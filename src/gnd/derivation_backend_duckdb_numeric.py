"""Exact numeric policy for the private DuckDB derivation worker.

DuckDB supplies bounded candidate joins and set semantics. This module owns the
narrow numeric representation and checks every exact operation before publication.
"""
from __future__ import annotations

import math
from fractions import Fraction

from gnd import exact_numbers, terms
from gnd.extensions import _aggregate_identity_token

# BIGINT is used for Integer columns. Exact text columns avoid implicit DOUBLE
# casts and preserve identity across the worker's SQL boundary.
STORED_TYPES = {
    "String": "VARCHAR", "Boolean": "BOOLEAN", "Integer": "BIGINT",
    "Decimal": "VARCHAR", "Rational": "VARCHAR",
}
HEAD_TYPES = {**STORED_TYPES, "Float": "DOUBLE"}
MIN_INT = -(1 << 63)
MAX_INT = (1 << 63) - 1
MAX_DECIMAL_DIGITS = 38
COMPARISONS = frozenset({"=", "!=", "<", "<=", ">", ">="})
EXACT_FUNCTIONS = frozenset({"add", "sub", "mul", "neg", "abs", "mod"})
FINAL_FUNCTIONS = EXACT_FUNCTIONS | {"round", "to_binary64"}


def _fits(number: Fraction) -> bool:
    limit = 10 ** MAX_DECIMAL_DIGITS
    return abs(number.numerator) < limit and number.denominator < limit


def cell_reason(value, primitive):
    if primitive == "String":
        return None if type(value) is str and "\x00" not in value else "unsupported-feature"
    if primitive == "Boolean":
        return None if type(value) is bool else "unsupported-feature"
    if primitive == "Integer":
        return None if type(value) is int and MIN_INT <= value <= MAX_INT else "unsupported-feature"
    if primitive in exact_numbers.KINDS:
        try:
            canonical = exact_numbers.parse(primitive, value)
        except ValueError:
            return "unsupported-feature"
        if str(canonical) != str(value):
            return "unsupported-feature"
        return None if _fits(canonical.ratio()) else "unsupported-precision"
    if primitive == "Float":
        return None if type(value) is float and math.isfinite(value) else "unsupported-feature"
    return "unsupported-feature"


def decode(value, primitive):
    """Decode only canonical, declared exact wire values."""
    if primitive in exact_numbers.KINDS:
        if type(value) is not str or cell_reason(value, primitive) is not None:
            raise ValueError("invalid exact wire cell")
        return exact_numbers.parse(primitive, value)
    if cell_reason(value, primitive) is not None:
        raise ValueError("invalid wire cell")
    return value


def allowed_term(term, *, final=False):
    """Total bounded admission for the scalar syntax used by this adapter."""
    pending = [(term, 1, final)]
    nodes = 0
    while pending:
        value, depth, final_position = pending.pop()
        nodes += 1
        if nodes > 256 or depth > 32:
            return False
        if isinstance(value, str):
            if "\x00" in value:
                return False
            continue
        if type(value) in (int, bool):
            continue
        if not isinstance(value, dict):
            return False
        kind = exact_numbers.literal(value)
        if kind:
            try:
                if str(exact_numbers.parse(kind, value[kind.lower()])) != value[kind.lower()]:
                    return False
            except ValueError:
                return False
            continue
        function = value.get("fn")
        arguments = value.get("args")
        functions = FINAL_FUNCTIONS if final_position else EXACT_FUNCTIONS
        if (set(value) != {"fn", "args"} or type(function) is not str
                or function not in functions or not isinstance(arguments, list)
                or len(arguments) != (
                    1 if function in {"neg", "abs", "to_binary64"} else 2
                )):
            return False
        pending.extend((arg, depth + 1, False) for arg in arguments)
    return True


def allowed_projection(rule, roles):
    head = rule.get("head")
    if not isinstance(head, dict) or set(head) != {name for name, _ in roles}:
        return False
    if not all(
        allowed_term(term, final=(primitive == "Float"))
        and (primitive != "Float"
             or isinstance(term, dict) and term.get("fn") == "round")
        for name, primitive in roles for term in (head[name],)
    ):
        return False
    where = rule.get("where", [])
    return (isinstance(where, list)
            and all(isinstance(item, dict)
                    and set(item) == {"left", "operator", "right"}
                    and type(item["operator"]) is str
                    and item["operator"] in COMPARISONS
                    and allowed_term(item["left"])
                    and allowed_term(item["right"])
                    for item in where))


def fold(function, primitive, values):
    """Fold canonical SQL DISTINCT contributions in the reference token order."""
    ordered = sorted(values, key=_aggregate_identity_token)
    if function == "count":
        return len(ordered), None
    if not ordered:
        return None, "unsupported-feature"
    if primitive not in {"Integer", "Decimal", "Rational"}:
        return None, "unsupported-feature"
    numbers = [Fraction(value.ratio() if isinstance(value, exact_numbers.ExactScalar)
                        else value) for value in ordered]
    if any(not _fits(number) for number in numbers):
        return None, "unsupported-precision"
    if function in {"sum", "avg"}:
        result = Fraction()
        for number in numbers:
            result += number
            if not _fits(result):
                return None, "unsupported-precision"
        if function == "avg":
            result /= len(numbers)
    elif function == "min":
        result = min(numbers)
    elif function == "max":
        result = max(numbers)
    else:
        return None, "unsupported-feature"
    if not _fits(result):
        return None, "unsupported-precision"
    if primitive == "Integer" and function != "avg":
        if result.denominator != 1 or not MIN_INT <= result.numerator <= MAX_INT:
            return None, "unsupported-precision"
        return result.numerator, None
    if primitive in exact_numbers.KINDS:
        kind = "Rational" if function == "avg" else primitive
        try:
            return exact_numbers.encode(kind, result), None
        except ValueError:
            return None, "unsupported-precision"
    return result, None


