"""C1 population byte bounds and inherited parser refusals."""
from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor
from copy import deepcopy
from io import StringIO
from pathlib import Path
from threading import Barrier, Event, Thread
from types import SimpleNamespace

import pytest
from ruamel.yaml import YAML

from gnd import api, disclosure, extensions, input_policy
from gnd import population as population_module
from gnd.model import load_model
from gnd.population import (
    Population,
    PopulationLoadError,
    PopulationValidationError,
    load_population,
    load_population_bytes,
    read_population_bytes,
)

FIXTURES = Path(__file__).parent / "fixtures" / "skeleton"
MODEL = FIXTURES / "model.orm.yaml"
SOURCES = (
    FIXTURES / "population.good.json",
    FIXTURES / "population.good.yaml",
)
DEFAULT = 10 * 1024 * 1024
CEILING = 256 * 1024 * 1024
EXPECTED = json.loads(
    (Path(__file__).parent / "fixtures" / "population_bounds" / "expected.json").read_text(
        encoding="utf-8"
    )
)



# C2 controls use real files, loaded objects, and the actual lookup owners.
def _prepared_pair(folder, *, rows=("a", "b"), covered=True, protected=False,
                   opaque=False, claim=None, model_id="prepared-items", small=False):
    model = folder / "prepared.orm.json"
    population = folder / "prepared.pop.json"
    role = {"role_name": "id", "object_type": "item"}
    source = {"id": "enabled", "reading": "{Item} is enabled", "roles": [role]}
    heads = [
        {"id": name, "reading": "{Item} is active", "roles": [deepcopy(role)],
         "derivation": "derived",
         "derivation_rule": {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
                             "head": {"id": "$x"}}}
        for name in ("active", "eligible")
    ]
    extra_sources = []
    if small:
        extra_sources.append({
            "id": "enabled_single", "reading": "{Item} is singly enabled",
            "roles": [deepcopy(role)],
        })
        heads.append({
            "id": "single", "reading": "{Item} is single", "roles": [deepcopy(role)],
            "derivation": "derived",
            "derivation_rule": {
                "body": [{"fact_type": "enabled_single", "bind": {"id": "$x"}}],
                "head": {"id": "$x"},
            },
        })
    if protected:
        source["roles"][0]["redact"] = True
    model.write_text(json.dumps({
        "version": 1, "model_id": model_id,
        "object_types": [{"id": "item", "name": "Item", "kind": "value",
                          "primitive": "String"}],
        "fact_types": [*heads, source, *extra_sources],
    }))
    facts = {"enabled": [{"id": {"$opaque": "String"} if opaque else value} for value in rows]}
    if small:
        facts["enabled_single"] = [{"id": "a"}]
    if not covered:
        facts = {}
    if claim is not None:
        facts["active"] = [{"id": value} for value in claim]
    population.write_text(json.dumps({
        "format_version": 2,
        "population": {"model": model.name, "model_id": model_id,
                       "source": "fixture", "covers": list(facts)},
        "facts": facts,
    }))
    return model, population


def test_prepared_reuses_real_loads_marker_and_base_across_100_calls(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path, claim=("wrong",))
    counts = {"model": 0, "population": 0, "validation": 0, "marker": 0,
              "base": 0, "model_read": 0, "population_read": 0,
              "calculator": 0}
    from gnd import model as model_module
    from gnd import population as population_module
    from gnd import prepared_derivations as service
    for owner, name, key in (
        (service, "load_model", "model"),
        (service, "load_population", "population"),
        (population_module, "population_validate", "validation"),
        (service, "_base_relations", "base"),
        (Population, "matches_validation_marker", "marker"),
        (model_module, "_load_model_no_follow", "model_read"),
        (population_module, "_read_population_bytes_bounded", "population_read"),
        (extensions, "_python_extension_calculator", "calculator"),
    ):
        original = getattr(owner, name)
        def counted(*args, _original=original, _key=key, **kwargs):
            counts[_key] += 1
            return _original(*args, **kwargs)
        monkeypatch.setattr(owner, name, counted)
    with api.prepare_derivations(model, population) as snapshot:
        for _ in range(100):
            result = snapshot.evaluate(fact_types=["eligible", "active"])
            assert [item["status"] for item in result] == ["complete", "complete"]
            assert {row["id"] for row in result[0]["rows"]} == {"a", "b"}
            assert {row["id"] for row in result[1]["rows"]} == {"a", "b"}
            result[0]["rows"][0]["id"] = "mutated"
        assert counts == {"model": 1, "population": 1, "validation": 1,
                          "marker": 1, "base": 1, "model_read": 1,
                          "population_read": 1, "calculator": 100}
        _prepared_pair(tmp_path, rows=("c",), model_id="prepared-items-v2")
        assert {row["id"] for row in snapshot.evaluate(fact_types=["active"])[0]["rows"]} == {"a", "b"}
    with api.prepare_derivations(model, population) as later:
        assert later._model.model_id == "prepared-items-v2"
        assert later.evaluate(fact_types=["active"])[0]["rows"] == [{"id": "c"}]
    assert counts == {"model": 2, "population": 2, "validation": 2,
                      "marker": 2, "base": 2, "model_read": 2,
                      "population_read": 2, "calculator": 102}


def test_prepared_budget_coverage_and_unsupported(tmp_path):
    model, population = _prepared_pair(tmp_path)
    with api.prepare_derivations(model, population) as snapshot:
        result = snapshot.evaluate(
            fact_types=["eligible", "active", "unknown", "enabled"], max_rows=2
        )
        assert result[0]["status"] == "complete"
        assert result[1] == {"fact_type": "active", "status": "output-limit"}
        assert result[2] == {"fact_type": "unknown", "status": "unavailable",
                             "reason": "unsupported-head"}
        assert result[3] == {"fact_type": "enabled", "status": "unavailable",
                             "reason": "unsupported-head"}
        assert snapshot.evaluate(fact_types=["active"], max_rows=1) == [
            {"fact_type": "active", "status": "output-limit"}
        ]
    _prepared_pair(tmp_path, small=True)
    with api.prepare_derivations(model, population) as budget:
        assert budget.evaluate(fact_types=["eligible", "single"], max_rows=1) == [
            {"fact_type": "eligible", "status": "output-limit"},
            {"fact_type": "single", "status": "complete", "rows": [{"id": "a"}]},
        ]
    _prepared_pair(tmp_path, rows=())
    with api.prepare_derivations(model, population) as empty:
        assert empty.evaluate(fact_types=["active"], max_rows=0) == [
            {"fact_type": "active", "status": "complete", "rows": []}
        ]
    _prepared_pair(tmp_path, covered=False)
    with api.prepare_derivations(model, population) as uncovered:
        assert uncovered.evaluate(fact_types=["active"]) == [
            {"fact_type": "active", "status": "unavailable",
             "reason": "incomplete-coverage"}
        ]


