"""Native C1 controls for the privately injected DuckDB derivation adapter."""
from __future__ import annotations

import json
import multiprocessing
import time
from dataclasses import replace

import pytest

from gnd import api, exact_numbers
from gnd.derivation_backend_duckdb import DuckDBAdapter, _Session
from gnd.derivation_backend_duckdb_numeric import project
from gnd.derivation_backend_process import SnapshotSession, _worker
from gnd.derivation_backends import (
    _REGISTERED,
    BackendRefused,
    Clause,
    Component,
    Plan,
    check_support,
    validate_output,
)
from gnd.extensions import _TypedRelation
from tests.test_derivation_backend_api import _pair

ROLES = (("left", "String"), ("right", "String"))


def _relation(name, rows, *, covered=True):
    return _TypedRelation(name, ROLES, tuple(rows), covered=covered)


def _atom(name, **bindings):
    return {"fact_type": name, "bind": bindings}


def _clause(head, index, body, *, negative=(), where=(), projection=None):
    rule = {
        "body": list(body),
        "negate": list(negative),
        "head": projection or {"left": "$x", "right": "$y"},
    }
    if where:
        rule["where"] = list(where)
    kinds = ("positive", "negation") if negative else ("positive",)
    return Clause(head, index, kinds, rule, rule)


def _plan(*components, base):
    heads = tuple(head for component in components for head in component.heads)
    return Plan(heads, tuple(components), {head: ROLES for head in heads}, base)


def _component(head, *clauses):
    return Component((head,), clauses)


def _base():
    return {
        "pair": _relation("pair", (
            ("a", "b"), ("a", "b"), ("a", "a"),
            ("A", "b"), ("é\n", "quote'\n"),
        )),
        "blocked": _relation("blocked", (("a", "b"), ("A", "b"))),
    }


def _eligible():
    return _clause(
        "eligible", 0, (_atom("pair", left="$x", right="$y"),),
        negative=(_atom("blocked", left="$x", right="$y"),),
    )


def _swapped():
    return _clause(
        "swapped", 0, (_atom("eligible", left="$y", right="$x"),),
        projection={"left": "$x", "right": "$y"},
    )


def _proof_documents(tmp_path, proofs):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["object_types"] = [
        {"id": "decimal", "name": "Decimal", "kind": "value", "primitive": "Decimal"},
        {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"},
    ]

    def decimal_roles(*names):
        return [{"object_type": "decimal", "role_name": name} for name in names]

    document["fact_types"] = [
        {"id": "pair", "reading": "{Decimal} pairs {Decimal} via {Integer}",
         "roles": [*decimal_roles("lhs", "rhs"),
                   {"object_type": "integer", "role_name": "proof"}]},
        {"id": "selected", "reading": "{Decimal} is selected with {Decimal}",
         "roles": decimal_roles("a", "b"), "derivation": "derived",
         "derivation_rule": {
             "body": [_atom("pair", lhs="$a", rhs="$b", proof="$proof")],
             "where": [{"left": "$a", "operator": "=", "right": "$b"}],
             "head": {"a": "$a", "b": "$b"},
         }},
        {"id": "joined", "reading": "{Decimal} reaches {Decimal}",
         "roles": decimal_roles("start", "finish"), "derivation": "derived",
         "derivation_rule": {
             "body": [_atom("selected", a="$a", b="$b"),
                      _atom("selected", a="$b", b="$c")],
             "head": {"start": "$a", "finish": "$c"},
         }},
        {"id": "total", "reading": "{Decimal} has sum {Decimal}",
         "roles": decimal_roles("a", "value"), "derivation": "derived",
         "derivation_rule": {
             "body": [_atom("selected", a="$a", b="$b")],
             "aggregate": {
                 "fn": "sum", "of": "$b", "over": ["$b"], "as": "$sum",
             },
             "head": {"a": "$a", "value": "$sum"},
         }},
        {"id": "seed", "reading": "{Integer} is a seed",
         "roles": [{"object_type": "integer", "role_name": "value"}]},
        {"id": "witness", "reading": "{Integer} is witnessed",
         "roles": [{"object_type": "integer", "role_name": "value"}],
         "derivation": "derived",
         "derivation_rule": {
             "body": [_atom("seed", value="$value")],
             "head": {"value": "$value"},
         }},
    ]
    document["operations"] = []
    document["constraints"] = []
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture",
                       "covers": ["pair", "seed"]},
        "facts": {
            "pair": [{"lhs": "1", "rhs": "1", "proof": proof}
                     for proof in range(proofs)],
            "seed": [{"value": 7}],
        },
    }))
    return model, population


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("proofs", [315, 316, 10_001])
def test_public_projected_relation_is_a_set_in_later_strata(
    tmp_path, monkeypatch, proofs
):
    model, population = _proof_documents(tmp_path, proofs)
    expected = {
        "selected": [{"fact_type": "selected", "status": "complete",
                      "rows": [{"a": "1", "b": "1"}]}],
        "joined": [{"fact_type": "joined", "status": "complete",
                    "rows": [{"start": "1", "finish": "1"}]}],
        "total": [{"fact_type": "total", "status": "complete",
                   "rows": [{"a": "1", "value": "1"}]}],
    }
    with api.prepare_derivations(model, population) as reference:
        python = {name: reference.evaluate(fact_types=[name])
                  for name in expected}
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = {name: native.evaluate(fact_types=[name])
                  for name in expected}
    assert actual == python == expected


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("proofs", [100_000, 100_001])
def test_public_duplicate_proof_budget_and_recoverable_reuse(
    tmp_path, monkeypatch, proofs
):
    model, population = _proof_documents(tmp_path, proofs)
    selected = [{"fact_type": "selected", "status": "complete",
                 "rows": [{"a": "1", "b": "1"}]}]
    witness = [{"fact_type": "witness", "status": "complete",
                "rows": [{"value": 7}]}]
    with api.prepare_derivations(model, population) as reference:
        assert reference.evaluate(fact_types=["selected"]) == selected
        assert reference.evaluate(fact_types=["witness"]) == witness
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        if proofs == 100_000:
            assert native.evaluate(fact_types=["selected"]) == selected
        else:
            assert native.evaluate_result(fact_types=["selected"]) == {
                "backend": "duckdb", "status": "refused",
                "reason": "resource-limit", "extensions": [],
            }
        worker = native._session._process
        assert worker is not None and worker.is_alive()
        assert native.evaluate(fact_types=["witness"]) == witness
        assert native._session._process is worker and worker.is_alive()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("reverse", [False, True])
def test_public_mixed_predicate_selects_one_of_100001_proofs(
    tmp_path, monkeypatch, reverse
):
    model, population = _proof_documents(tmp_path, 100_001)
    document = json.loads(model.read_text())
    selected = next(fact for fact in document["fact_types"]
                    if fact["id"] == "selected")
    integer = {"left": "$proof", "operator": ">=", "right": 0}
    exact = {"left": "$a", "operator": "=", "right": "$b"}
    selected["derivation_rule"]["where"] = (
        [exact, integer] if reverse else [integer, exact]
    )
    model.write_text(json.dumps(document))
    facts = json.loads(population.read_text())
    for proof, pair in enumerate(facts["facts"]["pair"]):
        pair["lhs"] = str(proof - 50_000)
        pair["rhs"] = "-2"
    population.write_text(json.dumps(facts))
    expected = [{"fact_type": "selected", "status": "complete",
                 "rows": [{"a": "-2", "b": "-2"}]}]
    with api.prepare_derivations(model, population) as reference:
        assert reference.evaluate(fact_types=["selected"]) == expected
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        assert native.evaluate(fact_types=["selected"]) == expected


@pytest.mark.derivation_oracle
def test_public_aggregate_projection_deduplicates_before_join(
    tmp_path, monkeypatch
):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["object_types"] = [
        {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"},
        {"id": "decimal", "name": "Decimal", "kind": "value", "primitive": "Decimal"},
        {"id": "sample", "name": "Sample", "kind": "value", "primitive": "String"},
    ]
    document["fact_types"] = [
        {"id": "observation", "reading": "{Integer} has {Sample} worth {Decimal}",
         "roles": [
             {"object_type": "integer", "role_name": "key"},
             {"object_type": "sample", "role_name": "sample"},
             {"object_type": "decimal", "role_name": "value"},
         ]},
        {"id": "bucket", "reading": "{Integer} has bucket sum {Decimal}",
         "roles": [
             {"object_type": "integer", "role_name": "parity"},
             {"object_type": "decimal", "role_name": "total"},
         ],
         "derivation": "derived", "derivation_rule": {
             "body": [_atom("observation", key="$key", sample="$sample",
                            value="$value")],
             "aggregate": {
                 "fn": "sum", "of": "$value", "over": ["$sample"], "as": "$sum",
             },
             "head": {
                 "parity": {"fn": "mod", "args": ["$key", 2]},
                 "total": "$sum",
             },
         }},
        {"id": "echo", "reading": "{Integer} echoes {Decimal}",
         "roles": [
             {"object_type": "integer", "role_name": "class"},
             {"object_type": "decimal", "role_name": "amount"},
         ],
         "derivation": "derived", "derivation_rule": {
             "body": [_atom("bucket", parity="$parity", total="$total"),
                      _atom("bucket", parity="$parity", total="$total")],
             "head": {"class": "$parity", "amount": "$total"},
         }},
    ]
    document["operations"] = []
    document["constraints"] = []
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture",
                       "covers": ["observation"]},
        "facts": {"observation": [
            {"key": key, "sample": f"s{key}", "value": "1"}
            for key in range(450)
        ]},
    }))
    expected_rows = [{"class": key, "amount": "1"} for key in (0, 1)]
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=["echo"])
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.evaluate(fact_types=["echo"])
    assert actual[0]["status"] == python[0]["status"] == "complete"
    assert {tuple(row.items()) for row in actual[0]["rows"]} == {
        tuple(row.items()) for row in python[0]["rows"]
    } == {tuple(row.items()) for row in expected_rows}
    assert len(actual[0]["rows"]) == len(python[0]["rows"]) == 2


