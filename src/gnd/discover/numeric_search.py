"""Exact bounded sparse equalities on aligned, varying integer predictors."""

from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations, product
from math import lcm
from time import perf_counter_ns


@dataclass
class Search:
    path: str
    coefficients: tuple[int, ...] | None = None
    rank: int | None = None
    augmented_rank: int | None = None
    tested: int = 0
    rows_touched: int = 0
    reduction_ns: int = 0
    search_ns: int = 0
    verify_ns: int = 0
    complete: bool = True


class _CandidateLimit(Exception):
    pass


def _count_candidate(result, limit):
    if limit is not None and result.tested >= limit:
        raise _CandidateLimit
    result.tested += 1


def _vectors(width, terms, magnitudes):
    """Visit exactly the vectors with this support size and number of twos."""
    for support in combinations(range(width), terms):
        for doubled in combinations(support, magnitudes):
            for signs in product((-1, 1), repeat=terms):
                vector = [0] * width
                for col, sign in zip(support, signs):
                    vector[col] = sign * (2 if col in doubled else 1)
                yield tuple(vector)


def _fits(rows, vector, result):
    terms = [(j, a) for j, a in enumerate(vector) if a]
    for row in rows:
        result.rows_touched += 1
        if sum(a * row[j] for j, a in terms) != row[-1]:
            return False
    return True


def _enumerate(rows, width, result, limit):
    # Fixed first-eight prefix. Only prefix survivors visit the remaining rows.
    prefix, rest = rows[:8], rows[8:]
    for terms in range(1, min(4, width) + 1):
        for magnitudes in range(terms + 1):
            best = None
            for vector in _vectors(width, terms, magnitudes):
                _count_candidate(result, limit)
                if (
                    _fits(prefix, vector, result)
                    and _fits(rest, vector, result)
                    and (best is None or vector < best)
                ):
                    best = vector
            if best is not None:
                return best
    return None


def _integer_equations(basis):
    equations = {}
    for pivot, row in basis.items():
        scale = lcm(*(x.denominator for x in row))
        equations[pivot] = tuple(int(x * scale) for x in row)
    return equations


def _basis(rows, width, result):
    """Incremental augmented RREF. Only independent rows incur rational elimination.

    Between basis changes, a row is in its span iff every nonpivot coordinate
    equals the linear combination of the basis rows fixed by its pivot entries.
    Cache those exact column tests with denominators cleared.
    """
    basis = {}
    tests = []
    for row in rows:
        result.rows_touched += 1
        if basis and all(
            row[j] * scale == sum(row[p] * w for p, w in weights) for j, scale, weights in tests
        ):
            continue
        residual = list(map(Fraction, row))
        for p, equation in basis.items():
            factor = residual[p]
            if factor:
                residual = [x - factor * y for x, y in zip(residual, equation)]
        pivot = next((j for j, value in enumerate(residual) if value), None)
        if pivot is None:
            continue
        new = [x / residual[pivot] for x in residual]
        for p, equation in basis.items():
            factor = equation[pivot]
            if factor:
                basis[p] = [x - factor * y for x, y in zip(equation, new)]
        basis[pivot] = new
        if len(basis) == width + 1:
            break
        tests = []
        for col in range(width + 1):
            if col not in basis:
                scale = lcm(*(eq[col].denominator for eq in basis.values()))
                weights = [(p, int(eq[col] * scale)) for p, eq in basis.items() if eq[col]]
                tests.append((col, scale, weights))
    return _integer_equations(basis)


def _reduced(rows, width, result, limit):
    start = perf_counter_ns()
    equations = _basis(rows, width, result)
    result.reduction_ns = perf_counter_ns() - start
    result.augmented_rank = len(equations)
    result.rank = len(equations) - (width in equations)
    if width in equations:
        result.path = "inconsistent"
        return None
    free = [j for j in range(width) if j not in equations]
    result.path = "free-enumeration" if free else "full-rank"
    best = None
    for terms in range(min(4, len(free)) + 1):
        if best and terms > best[0]:
            break
        for twos in range(terms + 1):
            for assignment in _vectors(len(free), terms, twos):
                _count_candidate(result, limit)
                vector = [0] * width
                for col, val in zip(free, assignment):
                    vector[col] = val
                for pivot, equation in equations.items():
                    numerator = equation[-1] - sum(equation[j] * vector[j] for j in free)
                    value, rem = divmod(numerator, equation[pivot])
                    if rem or abs(value) > 2:
                        break
                    vector[pivot] = value
                else:
                    size = sum(x != 0 for x in vector)
                    score = size, sum(map(abs, vector)), tuple(vector)
                    if 1 <= size <= 4 and (best is None or score < best):
                        best = score
    return best[2] if best else None


def search(rows, *, method="reduce", max_candidates=None):
    """Rows are predictor integers followed by target, as produced by numeric_join."""
    width = len(rows[0]) - 1
    if not 1 <= width <= 12 or method not in ("enumerate", "reduce"):
        raise ValueError("invalid sparse search configuration")
    if max_candidates is not None and (type(max_candidates) is not int or max_candidates < 0):
        raise ValueError("max_candidates must be a nonnegative integer")
    result = Search(method)
    start = perf_counter_ns()
    solve = _enumerate if method == "enumerate" else _reduced
    try:
        result.coefficients = solve(rows, width, result, max_candidates)
    except _CandidateLimit:
        result.complete = False
    result.search_ns = perf_counter_ns() - start - result.reduction_ns
    start = perf_counter_ns()
    if result.coefficients is not None and not _fits(rows, result.coefficients, result):
        raise ArithmeticError("invalid sparse optimum on original rows")
    result.verify_ns = perf_counter_ns() - start
    return result