def test_prepared_disclosure_is_per_call_and_precedes_budget(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path, protected=True)
    declarations = {fact["id"]: fact for fact in json.loads(model.read_text())["fact_types"]}
    assert declarations["enabled"]["roles"][0]["redact"] is True
    assert "redact" not in declarations["active"]["roles"][0]
    with api.prepare_derivations(model, population) as snapshot:
        monkeypatch.setenv("GND_DISCLOSURE", "customer")
        assert snapshot.evaluate(fact_types=["active"], max_rows=0) == [
            {"fact_type": "active", "status": "protected"}
        ]
        with pytest.raises(api.DisclosureRefused, match="unredacted=True"):
            snapshot.evaluate(fact_types=["active"], unredacted=True)
        monkeypatch.setenv("GND_DISCLOSURE", "internal")
        assert {row["id"] for row in snapshot.evaluate(fact_types=["active"])[0]["rows"]} == {"a", "b"}
        monkeypatch.delenv("GND_DISCLOSURE")
        assert snapshot.evaluate(fact_types=["active"], unredacted=True)[0]["status"] == "complete"
        monkeypatch.setenv("GND_DISCLOSURE", "invalid")
        with pytest.raises(api.DisclosureRefused):
            snapshot.evaluate(fact_types=["active"])
        monkeypatch.delenv("GND_DISCLOSURE")
        assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "protected"
        monkeypatch.setenv("GND_DISCLOSURE", "internal")
        with disclosure.invocation("customer"):
            assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "protected"
            with pytest.raises(api.DisclosureRefused):
                snapshot.evaluate(fact_types=["active"], unredacted=True)
    _prepared_pair(tmp_path, rows=(), covered=False, protected=True)
    with api.prepare_derivations(model, population) as empty_protected:
        monkeypatch.delenv("GND_DISCLOSURE")
        assert empty_protected.evaluate(fact_types=["active"], max_rows=0) == [
            {"fact_type": "active", "status": "protected"}
        ]


def test_prepared_opaque_and_real_recursive_dispatch(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path, opaque=True)
    with api.prepare_derivations(model, population) as snapshot, monkeypatch.context() as patch:
        patch.setattr(
            extensions, "_opaque_cell",
            lambda value: pytest.fail("opaque base rebuilt during evaluation"),
        )
        token = extensions._PARTIAL_OPAQUE.set(True)
        try:
            for _ in range(2):
                assert snapshot.evaluate(fact_types=["active"]) == [
                    {"fact_type": "active", "status": "unavailable", "reason": "opaque-value"}
                ]
                assert extensions._PARTIAL_OPAQUE.get() is True
        finally:
            extensions._PARTIAL_OPAQUE.reset(token)
    recursive = Path(__file__).parent / "fixtures/v70-phase4"
    with api.prepare_derivations(recursive / "recursive.orm.yaml",
                                 recursive / "recursive.pop.json") as snapshot:
        assert snapshot.evaluate(fact_types=["reaches"]) == [{
            "fact_type": "reaches", "status": "complete",
            "rows": [
                {"source": "A", "target": "B"},
                {"source": "A", "target": "C"},
                {"source": "B", "target": "C"},
            ],
        }]


def test_selective_diamond_multiclause_and_full_control(tmp_path, monkeypatch):
    model_path, population_path = _prepared_pair(tmp_path)
    document = json.loads(model_path.read_text())
    population = json.loads(population_path.read_text())
    role = {"role_name": "id", "object_type": "item"}

    def source(name):
        return {"id": name, "reading": "{Item} is " + name,
                "roles": [deepcopy(role)]}

    def head(name, dependency):
        return {"id": name, "reading": "{Item} is " + name,
                "roles": [deepcopy(role)], "derivation": "derived",
                "derivation_rule": {
                    "body": [{"fact_type": dependency, "bind": {"id": "$x"}}],
                    "head": {"id": "$x"},
                }}

    by_id = {fact["id"]: fact for fact in document["fact_types"]}
    by_id["active"]["derivation_rule"] = {
        "clauses": [
            head("unused", "shared")["derivation_rule"],
            head("unused", "extra")["derivation_rule"],
        ]
    }
    by_id["eligible"]["derivation_rule"] = head("unused", "shared")["derivation_rule"]
    document["fact_types"].extend([
        source("extra"), source("noise"), source("empty_source"),
        head("shared", "enabled"), head("downstream", "active"),
        head("unused", "noise"), head("empty_head", "empty_source"),
    ])
    population["facts"]["enabled"].append({"id": "a"})
    population["facts"].update({
        "extra": [{"id": "c"}],
        "noise": [{"id": str(i)} for i in range(200)],
        "empty_source": [],
    })
    population["population"]["covers"] = list(population["facts"])
    model_path.write_text(json.dumps(document))
    population_path.write_text(json.dumps(population))
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    base = extensions._base_relations(loaded_model, loaded_population)
    assert base["enabled"].rows == (("a",), ("b",), ("a",))
    full = extensions._calculate_prepared_relations(loaded_model, base)
    expected = [
        {"fact_type": "active", "status": "complete",
         "rows": [{"id": "a"}, {"id": "b"}, {"id": "c"}]},
        {"fact_type": "eligible", "status": "complete",
         "rows": [{"id": "a"}, {"id": "b"}]},
    ]
    for result in expected:
        relation = full[result["fact_type"]]
        assert [dict(zip(("id",), row, strict=True)) for row in relation.rows] == result["rows"]
    assert full["empty_head"].rows == ()
    assert full["downstream"].rows

    calls = []
    original = extensions._clause_bindings

    def counted(rule, *args, **kwargs):
        calls.append(tuple(atom["fact_type"] for atom in rule.get("body", ())))
        return original(rule, *args, **kwargs)

    monkeypatch.setattr(extensions, "_clause_bindings", counted)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["active", "eligible"]) == expected
        assert calls.count(("enabled",)) == 1
        assert ("noise",) not in calls
        assert ("active",) not in calls
        calls.clear()
        assert snapshot.evaluate(fact_types=["eligible", "active"]) == expected[::-1]
        assert calls.count(("enabled",)) == 1
        calls.clear()
        assert snapshot.evaluate(fact_types=["empty_head"]) == [
            {"fact_type": "empty_head", "status": "complete", "rows": []}
        ]
        assert ("noise",) not in calls
        calls.clear()
        snapshot._dependencies["active"].remove("extra")
        assert snapshot.evaluate(fact_types=["active"]) == [
            {"fact_type": "active", "status": "complete",
             "rows": [{"id": "a"}, {"id": "b"}]},
        ]
        snapshot._dependencies["active"].add("extra")
        calls.clear()
        assert snapshot.evaluate(fact_types=["active"]) == expected[:1]
        assert ("noise",) not in calls