@pytest.mark.derivation_oracle
def test_rounded_float_is_final_only_even_for_noncomparison_consumers():
    base = {"observation": _TypedRelation(
        "observation", (("sample", "String"), ("number", "Integer")),
        (("one", 1), ("two", 2)),
    )}
    rounded_roles = (("sample", "String"), ("value", "Float"))
    ids_roles = (("sample", "String"),)
    round_rule = {
        "body": [_atom("observation", sample="$sample", number="$number")],
        "aggregate": {
            "fn": "avg", "of": "$number", "over": ["$sample"], "as": "$mean",
        },
        "head": {
            "sample": "all", "value": {"fn": "round", "args": ["$mean", 0]},
        },
    }
    first = Component(("rounded",), (
        Clause("rounded", 0, ("positive", "aggregate"), round_rule, round_rule),
    ))
    final = Plan(("rounded",), (first,), {"rounded": rounded_roles}, base)
    adapter = DuckDBAdapter()
    assert adapter.supports_plan(final)
    session = adapter.prepare(base, {"rounded", "ids"})
    try:
        assert session.run(final, 1000)["relations"]["rounded"] == [["all", 2.0]]
        session.reset()
        observed = _atom("observation", sample="$id", number="$number")
        rounded = _atom("rounded", sample="$label", value="$float")
        consumers = {
            "join": {
                "body": [rounded, rounded, observed],
                "head": {"sample": "$id"},
            },
            "negation": {
                "body": [rounded, observed],
                "negate": [rounded],
                "head": {"sample": "$id"},
            },
            "aggregate": {
                "body": [rounded, observed],
                "aggregate": {
                    "fn": "count", "of": "$number", "over": ["$id"],
                    "as": "$count",
                },
                "head": {"sample": "$id"},
            },
            "domain": {
                "body": [observed],
                "aggregate": {
                    "fn": "count", "of": "$number", "over": ["$id"],
                    "as": "$count",
                    "domain": _atom("rounded", sample="$id"),
                },
                "head": {"sample": "$id"},
            },
            "recursion": {
                "body": [rounded, observed],
                "head": {"sample": "$id"},
            },
        }
        for name, rule in consumers.items():
            kinds = {
                "negation": ("positive", "negation"),
                "aggregate": ("positive", "aggregate"),
                "domain": ("positive", "aggregate"),
                "recursion": ("positive", "recursive"),
            }.get(name, ("positive",))
            second = Component(("ids",), (
                Clause("ids", 0, kinds, rule, rule),
            ))
            plan = Plan(
                ("rounded", "ids"), (first, second),
                {"rounded": rounded_roles, "ids": ids_roles}, base,
            )
            assert not adapter.supports_plan(plan), name
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-feature"
            assert session._derived_tables == []
        assert session.run(final, 1000)["relations"]["rounded"] == [["all", 2.0]]
        session.reset()
        float_filter = {
            "where": [{"left": "$float", "operator": "=", "right": "$float"}],
            "head": {"value": {"fn": "round", "args": [1, 0]}},
        }
        with pytest.raises(BackendRefused) as error:
            session._compile_terms(
                float_filter, (("value", "Float"),),
                {"float": "a0.c0"}, {"float": "Float"}, [], [], ["t0 AS a0"],
            )
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_derived_batch_codec_preserves_binary_and_exact_identity():
    roles = (("label", "String"), ("number", "Integer"),
             ("decimal", "Decimal"), ("rational", "Rational"),
             ("rounded", "Float"), ("enabled", "Boolean"))
    rows = [
        (f"é\n{index}", (1 << 53) + 1 + index, "0.1", "1/3", 0.5, True)
        for index in range(10_001)
    ]
    session = DuckDBAdapter().prepare({}, set())
    try:
        session.connection.execute(
            "CREATE TEMP TABLE d0 (c0 VARCHAR, c1 BIGINT, c2 VARCHAR, "
            "c3 VARCHAR, c4 DOUBLE, c5 BOOLEAN)"
        )
        for start in range(0, len(rows), 10000):
            session._insert_chunk(
                "d0", roles, rows[start:start + 10000], count_load=False
            )
        assert session.connection.execute(
            "SELECT * FROM d0 WHERE c1 IN (?, ?) ORDER BY c1",
            [(1 << 53) + 1, (1 << 53) + 10_001],
        ).fetchall() == [rows[0], rows[-1]]
        assert session.loaded_rows == 0
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_large_selective_base_is_loaded_without_spending_query_work():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    roles = (("n", "Integer"),)
    base = {"number": _TypedRelation(
        "number", roles, tuple((n,) for n in range(100_001))
    )}
    rule = {
        "body": [_atom("number", n="$n")],
        "where": [{"left": "$n", "operator": "=", "right": 100_000}],
        "head": {"n": "$n"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        assert session.loaded_rows == 100_001
        first = session.run(plan, 1000)
        assert first["intermediate_rows"] == 1
        assert first["relations"]["selected"] == [[100_000]]
        session.reset()
        assert session.run(plan, 1000)["relations"]["selected"] == [[100_000]]
        assert session.load_batches == 1
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("primitive", ["Integer", "Decimal", "Rational"])
def test_exact_equality_selects_one_of_100001_bindings(primitive):
    from decimal import Decimal
    from fractions import Fraction

    roles = (("source_value", primitive), ("target_value", primitive))
    if primitive == "Integer":
        values = tuple(range(100_001))
        numeric = int
    elif primitive == "Decimal":
        values = tuple(str(index) for index in range(100_001))
        numeric = Decimal
    else:
        values = tuple(f"{index}/1" for index in range(100_001))
        numeric = Fraction
    target = values[-1]
    rows = tuple((value, target) for value in values)
    python = [list(row) for row in rows if numeric(row[0]) == numeric(row[1])]
    assert python == [[target, target]]
    base = {"pair": _TypedRelation("pair", roles, rows)}
    rule = {
        "body": [_atom("pair", source_value="$candidate",
                       target_value="$target")],
        "where": [{"left": "$candidate", "operator": "=", "right": "$target"}],
        "head": {"source_value": "$candidate", "target_value": "$target"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    check_support(DuckDBAdapter(), plan, "duckdb")
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        assert session.loaded_rows == 100_001
        first = session.run(plan, 1000)
        assert first["intermediate_rows"] == 1
        assert first["relations"]["selected"] == python
        assert validate_output(first, plan, "duckdb")["selected"].rows == (
            (target, target),
        )
        session.reset()
        assert session.run(plan, 1000)["relations"]["selected"] == python
        assert session.load_batches == 1
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_exact_filter_counts_survivors_before_distinct_and_reuses_session():
    roles = (("left_number", "Decimal"), ("right_number", "Decimal"))
    source_roles = (*roles, ("proof", "Integer"))
    rows = tuple(("1", "1", proof) for proof in range(100_001))
    base = {"pair": _TypedRelation("pair", source_roles, rows)}

    def plan_for(operator):
        rule = {
            "body": [_atom("pair", left_number="$left", right_number="$right",
                           proof="$proof")],
            "where": [{"left": "$left", "operator": operator, "right": "$right"}],
            "head": {"left_number": "$left", "right_number": "$right"},
        }
        return _numeric_case(
            base, "selected", roles, rule, kind=("positive", "filter")
        )

    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan_for("="), 1000)
        assert error.value.reason == "resource-limit"
        assert session._derived_tables == []
        empty = session.run(plan_for("!="), 1000)
        assert empty["intermediate_rows"] == 0
        assert empty["relations"]["selected"] == []
        session.reset()
        assert session.run(plan_for("!="), 1000)["relations"]["selected"] == []
        assert session.load_batches == 1
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(
    ("primitive", "rows", "expected"),
    [
        ("Decimal", (("2", "10"), ("10", "2")), [["2", "10"]]),
        ("Rational", (("2/1", "10/1"), ("10/1", "2/1")),
         [["2/1", "10/1"]]),
    ],
)
def test_exact_ordering_uses_numeric_comparison(primitive, rows, expected):
    roles = (("source_value", primitive), ("target_value", primitive))
    base = {"pair": _TypedRelation("pair", roles, rows)}
    rule = {
        "body": [_atom("pair", source_value="$source", target_value="$target")],
        "where": [{"left": "$source", "operator": "<", "right": "$target"}],
        "head": {"source_value": "$source", "target_value": "$target"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        actual = session.run(plan, 1000)
        assert actual["intermediate_rows"] == 1
        assert actual["relations"]["selected"] == expected
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator", ["=", "!="])
def test_decimal_comparison_18_19_character_boundary(operator):
    from decimal import Decimal

    roles = (("source_value", "Decimal"), ("target_value", "Decimal"))
    rows = (
        ("999999999999999999", "999999999999999999"),
        ("999999999999999998", "999999999999999999"),
        ("1000000000000000000", "1000000000000000000"),
        ("1000000000000000000", "1000000000000000001"),
        ("1000000000000000000", "999999999999999999"),
    )
    python = [
        list(row) for row in rows
        if (Decimal(row[0]) == Decimal(row[1])) == (operator == "=")
    ]
    assert python == [
        list(rows[index]) for index in ((0, 2) if operator == "=" else (1, 3, 4))
    ]
    base = {"pair": _TypedRelation("pair", roles, rows)}
    rule = {
        "body": [_atom("pair", source_value="$source", target_value="$target")],
        "where": [{"left": "$source", "operator": operator, "right": "$target"}],
        "head": {"source_value": "$source", "target_value": "$target"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        actual = session.run(plan, 1000)
        assert actual["intermediate_rows"] == len(python)
        assert len(actual["relations"]["selected"]) == len(python)
        assert {tuple(row) for row in actual["relations"]["selected"]} == {
            tuple(row) for row in python
        }
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator", ["=", "!="])
def test_decimal_comparison_overflow_survives_sql_pruning(operator):
    wide = "1000000000000000000.000000000000000001"
    other = "1000000000000000000.000000000000000002"
    right = other if operator == "=" else wide
    roles = (("source_value", "Decimal"), ("target_value", "Decimal"))
    base = {"pair": _TypedRelation("pair", roles, ((wide, right),))}
    rule = {
        "body": [_atom("pair", source_value="$source", target_value="$target")],
        "where": [{"left": "$source", "operator": operator, "right": "$target"}],
        "head": {"source_value": "$source", "target_value": "$target"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "unsupported-precision"
        assert session._derived_tables == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("reverse", [False, True])
def test_exact_filter_order_preserves_overflow_and_boolean_short_circuit(reverse):
    roles = (("enabled", "Boolean"), ("left_number", "Rational"),
             ("right_number", "Rational"))
    rows = ((False, "10000000000000000000/10000000000000000001",
             "9999999999999999999/10000000000000000000"),)
    base = {"pair": _TypedRelation("pair", roles, rows)}
    boolean = {"left": "$enabled", "operator": "=", "right": True}
    exact = {"left": "$left", "operator": "=", "right": "$right"}
    rule = {
        "body": [_atom("pair", enabled="$enabled", left_number="$left",
                       right_number="$right")],
        "where": [exact, boolean] if reverse else [boolean, exact],
        "head": {"enabled": "$enabled", "left_number": "$left",
                 "right_number": "$right"},
    }
    plan = _numeric_case(base, "selected", roles, rule, kind=("positive", "filter"))
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        if reverse:
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-precision"
            assert session._derived_tables == []
        else:
            result = session.run(plan, 1000)
            assert result["intermediate_rows"] == 0
            assert result["relations"]["selected"] == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("literal_first", [False, True])
def test_safe_prefix_prunes_mixed_direct_comparisons(literal_first):
    roles = (("number", "Integer"), ("enabled", "Boolean"),
             ("label", "String"), ("amount", "Decimal"),
             ("ratio", "Rational"))
    base = {"source": _TypedRelation("source", roles, (
        (1, True, "é", "1", "1/2"),
        (2, False, "é", "1", "1/2"),
        (3, True, "É", "1", "1/2"),
        (4, True, "é", "2", "1/2"),
        (5, True, "é", "1", "2/3"),
    ))}
    comparisons = [
        ("$number", ">=", 1),
        ("$enabled", "=", True),
        ("$label", "=", "é"),
        ("$amount", "=", {"decimal": "1"}),
        ("$ratio", "=", {"rational": "1/2"}),
    ]
    filters = [
        {"left": right if literal_first else left,
         "operator": "<=" if literal_first and operator == ">=" else operator,
         "right": left if literal_first else right}
        for left, operator, right in comparisons
    ]
    rule = {
        "body": [_atom("source", number="$number", enabled="$enabled",
                       label="$label", amount="$amount", ratio="$ratio")],
        "where": filters,
        "head": {"answer": {"fn": "add", "args": ["$number", 1]}},
    }
    plan = _numeric_case(
        base, "selected", (("answer", "Integer"),), rule,
        kind=("positive", "filter"),
    )
    adapter = DuckDBAdapter()
    assert adapter.supports_plan(plan)
    session = adapter.prepare(base, {"selected"})
    try:
        query = session._compile_clause(plan.components[0].clauses[0],
                                        plan.roles["selected"])
        assert query.sql.count(" OR ") >= 3
        assert 'COLLATE "binary"' in query.sql
        assert session.run(plan, 1000)["relations"]["selected"] == [[2]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_sql_prefix_cost_is_bounded_and_late_filter_still_applies():
    roles = (("amount", "Decimal"),)
    base = {"source": _TypedRelation("source", roles, (("1",),))}
    comparisons = [
        {"left": "$n", "operator": "!=", "right": {"decimal": str(i + 2)}}
        for i in range(128)
    ]

    def plan_for(filters):
        rule = {
            "body": [_atom("source", amount="$n")],
            "where": filters,
            "head": {"amount": "$n"},
        }
        return _numeric_case(
            base, "selected", roles, rule, kind=("positive", "filter")
        )

    short = plan_for(comparisons[:32])
    long = plan_for([
        *comparisons,
        {"left": "$n", "operator": "=", "right": {"decimal": "2"}},
    ])
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        short_query = session._compile_clause(
            short.components[0].clauses[0], roles
        )
        long_query = session._compile_clause(
            long.components[0].clauses[0], roles
        )
        assert len(long_query.sql) < 4_096
        assert len(long_query.parameters) < 100
        assert long_query.sql == short_query.sql
        assert long_query.parameters == short_query.parameters
        assert long_query.count_sql == short_query.count_sql
        assert long_query.count_parameters == short_query.count_parameters
        assert session.run(short, 1000)["relations"]["selected"] == [["1"]]
        session.reset()
        assert session.run(long, 1000)["relations"]["selected"] == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("exact_first", [False, True])
def test_long_exact_operand_blocks_later_integer_sql_pruning(exact_first):
    wide = "1000000000000000000.000000000000000001"
    other = "1000000000000000000.000000000000000002"
    roles = (("number", "Integer"), ("left", "Decimal"), ("right", "Decimal"))
    base = {"source": _TypedRelation("source", roles, ((0, wide, other),))}
    integer = {"left": "$number", "operator": ">", "right": 0}
    exact = {"left": "$left", "operator": "=", "right": "$right"}
    rule = {
        "body": [_atom("source", number="$number", left="$left",
                       right="$right")],
        "where": [exact, integer] if exact_first else [integer, exact],
        "head": {"answer": {"fn": "add", "args": ["$number", 1]}},
    }
    plan = _numeric_case(
        base, "selected", (("answer", "Integer"),), rule,
        kind=("positive", "filter"),
    )
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        if exact_first:
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-precision"
        else:
            result = session.run(plan, 1000)
            assert result["intermediate_rows"] == 0
            assert result["relations"]["selected"] == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("unavailable_first", [False, True])
def test_non_total_filter_precedes_later_false_integer_comparison(
    unavailable_first
):
    base = {"source": _TypedRelation(
        "source", (("number", "Integer"),), ((1,),),
    )}
    unavailable = {
        "left": {"fn": "mod", "args": ["$number", 0]},
        "operator": "=", "right": 0,
    }
    false = {"left": "$number", "operator": "<", "right": 0}
    rule = {
        "body": [_atom("source", number="$number")],
        "where": [unavailable, false] if unavailable_first else [false, unavailable],
        "head": {"answer": {"fn": "add", "args": ["$number", 1]}},
    }
    plan = _numeric_case(
        base, "selected", (("answer", "Integer"),), rule,
        kind=("positive", "filter"),
    )
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        result = session.run(plan, 1000)
        assert result["relations"]["selected"] == []
        assert result["unavailable"] == (
            {"selected": "term:mod-zero"} if unavailable_first else {}
        )
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_constant_only_term_projection_uses_unbound_dummy_column():
    base = {"source": _TypedRelation(
        "source", (("number", "Integer"),), ((1,), (1,)),
    )}
    rule = {
        "body": [_atom("source", number=1)],
        "where": [{"left": 1, "operator": "=", "right": 1}],
        "head": {"answer": {"fn": "add", "args": [1, 1]}},
    }
    plan = _numeric_case(
        base, "selected", (("answer", "Integer"),), rule,
        kind=("positive", "filter"),
    )
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        result = session.run(plan, 1000)
        assert result["intermediate_rows"] == 2
        assert result["relations"]["selected"] == [[2]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_large_exact_filter_with_boolean_predicate_in_both_orders():
    roles = (("enabled", "Boolean"), ("source_value", "Decimal"),
             ("target_value", "Decimal"))
    rows = tuple(
        (index == 100_000, str(index), "100000")
        for index in range(100_001)
    )
    python = [list(row) for row in rows if row[0] and int(row[1]) == int(row[2])]
    assert python == [[True, "100000", "100000"]]
    base = {"pair": _TypedRelation("pair", roles, rows)}
    boolean = {"left": "$enabled", "operator": "=", "right": True}
    exact = {"left": "$source", "operator": "=", "right": "$target"}
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        for filters in ([boolean, exact], [exact, boolean]):
            rule = {
                "body": [_atom("pair", enabled="$enabled",
                               source_value="$source", target_value="$target")],
                "where": filters,
                "head": {"enabled": "$enabled", "source_value": "$source",
                         "target_value": "$target"},
            }
            plan = _numeric_case(
                base, "selected", roles, rule, kind=("positive", "filter")
            )
            result = session.run(plan, 1000)
            assert result["intermediate_rows"] == 1
            assert result["relations"]["selected"] == python
            session.reset()
        assert session.load_batches == 1
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("offset", [0, 10 ** 18])
def test_python_reference_selects_one_of_100001_decimal_pairs(
    tmp_path, monkeypatch, offset
):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["object_types"] = [
        {"id": "decimal", "name": "Decimal", "kind": "value", "primitive": "Decimal"}
    ]
    roles = [
        {"object_type": "decimal", "role_name": "source_value"},
        {"object_type": "decimal", "role_name": "target_value"},
    ]
    rule = {
        "body": [_atom("pair", source_value="$source", target_value="$target")],
        "where": [{"left": "$source", "operator": "=", "right": "$target"}],
        "head": {"source_value": "$source", "target_value": "$target"},
    }
    document["fact_types"] = [
        {"id": "pair", "reading": "{Decimal} is paired with {Decimal}",
         "roles": roles},
        {"id": "selected", "reading": "{Decimal} is selected with {Decimal}",
         "roles": roles, "derivation": "derived", "derivation_rule": rule},
    ]
    document["operations"] = []
    document["constraints"] = []
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    selected = str(offset + 100_000)
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture", "covers": ["pair"]},
        "facts": {"pair": [
            {"source_value": str(offset + index), "target_value": selected}
            for index in range(100_001)
        ]},
    }))
    expected = [{
        "fact_type": "selected", "status": "complete",
        "rows": [{"source_value": selected, "target_value": selected}],
    }]
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=["selected"])
        monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
        with api.prepare_derivations(model, population, backend="duckdb") as native:
            actual = native.evaluate(fact_types=["selected"])
    assert actual == python == expected


@pytest.mark.derivation_oracle
def test_exact_candidate_cap_precedes_unavailable_head(monkeypatch):
    import gnd.derivation_backend_duckdb as engine

    source_roles = (("left_number", "Decimal"), ("right_number", "Decimal"),
                    ("zero", "Integer"))
    head_roles = (("answer", "Integer"),)
    base = {"pair": _TypedRelation(
        "pair", source_roles, (("1", "1", 0),) * 3
    )}
    rule = {
        "body": [_atom("pair", left_number="$left", right_number="$right",
                       zero="$zero")],
        "where": [{"left": "$left", "operator": "=", "right": "$right"}],
        "head": {"answer": {"fn": "mod", "args": [1, "$zero"]}},
    }
    plan = _numeric_case(
        base, "selected", head_roles, rule, kind=("positive", "filter")
    )
    monkeypatch.setattr(engine, "MAX_INTERMEDIATE_ROWS", 2)
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
        assert session._derived_tables == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("reverse", [False, True])
def test_mixed_static_refusal_precedes_candidate_work(reverse):
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    base = {"pair": _relation("pair", tuple(
        (str(n), str(n)) for n in range(317)
    ))}
    wide = _clause(
        "wide", 0,
        (_atom("pair", left="$x"), _atom("pair", left="$y")),
        projection={"left": "$x", "right": "$y"},
    )
    unsupported = _clause(
        "bad", 0, (_atom("pair", left="$x", right="$y"),),
        where=({"left": "$x", "operator": "<", "right": "$y"},),
    )
    components = [_component("wide", wide), _component("bad", unsupported)]
    if reverse:
        components.reverse()
    plan = _plan(*components, base=base)
    with pytest.raises(BackendRefused) as error:
        check_support(DuckDBAdapter(), plan, "duckdb")
    assert error.value.reason == "unsupported-feature"
    session = DuckDBAdapter().prepare(base, {"wide", "bad"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "unsupported-feature"
        assert session._derived_tables == []
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(
    ("primitive", "rows", "operator", "expected"),
    [
        ("Boolean", ((False, False), (True, False)), "=", [[False, False]]),
        ("Decimal", (("0.1", "0.2"), ("0.2", "0.1")), "<", [["0.1", "0.2"]]),
        ("Rational", (("1/3", "2/3"), ("2/3", "1/3")), "<",
         [["1/3", "2/3"]]),
        ("String", (("é", "é"), ("é", "e")), "=", [["é", "é"]]),
    ],
)
def test_nonaggregate_variable_comparisons(primitive, rows, operator, expected):
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    roles = (("left", primitive), ("right", primitive))
    base = {"pair": _TypedRelation("pair", roles, rows)}
    rule = {
        "body": [_atom("pair", left="$a", right="$b")],
        "where": [{"left": "$a", "operator": operator, "right": "$b"}],
        "head": {"left": "$a", "right": "$b"},
    }
    clause = Clause("selected", 0, ("positive", "filter"), rule, rule)
    plan = Plan(("selected",), (_component("selected", clause),),
                {"selected": roles}, base)
    check_support(DuckDBAdapter(), plan, "duckdb")
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        assert session.run(plan, 1000)["relations"]["selected"] == expected
    finally:
        session.close()


@pytest.mark.parametrize(
    ("primitive", "wide", "safe", "expected"),
    [
        ("Decimal", "10000000000000000000", "9999999999999999999", "0"),
        ("Rational", "10000000000000000000/1",
         "9999999999999999999/1", "0/1"),
    ],
)
def test_scalar_intermediate_width_survives_cancellation_and_filters(
    primitive, wide, safe, expected
):
    def cancellation():
        product = {"fn": "mul", "args": ["$x", "$x"]}
        return {"fn": "sub", "args": [product, product]}

    roles = (("answer", primitive),)
    unsafe_binding = {"x": exact_numbers.parse(primitive, wide)}
    safe_binding = {"x": exact_numbers.parse(primitive, safe)}
    rule = {"head": {"answer": cancellation()}}
    assert project(rule, roles, safe_binding) == ((expected,), None)
    assert project(rule, roles, unsafe_binding) == (None, "unsupported-precision")
    filtered = {
        "where": [{"left": cancellation(), "operator": "=", "right": 0}],
        "head": {"answer": "$x"},
    }
    assert project(filtered, roles, unsafe_binding) == (
        None, "unsupported-precision"
    )


def test_rational_denominator_and_comparison_cross_products_are_bounded():
    roles = (("answer", "Rational"),)
    small = exact_numbers.parse("Rational", "1/10000000000000000000")
    square = {"fn": "mul", "args": ["$x", "$x"]}
    rule = {"head": {"answer": {
        "fn": "sub", "args": [square, square],
    }}}
    assert project(rule, roles, {"x": small}) == (None, "unsupported-precision")
    comparison = {
        "where": [{"left": "$x", "operator": "<", "right": "$y"}],
        "head": {"answer": {"rational": "0/1"}},
    }
    binding = {
        "x": exact_numbers.parse(
            "Rational", "10000000000000000000/10000000000000000001"
        ),
        "y": exact_numbers.parse(
            "Rational", "9999999999999999999/10000000000000000000"
        ),
    }
    assert project(comparison, roles, binding) == (None, "unsupported-precision")


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("primitive,wide", [
    ("Decimal", "10000000000000000000"),
    ("Rational", "10000000000000000000/1"),
])
def test_native_scalar_cancellation_refuses_oversized_intermediate(primitive, wide):
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    roles = (("x", primitive),)
    base = {"value": _TypedRelation("value", roles, ((wide,),))}
    product = {"fn": "mul", "args": ["$x", "$x"]}
    rule = {
        "body": [_atom("value", x="$x")],
        "head": {"x": {"fn": "sub", "args": [product, product]}},
    }
    plan = _numeric_case(base, "answer", roles, rule, kind=("positive",))
    check_support(DuckDBAdapter(), plan, "duckdb")
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "unsupported-precision"
    finally:
        session.close()


def test_one_shot_worker_preserves_safe_refusal():
    class Refusing:
        def compile(self, _plan, _documents):
            raise BackendRefused("duckdb", "unsupported-feature")

        def close(self):
            pass

    class Sink:
        def send_bytes(self, encoded):
            self.payload = json.loads(encoded)

        def close(self):
            pass

    sink = Sink()
    _worker(sink, Refusing(), None, None)
    assert sink.payload == {"error": "unsupported-feature"}


def test_first_query():
    """The default lane executes the MVP on pinned DuckDB when installed."""
    pytest.importorskip("duckdb")
    base = _base()
    session = DuckDBAdapter().prepare(base, {"eligible", "swapped"})
    try:
        first = _plan(_component("eligible", _eligible()), base=base)
        actual = session.run(first, 1000)
        assert {tuple(row) for row in actual["relations"]["eligible"]} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
        assert len(actual["relations"]["eligible"]) == 2
        session.reset()
        second = _plan(
            _component("eligible", _eligible()),
            _component("swapped", _swapped()), base=base,
        )
        actual = session.run(second, 1000)
        assert {tuple(row) for row in actual["relations"]["swapped"]} == {
            ("a", "a"), ("quote'\n", "é\n"),
        }
        assert session.loaded_rows == 7
        assert session.load_batches == 2
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_union_constants_repeated_roles_and_binary_equality():
    import duckdb  # noqa: F401 -- native lane must have the pinned runtime

    base = _base()
    same = _clause(
        "answer", 0, (_atom("pair", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    same_again = _clause(
        "answer", 1, (_atom("pair", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    quote = _clause(
        "answer", 2, (_atom("pair", left="é\n", right="quote'\n"),),
        projection={"left": "é\n", "right": "quote'\n"},
    )
    plan = _plan(_component("answer", same, same_again, quote), base=base)
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        actual = session.run(plan, 1000)["relations"]["answer"]
        assert {tuple(row) for row in actual} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
        assert len(actual) == 2
        settings = session.connection.execute(
            "SELECT current_setting('threads'), "
            "current_setting('enable_external_access'), "
            "current_setting('autoload_known_extensions'), "
            "current_setting('autoinstall_known_extensions'), "
            "current_setting('max_temp_directory_size')"
        ).fetchone()
        assert settings == (1, False, False, False, "0 bytes")
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_binary_string_equality_is_case_sensitive():
    import duckdb  # noqa: F401 -- native lane

    base = {"case": _relation("case", (("A", "a"), ("a", "a")))}
    same = _clause(
        "same", 0, (_atom("case", left="$x", right="$x"),),
        projection={"left": "$x", "right": "$x"},
    )
    session = DuckDBAdapter().prepare(base, {"same"})
    try:
        assert session.run(_plan(_component("same", same), base=base), 1000)[
            "relations"
        ]["same"] == [["a", "a"]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_two_key_absence_and_coverage():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    clause = _eligible()
    plan = _plan(_component("eligible", clause), base=base)
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        rows = session.run(plan, 1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "a"), ("é\n", "quote'\n"),
        }
    finally:
        session.close()
    empty = dict(base, blocked=_relation("blocked", ()))
    session = DuckDBAdapter().prepare(empty, {"eligible"})
    try:
        rows = session.run(plan, 1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "b"), ("a", "a"), ("A", "b"), ("é\n", "quote'\n"),
        }
    finally:
        session.close()
    uncovered = dict(base, blocked=replace(base["blocked"], covered=False))
    session = DuckDBAdapter().prepare(uncovered, {"eligible"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_private_prepared_worker_isolation_and_output_limit(tmp_path, monkeypatch):
    import duckdb  # noqa: F401 -- native lane

    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    model, population = _pair(tmp_path, dependency=True)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        first = snapshot.evaluate(fact_types=["upstream"])
        assert len(first) == 1
        assert first[0]["fact_type"] == "upstream"
        assert first[0]["status"] == "complete"
        assert {row["id"] for row in first[0]["rows"]} == {"a", "b"}
        assert snapshot.evaluate(fact_types=["active"], max_rows=0) == [{
            "fact_type": "active", "status": "output-limit",
        }]
        with api.prepare_derivations(model, population) as reference:
            for limit in (2, 1):
                assert snapshot.evaluate(fact_types=["active"], max_rows=limit) == (
                    reference.evaluate(fact_types=["active"], max_rows=limit)
                )
        second = snapshot.evaluate(fact_types=["active"])
        assert len(second) == 1
        assert second[0]["fact_type"] == "active"
        assert second[0]["status"] == "complete"
        assert {row["id"] for row in second[0]["rows"]} == {"a", "b"}
        child = snapshot._session._process
    assert child.pid is not None
    assert child.exitcode == 0
    assert not child.is_alive()
    snapshot.close()
    changed = json.loads(population.read_text())
    changed["facts"]["enabled"] = [{"id": "z"}]
    population.write_text(json.dumps(changed))
    with api.prepare_derivations(model, population, backend="duckdb") as second_snapshot:
        assert {row["id"] for row in second_snapshot.evaluate(
            fact_types=["active"]
        )[0]["rows"]} == {"z"}


class _HungSession(_Session):
    def _compile_clause(self, clause, head_roles):
        time.sleep(30)
        return super()._compile_clause(clause, head_roles)


class _HungAdapter(DuckDBAdapter):
    def prepare(self, base, derived):
        return _HungSession(base, derived)


class _RecordingSession(SnapshotSession):
    def close(self):
        if self._process is not None:
            self.last_process = self._process
        super().close()


class _AfterProgressSession(_Session):
    def __init__(self, base, derived, progress):
        super().__init__(base, derived)
        self.progress = progress

    def _compile_clause(self, clause, head_roles):
        if clause.head == "swapped" and self._derived_tables:
            self.progress.set()
            time.sleep(30)
        return super()._compile_clause(clause, head_roles)


class _AfterProgressAdapter(DuckDBAdapter):
    def __init__(self, progress):
        self.progress = progress

    def prepare(self, base, derived):
        return _AfterProgressSession(base, derived, self.progress)


class _RefusingSession(_Session):
    def run(self, plan, max_rows):
        raise BackendRefused("duckdb", "unsupported-feature")


class _CleanReuseSession(_Session):
    def run(self, plan, max_rows):
        if self._derived_tables or self.connection.execute(
            "SELECT COUNT(*) FROM duckdb_tables() WHERE table_name LIKE 'd%'"
        ).fetchone()[0]:
            raise BackendRefused("duckdb", "execution-failure")
        return super().run(plan, max_rows)


class _CleanReuseAdapter(DuckDBAdapter):
    def prepare(self, base, derived):
        return _CleanReuseSession(base, derived)


class _RefusingAdapter(DuckDBAdapter):
    def prepare(self, base, derived):
        return _RefusingSession(base, derived)


@pytest.mark.derivation_oracle
def test_persistent_worker_reuses_process_after_refusal_and_cleans_partial_tables():
    roles = (("x", "Decimal"),)
    base = {"value": _TypedRelation("value", roles, (("10000000000000000000",),))}
    good_rule = {
        "body": [_atom("value", x="$x")],
        "head": {"x": "$x"},
    }
    product = {"fn": "mul", "args": ["$x", "$x"]}
    bad_rule = {
        "body": [_atom("good", x="$x")],
        "head": {"x": {"fn": "sub", "args": [product, product]}},
    }
    good = Component(("good",), (
        Clause("good", 0, ("positive",), good_rule, good_rule),
    ))
    bad = Component(("bad",), (
        Clause("bad", 0, ("positive",), bad_rule, bad_rule),
    ))
    refused = Plan(("good", "bad"), (good, bad),
                   {"good": roles, "bad": roles}, base)
    accepted = Plan(("good",), (good,), {"good": roles}, base)
    worker = SnapshotSession()
    try:
        with pytest.raises(BackendRefused) as error:
            worker.execute(_CleanReuseAdapter(), refused, base,
                           {"good", "bad"}, "duckdb", 1000)
        assert error.value.reason == "unsupported-precision"
        process = worker._process
        assert process is not None and process.is_alive()
        assert not worker._invalid
        result = worker.execute(_CleanReuseAdapter(), accepted, base,
                                {"good", "bad"}, "duckdb", 1000)
        assert result["good"].rows == (("10000000000000000000",),)
        assert worker._process is process
        with pytest.raises(BackendRefused) as error:
            worker.execute(_CleanReuseAdapter(), accepted, base,
                           {"good", "bad"}, "duckdb", 10_001)
        assert error.value.reason == "resource-limit"
        assert worker._process is process and process.is_alive()
        assert worker.execute(_CleanReuseAdapter(), accepted, base,
                              {"good", "bad"}, "duckdb", 1000)["good"].rows == (
            ("10000000000000000000",),
        )
    finally:
        worker.close()


@pytest.mark.derivation_oracle
def test_hung_compile_is_reaped_and_session_invalidated():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    plan = _plan(_component("eligible", _eligible()), base=base)
    worker = _RecordingSession()
    with pytest.raises(BackendRefused) as error:
        worker.execute(_HungAdapter(), plan, base, {"eligible"}, "duckdb", 1000,
                       deadline=0.4)
    assert error.value.reason == "timeout"
    assert worker._process is None
    assert worker.last_process.pid is not None
    assert worker.last_process.exitcode is not None
    assert not worker.last_process.is_alive()
    with pytest.raises(BackendRefused) as again:
        worker.execute(DuckDBAdapter(), plan, base, {"eligible"}, "duckdb", 1000)
    assert again.value.reason == "execution-failure"
    worker.close()


@pytest.mark.derivation_oracle
def test_post_progress_timeout_discards_partial_tables_and_reaps_child():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    plan = _plan(
        _component("eligible", _eligible()),
        _component("swapped", _swapped()), base=base,
    )
    progress = multiprocessing.get_context("spawn").Event()
    worker = _RecordingSession()
    try:
        with pytest.raises(BackendRefused) as error:
            worker.execute(
                _AfterProgressAdapter(progress), plan, base,
                {"eligible", "swapped"}, "duckdb", 1000, deadline=5.0,
            )
        assert progress.is_set(), "first derived table must exist before timeout"
        assert error.value.reason == "timeout"
        assert worker._invalid
        assert worker.last_process.pid is not None
        assert worker.last_process.exitcode is not None
        assert not worker.last_process.is_alive()
        assert worker._process is None
        with pytest.raises(BackendRefused) as again:
            worker.execute(DuckDBAdapter(), plan, base,
                           {"eligible", "swapped"}, "duckdb", 1000)
        assert again.value.reason == "execution-failure"
    finally:
        worker.close()
    fresh = DuckDBAdapter().prepare(base, {"eligible", "swapped"})
    try:
        rows = fresh.run(plan, 1000)["relations"]["swapped"]
        assert {tuple(row) for row in rows} == {
            ("a", "a"), ("quote'\n", "é\n")
        }
        assert len(rows) == 2
    finally:
        fresh.close()


@pytest.mark.derivation_oracle
def test_unsupported_and_malformed_cells():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    for invalid in ((None, "x"), ("only-one-column",), None, ("a", "b", "c")):
        broken = dict(base, pair=_relation("pair", (invalid,)))
        with pytest.raises(BackendRefused) as error:
            DuckDBAdapter().prepare(broken, {"eligible"})
        assert error.value.reason == "unsupported-feature"
    wide = _TypedRelation("numbers", (("number", "Integer"),), ((1 << 63,),))
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare({"numbers": wide}, set())
    assert error.value.reason == "unsupported-feature"
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        unsupported = replace(
            _eligible(), kinds=("positive", "aggregate"),
            rule={**_eligible().rule, "aggregate": {"fn": "count"}},
        )
        assert not DuckDBAdapter().supports("aggregate", unsupported)
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", unsupported), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
        malformed_aggregate = replace(
            _eligible(), kinds=("positive", "aggregate"),
            rule={**_eligible().rule, "aggregate": "count"},
        )
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", malformed_aggregate), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
        recursive = replace(_eligible(), kinds=("positive", "recursive"))
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", recursive), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
        malformed = replace(_eligible(), rule={**_eligible().rule, "negate": None})
        with pytest.raises(BackendRefused) as error:
            session.run(_plan(_component("eligible", malformed), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_missing_dependency_reserved_names_and_fanout():
    import duckdb

    base = _base()
    missing = DuckDBAdapter().prepare({"pair": base["pair"]}, {"eligible"})
    try:
        with pytest.raises(BackendRefused) as error:
            missing.run(_plan(_component("eligible", _eligible()), base=base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        missing.close()

    caller = duckdb.connect(":memory:")
    caller.execute("CREATE TABLE untouched (value INTEGER)")
    caller.execute("INSERT INTO untouched VALUES (7)")
    reserved = {
        "select": _relation("select", (("left", "right"),))
    }
    clause = _clause("from", 0, (_atom("select", left="$x", right="$y"),))
    session = DuckDBAdapter().prepare(reserved, {"from"})
    try:
        result = session.run(_plan(_component("from", clause), base=reserved), 1000)
        assert result["relations"]["from"] == [["left", "right"]]
        assert caller.execute("SELECT * FROM untouched").fetchall() == [(7,)]
    finally:
        session.close()
        caller.close()

    roles = (("value", "Integer"),)
    cross = {
        "left": _TypedRelation("left", roles, tuple((i,) for i in range(317))),
        "right": _TypedRelation("right", roles, tuple((i,) for i in range(317))),
    }
    rule = {
        "body": [_atom("left", value="$x"), _atom("right", value="$y")],
        "head": {"value": "$x"},
    }
    clause = Clause("fanout", 0, ("positive",), rule, rule)
    plan = Plan(("fanout",), (_component("fanout", clause),), {"fanout": roles}, cross)
    session = DuckDBAdapter().prepare(cross, {"fanout"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_integer_filter_and_result_shape_controls():
    import duckdb  # noqa: F401 -- native lane

    roles = (("subject", "String"), ("score", "Integer"))
    base = {
        "measure": _TypedRelation(
            "measure", roles, (("a", 1), ("a", 3), ("b", 3))
        )
    }
    rule = {
        "body": [_atom("measure", subject="$subject", score="$score")],
        "where": [{"left": "$score", "operator": ">", "right": 1}],
        "head": {"subject": "$subject", "score": "$score"},
    }
    clause = Clause("high", 0, ("positive", "filter"), rule, rule)
    plan = Plan(("high",), (_component("high", clause),), {"high": roles}, base)
    session = DuckDBAdapter().prepare(base, {"high"})
    try:
        actual = session.run(plan, 1000)
        assert {tuple(row) for row in actual["relations"]["high"]} == {
            ("a", 3), ("b", 3),
        }
    finally:
        session.close()
    for bad in ([["a", None]], [["a"]], [["a", 3], ["a", 3]]):
        with pytest.raises(BackendRefused) as error:
            validate_output(
                {"relations": {"high": bad}, "intermediate_rows": 1},
                plan, "duckdb",
            )
        assert error.value.reason == "malformed-result"


@pytest.mark.derivation_oracle
def test_boolean_round_trip_and_strict_cell_types():
    import duckdb  # noqa: F401 -- native lane

    roles = (("on", "Boolean"),)
    base = {"switch": _TypedRelation("switch", roles, ((True,), (False,)))}
    rule = {"body": [_atom("switch", on="$flag")], "head": {"on": "$flag"}}
    clause = Clause("flags", 0, ("positive",), rule, rule)
    plan = Plan(("flags",), (_component("flags", clause),), {"flags": roles}, base)
    session = DuckDBAdapter().prepare(base, {"flags"})
    try:
        rows = session.run(plan, 1000)["relations"]["flags"]
        assert len(rows) == 2
        assert {row[0] for row in rows} == {False, True}
        assert all(type(row[0]) is bool for row in rows)
        session.reset()
        literal = {"body": [_atom("switch", on=True)], "head": {"on": False}}
        constant = Clause("flags", 0, ("positive",), literal, literal)
        assert session.run(Plan(("flags",), (_component("flags", constant),),
                                {"flags": roles}, base), 1000)["relations"]["flags"] == [[False]]
    finally:
        session.close()
    for invalid in (0, 1):
        broken = {"switch": _TypedRelation("switch", roles, ((invalid,),))}
        with pytest.raises(BackendRefused) as error:
            DuckDBAdapter().prepare(broken, {"flags"})
        assert error.value.reason == "unsupported-feature"
        with pytest.raises(BackendRefused) as error:
            validate_output({"relations": {"flags": [[invalid]]},
                             "intermediate_rows": 1}, plan, "duckdb")
        assert error.value.reason == "malformed-result"


@pytest.mark.derivation_oracle
def test_negative_bindings_and_unsupported_terms():
    import duckdb  # noqa: F401 -- native lane

    base = _base()
    session = DuckDBAdapter().prepare(base, {"eligible"})
    try:
        constant_negate = _clause(
            "eligible", 0, (_atom("pair", left="$x", right="$y"),),
            negative=(_atom("blocked", left="a", right="$y"),),
            projection={"left": "$x", "right": "safe"},
        )
        rows = session.run(_plan(_component("eligible", constant_negate), base=base),
                           1000)["relations"]["eligible"]
        assert {tuple(row) for row in rows} == {
            ("a", "safe"), ("é\n", "safe"),
        }
        session.reset()
        empty_bind = _clause(
            "eligible", 0, (_atom("pair", left="$x", right="$y"),),
            negative=(_atom("blocked"),),
        )
        assert session.run(_plan(_component("eligible", empty_bind), base=base),
                           1000)["relations"]["eligible"] == []
        session.reset()
        invalid_rules = [
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    negative=(_atom("blocked", left="$new"),)),
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    where=({"left": "$x", "operator": "=", "right": 1},)),
            _clause("eligible", 0, (_atom("pair", left="$x", right="$y"),),
                    where=({"left": True, "operator": "=", "right": 1},)),
            _clause("eligible", 0, (_atom("pair", left="a\x00b", right="$y"),)),
        ]
        for clause in invalid_rules:
            with pytest.raises(BackendRefused) as error:
                session.run(_plan(_component("eligible", clause), base=base), 1000)
            assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    boolean_roles = (("on", "Boolean"),)
    boolean_base = {"switch": _TypedRelation("switch", boolean_roles, ((True,),))}
    bad_filter = {"body": [_atom("switch", on="$flag")],
                  "where": [{"left": "$flag", "operator": "=", "right": 1}],
                  "head": {"on": "$flag"}}
    clause = Clause("flags", 0, ("positive", "filter"), bad_filter, bad_filter)
    session = DuckDBAdapter().prepare(boolean_base, {"flags"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(Plan(("flags",), (_component("flags", clause),),
                             {"flags": boolean_roles}, boolean_base), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("operator,expected", [
    ("=", {("a", 3), ("b", 3)}),
    ("!=", {("a", 1)}),
    ("<", {("a", 1)}),
    ("<=", {("a", 1), ("a", 3), ("b", 3)}),
    (">", set()),
    (">=", {("a", 3), ("b", 3)}),
])
def test_integer_filter_operators(operator, expected):
    import duckdb  # noqa: F401 -- native lane

    roles = (("subject", "String"), ("score", "Integer"))
    base = {"measure": _TypedRelation("measure", roles,
                                      (("a", 1), ("a", 3), ("b", 3)))}
    rule = {"body": [_atom("measure", subject="$subject", score="$score")],
            "where": [{"left": "$score", "operator": operator, "right": 3}],
            "head": {"subject": "$subject", "score": "$score"}}
    clause = Clause("selected", 0, ("positive", "filter"), rule, rule)
    plan = Plan(("selected",), (_component("selected", clause),),
                {"selected": roles}, base)
    session = DuckDBAdapter().prepare(base, {"selected"})
    try:
        rows = session.run(plan, 1000)["relations"]["selected"]
        assert {tuple(row) for row in rows} == expected
        assert len(rows) == len(expected)
        session.reset()
        rule["where"] = [{"left": 3, "operator": operator, "right": "$score"}]
        reversed_rows = session.run(plan, 1000)["relations"]["selected"]
        reverse_expected = {
            "=": {("a", 3), ("b", 3)},
            "!=": {("a", 1)},
            "<": set(),
            "<=": {("a", 3), ("b", 3)},
            ">": {("a", 1)},
            ">=": {("a", 1), ("a", 3), ("b", 3)},
        }[operator]
        assert {tuple(row) for row in reversed_rows} == reverse_expected
        assert len(reversed_rows) == len(reverse_expected)
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_public_duckdb_refusal_and_default_reservation(tmp_path, monkeypatch):
    import duckdb  # noqa: F401 -- native lane

    from gnd.derivation_backends import resolve

    assert "duckdb" not in _REGISTERED
    with pytest.raises(BackendRefused) as error:
        resolve("duckdb")
    assert (error.value.backend, error.value.reason) == (
        "duckdb", "unqualified-backend"
    )
    monkeypatch.setitem(_REGISTERED, "duckdb", _RefusingAdapter())
    model, population = _pair(tmp_path)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"]) == {
            "backend": "duckdb", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }



def _numeric_case(base, head, roles, rule, *, kind=("positive", "aggregate")):
    clause = Clause(head, 0, kind, rule, rule)
    return Plan((head,), (Component((head,), (clause,)),), {head: roles}, base)


@pytest.mark.derivation_oracle
def test_c2_native_distinct_aggregates_and_domain_count():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    source_roles = (("subject", "String"), ("sample", "String"), ("value", "Integer"))
    base = {
        "observation": _TypedRelation("observation", source_roles, (
            ("a", "one", 7), ("a", "two", 7),
        )),
        "proof": _TypedRelation(
            "proof", (("sample", "String"), ("path", "String")),
            (("one", "p1"), ("one", "p2"), ("two", "p3")),
        ),
        "catalogue": _TypedRelation(
            "catalogue", (("subject", "String"),), (("a",), ("b",))
        ),
    }
    session = DuckDBAdapter().prepare(base, {"result"})
    try:
        for function, answer in (
            ("count", 2), ("sum", 14), ("min", 7), ("max", 7),
        ):
            aggregate = {"fn": function, "of": "$v", "over": ["$sample"], "as": "$n"}
            if function == "count":
                aggregate["domain"] = _atom("catalogue", subject="$subject")
            rule = {
                "body": [
                    _atom("observation", subject="$subject",
                          sample="$sample", value="$v"),
                    _atom("proof", sample="$sample", path="$proof"),
                ],
                "aggregate": aggregate,
                "head": {"subject": "$subject", "n": "$n"},
            }
            if function == "count":
                rule["where"] = [{"left": "$n", "operator": "<=", "right": 2}]
            plan = _numeric_case(base, "result",
                                 (("subject", "String"), ("n", "Integer")), rule)
            actual = session.run(plan, 1000)
            expected = {("a", answer)}
            if function == "count":
                expected.add(("b", 0))
            assert {tuple(row) for row in actual["relations"]["result"]} == expected
            assert actual["intermediate_rows"] == 3
            session.reset()
            if function == "count":
                rule["where"][0]["right"] = 1
                assert session.run(plan, 1000)["relations"]["result"] == [["b", 0]]
                session.reset()
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_candidate_budget_precedes_distinct():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    crowded = {
        "sample": _TypedRelation(
            "sample", (("sample", "String"),), (("same",),) * 318
        ),
        "value": _TypedRelation(
            "value", (("value", "Integer"),), ((7,),) * 318
        ),
    }
    rule = {
        "body": [_atom("sample", sample="$p"), _atom("value", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    session = DuckDBAdapter().prepare(crowded, {"result"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(
                _numeric_case(crowded, "result", (("n", "Integer"),), rule), 1000
            )
        assert error.value.reason == "resource-limit"
    finally:
        session.close()

    sparse_roles = (("subject", "String"), ("sample", "String"), ("value", "Integer"))
    sparse = {"observation": _TypedRelation(
        "observation", sparse_roles,
        tuple(("other", str(i), 7) for i in range(999))
        + (("chosen", "last", 7),),
    )}
    filtered = {
        "body": [_atom("observation", subject="chosen", sample="$p", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    session = DuckDBAdapter().prepare(sparse, {"result"})
    try:
        actual = session.run(
            _numeric_case(sparse, "result", (("n", "Integer"),), filtered), 1000
        )
        assert actual["intermediate_rows"] == 1
        assert actual["relations"]["result"] == [[1]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_reference_aggregate_limits_are_unavailable():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    decimal_roles = (("sample", "String"), ("value", "Decimal"))
    many = {"observation": _TypedRelation(
        "observation", decimal_roles, (("one", "0.1"),) * 10_001
    )}
    rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    plan = _numeric_case(many, "result", (("n", "Decimal"),), rule)
    session = DuckDBAdapter().prepare(many, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "aggregate:contribution-limit"}
        assert validate_output(payload, plan, "duckdb").unavailable[
            "result"
        ].reason == "aggregate:contribution-limit"
    finally:
        session.close()

    domain = {
        "observation": _TypedRelation(
            "observation", (("sample", "String"), ("value", "Integer")),
            (("a", 7),),
        ),
        "catalogue": _TypedRelation(
            "catalogue", (("sample", "String"),), (("a",),) * 10_001
        ),
    }
    count = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n",
                      "domain": _atom("catalogue", sample="$p")},
        "head": {"sample": "$p", "n": "$n"},
    }
    plan = _numeric_case(
        domain, "result", (("sample", "String"), ("n", "Integer")), count
    )
    session = DuckDBAdapter().prepare(domain, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "aggregate:domain-row-limit"}
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_c2_distinct_proof_fanout_matches_reference_limits():
    from gnd.extensions import _aggregate_bindings, _clause_bindings, _ExactJoinWork
    from gnd.model import analyze_aggregate

    paths = tuple(("one", f"path-{index}") for index in range(10_001))
    proof = _TypedRelation("proof", (("sample", "String"), ("path", "String")), paths)
    body = [
        _atom("observation", sample="$p", value="$v"),
        _atom("proof", sample="$p", path="$proof"),
    ]
    count_rule = {
        "body": body,
        "aggregate": {"fn": "count", "of": "$v", "over": ["$p"], "as": "$n",
                      "domain": _atom("catalogue", sample="$p")},
        "head": {"sample": "$p", "n": "$n"},
    }
    decimal_rule = {
        "body": body,
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    for primitive, value, rule, expected in (
        ("Integer", 7, count_rule, "aggregate:domain-row-limit"),
        ("Decimal", "0.1", decimal_rule, "aggregate:contribution-limit"),
    ):
        base = {
            "observation": _TypedRelation(
                "observation", (("sample", "String"), ("value", primitive)),
                (("one", value),),
            ),
            "proof": proof,
            "catalogue": _TypedRelation(
                "catalogue", (("sample", "String"),), (("one",),)
            ),
        }
        roles = (("sample", "String"), ("n", "Integer")) if primitive == "Integer" else (
            ("n", "Decimal"),
        )
        plan = _numeric_case(base, "result", roles, rule)
        session = DuckDBAdapter().prepare(base, {"result"})
        try:
            payload = session.run(plan, 1000)
            assert payload["relations"]["result"] == []
            assert payload["unavailable"] == {"result": expected}
            if primitive == "Integer":
                session.reset()
                without_domain = {
                    **rule,
                    "aggregate": {key: item for key, item in rule["aggregate"].items()
                                  if key != "domain"},
                }
                complete = session.run(
                    _numeric_case(base, "result", roles, without_domain), 1000
                )
                assert complete["relations"]["result"] == [["one", 1]]
                assert complete["unavailable"] == {}
        finally:
            session.close()
        analysis = analyze_aggregate(
            rule, {"p": "String", "v": primitive, "proof": "String"}
        )
        assert analysis is not None and analysis.issue is None
        facts = {
            "observation": [{"sample": "one", "value": value}],
            "proof": [{"sample": sample, "path": path} for sample, path in paths],
            "catalogue": [{"sample": "one"}],
        }
        bindings = _clause_bindings(rule, facts, _ExactJoinWork(), analysis)
        assert bindings is None
        _, unavailable = _aggregate_bindings(
            rule, bindings, _ExactJoinWork(), analysis, facts
        )
        assert unavailable is not None and unavailable.reason == expected
        if primitive == "Integer":
            without_domain = {
                **rule,
                "aggregate": {key: item for key, item in rule["aggregate"].items()
                              if key != "domain"},
            }
            count_bindings = _clause_bindings(
                without_domain, facts, _ExactJoinWork(), analysis
            )
            assert count_bindings is not None and len(count_bindings) == 10_001
            collapsed, failure = _aggregate_bindings(
                without_domain, count_bindings, _ExactJoinWork(), analysis, facts
            )
            assert failure is None and collapsed == [{"p": "one", "n": 1}]


@pytest.mark.derivation_oracle
def test_c2_postfilter_scope_and_average_targets():
    from gnd.derivation_backend_duckdb_numeric import fold, project
    from gnd.exact_numbers import parse
    from gnd.model import analyze_aggregate

    integer = {"observation": _TypedRelation(
        "observation", (("sample", "String"), ("value", "Integer")),
        (("a", 0), ("b", 0), ("c", 1)),
    )}
    rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    analysis = analyze_aggregate(rule, {"p": "String", "v": "Integer"})
    assert analysis is not None
    assert analysis.issue == "semantic:aggregate-head-needs-round"
    plan = _numeric_case(integer, "result", (("n", "Rational"),), rule)
    session = DuckDBAdapter().prepare(integer, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == []
        assert payload["unavailable"] == {"result": "term:head-non-integral"}
        mean, failure = fold("avg", "Integer", [0, 0, 1])
        assert failure is None
        assert project(rule, (("n", "Rational"),), {"n": mean})[1] == (
            "term:head-non-integral"
        )
        postfilter = {
            **rule,
            "where": [{"left": "$p", "operator": "=", "right": "a"}],
        }
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(
                integer, "result", (("n", "Rational"),), postfilter
            ), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    decimal_analysis = analyze_aggregate(rule, {"p": "String", "v": "Decimal"})
    assert decimal_analysis is not None and decimal_analysis.issue is None
    assert decimal_analysis.result_primitive == "Rational"
    decimal = parse("Decimal", "0.15")
    assert str(decimal) == "0.15"
    value, failure = fold("avg", "Decimal", [
        parse("Decimal", "0.1"), parse("Decimal", "0.2")
    ])
    assert failure is None and str(value) == "3/20"
    assert project(rule, (("n", "Decimal"),), {"n": value})[1] == (
        "unsupported-feature"
    )


@pytest.mark.derivation_oracle
def test_c2_native_exact_values_widths_and_cancellation():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    roles = (("subject", "String"), ("sample", "String"), ("value", "Decimal"))
    base = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "0.1"), ("a", "two", "0.2"),
    ))}
    rule = {
        "body": [_atom("observation", subject="$s", sample="$p", value="$v")],
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"subject": "$s", "n": "$n"},
    }
    plan = _numeric_case(base, "result", (("subject", "String"), ("n", "Decimal")), rule)
    session = DuckDBAdapter().prepare(base, {"result"})
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"]["result"] == [["a", "0.3"]]
        decoded = validate_output(payload, plan, "duckdb")["result"].rows
        assert str(decoded[0][1]) == "0.3"
        assert type(decoded[0][1]).__name__ == "DecimalScalar"
    finally:
        session.close()

    pair_roles = (("left", "Decimal"), ("right", "Decimal"))
    pair = {"terms": _TypedRelation("terms", pair_roles, (("0.1", "0.2"),))}
    addition = {
        "body": [_atom("terms", left="$a", right="$b")],
        "head": {"total": {"fn": "add", "args": ["$a", "$b"]}},
    }
    session = DuckDBAdapter().prepare(pair, {"result"})
    try:
        assert session.run(
            _numeric_case(pair, "result", (("total", "Decimal"),),
                          addition, kind=("positive",)), 1000
        )["relations"]["result"] == [["0.3"]]
    finally:
        session.close()

    rational_roles = (("sample", "String"), ("value", "Rational"))
    rational = {"observation": _TypedRelation("observation", rational_roles, (
        ("one", "0/1"), ("two", "0/1"), ("three", "1/1"),
    ))}
    mean_rule = {
        "body": [_atom("observation", sample="$p", value="$v")],
        "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$n"},
        "head": {"n": "$n"},
    }
    mean = _numeric_case(rational, "result", (("n", "Rational"),), mean_rule)
    session = DuckDBAdapter().prepare(rational, {"result"})
    try:
        assert session.run(mean, 1000)["relations"]["result"] == [["1/3"]]
    finally:
        session.close()

    integer_roles = (("sample", "String"), ("value", "Integer"))
    rule["body"] = [_atom("observation", sample="$p", value="$v")]
    rule["head"] = {"n": "$n"}
    for values, expected in (
        (((1 << 53) + 1,), (1 << 53) + 1),
        (((1 << 63) - 1,), (1 << 63) - 1),
        ((-((1 << 63) - 1), (1 << 63) - 1), 0),
    ):
        source = {"observation": _TypedRelation(
            "observation", integer_roles,
            tuple((str(index), value) for index, value in enumerate(values))
        )}
        numeric = _numeric_case(source, "result", (("n", "Integer"),), rule)
        session = DuckDBAdapter().prepare(source, {"result"})
        try:
            assert session.run(numeric, 1000)["relations"]["result"] == [[expected]]
        finally:
            session.close()
    minimum = {"observation": _TypedRelation(
        "observation", integer_roles, (("one", -(1 << 63)),)
    )}
    session = DuckDBAdapter().prepare(minimum, {"result"})
    try:
        assert session.run(
            _numeric_case(minimum, "result", (("n", "Integer"),), rule), 1000
        )["relations"]["result"] == [[-(1 << 63)]]
    finally:
        session.close()
    below_minimum = {"observation": _TypedRelation(
        "observation", integer_roles, (("one", -(1 << 63) - 1),)
    )}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(below_minimum, {"result"})
    assert error.value.reason == "unsupported-feature"
    over = {"observation": _TypedRelation("observation", integer_roles, (
        ("one", (1 << 63) - 1), ("two", 1),
    ))}
    session = DuckDBAdapter().prepare(over, {"result"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(over, "result", (("n", "Integer"),), rule), 1000)
        assert error.value.reason == "unsupported-precision"
    finally:
        session.close()
    exact_limit = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "9" * 38),
    ))}
    decimal_plan = _numeric_case(
        exact_limit, "result", (("subject", "String"), ("n", "Decimal")),
        {"body": [_atom("observation", subject="$s", sample="$p", value="$v")],
         "aggregate": {"fn": "sum", "of": "$v", "over": ["$p"], "as": "$n"},
         "head": {"subject": "$s", "n": "$n"}},
    )
    session = DuckDBAdapter().prepare(exact_limit, {"result"})
    try:
        assert session.run(decimal_plan, 1000)["relations"]["result"] == [
            ["a", "9" * 38]
        ]
    finally:
        session.close()
    too_precise = {"observation": _TypedRelation("observation", roles, (
        ("a", "one", "1" * 39),
    ))}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(too_precise, {"result"})
    assert error.value.reason == "unsupported-precision"
    rational_limit = {"observation": _TypedRelation(
        "observation", rational_roles, (("one", "9" * 38 + "/1"),)
    )}
    session = DuckDBAdapter().prepare(rational_limit, {"result"})
    try:
        assert session.run(
            _numeric_case(rational_limit, "result", (("n", "Rational"),),
                          mean_rule), 1000
        )["relations"]["result"] == [["9" * 38 + "/1"]]
    finally:
        session.close()
    over_rational = {"observation": _TypedRelation(
        "observation", rational_roles, (("one", "1" * 39 + "/1"),)
    )}
    with pytest.raises(BackendRefused) as error:
        DuckDBAdapter().prepare(over_rational, {"result"})
    assert error.value.reason == "unsupported-precision"


@pytest.mark.derivation_oracle
def test_c2_native_terms_unavailability_and_wire():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    source_roles = (("n", "Integer"),)
    base = {"number": _TypedRelation("number", source_roles, ((-5,),))}
    mod_rule = {
        "body": [_atom("number", n="$n")],
        "head": {"n": {"fn": "mod", "args": ["$n", 3]}},
    }
    good = _numeric_case(base, "good", source_roles, mod_rule, kind=("positive",))
    session = DuckDBAdapter().prepare(base, {"good", "bad", "dependent"})
    try:
        assert session.run(good, 1000)["relations"]["good"] == [[1]]
        session.reset()
        mod_rule["head"]["n"]["args"][1] = -3
        assert session.run(good, 1000)["relations"]["good"] == [[-2]]
        session.reset()
        mod_rule["head"]["n"]["args"][1] = 3
        bad_rule = {
            "body": [_atom("number", n="$n")],
            "head": {"n": {"fn": "mod", "args": ["$n", 0]}},
        }
        dependent_rule = {
            "body": [_atom("bad", n="$n")], "head": {"n": "$n"},
        }
        clauses = tuple(
            Component((head,), (Clause(head, 0, kinds, rule, rule),))
            for head, kinds, rule in (
                ("bad", ("positive",), bad_rule),
                ("dependent", ("positive",), dependent_rule),
                ("good", ("positive",), mod_rule),
            )
        )
        plan = Plan(("bad", "dependent", "good"), clauses,
                    {head: source_roles for head in ("bad", "dependent", "good")}, base)
        payload = session.run(plan, 1000)
        assert payload["unavailable"] == {
            "bad": "term:mod-zero", "dependent": "term:mod-zero",
        }
        assert payload["relations"] == {
            "bad": [], "dependent": [], "good": [[1]],
        }
        decoded = validate_output(payload, plan, "duckdb")
        assert decoded.unavailable["dependent"].reason == "term:mod-zero"
        session.reset()
        division = {
            "body": [_atom("number", n="$n")],
            "head": {"n": {"fn": "div", "args": ["$n", 2]}},
        }
        with pytest.raises(BackendRefused) as error:
            session.run(_numeric_case(base, "good", source_roles, division,
                                      kind=("positive",)), 1000)
        assert error.value.reason == "unsupported-feature"
    finally:
        session.close()

    mean_roles = (("sample", "String"), ("value", "Integer"))
    for values, expected in (((0, 1), 0.0), ((1, 2), 2.0)):
        source = {"observation": _TypedRelation(
            "observation", mean_roles,
            tuple((str(index), value) for index, value in enumerate(values))
        )}
        rule = {
            "body": [_atom("observation", sample="$p", value="$v")],
            "aggregate": {"fn": "avg", "of": "$v", "over": ["$p"], "as": "$mean"},
            "head": {"rounded": {"fn": "round", "args": ["$mean", 0]}},
        }
        plan = _numeric_case(source, "result", (("rounded", "Float"),), rule)
        session = DuckDBAdapter().prepare(source, {"result"})
        try:
            assert session.run(plan, 1000)["relations"]["result"] == [[expected]]
        finally:
            session.close()

    exact_roles = (("value", "Decimal"),)
    empty = Plan(("exact",), (), {"exact": exact_roles}, {})
    for invalid in ("+0.3", "1e-1", "0.300"):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": [[invalid]]},
                "intermediate_rows": 1, "unavailable": {},
            }, empty, "duckdb")
        assert error.value.reason == "malformed-result"
    rational = Plan(("exact",), (), {"exact": (("value", "Rational"),)}, {})
    accepted = validate_output({
        "relations": {"exact": [["1/3"]]},
        "intermediate_rows": 1, "unavailable": {},
    }, rational, "duckdb")
    assert type(accepted["exact"].rows[0][0]).__name__ == "RationalScalar"
    for invalid in ("2/0", "2/4"):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": [[invalid]]},
                "intermediate_rows": 1, "unavailable": {},
            }, rational, "duckdb")
        assert error.value.reason == "malformed-result"
    from gnd.derivation_backend_process import _accepted_error, _worker_reason

    for reason in ([], {}, 1):
        with pytest.raises(BackendRefused) as error:
            validate_output({
                "relations": {"exact": []},
                "intermediate_rows": 0,
                "unavailable": {"exact": reason},
            }, rational, "duckdb")
        assert error.value.reason == "malformed-result"
        assert not _accepted_error({"error": reason}, "duckdb")
        assert _worker_reason(BackendRefused("duckdb", reason)) == "execution-failure"
    assert _worker_reason(BackendRefused("pyrel", "unsupported-precision")) == (
        "execution-failure"
    )
    assert _worker_reason(BackendRefused("duckdb", "unsupported-precision")) == (
        "unsupported-precision"
    )


@pytest.mark.derivation_oracle
def test_f3_requested_component_coverage():
    base = {"pair": _relation("pair", (("a", "b"),))}
    clause = _clause("h", 0, (_atom("pair", left="$x", right="$y"),))
    component = _component("h", clause)
    valid = Plan(("h",), (component,), {"h": ROLES}, base, requested=("h",))
    missing = replace(valid, components=())
    duplicate = replace(valid, components=(component, component))
    wrong_clause = replace(valid, components=(
        _component("h", replace(clause, head="other")),
    ))
    adapter = DuckDBAdapter()
    session = adapter.prepare(base, {"h"})
    try:
        for plan in (missing, duplicate, wrong_clause):
            assert not adapter.supports_plan(plan)
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-feature"
        assert adapter.supports_plan(valid)
        assert session.run(valid, 1000)["relations"] == {"h": [["a", "b"]]}
    finally:
        session.close()


def test_exact_primitive_preflight_requires_adapter_opt_in():
    from tests.support.derivation_backend_spy import SpyAdapter

    for primitive in ("Decimal", "Rational"):
        roles = (("value", primitive),)
        plan = Plan(
            ("exact",), (), {"exact": roles},
            {"source": _TypedRelation("source", roles, ())},
        )
        check_support(DuckDBAdapter(), plan, "duckdb")
        with pytest.raises(BackendRefused) as error:
            check_support(SpyAdapter(), plan, "duckdb")
        assert error.value.reason == "unsupported-feature"
        with pytest.raises(BackendRefused) as error:
            check_support(DuckDBAdapter(), plan, "pyrel")
        assert error.value.reason == "unsupported-feature"

    for primitive in ("Number", "Binary", "Date", "DateTime"):
        roles = (("value", primitive),)
        plan = Plan(("existing",), (), {"existing": roles}, {})
        check_support(SpyAdapter(), plan, "duckdb")


@pytest.mark.derivation_oracle
def test_c2_private_prepared_matches_independent_answers(tmp_path, monkeypatch):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["fact_types"] = [
        fact for fact in document["fact_types"]
        if fact["id"] in {
            "observation", "scenario_catalog", "scenario_count",
            "scenario_sum", "scenario_min", "scenario_max",
        }
    ]
    document["object_types"] = [
        item for item in document["object_types"]
        if item["primitive"] in {"String", "Integer"}
    ]
    document["operations"] = []
    document["constraints"] = []
    observation = next(
        fact for fact in document["fact_types"] if fact["id"] == "observation"
    )
    value_role = next(role for role in observation["roles"] if role["role_name"] == "rb")
    assert value_role.pop("redact") is True
    domain = json.loads(json.dumps(next(
        fact for fact in document["fact_types"] if fact["id"] == "scenario_count"
    )))
    domain["id"] = "scenario_domain_count"
    domain["derivation_rule"]["aggregate"]["domain"] = _atom(
        "scenario_catalog", scenario="$scenario"
    )
    document["fact_types"].append(domain)
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture",
                       "covers": ["observation", "scenario_catalog"]},
        "facts": {
            "observation": [
                {"scenario": "a", "sample": "one", "rb": 7},
                {"scenario": "a", "sample": "one", "rb": 7},
                {"scenario": "a", "sample": "two", "rb": 7},
            ],
            "scenario_catalog": [{"scenario": "a"}, {"scenario": "b"}],
        },
    }))
    requested = [
        "scenario_count", "scenario_sum", "scenario_min",
        "scenario_max", "scenario_domain_count",
    ]
    hand = {
        "scenario_count": {("a", 2)},
        "scenario_sum": {("a", 14)},
        "scenario_min": {("a", 7)},
        "scenario_max": {("a", 7)},
        "scenario_domain_count": {("a", 2), ("b", 0)},
    }
    with api.prepare_derivations(model, population) as snapshot:
        reference = snapshot.evaluate(fact_types=requested)
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        native = snapshot.evaluate(fact_types=requested)
    for expected, actual in zip(reference, native, strict=True):
        head = actual["fact_type"]
        assert actual["status"] == expected["status"] == "complete"
        roles = tuple(actual["rows"][0])
        native_rows = {tuple(row[role] for role in roles) for row in actual["rows"]}
        python_rows = {tuple(row[role] for role in roles) for row in expected["rows"]}
        assert native_rows == python_rows == hand[head]


def _closure_plan(base, *, reverse=False, higher=False):
    seed = {"body": [_atom("edge", left="$a", right="$b")],
            "head": {"left": "$a", "right": "$b"}}
    atoms = [_atom("reach", left="$a", right="$m"),
             _atom("edge", left="$m", right="$b")]
    step = {"body": atoms[::-1] if reverse else atoms,
            "head": {"left": "$a", "right": "$b"}}
    component = Component(("reach",), (
        Clause("reach", 0, ("positive", "recursive"), seed, seed),
        Clause("reach", 1, ("positive", "recursive"), step, step),
    ))
    if not higher:
        return _plan(component, base=base)
    visible = _component("visible", _clause(
        "visible", 0, (_atom("reach", left="$x", right="$y"),),
        negative=(_atom("blocked", left="$x", right="$y"),),
    ))
    return _plan(component, visible, base=base)


@pytest.mark.derivation_oracle
def test_c3_native_diamond_cycle_empty_and_negative_stratum():
    import duckdb

    assert duckdb.__version__ == "1.5.5"
    cases = (
        ((("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")),
         {("a", "b"), ("a", "c"), ("b", "d"), ("c", "d"), ("a", "d")}),
        ((("a", "b"), ("b", "a")),
         {("a", "b"), ("b", "a"), ("a", "a"), ("b", "b")}),
        ((), set()),
    )
    for edges, hand in cases:
        base = {"edge": _relation("edge", edges + edges),
                "isolated": _TypedRelation("isolated", (("node", "String"),), (("z",),)),
                "blocked": _relation("blocked", (("a", "d"),))}
        for reverse in (False, True):
            plan = _closure_plan(base, reverse=reverse, higher=True)
            check_support(DuckDBAdapter(), plan, "duckdb")
            session = DuckDBAdapter().prepare(base, {"reach", "visible"})
            try:
                payload = session.run(plan, 1000)
                decoded = validate_output(payload, plan, "duckdb")
                assert set(decoded["reach"].rows) == hand
                assert len(decoded["reach"].rows) == len(hand)
                assert set(decoded["visible"].rows) == hand - {("a", "d")}
                assert all("z" not in row for row in decoded["reach"].rows)
            finally:
                session.close()


@pytest.mark.derivation_oracle
def test_c3_recursive_budget_rejects_prefix_and_unsupported_shape(monkeypatch):
    import gnd.derivation_backend_duckdb_recursive as recursion

    base = {"edge": _relation("edge", (
        ("a", "b"), ("b", "c"), ("c", "d"),
    ))}
    plan = _closure_plan(base)
    monkeypatch.setattr(recursion, "MAX_RECURSIVE_ITERATIONS", 1)
    session = DuckDBAdapter().prepare(base, {"reach"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
        assert "reach" not in session.roles
    finally:
        session.close()
    monkeypatch.setattr(recursion, "MAX_INTERMEDIATE_ROWS", 4)
    session = DuckDBAdapter().prepare(base, {"reach"})
    try:
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
        assert "reach" not in session.roles
    finally:
        session.close()
    bad_rule = {"body": [_atom("reach", left="$a", right="$b")],
                "head": {"left": "$a", "right": "$b"}}
    bad = _plan(Component(("reach",), (
        Clause("reach", 0, ("positive", "recursive"), bad_rule, bad_rule),
    )), base=base)
    with pytest.raises(BackendRefused) as error:
        check_support(DuckDBAdapter(), bad, "duckdb")
    assert error.value.reason == "unsupported-feature"


@pytest.mark.derivation_oracle
def test_c3_public_recursive_matches_hand_and_python(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    population_doc = corpus.population_document(6200)
    model = tmp_path / "combined.orm.json"
    population = tmp_path / "population.json"
    model.write_bytes(corpus.encoded(corpus.model_document(["q_recursive_00"])))
    population.write_bytes(corpus.encoded(population_doc))
    expected = corpus.expected_answers(population_doc)
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=["q_recursive_00"])
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.evaluate(fact_types=["q_recursive_00"])
    corpus.compare(actual, ["q_recursive_00"], expected)
    assert {tuple(row.values()) for row in actual[0]["rows"]} == {
        (f"n{start:02d}", f"n{end:02d}")
        for start in range(5) for end in range(start + 1, 6)
    }
    assert {tuple(row.items()) for row in actual[0]["rows"]} == {
        tuple(row.items()) for row in python[0]["rows"]
    }


def test_c3_optional_runtime_and_public_head_limit(monkeypatch, tmp_path):
    import sys

    from gnd.derivation_backends import resolve

    monkeypatch.setitem(sys.modules, "duckdb", None)
    assert not DuckDBAdapter().runtime_available()
    monkeypatch.delitem(sys.modules, "duckdb")
    class WrongVersion:
        __version__ = "1.5.4"

    monkeypatch.setitem(sys.modules, "duckdb", WrongVersion())
    assert not DuckDBAdapter().runtime_available()
    monkeypatch.delitem(sys.modules, "duckdb")
    with pytest.raises(BackendRefused) as error:
        resolve("duckdb")
    assert error.value.reason == "unqualified-backend"
    model, population = _pair(tmp_path)
    with api.prepare_derivations(model, population) as snapshot, pytest.raises(
        ValueError, match="64"
    ):
        snapshot.evaluate(fact_types=["active"] * 65)



@pytest.mark.derivation_oracle
def test_c3_typed_string_filters_and_integer_control():
    base = {
        "pair": _relation("pair", (("A", "a"), ("a", "a"), ("é\n", "quote'\n"))),
        "number": _TypedRelation("number", (("value", "Integer"),), ((2,),)),
    }
    cases = (
        ("=", "$x", "é\n", {("é\n", "quote'\n")}),
        ("=", "é\n", "$x", {("é\n", "quote'\n")}),
        ("!=", "$x", "$y", {("A", "a"), ("é\n", "quote'\n")}),
        ("=", "$x", "$y", {("a", "a")}),
        ("=", "$y", "quote'\n", {("é\n", "quote'\n")}),
    )
    for operator, left, right, hand in cases:
        clause = _clause("answer", 0, (_atom("pair", left="$x", right="$y"),),
                         where=({"left": left, "operator": operator, "right": right},))
        session = DuckDBAdapter().prepare(base, {"answer"})
        try:
            rows = session.run(_plan(_component("answer", clause), base=base), 1000)[
                "relations"
            ]["answer"]
            assert {tuple(row) for row in rows} == hand
        finally:
            session.close()
    integer = _clause(
        "answer", 0, (_atom("pair", left="$x", right="$y"),
                      _atom("number", value="$n")),
        where=({"left": "$n", "operator": ">", "right": 1},),
    )
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        rows = session.run(_plan(_component("answer", integer), base=base), 1000)[
            "relations"
        ]["answer"]
        assert {tuple(row) for row in rows} == set(base["pair"].rows)
    finally:
        session.close()
    for comparison in (
        {"left": "$x", "operator": "=", "right": 2},
        {"left": "$x", "operator": "=", "right": "$n"},
        {"left": "$x", "operator": "<", "right": "$y"},
    ):
        clause = _clause(
            "answer", 0, (_atom("pair", left="$x", right="$y"),
                          _atom("number", value="$n")),
            where=(comparison,),
        )
        session = DuckDBAdapter().prepare(base, {"answer"})
        try:
            with pytest.raises(BackendRefused) as error:
                session.run(_plan(_component("answer", clause), base=base), 1000)
            assert error.value.reason == "unsupported-feature"
        finally:
            session.close()


@pytest.mark.derivation_oracle
def test_c3_recursive_cleanup_reuse_empty_predicates_and_seed_budget(monkeypatch):
    import gnd.derivation_backend_duckdb_recursive as recursion

    base = {"edge": _relation("edge", (("a", "b"), ("b", "c"), ("c", "d")))}
    original = recursion.MAX_INTERMEDIATE_ROWS
    plan = _closure_plan(base)
    session = DuckDBAdapter().prepare(base, {"reach"})
    try:
        monkeypatch.setattr(recursion, "MAX_INTERMEDIATE_ROWS", 4)
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
        assert "reach" not in session.roles
        monkeypatch.setattr(recursion, "MAX_INTERMEDIATE_ROWS", original)
        assert {tuple(row) for row in session.run(plan, 1000)["relations"]["reach"]} == {
            ("a", "b"), ("b", "c"), ("c", "d"),
            ("a", "c"), ("b", "d"), ("a", "d"),
        }
        session.reset()
        clauses = tuple(replace(clause, rule={
            **clause.rule, "where": [], "negate": [],
        }) for clause in plan.components[0].clauses)
        empty_plan = replace(plan, components=(replace(plan.components[0],
                                                       clauses=clauses),))
        check_support(DuckDBAdapter(), empty_plan, "duckdb")
        assert len(session.run(empty_plan, 1000)["relations"]["reach"]) == 6
        session.reset()
        monkeypatch.setattr(recursion, "MAX_INTERMEDIATE_ROWS", 2)
        with pytest.raises(BackendRefused) as error:
            session.run(plan, 1000)
        assert error.value.reason == "resource-limit"
        assert "reach" not in session.roles
    finally:
        session.close()
    nonempty = replace(clauses[1], rule={
        **clauses[1].rule,
        "where": [{"left": "$a", "operator": "=", "right": "a"}],
    })
    bad = replace(empty_plan, components=(replace(empty_plan.components[0],
                                                  clauses=(clauses[0], nonempty)),))
    with pytest.raises(BackendRefused) as error:
        check_support(DuckDBAdapter(), bad, "duckdb")
    assert error.value.reason == "unsupported-feature"


@pytest.mark.derivation_oracle
def test_c3_recursive_edge_admission_reverse_clauses_and_two_heads():
    base = {"edge": _relation("edge", (("a", "b"), ("b", "c")))}
    first = _closure_plan(base).components[0]
    reversed_first = replace(first, clauses=first.clauses[::-1])
    second_rules = []
    for clause in first.clauses:
        rule = json.loads(json.dumps(clause.rule))
        for atom in rule["body"]:
            if atom["fact_type"] == "reach":
                atom["fact_type"] = "reach2"
        second_rules.append(Clause("reach2", clause.index, clause.kinds, rule, rule))
    second = Component(("reach2",), tuple(second_rules))
    plan = Plan(("reach", "reach2"), (reversed_first, second),
                {"reach": ROLES, "reach2": ROLES}, base)
    check_support(DuckDBAdapter(), plan, "duckdb")
    session = DuckDBAdapter().prepare(base, {"reach", "reach2"})
    try:
        result = session.run(plan, 1000)
        for head in plan.heads:
            assert {tuple(row) for row in result["relations"][head]} == {
                ("a", "b"), ("b", "c"), ("a", "c"),
            }
    finally:
        session.close()
    for edge in (
        _relation("edge", (("a", "b"),), covered=False),
        _TypedRelation("edge", (("left", "Integer"), ("right", "Integer")),
                       ((1, 2),)),
    ):
        with pytest.raises(BackendRefused) as error:
            check_support(DuckDBAdapter(), _closure_plan({"edge": edge}), "duckdb")
        assert error.value.reason == "unsupported-feature"


@pytest.mark.derivation_oracle
def test_c3_public_recursive_protection_precedes_output_limit(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model_doc = corpus.model_document(["q_recursive_00"])
    edge = next(item for item in model_doc["fact_types"] if item["id"] == "edge")
    edge["roles"][0]["redact"] = True
    model = tmp_path / "protected.orm.json"
    population = tmp_path / "population.json"
    model.write_bytes(corpus.encoded(model_doc))
    population.write_bytes(corpus.encoded(corpus.population_document(6200)))
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate(fact_types=["q_recursive_00"], max_rows=0) == [
            {"fact_type": "q_recursive_00", "status": "protected"}
        ]


@pytest.mark.derivation_oracle
def test_c3_public_typed_string_filters_match_hand_and_python(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    names = ["q_join_03", "q_join_06", "q_join_09", "q_filter_00"]
    population_doc = corpus.population_document(6200)
    model = tmp_path / "typed.orm.json"
    population = tmp_path / "population.json"
    model.write_bytes(corpus.encoded(corpus.model_document(names)))
    population.write_bytes(corpus.encoded(population_doc))
    expected = corpus.expected_answers(population_doc)
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=names)
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.evaluate(fact_types=names)
    assert all(item["status"] == "complete" for item in actual)
    corpus.compare(actual, names, expected)
    assert corpus.answer_digest(actual) == corpus.answer_digest(python)


@pytest.mark.derivation_oracle
def test_c3_measurement_helpers_preserve_all_outcomes(monkeypatch):
    from tools import measure_duckdb_derivations as measure

    class Snapshot:
        def __init__(self):
            self.names = None

        def __enter__(self):
            return self

        def __exit__(self, *_arguments):
            return None

        def evaluate_result(self, *, fact_types, max_rows):
            assert max_rows == 10000
            self.names = fact_types
            if len(fact_types) > 1:
                return {"status": "refused", "reason": "resource-limit"}
            return {"status": "ok", "extensions": [
                {"fact_type": fact_types[0], "status": "complete", "rows": []}
            ]}

    monkeypatch.setattr(measure.api, "prepare_derivations",
                        lambda *_args, **_kwargs: Snapshot())
    outcomes = measure._evaluate("model", "population", ["one", "two", "three"])
    assert [item["fact_type"] for item in outcomes] == ["one", "two", "three"]
    assert all(item["status"] == "complete" for item in outcomes)
    assert measure._evaluate("model", "population", []) == []
    monkeypatch.setattr(measure, "_timed",
                        lambda _snapshot, names, **_kwargs: ([
                            {"fact_type": name, "status": "complete", "rows": []}
                            for name in names
                        ], float(len(names))))
    monkeypatch.setattr(measure, "_cumulative_rss", lambda _snapshot: (1234, 2))
    monkeypatch.setattr(measure, "_rss", lambda: 5678)
    monkeypatch.setattr(measure.corpus, "compare", lambda *_args: None)
    sample = measure._arm(
        "duckdb_warm_batch", "model", "population", ["one"], {}, Snapshot()
    )
    assert sample["stages_seconds"]["evaluate"] == 1.0
    assert sample["process_count"] == 2
    assert sample["process_count_observed_at_sample"] == 2
    assert sample["process_count_estimated_for_arm"] == 2
    assert sample["cumulative_rss_sample_bytes"] == 1234
    _, crossover = measure._crossover("model", "population", ["one"], Snapshot())
    assert crossover == "none measured"


@pytest.mark.derivation_oracle
def test_f4_aggregate_unavailability_dependency_and_independent_result():
    decimal_roles = (("sample", "String"), ("value", "Decimal"))
    integer_roles = (("value", "Integer"),)
    base = {
        "observation": _TypedRelation(
            "observation", decimal_roles, (("one", "0.1"),) * 10_001
        ),
        "seed": _TypedRelation("seed", integer_roles, ((7,),)),
    }
    aggregate = {
        "body": [_atom("observation", sample="$sample", value="$value")],
        "aggregate": {
            "fn": "sum", "of": "$value", "over": ["$sample"], "as": "$total",
        },
        "head": {"value": "$total"},
    }
    dependent = {
        "body": [_atom("total", value="$value")],
        "head": {"value": "$value"},
    }
    independent = {
        "body": [_atom("seed", value="$value")],
        "head": {"value": "$value"},
    }
    components = tuple(
        Component((head,), (Clause(head, 0, kinds, rule, rule),))
        for head, kinds, rule in (
            ("total", ("positive", "aggregate"), aggregate),
            ("copy", ("positive",), dependent),
            ("good", ("positive",), independent),
        )
    )
    plan = Plan(
        ("total", "copy", "good"), components,
        {"total": (("value", "Decimal"),),
         "copy": (("value", "Decimal"),),
         "good": integer_roles},
        base,
    )
    check_support(DuckDBAdapter(), plan, "duckdb")
    session = DuckDBAdapter().prepare(base, set(plan.heads))
    try:
        payload = session.run(plan, 1000)
        assert payload["relations"] == {
            "total": [], "copy": [], "good": [[7]],
        }
        assert payload["unavailable"] == {
            "total": "aggregate:contribution-limit",
            "copy": "aggregate:contribution-limit",
        }
        validated = validate_output(payload, plan, "duckdb")
        assert validated.unavailable["copy"].reason == "aggregate:contribution-limit"
        assert validated["good"].rows == ((7,),)
        session.reset()
        assert session.run(plan, 1000)["unavailable"] == payload["unavailable"]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f4_public_unavailable_aggregate_matches_python_with_independent_result(
    tmp_path, monkeypatch
):
    from pathlib import Path

    from ruamel.yaml import YAML

    document = YAML(typ="safe").load(
        (Path(__file__).parent / "fixtures/v62-phase4/models/aggregates.orm.yaml").read_text()
    )
    document["object_types"].append({
        "id": "decimal", "name": "Decimal", "kind": "value", "primitive": "Decimal",
    })
    document["fact_types"] = [
        {
            "id": "observation", "reading": "{Sample} has value {Decimal}",
            "roles": [
                {"object_type": "sample", "role_name": "sample"},
                {"object_type": "decimal", "role_name": "value"},
            ],
        },
        {
            "id": "seed", "reading": "{Integer} is a seed",
            "roles": [{"object_type": "integer", "role_name": "value"}],
        },
        {
            "id": "total", "reading": "{Decimal} is a total",
            "roles": [{"object_type": "decimal", "role_name": "value"}],
            "derivation": "derived",
            "derivation_rule": {
                "body": [_atom("observation", sample="$sample", value="$value")],
                "aggregate": {
                    "fn": "sum", "of": "$value", "over": ["$sample"], "as": "$total",
                },
                "head": {"value": "$total"},
            },
        },
        {
            "id": "copy", "reading": "{Decimal} is a copied total",
            "roles": [{"object_type": "decimal", "role_name": "value"}],
            "derivation": "derived",
            "derivation_rule": {
                "body": [_atom("total", value="$value")],
                "head": {"value": "$value"},
            },
        },
        {
            "id": "good", "reading": "{Integer} is a good seed",
            "roles": [{"object_type": "integer", "role_name": "value"}],
            "derivation": "derived",
            "derivation_rule": {
                "body": [_atom("seed", value="$value")],
                "head": {"value": "$value"},
            },
        },
    ]
    document["operations"] = []
    document["constraints"] = []
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps(document))
    population.write_text(json.dumps({
        "population": {
            "model": model.name, "source": "fixture", "covers": ["observation", "seed"],
        },
        "facts": {
            "observation": [
                {"sample": f"s{index}", "value": "0.1"}
                for index in range(10_001)
            ],
            "seed": [{"value": 7}],
        },
    }))
    names = ["total", "copy", "good"]
    with api.prepare_derivations(model, population) as reference:
        python = reference.evaluate(fact_types=names)
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.evaluate(fact_types=names)
    assert actual == python == [
        {"fact_type": "total", "status": "unavailable",
         "reason": "aggregate:contribution-limit"},
        {"fact_type": "copy", "status": "unavailable",
         "reason": "aggregate:contribution-limit"},
        {"fact_type": "good", "status": "complete", "rows": [{"value": 7}]},
    ]


@pytest.mark.derivation_oracle
def test_f4_chunk_ingest_preserves_exact_cells_across_batches():
    roles = (("label", "String"), ("number", "Integer"),
             ("decimal", "Decimal"), ("rational", "Rational"))
    rows = tuple(
        (f"é\\n{index:05d}", (1 << 53) + 1 + index, "0.1", "1/3")
        for index in range(10_001)
    )
    base = {"wide": _TypedRelation("wide", roles, rows)}
    session = DuckDBAdapter().prepare(base, set())
    try:
        assert session.loaded_rows == 10_001
        assert session.connection.execute(
            "SELECT c0, c1, c2, c3 FROM t0 WHERE c0 IN (?, ?, ?) ORDER BY c0",
            [rows[index][0] for index in (0, 9_999, 10_000)],
        ).fetchall() == [rows[index] for index in (0, 9_999, 10_000)]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f4_work_cells_caller_boundaries_and_refusal_reuse(monkeypatch):
    import gnd.derivation_backend_duckdb as engine

    roles = (("n", "Integer"),)
    base = {"number": _TypedRelation("number", roles, ((0,), (1,), (2,)))}
    all_rows = {"body": [_atom("number", n="$n")], "head": {"n": "$n"}}
    selected = {
        **all_rows,
        "where": [{"left": "$n", "operator": "<", "right": 2}],
    }
    full_plan = _numeric_case(base, "answer", roles, all_rows, kind=("positive",))
    selected_plan = _numeric_case(
        base, "answer", roles, selected, kind=("positive", "filter")
    )
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        original_work = engine.MAX_INTERMEDIATE_ROWS
        monkeypatch.setattr(engine, "MAX_INTERMEDIATE_ROWS", 2)
        with pytest.raises(BackendRefused) as error:
            session.run(full_plan, 3)
        assert error.value.reason == "resource-limit"
        assert session._derived_tables == []
        equal = session.run(selected_plan, 2)
        assert equal["intermediate_rows"] == 2
        assert {tuple(row) for row in equal["relations"]["answer"]} == {(0,), (1,)}
        session.reset()
        monkeypatch.setattr(engine, "MAX_INTERMEDIATE_ROWS", original_work)

        original_cells = engine.MAX_RETURNED_CELLS
        monkeypatch.setattr(engine, "MAX_RETURNED_CELLS", 2)
        assert {tuple(row) for row in session.run(selected_plan, 2)["relations"]["answer"]} == {(0,), (1,)}
        session.reset()
        with pytest.raises(BackendRefused) as error:
            session.run(full_plan, 3)
        assert error.value.reason == "resource-limit"
        assert session._derived_tables == [("answer", "d1")]
        session.reset()
        assert session.connection.execute(
            "SELECT COUNT(*) FROM duckdb_tables() WHERE table_name = 'd1'"
        ).fetchone() == (0,)
        monkeypatch.setattr(engine, "MAX_RETURNED_CELLS", original_cells)

        assert {tuple(row) for row in session.run(selected_plan, 2)["relations"]["answer"]} == {(0,), (1,)}
        session.reset()
        overflow = session.run(full_plan, 2)
        assert {tuple(row) for row in overflow["relations"]["answer"]} == {(0,), (1,), (2,)}
        session.reset()
        assert {tuple(row) for row in session.run(full_plan, 3)["relations"]["answer"]} == {(0,), (1,), (2,)}
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f4_worker_memory_and_spill_configuration(monkeypatch):
    import duckdb

    original_connect = duckdb.connect
    observed = []

    def captured_connect(*args, **kwargs):
        observed.append(dict(kwargs["config"]))
        return original_connect(*args, **kwargs)

    monkeypatch.setattr(duckdb, "connect", captured_connect)
    session = DuckDBAdapter().prepare({}, set())
    try:
        assert observed == [{
            "enable_external_access": "false",
            "autoload_known_extensions": "false",
            "autoinstall_known_extensions": "false",
            "threads": "1",
            "memory_limit": "256MB",
            "max_temp_directory_size": "0B",
        }]
        assert session.connection.execute(
            "SELECT current_setting('threads')"
        ).fetchone() == (1,)
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f4_real_duckdb_memory_pressure_with_test_only_cap(monkeypatch):
    import duckdb

    original_connect = duckdb.connect

    def limited_connect(*args, **kwargs):
        config = dict(kwargs["config"])
        assert config["memory_limit"] == "256MB"
        config["memory_limit"] = "1MB"
        return original_connect(*args, **{**kwargs, "config": config})

    monkeypatch.setattr(duckdb, "connect", limited_connect)
    session = DuckDBAdapter().prepare({}, set())
    try:
        assert session.connection.execute(
            "SELECT current_setting('memory_limit')"
        ).fetchone() == ("976.5 KiB",)
        with pytest.raises(duckdb.OutOfMemoryException):
            session.connection.execute(
                "SELECT list(i) FROM range(1000000) AS source(i)"
            ).fetchone()
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f4_wire_bytes_at_equality_and_overflow(monkeypatch):
    import gnd.derivation_backend_process as process

    class Sink:
        def __init__(self):
            self.payload = None

        def send_bytes(self, payload):
            self.payload = payload

    message = {"result": {"relations": {"answer": [["é", 9007199254740993]]}}}
    encoded = json.dumps(
        message, ensure_ascii=False, allow_nan=False, separators=(",", ":")
    ).encode("utf-8")
    sink = Sink()
    monkeypatch.setattr(process, "MAX_OUTPUT_BYTES", len(encoded))
    assert process._send_payload(sink, message)
    assert sink.payload == encoded
    monkeypatch.setattr(process, "MAX_OUTPUT_BYTES", len(encoded) - 1)
    assert process._send_payload(sink, message)
    assert sink.payload == b'{"error":"resource-limit"}'


def test_f4_validator_work_and_cell_boundaries(monkeypatch):
    import gnd.derivation_backends as backends

    roles = (("n", "Integer"),)
    plan = Plan(("answer",), (), {"answer": roles}, {})
    monkeypatch.setattr(backends, "MAX_INTERMEDIATE_ROWS", 2)
    monkeypatch.setattr(backends, "MAX_RETURNED_CELLS", 2)
    equal = {"relations": {"answer": [[0], [1]]},
             "intermediate_rows": 2, "unavailable": {}}
    assert validate_output(equal, plan, "duckdb")["answer"].rows == ((0,), (1,))
    for overflow in (
        {**equal, "intermediate_rows": 3},
        {**equal, "relations": {"answer": [[0], [1], [2]]}},
    ):
        with pytest.raises(BackendRefused) as error:
            validate_output(overflow, plan, "duckdb")
        assert error.value.reason == "resource-limit"


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("aggregate", [False, True])
@pytest.mark.parametrize("limit", [1000, 10000])
def test_f1_unrequested_six_column_dependencies_do_not_consume_return_budget(
    tmp_path, monkeypatch, aggregate, limit
):
    """Both round-nine one-row public reproductions retain their work charge."""
    model, population = _proof_documents(tmp_path, 0)
    document = json.loads(model.read_text())
    document["object_types"] = [
        {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"}
    ]
    columns = "abcdef"

    def roles(names):
        return [{"object_type": "integer", "role_name": name} for name in names]

    def fact(name, names, rule=None):
        result = {
            "id": name,
            "reading": " ".join("{Integer}" for _ in names) + f" is {name}",
            "roles": roles(names),
        }
        if rule is not None:
            result.update(derivation="derived", derivation_rule=rule)
        return result

    def copy(source):
        return {
            "body": [_atom(source, **{name: f"${name}" for name in columns})],
            "head": {name: f"${name}" for name in columns},
        }

    if aggregate:
        answer_rule = {
            "body": [_atom("second", **{name: f"${name}" for name in columns})],
            "aggregate": {
                "fn": "count", "of": "$a", "over": ["$a"], "as": "$count",
            },
            "head": {"b": "$b", "a": "$count"},
        }
        expected_rows = [{"b": 1, "a": 20000}]
    else:
        answer_rule = {
            "body": [_atom("second", **{name: f"${name}" for name in columns})],
            "where": [{"left": "$a", "operator": "=", "right": 1}],
            "head": {"a": "$a"},
        }
        expected_rows = [{"a": 1}]
    document["fact_types"] = [
        fact("source", columns),
        fact("first", columns, copy("source")),
        fact("second", columns, copy("first")),
        fact("single", "ba" if aggregate else "a", answer_rule),
    ]
    model.write_text(json.dumps(document))
    rows = [
        {name: (1 if aggregate and name == "b" else index) for name in columns}
        for index in range(20000)
    ]
    population.write_text(json.dumps({
        "population": {"model": model.name, "source": "fixture", "covers": ["source"]},
        "facts": {"source": rows},
    }))
    expected = [{"fact_type": "single", "status": "complete", "rows": expected_rows}]
    with api.prepare_derivations(model, population) as reference:
        assert reference.evaluate(fact_types=["single"], max_rows=limit) == expected
    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        assert native.evaluate(fact_types=["single"], max_rows=limit) == expected
        for order in (["first", "single"], ["single", "first"]):
            batch = native.evaluate(fact_types=order, max_rows=limit)
            by_name = {item["fact_type"]: item for item in batch}
            assert [item["fact_type"] for item in batch] == order
            assert by_name["first"] == {"fact_type": "first", "status": "output-limit"}
            assert by_name["single"] == expected[0]


@pytest.mark.derivation_oracle
def test_f1_requested_order_cumulative_limit_and_legacy_private_prefix(monkeypatch):
    roles = (("n", "Integer"),)
    base = {"number": _TypedRelation("number", roles, ((0,), (1,), (2,)))}
    wide_rule = {"body": [_atom("number", n="$n")], "head": {"n": "$n"}}
    narrow_rule = {
        "body": [_atom("wide", n="$n")],
        "where": [{"left": "$n", "operator": "<", "right": 2}],
        "head": {"n": "$n"},
    }
    components = (
        Component(("wide",), (Clause("wide", 0, ("positive",), wide_rule, wide_rule),)),
        Component(("narrow",), (Clause(
            "narrow", 0, ("positive", "filter"), narrow_rule, narrow_rule
        ),)),
    )
    plan = Plan(("wide", "narrow"), components, {"wide": roles, "narrow": roles}, base)
    session = DuckDBAdapter().prepare(base, {"wide", "narrow"})
    try:
        legacy = session.run(plan, 2)
        assert {tuple(row) for row in legacy["relations"]["wide"]} == {
            (0,), (1,), (2,),
        }
        assert {tuple(row) for row in legacy["relations"]["narrow"]} == {
            (0,), (1,),
        }
        assert "overflow" not in legacy
        session.reset()
        for requested, limit, rows, overflow in (
            (("narrow", "wide"), 2, {"narrow": [[0], [1]], "wide": []}, ["wide"]),
            (("wide", "narrow"), 2, {"wide": [], "narrow": [[0], [1]]}, ["wide"]),
            (("narrow",), 2, {"narrow": [[0], [1]]}, []),
            (("wide",), 0, {"wide": []}, ["wide"]),
            (("wide",), 3, {"wide": [[0], [1], [2]]}, []),
            (("wide",), 2, {"wide": []}, ["wide"]),
        ):
            selected = replace(plan, requested=requested)
            payload = session.run(selected, limit)
            assert payload["intermediate_rows"] == 5
            assert {
                head: {tuple(row) for row in group}
                for head, group in payload["relations"].items()
            } == {
                head: {tuple(row) for row in group} for head, group in rows.items()
            }
            assert payload["overflow"] == overflow
            decoded = validate_output(payload, selected, "duckdb")
            assert decoded.overflow == frozenset(overflow)
            session.reset()
        import gnd.derivation_backend_duckdb as engine

        monkeypatch.setattr(engine, "MAX_RETURNED_CELLS", 1)
        with pytest.raises(BackendRefused) as error:
            session.run(replace(plan, requested=("narrow",)), 2)
        assert error.value.reason == "resource-limit"
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f1_recursive_dependency_is_not_collected_and_overflow_has_no_prefix():
    base = {
        "edge": _relation("edge", (("a", "b"), ("b", "c"))),
        "blocked": _relation("blocked", ()),
    }
    plan = replace(_closure_plan(base, higher=True), requested=("visible",))
    session = DuckDBAdapter().prepare(base, {"reach", "visible"})
    try:
        for limit, rows, overflow in (
            (0, [], ["visible"]),
            (2, [], ["visible"]),
            (3, [["a", "b"], ["b", "c"], ["a", "c"]], []),
        ):
            payload = session.run(plan, limit)
            assert set(payload["relations"]) == {"visible"}
            assert payload["overflow"] == overflow
            assert {tuple(row) for row in payload["relations"]["visible"]} == {
                tuple(row) for row in rows
            }
            assert validate_output(payload, plan, "duckdb").overflow == frozenset(overflow)
            session.reset()
    finally:
        session.close()

@pytest.mark.derivation_oracle
def test_f1_empty_requested_head_at_zero_limit_is_complete():
    roles = (("n", "Integer"),)
    base = {"number": _TypedRelation("number", roles, ())}
    rule = {"body": [_atom("number", n="$n")], "head": {"n": "$n"}}
    plan = replace(_numeric_case(base, "answer", roles, rule,
                                 kind=("positive",)), requested=("answer",))
    session = DuckDBAdapter().prepare(base, {"answer"})
    try:
        payload = session.run(plan, 0)
        assert payload["relations"] == {"answer": []}
        assert payload["overflow"] == []
        assert payload["unavailable"] == {}
        decoded = validate_output(payload, plan, "duckdb")
        assert decoded["answer"].rows == ()
        assert decoded.overflow == frozenset()
    finally:
        session.close()


def test_f1_requested_wire_rejects_forged_rows_and_metadata():
    roles = (("n", "Integer"),)
    plan = Plan(("wide", "narrow"), (), {"wide": roles, "narrow": roles}, {},
                requested=("narrow", "wide"))
    valid = {
        "relations": {"narrow": [[0]], "wide": []},
        "intermediate_rows": 1,
        "unavailable": {},
        "overflow": ["wide"],
    }
    decoded = validate_output(valid, plan, "duckdb")
    assert decoded["narrow"].rows == ((0,),)
    assert decoded.overflow == frozenset({"wide"})
    both = {**valid, "relations": {"narrow": [], "wide": []},
            "overflow": ["narrow", "wide"]}
    assert validate_output(both, plan, "duckdb").overflow == frozenset(
        {"narrow", "wide"}
    )
    unavailable = {
        **valid,
        "relations": {"narrow": [], "wide": []},
        "unavailable": {"narrow": "term:div-zero"},
    }
    decoded = validate_output(unavailable, plan, "duckdb")
    assert decoded.unavailable["narrow"].reason == "term:div-zero"
    assert decoded.overflow == frozenset({"wide"})
    malformed = [
        {**valid, "relations": {"narrow": [[0]], "wide": [[1]]}},
        {**valid, "relations": {"narrow": [[0]], "wide": [], "extra": []}},
        {**valid, "relations": {"narrow": [[0]]}},
        {**valid, "overflow": ["wide", "wide"]},
        {**valid, "overflow": ["extra"]},
        {**valid, "overflow": ["wide", "narrow"]},
        {**valid, "relations": {"narrow": [], "wide": []},
         "overflow": ["wide", "narrow"]},
        {**valid, "overflow": "wide"},
        {**valid, "unavailable": {"wide": "term:div-zero"}},
        {**valid, "unavailable": {"extra": "term:div-zero"}},
        {**valid, "unavailable": {"narrow": "term:div-zero"}},
        {key: value for key, value in valid.items() if key != "overflow"},
    ]
    for payload in malformed:
        with pytest.raises(BackendRefused) as error:
            validate_output(payload, plan, "duckdb")
        assert error.value.reason == "malformed-result"
    with pytest.raises(BackendRefused) as error:
        validate_output(valid, replace(plan, requested=None), "duckdb")
    assert error.value.reason == "malformed-result"


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(("rows", "counts"), [
    ((), ()),
    ((("a", "b"),), (("a", 1),)),
    ((("a", "b"), ("a", "c"), ("d", "c")), (("a", 2), ("d", 1))),
])
def test_f2_static_admission_on_empty_and_populated_sources(rows, counts):
    base = {"src": _relation("src", rows)}
    adapter = DuckDBAdapter()
    count = {"fn": "count", "of": "$y", "over": ["$y"], "as": "$z"}
    cases = (
        ("sum-string", "sum", {"g": "$x", "n": "$z"}, (), None),
        ("min-string", "min", {"g": "$x", "n": "$z"}, (), None),
        ("max-string", "max", {"g": "$x", "n": "$z"}, (), None),
        ("avg-string", "avg", {"g": "$x", "n": "$z"}, (), None),
        ("direct-projection", None, {"g": "$x", "n": "$y"}, (), None),
        ("term-projection", None,
         {"g": "$x", "n": {"fn": "add", "args": ["$y", 1]}}, (), None),
        ("group-projection", count, {"g": "$x", "n": "$z"}, (), None),
        ("result-projection", count, {"g": "$x", "n": "$z"}, (), None),
        ("post-mixed-equality", count, {"g": "$x", "n": "$z"},
         ({"left": "$z", "operator": "=", "right": "1"},), None),
        ("post-string-order", count, {"g": "$x", "n": "$z"},
         ({"left": "$x", "operator": "<", "right": "z"},), None),
        ("post-string-equality", count, {"g": "$x", "n": "$z"},
         ({"left": "$x", "operator": "=", "right": "a"},),
         [["a", number] for group, number in counts if group == "a"]),
        ("post-count-order", count, {"g": "$x", "n": "$z"},
         ({"left": "$z", "operator": "<", "right": 2},),
         [[group, number] for group, number in counts if number < 2]),
        ("count-string", count, {"g": "$x", "n": "$z"}, (),
         [[group, number] for group, number in counts]),
    )
    for name, aggregate, head, where, expected in cases:
        rule = {"body": [_atom("src", left="$x", right="$y")], "head": head}
        if aggregate is not None:
            rule["aggregate"] = {**count, "fn": aggregate} if isinstance(
                aggregate, str
            ) else aggregate
        if where:
            rule["where"] = list(where)
        roles = (
            (("g", "Integer"), ("n", "Integer"))
            if name == "group-projection" else
            (("g", "String"), ("n", "String"))
            if name == "result-projection" else
            (("g", "String"), ("n", "Integer"))
        )
        plan = _numeric_case(
            base, "out", roles, rule,
            kind=("positive", "aggregate") if aggregate is not None
            else ("positive",),
        )
        assert adapter.supports_plan(plan) is (expected is not None), name
        session = adapter.prepare(base, {"out"})
        try:
            if expected is None:
                with pytest.raises(BackendRefused) as error:
                    session.run(plan, 1000)
                assert error.value.reason == "unsupported-feature", name
            else:
                assert session.run(plan, 1000)["relations"]["out"] == expected, name
        finally:
            session.close()


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(("primitive", "values", "floor", "expected"), [
    ("Integer", (1, 2), 1, 3),
    ("Decimal", ("0.1", "0.2"), {"decimal": "0.1"}, "0.3"),
    ("Rational", ("1/3", "1/6"), {"rational": "1/6"}, "1/2"),
])
@pytest.mark.parametrize("populated", [False, True])
def test_f2_exact_aggregate_post_comparisons(primitive, values, floor,
                                              expected, populated):
    roles = (("group", "String"), ("value", primitive))
    rows = tuple(("a", value) for value in values) if populated else ()
    base = {"src": _TypedRelation("src", roles, rows)}
    rule = {
        "body": [_atom("src", group="$g", value="$v")],
        "aggregate": {"fn": "sum", "of": "$v", "over": ["$v"], "as": "$sum"},
        "where": [{"left": "$sum", "operator": ">=", "right": floor}],
        "head": {"group": "$g", "total": "$sum"},
    }
    plan = _numeric_case(
        base, "out", (("group", "String"), ("total", primitive)), rule
    )
    adapter = DuckDBAdapter()
    assert adapter.supports_plan(plan)
    session = adapter.prepare(base, {"out"})
    try:
        assert session.run(plan, 1000)["relations"]["out"] == (
            [["a", expected]] if populated else []
        )
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_f3_private_role_maps_refuse_before_execution():
    base = {"src": _relation("src", (("a", "b"),))}
    rule = {"body": [_atom("src", left="$x", right="$y")],
            "head": {"left": "$x", "right": "$y"}}
    valid = _numeric_case(base, "out", ROLES, rule, kind=("positive",))
    invalid_maps = (
        {},
        {"out": []},
        {"out": "left"},
        {"out": (("left", "String"), ("right", "Bogus"))},
        {"out": (("left", "String"), ("left", "String"))},
        {"out": (("left", "String"), ("right",))},
    )
    adapter = DuckDBAdapter()
    session = adapter.prepare(base, {"out"})
    try:
        for roles in invalid_maps:
            plan = replace(valid, roles=roles)
            assert not adapter.supports_plan(plan)
            with pytest.raises(BackendRefused) as error:
                session.run(plan, 1000)
            assert error.value.reason == "unsupported-feature"
            assert session._derived_tables == []
        missing = Plan(("out",), (), {}, base)
        assert not adapter.supports_plan(missing)
        with pytest.raises(BackendRefused) as error:
            session.run(missing, 1000)
        assert error.value.reason == "unsupported-feature"
        assert session.run(valid, 1000)["relations"]["out"] == [["a", "b"]]
    finally:
        session.close()


@pytest.mark.derivation_oracle
def test_benchmark():
    """Bounded benchmark smoke; full small and large runs use the separate CLI."""
    import hashlib
    from pathlib import Path

    from tools import measure_prepared_derivations as corpus
    from tools.measure_duckdb_derivations import (
        GENERATOR_SHA256,
        _group_setup_probe,
        driver_invocation,
    )

    # Full small and large CLI ledgers remain separate from this smoke gate.
    assert corpus.SCALES["small"][1] == 5
    assert corpus.SCALES["large"][1] == 3
    command = driver_invocation("small", Path("small-ledger.json"))
    assert command[-4:] == [
        "--scale", "small", "--out", str(Path("small-ledger.json").resolve()),
    ]

    assert hashlib.sha256(Path(corpus.__file__).read_bytes()).hexdigest() == GENERATOR_SHA256
    assert len(corpus.heads()) == 200
    assert len(corpus.timed_heads()) == 20
    assert len(corpus.population_document(6200)["facts"]) == 73
    samples = _group_setup_probe()
    assert [row["groups"] for row in samples] == [1, 10, 100]
    assert all(row["seconds"] >= 0 for row in samples)
