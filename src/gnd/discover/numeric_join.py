"""Discover checked numeric comparisons on one declared, integer-valued equijoin."""

import hashlib
import json
from dataclasses import dataclass
from time import perf_counter_ns

from gnd.discover.candidates import Candidate
from gnd.discover.numeric_search import Search, search
from gnd.discover.support import EXAMPLES_MAX, PopulationView, Subjects, identity
from gnd.terms import compile_membership

FAMILY = "numeric-join"


class NumericRefusal(ValueError):
    """The selected population cannot support this family."""


@dataclass(frozen=True)
class Selection:
    left: str
    left_key: str
    target: str
    right: str
    right_key: str
    predictors: tuple[str, ...]
    guards: tuple[str, ...] = ()


@dataclass
class Result:
    sparse: Search
    direct: list[tuple[int, str]]
    references: list[tuple[str, str]]
    unmatched: tuple[int, int]
    constant_predictors: int
    join_ns: int
    scan_ns: int
    bindings: list[tuple[tuple[int, ...], int, tuple]]
    checker_bindings: int
    multiplicities: list[int]


def _index(view, fact, key, names, eligible, redacted, guards=()):
    if fact not in eligible or fact not in view.population.covers:
        raise NumericRefusal("ineligible-or-uncovered")
    roles = {r.name: r for r in view.roles[fact]}
    selected = (key, *names, *guards)
    if len(set(selected)) != len(selected) or any(n not in roles for n in selected):
        raise NumericRefusal("invalid-roles")
    if any((fact, n) in redacted for n in selected):
        raise NumericRefusal("redacted-role")
    if any(roles[n].primitive != "Integer" for n in names):
        raise NumericRefusal("non-integer-role")
    if any(roles[n].primitive not in {"Boolean", "String"} for n in guards):
        raise NumericRefusal("invalid-guard-role")
    rows = view.population.facts.get(fact, ())
    index = {}
    duplicate_rows = {}

    def full_row(position):
        return tuple(identity(rows[position].get(r.name), r.primitive) for r in roles.values())

    for i, row in enumerate(rows):
        values = tuple(row.get(n) for n in names)
        token = identity(row.get(key), roles[key].primitive)
        if token is None or any(type(v) is not int for v in values):
            raise NumericRefusal("invalid-value")
        guard_values = tuple(row.get(n) for n in guards)
        if any(type(v) is not (bool if roles[n].primitive == "Boolean" else str)
               for n, v in zip(guards, guard_values, strict=True)):
            raise NumericRefusal("invalid-guard-value")
        if token in index:
            if (values, guard_values) != index[token][:2]:
                raise NumericRefusal("conflicting-projection")
            if token not in duplicate_rows:
                duplicate_rows[token] = {full_row(index[token][2])}
            duplicate_rows[token].add(full_row(i))
        else:
            index[token] = (values, guard_values, i)
    return roles[key].object_type, index, {key: len(group) for key, group in duplicate_rows.items()}