def test_selective_ordinary_and_exact_rule_visits(tmp_path, monkeypatch):
    model_path, population_path = _prepared_pair(tmp_path)
    calls = []
    original = extensions._clause_bindings

    def counted(rule, *args, **kwargs):
        calls.append(tuple(atom["fact_type"] for atom in rule.get("body", ())))
        return original(rule, *args, **kwargs)

    monkeypatch.setattr(extensions, "_clause_bindings", counted)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["active"])[0]["rows"] == [
            {"id": "a"}, {"id": "b"}
        ]
    assert calls == [("enabled",)]
    calls.clear()

    root = Path(__file__).parent / "fixtures/fu1-term-reasons"
    model_path = root / "models/terms.orm.yaml"
    population_path = root / "populations/mod-zero.pop.yaml"
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    full = extensions._calculate_prepared_relations(
        loaded_model, extensions._base_relations(loaded_model, loaded_population)
    )
    assert full.unavailable["out_mod"].reason == "term:mod-zero"
    assert {("in_div",), ("in_hav",), ("in_mod",), ("in_sqrt",),
            ("in_wide",)} <= set(calls)
    calls.clear()
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["out_mod"]) == [
            {"fact_type": "out_mod", "status": "unavailable", "reason": "term:mod-zero"}
        ]
    assert calls == [("in_mod",)]


def test_selective_negated_derived_and_recursive_visits(tmp_path, monkeypatch):
    model_path, population_path = _prepared_pair(tmp_path)
    document = json.loads(model_path.read_text())
    population = json.loads(population_path.read_text())
    active = next(fact for fact in document["fact_types"] if fact["id"] == "active")
    blocker = deepcopy(active)
    blocker["id"] = "blocker"
    blocker["derivation_rule"]["body"][0]["fact_type"] = "blocked_input"
    document["fact_types"].append(blocker)
    blocked_input = deepcopy(next(fact for fact in document["fact_types"]
                                  if fact["id"] == "enabled"))
    blocked_input["id"] = "blocked_input"
    document["fact_types"].append(blocked_input)
    active["derivation_rule"]["negate"] = [
        {"fact_type": "blocker", "bind": {"id": "$x"}}
    ]
    population["facts"]["blocked_input"] = [{"id": "b"}]
    population["population"]["covers"].append("blocked_input")
    model_path.write_text(json.dumps(document))
    population_path.write_text(json.dumps(population))
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    full = extensions._calculate_prepared_relations(
        loaded_model, extensions._base_relations(loaded_model, loaded_population)
    )
    assert full["active"].rows == (("a",),)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["active"]) == [
            {"fact_type": "active", "status": "complete", "rows": [{"id": "a"}]}
        ]

    recursive = Path(__file__).parent / "fixtures/v70-phase4"
    document = YAML(typ="safe").load((recursive / "recursive.orm.yaml").read_text())
    population = json.loads((recursive / "recursive.pop.json").read_text())
    other = deepcopy(next(fact for fact in document["fact_types"]
                          if fact["id"] == "reaches"))
    other["id"] = "other"
    other["derivation_rule"] = {
        "body": [{"fact_type": "edge",
                  "bind": {"source": "$x", "target": "$y"}}],
        "head": {"source": "$x", "target": "$y"},
    }
    document["fact_types"].append(other)
    model_path = tmp_path / "recursive.orm.json"
    population_path = tmp_path / "recursive.pop.json"
    model_path.write_text(json.dumps(document))
    population["population"]["model"] = model_path.name
    population_path.write_text(json.dumps(population))
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    full = extensions._calculate_prepared_relations(
        loaded_model, extensions._base_relations(loaded_model, loaded_population)
    )
    assert full["other"].rows
    calls = []
    original = extensions._clause_bindings

    def counted(rule, *args, **kwargs):
        calls.append(tuple(atom["fact_type"] for atom in rule.get("body", ())))
        return original(rule, *args, **kwargs)

    monkeypatch.setattr(extensions, "_clause_bindings", counted)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        result = snapshot.evaluate(fact_types=["reaches"])
    assert result[0]["rows"] == [
        dict(zip(("source", "target"), row, strict=True))
        for row in full["reaches"].rows
    ]
    assert set(calls) == {("edge",), ("edge", "reaches")}
    assert calls.count(("edge",)) == 1


def test_selective_domain_zero_and_model_wide_exact(tmp_path, monkeypatch):
    numeric = Path(__file__).parent / "fixtures/exact-numeric/count.orm.yaml"
    document = YAML(typ="safe").load(numeric.read_text())
    rule = document["fact_types"][-1]["derivation_rule"]
    rule["aggregate"]["domain"] = rule["body"].pop(0)
    model_path = tmp_path / "count.orm.json"
    population_path = tmp_path / "count.pop.json"
    model_path.write_text(json.dumps(document))
    population_path.write_text(json.dumps({
        "population": {"model": model_path.name, "source": "fixture",
                       "covers": ["catalogue", "reading"]},
        "facts": {
            "catalogue": [{"id": "a"}, {"id": "b"}, {"id": "b"}],
            "reading": [{"id": "b", "amount": 1},
                        {"id": "b", "amount": 2},
                        {"id": "b", "amount": 2}],
        },
    }))
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    full = extensions._calculate_prepared_relations(
        loaded_model, extensions._base_relations(loaded_model, loaded_population)
    )
    assert full["reading_count"].rows == (("a", 0), ("b", 2))
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["reading_count"]) == [{
            "fact_type": "reading_count", "status": "complete",
            "rows": [{"id": "a", "n": 0}, {"id": "b", "n": 2}],
        }]

    root = Path(__file__).parent / "fixtures/fu1-term-reasons"
    document = YAML(typ="safe").load((root / "models/terms.orm.yaml").read_text())
    ordinary = deepcopy(next(fact for fact in document["fact_types"]
                             if fact["id"] == "out_mod"))
    ordinary["id"] = "ordinary"
    ordinary["roles"] = [deepcopy(ordinary["roles"][0])]
    ordinary["reading"] = "{Ticket} is ordinary"
    ordinary["derivation_rule"]["head"] = {"ticket": "$ticket"}
    document["fact_types"].append(ordinary)
    population = YAML(typ="safe").load(
        (root / "populations/mod-zero.pop.yaml").read_text()
    )
    model_path = tmp_path / "terms.orm.json"
    population_path = tmp_path / "terms.pop.json"
    model_path.write_text(json.dumps(document))
    population["population"]["model"] = model_path.name
    population_path.write_text(json.dumps(population))
    calls = []
    original = extensions._exact_extension_calculator

    def counted(*args, **kwargs):
        calls.append(kwargs.get("heads"))
        return original(*args, **kwargs)

    monkeypatch.setattr(extensions, "_exact_extension_calculator", counted)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["ordinary"])[0]["status"] == "complete"
    assert len(calls) == 1
    assert calls[0] == {"ordinary"}


