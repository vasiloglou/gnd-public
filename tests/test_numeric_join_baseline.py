"""Differential controls for the experimental NJ1 solver-free baseline."""

import itertools
import random

import pytest

from gnd.discover.numeric_search import search


def oracle(rows):
    fits = []
    for a in itertools.product(range(-2, 3), repeat=len(rows[0]) - 1):
        terms = sum(x != 0 for x in a)
        if 0 < terms <= 4 and all(sum(x * c for x, c in zip(r, a)) == r[-1] for r in rows):
            fits.append((terms, sum(map(abs, a)), a))
    return min(fits)[2] if fits else None


@pytest.mark.parametrize("method", ["reduce", "enumerate"])
def test_exact_branches_against_raw_oracle(method):
    n = 2**53 + 1
    cases = [
        [(n, n + 1, -1), (n + 1, n + 2, -1)],
        [(2, 1)],
        [(1, 3)],
        [(0, 1)],
        [(1, 1, 1), (2, 2, 2)],
        [(1, 1, 3), (2, 2, 7)],
        [(1, 1, 5), (2, 2, 10)],
        [(1, 1, -3), (2, 2, -6)],
        [(0, 2, 0, 2), (1, 0, 1, 2)],
        [tuple(int(i == j) for j in range(5)) + (1,) for i in range(5)],
    ]
    rng = random.Random(41)
    for _ in range(30):
        width = rng.randint(1, 4)
        rows = [tuple(rng.randint(-3, 3) for _ in range(width)) for _ in range(rng.randint(1, 9))]
        coeff = [rng.randint(-2, 2) for _ in range(width)]
        cases.append([r + (sum(x * a for x, a in zip(r, coeff)),) for r in rows])
    for rows in cases:
        expected = oracle(rows)
        for ordered in (rows, list(reversed(rows))):
            assert search(ordered, method=method).coefficients == expected
    assert search([(1, 1, 1), (2, 2, 2)], method=method).coefficients == (0, 1)


def test_rank_and_inconsistent_augmented_rank():
    assert search([(1, 1, 2), (2, 2, 4)]).rank == 1
    outcome = search([(0, 0, 1), (0, 1, 1), (1, 0, 1)])
    assert (outcome.rank, outcome.augmented_rank, outcome.path) == (2, 3, "inconsistent")


def joined_inputs():
    from gnd.discover.numeric_join import Selection
    from gnd.discover.support import PopulationView, Work
    from gnd.documents import Model
    from gnd.population import Population

    selection = Selection("refund", "claim", "cents", "payment", "id", ("flat", "paid"))
    facts = []
    for name, key, amounts in [
        ("refund", "claim", ("cents",)),
        ("payment", "id", ("flat", "paid")),
    ]:
        roles = [{"role_name": key, "object_type": "key"}]
        roles.extend({"role_name": role, "object_type": "amount"} for role in amounts)
        facts.append({"id": name, "roles": roles})
    model = Model(
        version=1,
        object_types=[
            {"id": "key", "name": "Key", "kind": "value", "primitive": "String"},
            {"id": "amount", "name": "Amount", "kind": "value", "primitive": "Integer"},
        ],
        fact_types=facts,
    )
    left = [{"claim": k, "cents": i} for i, k in enumerate("abcd")]
    right = [{"id": k, "flat": 7, "paid": i} for i, k in enumerate("abce")]
    pop = Population(
        source="synthetic",
        model="test",
        covers=["refund", "payment"],
        facts={"refund": left + [left[0]], "payment": list(reversed(right))},
    )
    return PopulationView(model, pop, Work()), selection


def test_join_references_and_constant_slots():
    from gnd.discover.numeric_join import comparison_rules, discover_numeric

    view, selection = joined_inputs()
    result = discover_numeric(view, selection, eligible=view.fact_type_ids, redacted=set())
    assert result.sparse.coefficients == (0, 1)
    assert result.unmatched == (1, 1)
    assert result.constant_predictors == 1
    assert result.references == [("ft0#0", "ft1#3"), ("ft0#1", "ft1#2"), ("ft0#2", "ft1#1")]
    assert len(comparison_rules(selection, result)) == 3


@pytest.mark.parametrize(
    ("case", "reason"),
    [
        ("conflict", "conflicting-projection"),
        ("redaction", "redacted-role"),
        ("budget", "row-limit"),
        ("boolean", "invalid-value"),
        ("coverage", "ineligible-or-uncovered"),
        ("few", "insufficient-support"),
        ("constant", "constant-target"),
    ],
)
def test_join_refusals(case, reason):
    from gnd.discover.numeric_join import NumericRefusal, discover_numeric

    view, selection = joined_inputs()
    if case == "conflict":
        view.population.facts["payment"].append({"id": "e", "flat": 7, "paid": -999})
    if case == "boolean":
        view.population.facts["payment"][0]["paid"] = True
    if case == "few":
        del view.population.facts["payment"][1:]
    if case == "constant":
        for row in view.population.facts["refund"]:
            row["cents"] = 0
    with pytest.raises(NumericRefusal, match=reason):
        discover_numeric(
            view,
            selection,
            eligible=[] if case == "coverage" else view.fact_type_ids,
            redacted={("payment", "paid")} if case == "redaction" else set(),
            max_rows=0 if case == "budget" else 100,
        )