def discover_numeric(
    view: PopulationView,
    s: Selection,
    *,
    eligible,
    redacted,
    method="policy",
    max_rows=100_000,
    max_candidates=None,
):
    """Discover on the same covered, disclosure-filtered inputs as the other families."""
    start = perf_counter_ns()
    if s.left == s.right or not 1 <= len(s.predictors) <= 12 or len(s.guards) > 8:
        raise NumericRefusal("invalid-selection")
    if sum(len(view.population.facts.get(f, ())) for f in (s.left, s.right)) > max_rows:
        raise NumericRefusal("row-limit")
    lt, left, left_counts = _index(view, s.left, s.left_key, (s.target,), eligible, redacted)
    rt, right, right_counts = _index(view, s.right, s.right_key, s.predictors, eligible, redacted, s.guards)
    if lt != rt:
        raise NumericRefusal("incompatible-keys")
    rows, refs, bindings = [], [], []
    multiplicities = []
    checker_bindings = 0
    for key, (target, _, left_index) in left.items():
        if key in right:
            values, guard_values, right_index = right[key]
            multiplicity = left_counts.get(key, 1) * right_counts.get(key, 1)
            multiplicities.append(multiplicity)
            checker_bindings += multiplicity
            if checker_bindings > max_rows:
                raise NumericRefusal("join-limit")
            bindings.append((values, target[0], guard_values))
            rows.append(values + target)
            refs.append((view.fact_id(s.left, left_index), view.fact_id(s.right, right_index)))
    if len(rows) < 3:
        raise NumericRefusal("insufficient-support")
    if all(r[-1] == rows[0][-1] for r in rows):
        raise NumericRefusal("constant-target")
    join_ns = perf_counter_ns() - start
    start = perf_counter_ns()
    active, direct = [], []
    for j in range(len(s.predictors)):
        if all(r[j] == rows[0][j] for r in rows):
            continue
        active.append(j)
        le = all(r[-1] <= r[j] for r in rows)
        ge = all(r[-1] >= r[j] for r in rows)
        if le and ge:
            direct.append((j, "="))
        if le:
            direct.append((j, "<="))
        if ge:
            direct.append((j, ">="))
    if not active:
        raise NumericRefusal("constant-predictors")
    excluded = len(s.predictors) - len(active)
    if excluded:
        rows = [tuple(r[j] for j in active) + (r[-1],) for r in rows]
    if method == "policy":
        method = "enumerate" if len(active) <= 2 or any(op == "=" for _, op in direct) else "reduce"
    scan_ns = perf_counter_ns() - start
    try:
        sparse = search(rows, method=method, max_candidates=max_candidates)
    except TimeoutError:
        sparse = Search(method, complete=False)
    if excluded and sparse.coefficients is not None:
        restored = [0] * len(s.predictors)
        for j, a in zip(active, sparse.coefficients):
            restored[j] = a
        sparse.coefficients = tuple(restored)
    return Result(
        sparse,
        direct,
        refs,
        (len(left) - len(rows), len(right) - len(rows)),
        excluded,
        join_ns,
        scan_ns,
        bindings,
        checker_bindings,
        multiplicities,
    )


def comparison_rules(s, result):
    """Structured guarded comparisons. Share the simple direct/sparse equality."""
    rules = []

    def add(op, rhs):
        lhs_bind = {s.left_key: "$k", s.target: "$y"}
        rhs_bind = {s.right_key: "$k"}
        rhs_bind.update((r, f"$x{i}") for i, r in enumerate(s.predictors))
        comparison = {"operator": op, "left": "$y", "right": rhs}
        rule = {
            "type": "guarded",
            "antecedent": [
                {"fact_type": s.left, "bind": lhs_bind},
                {"fact_type": s.right, "bind": rhs_bind},
            ],
            "consequent": {"comparison": comparison},
        }
        if rule not in rules:
            rules.append(rule)

    for i, op in result.direct:
        add(op, f"$x{i}")
    if result.sparse.coefficients:
        terms = []
        for i, a in enumerate(result.sparse.coefficients):
            if a:
                var = f"$x{i}"
                terms.append(var if a == 1 else {"fn": "mul", "args": [a, var]})
        rhs = terms[0]
        for term in terms[1:]:
            rhs = {"fn": "add", "args": [rhs, term]}
        add("=", rhs)
    return rules


def templates(selection, result, *, show_values=False):
    """Keep open choices separate from the production fit and from any expected answer."""
    if not selection.guards:
        return []
    choices = []
    for index, role in enumerate(selection.guards):
        values = {guards[index] for _, _, guards in result.bindings}
        if all(type(v) is bool for v in values):
            values = {False, True}
        elif not show_values:
            raise NumericRefusal("categorical-disclosure")
        if any(compile_membership([v]) is None for v in values):
            raise NumericRefusal("unsupported-guard-literal")
        choices.extend((role, literal) for literal in sorted(values))
    if len(choices) > 32:
        raise NumericRefusal("guard-domain-limit")
    return [
        {
            "kind": "conditional-fee",
            "join": [[selection.left, selection.left_key], [selection.right, selection.right_key]],
            "target": [selection.left, selection.target],
            "base": [selection.right, base],
            "predicates": [{"role": role, "equals": literal} for role, literal in choices],
            "fee_domain": [1, 1_000_000],
        }
        for base in selection.predictors
    ]