def test_opaque_claim_source_matches_full_dispatch(tmp_path):
    model_path, population_path = _prepared_pair(
        tmp_path, claim=({"$opaque": "private"},)
    )
    loaded_model = load_model(model_path)
    loaded_population = load_population(population_path, model=loaded_model)
    full, verdicts = extensions._evaluate_derivations_dispatch(
        loaded_model, loaded_population
    )
    assert "active" not in full
    assert full["eligible"].rows == (("a",), ("b",))
    assert next(verdict for verdict in verdicts
                if verdict.fact_type == "active").reason_code == "opaque-value"
    with api.prepare_derivations(model_path, population_path) as snapshot:
        assert snapshot.evaluate(fact_types=["active", "eligible"]) == [
            {"fact_type": "active", "status": "unavailable", "reason": "opaque-value"},
            {"fact_type": "eligible", "status": "complete",
             "rows": [{"id": "a"}, {"id": "b"}]},
        ]


def test_prepared_refuses_reference_model(tmp_path):
    reference = Path(__file__).parent / "fixtures/mc1-includes/project.orm.yaml"
    with pytest.raises(ValueError, match="standalone model"):
        api.prepare_derivations(reference, tmp_path / "missing.population.json")


def test_prepared_path_and_bound_precede_file_io(tmp_path):
    missing = tmp_path / "missing"
    for model, population in ((object(), missing), (missing, object()),
                              (b"model", missing), (missing, b"population")):
        with pytest.raises(TypeError, match="text path"):
            api.prepare_derivations(model, population)
    for bad in (0, -1, True, 256 * 1024 * 1024 + 1, 1.0):
        with pytest.raises(ValueError, match="max_input_bytes"):
            api.prepare_derivations(missing, missing, max_input_bytes=bad)
    model, population = _prepared_pair(tmp_path)
    raw = population.read_bytes()
    assert api.prepare_derivations(model, population, max_input_bytes=len(raw)).close() is None
    with pytest.raises(PopulationLoadError, match="byte cap"):
        api.prepare_derivations(model, population, max_input_bytes=len(raw) - 1)
    padded = raw + b" " * (DEFAULT + 1 - len(raw))
    population.write_bytes(padded)
    with pytest.raises(PopulationLoadError, match="10485760-byte cap"):
        api.prepare_derivations(model, population)
    with api.prepare_derivations(model, population, max_input_bytes=len(padded)) as snapshot:
        assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"


def test_prepared_busy_close_failure_and_invalid_requests(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path)
    snapshot = api.prepare_derivations(model, population)
    for names, cap in (([], 1), (["active", "active"], 1),
                       (["active"], True), (["active"], 10001)):
        with pytest.raises(ValueError):
            snapshot.evaluate(fact_types=names, max_rows=cap)
    from gnd import prepared_derivations as service
    original = service._calculate_prepared_relations
    def reentrant(*args, **kwargs):
        with pytest.raises(RuntimeError, match="busy"):
            snapshot.evaluate(fact_types=["active"])
        with pytest.raises(RuntimeError, match="busy"):
            snapshot.close()
        raise ArithmeticError("request failure")
    monkeypatch.setattr(service, "_calculate_prepared_relations", reentrant)
    with pytest.raises(ArithmeticError, match="request failure"):
        snapshot.evaluate(fact_types=["active"])
    monkeypatch.setattr(service, "_calculate_prepared_relations", original)
    assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"
    snapshot.close()
    snapshot.close()
    with pytest.raises(RuntimeError, match="closed"):
        snapshot.evaluate(fact_types=["active"])
    with pytest.raises(RuntimeError, match="closed"), snapshot:
        pass



def test_prepared_ignores_borrowed_calculation_context(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path)
    from gnd import extension_preparation, incremental_state
    snapshot = api.prepare_derivations(model, population)
    original = extensions._python_extension_calculator
    def checked(*args, **kwargs):
        assert extension_preparation.current_scope() is None
        assert incremental_state._ACTIVE.get() is None
        return original(*args, **kwargs)
    monkeypatch.setattr(extensions, "_python_extension_calculator", checked)
    with extension_preparation.calculation_scope(object(), object()) as borrowed:
        token = incremental_state._ACTIVE.set(object())
        try:
            assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"
            assert extension_preparation.current_scope() is borrowed
            assert incremental_state._ACTIVE.get() is not None
        finally:
            incremental_state._ACTIVE.reset(token)
    snapshot.close()


def test_prepared_refuses_other_thread_without_waiting(tmp_path, monkeypatch):
    model, population = _prepared_pair(tmp_path)
    snapshot = api.prepare_derivations(model, population)
    from gnd import prepared_derivations as service
    original = service._calculate_prepared_relations
    entered, release = Event(), Event()
    result = []
    def blocked(*args, **kwargs):
        entered.set()
        assert release.wait(timeout=5)
        return original(*args, **kwargs)
    monkeypatch.setattr(service, "_calculate_prepared_relations", blocked)
    thread = Thread(target=lambda: result.extend(snapshot.evaluate(fact_types=["active"])))
    thread.start()
    assert entered.wait(timeout=5)
    try:
        with pytest.raises(RuntimeError, match="busy"):
            snapshot.evaluate(fact_types=["active"])
        with pytest.raises(RuntimeError, match="busy"):
            snapshot.close()
    finally:
        release.set()
        thread.join(timeout=5)
    assert not thread.is_alive()
    assert result[0]["status"] == "complete"
    snapshot.close()