def _ratio(value):
    if isinstance(value, exact_numbers.ExactScalar):
        return value.ratio()
    if isinstance(value, Fraction):
        return value
    if type(value) is int:
        return Fraction(value)
    return None


def _bounded_term(term, binding):
    """Check every scalar subexpression in addition to its final value."""
    if isinstance(term, dict) and "fn" in term:
        for argument in term["args"]:
            failure = _bounded_term(argument, binding)
            if failure is not None:
                return failure
    if isinstance(term, dict) and term.get("fn") in {"add", "sub", "mul"}:
        operands = [
            _ratio(terms.evaluate_term(argument, binding).value)
            for argument in term["args"]
        ]
        if all(value is not None for value in operands):
            left, right = operands
            if term["fn"] == "mul":
                raw = (left.numerator * right.numerator,
                       left.denominator * right.denominator)
            else:
                left_cross = left.numerator * right.denominator
                right_cross = right.numerator * left.denominator
                raw = (left_cross, right_cross,
                       left.denominator * right.denominator,
                       left_cross + right_cross if term["fn"] == "add"
                       else left_cross - right_cross)
            if any(abs(value) >= 10 ** MAX_DECIMAL_DIGITS for value in raw):
                return "unsupported-precision"
    answer = terms.evaluate_term(term, binding)
    if not answer.available:
        return answer.reason
    ratio = _ratio(answer.value)
    if ratio is not None and not _fits(ratio):
        return "unsupported-precision"
    return None


def filter_binding(rule, binding):
    """Evaluate ordered typed filters, including every required width check."""
    for comparison in rule.get("where", ()):
        for side in ("left", "right"):
            failure = _bounded_term(comparison[side], binding)
            if failure is not None:
                return False, failure
        left = _ratio(terms.evaluate_term(comparison["left"], binding).value)
        right = _ratio(terms.evaluate_term(comparison["right"], binding).value)
        if left is not None and right is not None:
            limit = 10 ** MAX_DECIMAL_DIGITS
            if (abs(left.numerator * right.denominator) >= limit
                    or abs(right.numerator * left.denominator) >= limit):
                return False, "unsupported-precision"
        decision = terms.compare_terms(
            comparison["operator"], comparison["left"], comparison["right"],
            binding, bound_cross_product=True,
        )
        if not decision.available:
            return False, decision.reason
        if decision.value is not True:
            return False, None
    return True, None


def project_head(rule, roles, binding):
    """Materialize a head after its ordered filters have passed."""
    row = []
    for name, primitive in roles:
        failure = _bounded_term(rule["head"][name], binding)
        if failure is not None:
            return None, failure
        answer = terms.evaluate_term(rule["head"][name], binding)
        if not answer.available:
            return None, answer.reason
        try:
            value = terms.materialize_scalar(answer.value)
        except ValueError:
            return None, "term:head-non-integral"
        reason = cell_reason(value, primitive)
        if reason is not None:
            return None, reason
        row.append(str(value) if primitive in exact_numbers.KINDS else value)
    return tuple(row), None


def project(rule, roles, binding):
    """Apply post-aggregate filters, then materialize the declared head."""
    selected, failure = filter_binding(rule, binding)
    if failure is not None or not selected:
        return None, failure
    return project_head(rule, roles, binding)


def native_fold(connection, function, primitive, values):
    """Prove a scaled HUGEINT aggregation, then obtain its value from DuckDB."""
    expected, failure = fold(function, primitive, values)
    if failure is not None:
        return None, failure
    if function == "count":
        scale = 1
        scaled = [0] * len(values)
    else:
        fractions = [
            Fraction(value.ratio() if isinstance(value, exact_numbers.ExactScalar)
                     else value)
            for value in values
        ]
        scale = 1
        for number in fractions:
            scale = math.lcm(scale, number.denominator)
            if not _fits(Fraction(scale)):
                return None, "unsupported-precision"
        scaled = [number.numerator * (scale // number.denominator)
                  for number in fractions]
        # SUM may reorder inputs. The absolute total proves every ordering fits.
        if sum(abs(number) for number in scaled) > (1 << 127) - 1:
            return None, "unsupported-precision"
    connection.execute("CREATE TEMP TABLE numeric_work (v HUGEINT)")
    try:
        if scaled:
            connection.executemany(
                "INSERT INTO numeric_work VALUES (CAST(? AS HUGEINT))",
                [(str(number),) for number in scaled],
            )
        sql_function = {
            "count": "COUNT(*)", "sum": "SUM(v)", "min": "MIN(v)",
            "max": "MAX(v)", "avg": "SUM(v)",
        }[function]
        native = connection.execute(
            f"SELECT {sql_function} FROM numeric_work"
        ).fetchone()[0]
    finally:
        connection.execute("DROP TABLE numeric_work")
    if function == "count":
        return native, None
    if native is None:
        return None, "unsupported-feature"
    result = Fraction(native, scale)
    if function == "avg":
        result /= len(scaled)
    expected_ratio = (
        expected.ratio() if isinstance(expected, exact_numbers.ExactScalar)
        else Fraction(expected)
    )
    if result != expected_ratio:
        return None, "malformed-result"
    if primitive == "Integer" and function != "avg":
        return result.numerator, None
    if primitive in exact_numbers.KINDS:
        kind = "Rational" if function == "avg" else primitive
        return exact_numbers.encode(kind, result), None
    return result, None