def _linear(term, variables):
    if type(term) is int:
        return {("integer",): term}
    if isinstance(term, str) and term in variables:
        return {variables[term]: 1}
    if not isinstance(term, dict):
        return None
    fn, args = term.get("fn"), term.get("args", ())
    if len(args) != 2:
        return None
    if fn == "mul":
        first, second = args
        for scale, other in ((first, second), (second, first)):
            if type(scale) is int:
                terms = _linear(other, variables)
                if terms is not None:
                    return {k: scale * v for k, v in terms.items()}
        return None
    if fn not in ("add", "sub"):
        return None
    left, right = (_linear(arg, variables) for arg in args)
    if left is None or right is None:
        return None
    for k, v in right.items():
        left[k] = left.get(k, 0) + (v if fn == "add" else -v)
    return left


def rule_key(rule):
    """Identify linear guarded comparisons modulo variable, atom and term order."""
    if rule.get("type") != "guarded" or rule.get("negate"):
        return None
    comparison = rule.get("consequent", {}).get("comparison")
    atoms = rule.get("antecedent", ())
    if not isinstance(comparison, dict) or len(atoms) != 2:
        return None
    if atoms[0]["fact_type"] == atoms[1]["fact_type"]:
        return None
    occurrences = {}
    literals = []
    for atom in atoms:
        for role, value in atom.get("bind", {}).items():
            coord = (atom["fact_type"], role)
            if isinstance(value, str) and value.startswith("$"):
                occurrences.setdefault(value, []).append(coord)
            else:
                literals.append((coord, type(value).__name__, value))
    variables = {v: tuple(sorted(coords)) for v, coords in occurrences.items()}
    filters = []
    for predicate in rule.get("where", ()):
        var, values = predicate.get("left"), predicate.get("right")
        if (not isinstance(var, str) or var not in variables or predicate.get("operator") not in {"in", "not in"}
                or not isinstance(values, list) or not all(isinstance(v, str) for v in values)):
            return None
        filters.append((variables[var], predicate["operator"], sorted(set(values))))
    terms = _linear({"fn": "sub", "args": [comparison.get("left"), comparison.get("right")]}, variables)
    op = comparison.get("operator")
    if terms is None or op not in ("<=", ">=", "="):
        return None
    encoded = sorted((json.dumps(k), v) for k, v in terms.items() if v)
    if op == ">=" or (op == "=" and encoded and encoded[0][1] < 0):
        encoded = [(k, -v) for k, v in encoded]
    shape = [sorted(coords for coords in variables.values() if len(coords) > 1), sorted(literals),
             "=" if op == "=" else "<=", encoded]
    if filters:
        shape.append(sorted(filters))
    return json.dumps(shape)


def candidates_for(view, selection, result):
    subjects = Subjects(len(result.references), 0,
                        tuple(":".join(pair) for pair in result.references[:EXAMPLES_MAX]), ())
    candidates = []
    for rule in comparison_rules(selection, result):
        for side, atom in enumerate(rule["antecedent"]):
            for i, role in enumerate(view.roles[atom["fact_type"]]):
                atom["bind"].setdefault(role.name, f"$unused{side}_{i}")
        key = rule_key(rule)
        rule["id"] = "nj_" + hashlib.sha256(key.encode()).hexdigest()[:24]
        candidates.append(Candidate(FAMILY, None, rule, subjects))
    return candidates


def generate(view, selection, *, eligible, redacted, show_values=False):
    try:
        result = discover_numeric(view, selection, eligible=eligible, redacted=redacted)
    except NumericRefusal as error:
        return [], {"status": "refused", "reason": str(error), "templates": []}, None
    template_report = {}
    try:
        hypotheses = templates(selection, result, show_values=show_values)
    except NumericRefusal as error:
        hypotheses = []
        template_report["template_reason"] = str(error)
    sparse = result.sparse
    status = "incomplete" if not sparse.complete else "no-fit" if sparse.coefficients is None else "fit"
    return candidates_for(view, selection, result), {
        "status": status, "coefficients": sparse.coefficients, "direct": result.direct,
        "support": len(result.references), "references": result.references[:EXAMPLES_MAX],
        "unmatched": result.unmatched, "constant_predictors": result.constant_predictors,
        "templates": hypotheses, **template_report,
        "search": {"path": sparse.path, "complete": sparse.complete, "rank": sparse.rank,
                   "augmented_rank": sparse.augmented_rank, "tested": sparse.tested,
                   "rows_touched": sparse.rows_touched},
    }, result