def test_prepared_exact_failure_reason_is_relation_reason():
    root = Path(__file__).parent / "fixtures/fu1-term-reasons"
    model = root / "models/terms.orm.yaml"
    with api.prepare_derivations(
        model, root / "populations/mod-zero.pop.yaml"
    ) as snapshot:
        assert snapshot.evaluate(fact_types=["out_mod"]) == [{
            "fact_type": "out_mod", "status": "unavailable", "reason": "term:mod-zero"
        }]
        assert snapshot.evaluate(fact_types=["out_div"]) == [{
            "fact_type": "out_div", "status": "complete", "rows": []
        }]
    with api.prepare_derivations(
        model, root / "populations/div-zero.pop.yaml"
    ) as snapshot:
        assert snapshot.evaluate(fact_types=["out_div"]) == [{
            "fact_type": "out_div", "status": "unavailable", "reason": "term:div-zero"
        }]

def test_prepared_opaque_exact_failure_does_not_hide_unrelated_failure(tmp_path):
    root = Path(__file__).parent / "fixtures/fu1-term-reasons"
    model = root / "models/terms.orm.yaml"
    yaml = YAML(typ="safe")
    document = yaml.load((root / "populations/mod-zero.pop.yaml").read_text(encoding="utf-8"))
    document["format_version"] = 2
    document["facts"]["in_mod"].append({
        "ticket": {"$opaque": "ticket-2"}, "a": 3, "b": 1,
    })
    document["facts"]["in_div"].append({"ticket": "d1", "a": 1, "b": 0})
    population = tmp_path / "mixed.pop.json"
    population.write_text(json.dumps(document), encoding="utf-8")
    with api.prepare_derivations(model, population) as snapshot:
        assert snapshot.evaluate(fact_types=["out_mod", "out_div"]) == [
            {"fact_type": "out_mod", "status": "unavailable", "reason": "opaque-value"},
            {"fact_type": "out_div", "status": "unavailable", "reason": "term:div-zero"},
        ]


def test_prepared_preserves_lexical_paths_and_preflights_loops(tmp_path, monkeypatch):
    from gnd import prepared_derivations as service

    model, population = _prepared_pair(tmp_path)
    real_yaml = tmp_path / "real.yaml"
    yaml = YAML(typ="safe")
    stream = StringIO()
    yaml.dump(json.loads(population.read_text(encoding="utf-8")), stream)
    real_yaml.write_text(stream.getvalue(), encoding="utf-8")
    alias_json = tmp_path / "alias.json"
    alias_json.symlink_to(real_yaml.name)
    with pytest.raises(PopulationLoadError):
        load_population(alias_json, model=load_model(model))
    with pytest.raises(PopulationLoadError):
        api.prepare_derivations(model, alias_json)

    alias_yaml = tmp_path / "alias.yaml"
    alias_yaml.symlink_to(real_yaml.name)
    model_alias = tmp_path / "model-alias.orm.json"
    model_alias.symlink_to(model.name)
    observed = []
    original_model = service.load_model
    original_population = service.load_population
    def observed_model(path):
        observed.append(("model", path))
        return original_model(path)
    def observed_population(path, **kwargs):
        observed.append(("population", path))
        return original_population(path, **kwargs)
    monkeypatch.setattr(service, "load_model", observed_model)
    monkeypatch.setattr(service, "load_population", observed_population)
    with api.prepare_derivations(model_alias, alias_yaml) as snapshot:
        assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"
    assert observed == [("model", model_alias), ("population", alias_yaml)]

    observed.clear()
    loop = tmp_path / "loop.json"
    loop.symlink_to(loop.name)
    with pytest.raises(OSError):
        api.prepare_derivations(model, loop)
    assert observed == []
    first = tmp_path / "first"
    second = tmp_path / "second"
    first.symlink_to(second.name, target_is_directory=True)
    second.symlink_to(first.name, target_is_directory=True)
    with pytest.raises(OSError):
        api.prepare_derivations(first / model.name, population)
    assert observed == []
    with pytest.raises(ValueError, match="max_input_bytes"):
        api.prepare_derivations(model, loop, max_input_bytes=0)
    assert observed == []


def _document(path: Path) -> bytes:
    """Put a multibyte model header in the parsed corpus document."""
    if path.suffix == ".json":
        doc = json.loads(path.read_text(encoding="utf-8"))
        doc["population"]["model"] = "café.orm.yaml"
        return json.dumps(doc, ensure_ascii=False).encode("utf-8")
    yaml = YAML(typ="safe")
    yaml.allow_unicode = True
    doc = yaml.load(path.read_text(encoding="utf-8"))
    doc["population"]["model"] = "café.orm.yaml"
    output = StringIO()
    yaml.dump(doc, output)
    return output.getvalue().encode("utf-8")


def test_yaml_corpus_converter_handles_quoted_continuation(tmp_path):
    path = tmp_path / "population.yaml"
    path.write_text(
        'population:\n  model: "model.orm.\\\n    yaml"\n  source: fixture\nfacts: {}\n',
        encoding="utf-8",
    )
    yaml = YAML(typ="safe")
    assert yaml.load(path.read_text(encoding="utf-8"))["population"]["model"] == "model.orm.yaml"
    transformed = _document(path)
    assert yaml.load(transformed)["population"]["model"] == "café.orm.yaml"
    assert load_population_bytes(transformed, source=path).model == "café.orm.yaml"


def _padded_json(size: int) -> bytes:
    raw = _document(SOURCES[0])
    assert len(raw) < size
    return raw + b" " * (size - len(raw))


@pytest.mark.parametrize("source", SOURCES, ids=["json", "yaml"])
def test_encoded_bound_at_and_across_limit(tmp_path, source):
    raw = _document(source)
    bound = len(raw)
    assert bound > len(raw.decode("utf-8"))
    path = tmp_path / source.name
    path.write_bytes(raw)
    for key, limit in (("N-1", bound - 1), ("N", bound), ("N+1", bound + 1)):
        outcome = EXPECTED["encoded"][key]
        if outcome == PopulationLoadError.__name__:
            for load in (
                lambda limit=limit: load_population(path, max_input_bytes=limit),
                lambda limit=limit: load_population_bytes(
                    raw, source=path, max_input_bytes=limit
                ),
                lambda limit=limit: read_population_bytes(path, max_input_bytes=limit),
            ):
                with pytest.raises(PopulationLoadError, match="byte cap"):
                    load()
        else:
            assert outcome == "accept"
            assert load_population(path, max_input_bytes=limit).model == "café.orm.yaml"
            assert load_population_bytes(
                raw, source=path, max_input_bytes=limit
            ).model == "café.orm.yaml"
            assert read_population_bytes(path, max_input_bytes=limit) == raw


def test_zero_bytes_and_lowest_legal_limit(tmp_path):
    path = tmp_path / "empty.json"
    path.write_bytes(b"")
    assert read_population_bytes(path, max_input_bytes=1) == b""
    for load in (
        lambda: load_population(path, max_input_bytes=1),
        lambda: load_population_bytes(b"", source=path, max_input_bytes=1),
    ):
        with pytest.raises((PopulationLoadError, ValueError)):
            load()
    path.write_bytes(b"{}")
    with pytest.raises(PopulationLoadError, match="byte cap"):
        read_population_bytes(path, max_input_bytes=1)


def test_raised_json_limit(tmp_path):
    original_limits = (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES)
    raw = _padded_json(DEFAULT + 1)
    path = tmp_path / "large.json"
    path.write_bytes(raw)
    expected_error = {"PopulationLoadError": PopulationLoadError}[EXPECTED["large"]["default"]]
    with pytest.raises(expected_error, match="10485760-byte cap"):
        load_population(path)
    for size in (len(raw), CEILING):
        assert EXPECTED["large"][str(size)] == "accept"
        assert load_population(path, max_input_bytes=size).source == "fixture"
        assert load_population_bytes(
            raw, source=path, max_input_bytes=size
        ).source == "fixture"
        assert read_population_bytes(path, max_input_bytes=size) == raw
    with pytest.raises(PopulationLoadError, match="10485760-byte cap"):
        load_population(path)
    assert (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES) == original_limits


def test_independent_decoder_default_and_explicit_bound(tmp_path, monkeypatch):
    raw = _padded_json(1024 * 1024)
    path = tmp_path / "population.json"
    path.write_bytes(raw)
    monkeypatch.setattr(input_policy, "MAX_BYTES", len(raw) - 1)
    with pytest.raises(PopulationLoadError, match="byte cap") as error:
        load_population(path)
    assert "invalid number" not in str(error.value)
    with pytest.raises(PopulationLoadError, match="byte cap"):
        load_population_bytes(raw, source=path)
    assert load_population(path, max_input_bytes=len(raw)).source == "fixture"
    assert load_population_bytes(
        raw, source=path, max_input_bytes=len(raw)
    ).source == "fixture"
    with pytest.raises(PopulationLoadError, match="byte cap"):
        load_population(path)


def test_default_json_limit_is_independent_of_override_ceiling(monkeypatch):
    raw = _padded_json(32768)
    monkeypatch.setattr(input_policy, "MAX_BYTES_CEILING", len(raw))
    assert load_population_bytes(raw, source="data.json").source == "fixture"
    assert load_population_bytes(
        raw, source="data.json", max_input_bytes=len(raw)
    ).source == "fixture"
    with pytest.raises(ValueError, match="max_input_bytes"):
        load_population_bytes(raw, source="data.json", max_input_bytes=len(raw) + 1)


def test_concurrent_distinct_limits(tmp_path):
    raw = _document(SOURCES[0])
    path = tmp_path / "population.json"
    path.write_bytes(raw)
    original_limits = (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES)
    barrier = Barrier(2)

    def load(limit):
        barrier.wait(timeout=10)
        try:
            return load_population(path, max_input_bytes=limit).source
        except PopulationLoadError as error:
            assert "byte cap" in str(error)
            return type(error).__name__

    with ThreadPoolExecutor(max_workers=2) as pool:
        outcomes = list(pool.map(load, (len(raw) - 1, len(raw))))
    assert outcomes == [EXPECTED["encoded"]["N-1"], "fixture"]
    assert (population_module.MAX_POPULATION_BYTES, input_policy.MAX_BYTES) == original_limits


@pytest.mark.parametrize("bad", EXPECTED["invalid_options"])
def test_bad_option_before_io_and_syntax(tmp_path, bad, monkeypatch):
    missing = tmp_path / "missing.json"
    monkeypatch.setattr(
        population_module, "_parse_document_bytes",
        lambda *args, **kwargs: pytest.fail("syntax inspected before option"),
    )
    for load in (
        lambda: load_population(missing, max_input_bytes=bad),
        lambda: read_population_bytes(missing, max_input_bytes=bad),
        lambda: load_population_bytes(
            b"{", source=missing, max_input_bytes=bad
        ),
    ):
        expected_error = {"ValueError": ValueError}[EXPECTED["invalid_option_error"]]
        with pytest.raises(expected_error, match="max_input_bytes"):
            load()


def test_nonregular_and_growth_after_small_stat(tmp_path, monkeypatch):
    with pytest.raises(PopulationLoadError, match="regular file"):
        read_population_bytes(tmp_path, max_input_bytes=1)
    path = tmp_path / "growing.json"
    path.write_bytes(b"{}")
    original_fdopen = population_module.os.fdopen
    requests = []

    class ObservedStream:
        def __init__(self, stream):
            self.stream = stream

        def __enter__(self):
            return self

        def __exit__(self, *args):
            return self.stream.__exit__(*args)

        def fileno(self):
            return self.stream.fileno()

        def read(self, size):
            requests.append(size)
            return self.stream.read(size)

    monkeypatch.setattr(
        population_module.os, "fdopen",
        lambda fd, mode: ObservedStream(original_fdopen(fd, mode)),
    )
    with pytest.raises(PopulationLoadError, match="byte cap"):
        read_population_bytes(path, max_input_bytes=1)
    assert requests == []

    original_fstat = population_module.os.fstat
    monkeypatch.setattr(
        population_module.os, "fstat",
        lambda fd: SimpleNamespace(st_mode=original_fstat(fd).st_mode, st_size=1),
    )
    with pytest.raises(PopulationLoadError, match="2 bytes"):
        read_population_bytes(path, max_input_bytes=1)
    assert requests == [2]


@pytest.mark.parametrize(
    ("raw", "suffix", "message"),
    [
        (b'{"population":{"model":"m","source":"fixture","source":"fixture"}}', ".json", "duplicate"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":NaN}', ".json", "NaN"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":Infinity}', ".json", "Infinity"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":1e999}', ".json", "invalid number"),
        (b'{"population":{"model":"m","source":"fixture"},"facts":' + b"[" * 65 + b"0" + b"]" * 65 + b"}", ".json", "invalid number"),
        (b"\xff", ".json", "utf"),
        (b"\xff", ".yaml", "utf"),
        (b"population: &p {model: m, source: fixture}\nfacts: *p\n", ".yaml", "alias"),
        (b"population: {model: m, source: fixture}\nfacts: " + b"[" * 65 + b"0" + b"]" * 65, ".yaml", "depth"),
        (b"population: {model: m, source: fixture}\nfacts: []\n", ".yaml", "shape"),
    ],
)
def test_parser_and_schema_refusals(tmp_path, raw, suffix, message):
    path = tmp_path / ("case" + suffix)
    path.write_bytes(raw)
    for load in (
        lambda: load_population_bytes(raw, source=path),
        lambda: load_population_bytes(raw, source=path, max_input_bytes=len(raw)),
        lambda: load_population(path, max_input_bytes=len(raw)),
    ):
        with pytest.raises((PopulationLoadError, PopulationValidationError, UnicodeError)) as error:
            load()
        if message == "shape":
            assert isinstance(error.value, PopulationValidationError)
            assert error.value.issues
        else:
            assert message.lower() in str(error.value).lower()


def test_overlong_integer_parser_refusal(tmp_path):
    original_bound = sys.get_int_max_str_digits()
    raw = b'{"population":{"model":"m","source":"fixture"},"facts":' + b"9" * 641 + b"}"
    path = tmp_path / "overlong.json"
    path.write_bytes(raw)
    try:
        sys.set_int_max_str_digits(640)
        for load in (
            lambda: load_population_bytes(raw, source=path),
            lambda: load_population_bytes(raw, source=path, max_input_bytes=len(raw)),
            lambda: load_population(path, max_input_bytes=len(raw)),
        ):
            with pytest.raises(PopulationLoadError, match="invalid number"):
                load()
    finally:
        sys.set_int_max_str_digits(original_bound)


def test_yaml_event_guard_and_validation_order(monkeypatch):
    raw = b"population: {model: m, source: fixture}\nfacts: {}\n"
    monkeypatch.setattr(population_module, "MAX_YAML_EVENTS", 3)
    monkeypatch.setattr(
        population_module, "_schema_issues",
        lambda doc: pytest.fail("schema ran before YAML guard"),
    )
    with pytest.raises(PopulationLoadError, match="parse-event"):
        load_population_bytes(raw, source="case.yaml")


def test_schema_before_model_validation(monkeypatch):
    monkeypatch.setattr(
        population_module, "population_validate",
        lambda doc, model: pytest.fail("model validation ran before schema"),
    )
    with pytest.raises(PopulationValidationError):
        load_population_bytes(
            b'{"population":{"model":"m","source":"fixture"},"facts":[]}',
            source="case.json",
            model=load_model(MODEL),
        )


def test_model_role_validation_and_marker(tmp_path):
    model = load_model(MODEL)
    raw = _document(SOURCES[0])
    path = tmp_path / "good.json"
    path.write_bytes(raw)
    loaded = load_population(path, model=model, max_input_bytes=len(raw))
    assert loaded.validated_against is model
    assert loaded.matches_validation_marker(model)
    assert loaded.warnings == load_population_bytes(
        raw, source=path, model=model, max_input_bytes=len(raw)
    ).warnings
    loaded.facts["movie_has_title"][0]["title"] = "changed"
    assert not loaded.matches_validation_marker(model)
    bad = json.loads(raw)
    bad["facts"]["movie_has_title"][0].pop("title")
    with pytest.raises(PopulationValidationError) as error:
        load_population_bytes(
            json.dumps(bad).encode(), source=path, model=model
        )
    assert any(issue.rule_id == "population:missing-role" for issue in error.value.issues)


def test_cli_default_size_band(tmp_path, capsys):
    from gnd.cli import main

    path = tmp_path / "large.json"
    path.write_bytes(_padded_json(DEFAULT + 1))
    assert main(["check", str(MODEL), str(path), "--format", "json"]) == EXPECTED["large"]["cli_exit"]
    capsys.readouterr()


def test_ossie_bound_remains_independent():
    from gnd.ossie_import import plan_ossie_import

    bundle = Path(".gnd-planning/milestones/ossie-interchange/evidence/OS3/flights.ontology.yaml")
    with pytest.raises(ValueError, match="max_input_bytes"):
        plan_ossie_import(bundle, max_input_bytes=0)
    assert plan_ossie_import(bundle).model


@pytest.mark.parametrize("size", [1024 * 1024, 12 * 1024 * 1024])
def test_fresh_process_bounded_read_and_decode(tmp_path, size):
    path = tmp_path / "padded.json"
    path.write_bytes(_padded_json(size))
    script = (
        "import sys, time\n"
        "from gnd.population import load_population, read_population_bytes\n"
        "path, size = sys.argv[1], int(sys.argv[2])\n"
        "start = time.monotonic()\n"
        "assert len(read_population_bytes(path, max_input_bytes=size)) == size\n"
        "assert load_population(path, max_input_bytes=size).source == 'fixture'\n"
        "assert time.monotonic() - start < 30\n"
    )
    subprocess.run(
        [sys.executable, "-B", "-c", script, str(path), str(size)],
        check=True,
        timeout=30,
    )


def _measurement_tool():
    path = Path(__file__).parents[1] / "tools" / "measure_prepared_derivations.py"
    spec = importlib.util.spec_from_file_location("measure_prepared_derivations", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def test_measurement_corpus_and_oracle_tiny():
    from gnd.model import load_model_bytes

    tool = _measurement_tool()
    assert len(tool.heads()) == 200
    assert len(tool.timed_heads()) == 20
    population_doc = tool.population_document(6200)
    assert len(population_doc["facts"]) == 73
    assert sum(map(len, population_doc["facts"].values())) == 6200
    model_doc = tool.model_document(tool.heads())
    model = load_model_bytes(tool.encoded(model_doc), source="combined.orm.json")
    population = load_population_bytes(
        tool.encoded(population_doc), source="population.json", model=model,
        max_input_bytes=tool.MAX_BYTES,
    )
    relations = extensions._calculate_prepared_relations(
        model, extensions._base_relations(model, population)
    )
    actual = []
    for name in tool.heads():
        relation = relations[name]
        roles = [role for role, _primitive in relation.roles]
        actual.append({
            "fact_type": name, "status": "complete",
            "rows": [dict(zip(roles, row, strict=True)) for row in relation.rows],
        })
    expected = tool.expected_answers(population_doc)
    tool.compare(actual, tool.heads(), expected)
    changed = json.loads(json.dumps(actual))
    changed[47]["rows"][0][next(iter(changed[47]["rows"][0]))] = "mutation"
    with pytest.raises(AssertionError, match="row mismatch"):
        tool.compare(changed, tool.heads(), expected)
    selected = tool.heads()
    dispatched, _verdicts = extensions._evaluate_derivations_dispatch(model, population)
    tool.compare(tool.project_relations(dispatched, selected), selected, expected)


def test_measurement_dependencies_and_seed():
    tool = _measurement_tool()
    def derived(selected):
        document = tool.model_document(selected)
        names = {item["id"] for item in document["fact_types"]
                 if item.get("derivation") == "derived"}
        assert len(document["fact_types"]) == 73 + len(names)
        return names

    assert derived(["q_filter_00"]) == {"q_filter_00"}
    assert derived(["q_anti_00"]) == {"q_anti_00", "eligible"}
    assert derived(["q_recursive_00"]) == {"q_recursive_00", "reach"}
    assert derived(["q_join_03"]) == {"q_join_03", "eligible"}
    original = tool.population_document(6200)
    tool.SEED = 442
    try:
        changed = tool.population_document(6200)
    finally:
        tool.SEED = 443
    assert any(original["facts"][name] != changed["facts"][name] for name in tool.AUX)
    assert {name: sorted(map(tool.encoded, rows)) for name, rows in original["facts"].items()} == {
        name: sorted(map(tool.encoded, rows)) for name, rows in changed["facts"].items()
    }


def test_measurement_individual_dispatch_tiny():
    from gnd.model import load_model_bytes

    tool = _measurement_tool()
    population_doc = tool.population_document(6200)
    expected = tool.expected_answers(population_doc)
    for name in (
        "q_join_03", "q_anti_00", "q_filter_00",
        "q_aggregate_00", "q_exact_00", "q_recursive_00",
    ):
        model = load_model_bytes(
            tool.encoded(tool.model_document([name])), source="combined.orm.json"
        )
        population = load_population_bytes(
            tool.encoded(population_doc), source="population.json",
            model=model, max_input_bytes=tool.MAX_BYTES,
        )
        calculated = extensions._calculate_prepared_relations(
            model, extensions._base_relations(model, population)
        )
        dispatched, _verdicts = extensions._evaluate_derivations_dispatch(model, population)
        tool.compare(tool.project_relations(calculated, [name]), [name], expected)
        tool.compare(tool.project_relations(dispatched, [name]), [name], expected)


def test_measurement_rejects_incomplete_timing():
    tool = _measurement_tool()
    with pytest.raises(ValueError, match="incomplete timing"):
        tool.summarize([], 5)


def test_measurement_rejects_bad_timing_samples():
    tool = _measurement_tool()
    samples = [{
        "arm": arm, "repetition": 0, "seconds": 1.0,
        "stages_seconds": {"setup": 0.2},
        "query_latencies_seconds": [0.5],
        "latency_kind": tool.LATENCY_KINDS[arm],
        "rss_process_high_water_bytes": 100,
    } for arm in tool.ARM_NAMES]
    summary = tool.summarize(samples, 1)
    for arm in tool.ARM_NAMES:
        assert summary[arm]["p95_latency_kind"] == tool.LATENCY_KINDS[arm]
    for changed, match in (
        (samples[:-1], "incomplete timing"),
        ([dict(item, arm="cold") if item["arm"] == "combined" else item
          for item in samples], "unbalanced timing arms"),
        (list(reversed(samples)), "unpaired timing repetition"),
        ([dict(item, seconds=float("nan")) if item["arm"] == "cold" else item
          for item in samples], "invalid timing sample"),
        ([dict(item, query_latencies_seconds=[float("inf")])
          if item["arm"] == "combined" else item for item in samples],
         "invalid timing sample"),
    ):
        with pytest.raises(ValueError, match=match):
            tool.summarize(changed, 1)


def test_measurement_cli_fails_on_threshold(tmp_path, monkeypatch):
    tool = _measurement_tool()
    monkeypatch.setattr(
        tool, "run",
        lambda _scale, _output: {"complete": True, "summary": {"threshold_met": False}},
    )
    assert tool.main(["--scale", "small", "--out", str(tmp_path / "result.json")]) == 1


def test_measurement_output_limit_is_distinct(tmp_path):
    tool = _measurement_tool()
    model_path = tmp_path / "combined.orm.json"
    population_path = tmp_path / "population.json"
    names = tool.heads()
    model_path.write_bytes(tool.encoded(tool.model_document(names)))
    population_doc = tool.population_document(6200)
    population_path.write_bytes(tool.encoded(population_doc))
    with api.prepare_derivations(
        model_path, population_path, max_input_bytes=tool.MAX_BYTES
    ) as snapshot:
        result = snapshot.evaluate(fact_types=["q_join_00"], max_rows=0)
        batches = [item for start in range(0, len(names), 64)
                   for item in snapshot.evaluate(
                       fact_types=names[start:start + 64], max_rows=10000
                   )]
        again = snapshot.evaluate(fact_types=tool.timed_heads(), max_rows=10000)
    assert result == [{"fact_type": "q_join_00", "status": "output-limit"}]
    model = load_model(model_path)
    population = load_population(population_path, model=model, max_input_bytes=tool.MAX_BYTES)
    relations = extensions._calculate_prepared_relations(
        model, extensions._base_relations(model, population)
    )
    assert tool.project_relations(relations, ["q_join_00"], max_rows=0) == result
    assert tool.project_relations(
        relations, ["q_filter_00", "q_join_00"], max_rows=12
    )[1] == {"fact_type": "q_join_00", "status": "output-limit"}
    expected = tool.expected_answers(population_doc)
    tool.compare(batches, names, expected)
    tool.compare(again, tool.timed_heads(), expected)
    tool.compare(tool.full_answers(model_path, population_path, names), names, expected)
    tool.compare(tool.dispatch_answers(model_path, population_path, names), names, expected)


def test_measurement_arithmetic_overflow_is_separate():
    tool = _measurement_tool()
    root = Path(__file__).parent / "fixtures" / "fu1-term-reasons"
    with api.prepare_derivations(
        root / "models" / "terms.orm.yaml",
        root / "populations" / "float-overflow.pop.yaml",
    ) as snapshot:
        actual = snapshot.evaluate(fact_types=["out_sqrt"], max_rows=10000)
    expected = {
        "out_sqrt": {
            "fact_type": "out_sqrt", "status": "unavailable",
            "reason": "term:float-overflow",
        }
    }
    tool.compare(actual, ["out_sqrt"], expected)
    model = load_model(root / "models" / "terms.orm.yaml")
    population = load_population(
        root / "populations" / "float-overflow.pop.yaml", model=model
    )
    relations = extensions._calculate_prepared_relations(
        model, extensions._base_relations(model, population)
    )
    tool.compare(tool.project_relations(relations, ["out_sqrt"]), ["out_sqrt"], expected)
