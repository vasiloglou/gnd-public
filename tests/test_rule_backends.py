"""Prepared constraint verdicts over the validated physical population."""
import json

from test_duckdb_bindings import fixture

from gnd import api
from gnd.address import positional_constraint_ref


def test_public_duckdb_constraint_result_matches_reference(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    ref = positional_constraint_ref("pair", 0)
    population = tmp_path / "prepared.pop.json"
    for rows, outcome in ((((7, "a"), (8, "b")), "pass"),
                          (((7, "a"), (7, "a")), "fail")):
        population.write_text(json.dumps({
            "population": {"model": model.name, "source": "fixture",
                           "covers": ["pair", "listed"]},
            "facts": {"pair": [{"key": key, "label": label} for key, label in rows],
                      "listed": [{"key": 7}, {"key": 8}]},
            "instances": {"key": [7]},
        }))
        with api.prepare_derivations(model, population, backend="python") as reference:
            expected = reference.check_constraints_result(constraint_refs=[ref])
        with api.prepare_derivations(model, population, backend="duckdb") as native:
            actual = native.check_constraints_result(constraint_refs=[ref])
            assert native.check_constraints(constraint_refs=[ref]) == actual["verdicts"]
        assert expected["status"] == actual["status"] == "ok"
        assert expected["kind"] == actual["kind"] == "constraints"
        assert expected["reason"] is actual["reason"] is None
        assert len(expected["verdicts"]) == len(actual["verdicts"]) == 1
        for result in (expected, actual):
            assert result["verdicts"] == [{
                "constraint_ref": ref, "constraint_type": "uniqueness",
                "modality": "alethic", "verdict": outcome, "reason_code": None,
            }]



def _population_file(path, model, *, pair=None, listed=None, covers=None,
                     instance_keys=(7,)):
    path.write_text(json.dumps({
        "population": {
            "model": model.name, "source": "fixture",
            "covers": ["pair", "listed"] if covers is None else covers,
        },
        "facts": {
            "pair": [{"key": key, "label": label} for key, label in (pair or [])],
            "listed": [{"key": key} for key in (listed or [])],
        },
        "instances": {} if instance_keys is None else {"key": list(instance_keys)},
    }))
    return path


def test_selection_and_python_incomplete_are_distinct(tmp_path):
    from gnd.derivation_backends import BackendRefused

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "incomplete.pop.json", model, listed=[7], covers=["listed"],
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="python") as snapshot:
        for invalid in ([], [ref, ref], [""], [7], "pair", [ref] * 65):
            try:
                snapshot.check_constraints_result(constraint_refs=invalid)
            except ValueError:
                pass
            else:
                raise AssertionError("invalid selection was accepted")
        assert snapshot.check_constraints_result(
            constraint_refs=["unknown"],
        ) == {
            "backend": "python", "kind": "constraints", "status": "refused",
            "reason": "unknown-constraint", "verdicts": [],
        }
        result = snapshot.check_constraints_result(constraint_refs=[ref])
        assert result["status"] == "ok"
        assert result["verdicts"][0]["verdict"] == "vacuous"
        assert result["verdicts"][0]["reason_code"] is None
        try:
            snapshot.check_constraints(constraint_refs=["unknown"])
        except BackendRefused as error:
            assert error.reason == "unknown-constraint"
        else:
            raise AssertionError("convenience method accepted unknown reference")
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        refused = native.check_constraints_result(constraint_refs=[ref])
        assert refused["status"] == "refused"
        assert refused["reason"] == "incomplete-coverage"
        assert refused["verdicts"] == []
    try:
        snapshot.check_constraints_result(constraint_refs=[ref])
    except RuntimeError:
        pass
    else:
        raise AssertionError("closed snapshot accepted a request")


def test_native_protocol_and_disagreement_refuse(tmp_path, monkeypatch):
    from gnd import duckdb_check

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "native.pop.json", model, pair=[(7, "a")], listed=[7],
    )
    ref = positional_constraint_ref("pair", 0)
    base = {
        "constraint_ref": ref, "constraint_type": "uniqueness",
        "modality": "alethic", "verdict": "pass",
        "violation_count": 0, "examples": [], "truncated": False,
    }
    cases = (
        ([{**base, "reason_code": "bogus"}], "malformed-native-result"),
        ([{**base, "constraint_ref": "unknown"}], "malformed-native-result"),
        ([{**base, "extra": "x"}], "malformed-native-result"),
        ([{**base, "modality": "deontic"}], "native-disagreement"),
        ([{**base, "verdict": "fail"}], "native-disagreement"),
        ([{**base, "violation_count": 1, "examples": [[7, "private"]],
           "truncated": False}], "native-disagreement"),
        ([{key: value for key, value in base.items() if key not in {"violation_count", "examples", "truncated"}} | {"verdict": "unchecked", "reason_code": "uncovered-fact"}],
         "native-unsupported"),
        ([{key: value for key, value in base.items() if key not in {"violation_count", "examples", "truncated"}} | {"verdict": "vacuous", "reason_code": "empty-scope"}],
         "native-disagreement"),
    )
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        for rows, reason in cases:
            def supplied(*_args, _rows=rows, **_kwargs):
                return _rows

            monkeypatch.setattr(duckdb_check, "_evaluate_population", supplied)
            result = snapshot.check_constraints_result(constraint_refs=[ref])
            assert result == {
                "backend": "duckdb", "kind": "constraints",
                "status": "refused", "reason": reason, "verdicts": [],
            }
        def broken(*_args, **_kwargs):
            raise RuntimeError("private native detail")
        monkeypatch.setattr(duckdb_check, "_evaluate_population", broken)
        result = snapshot.check_constraints_result(constraint_refs=[ref])
        assert result["reason"] == "native-error"
        assert result["verdicts"] == []


def test_snapshot_cell_budget_precedes_reference():
    from types import SimpleNamespace

    from gnd.derivation_backends import BackendRefused
    from gnd.rule_backends import _bound_snapshot

    index = SimpleNamespace(role_object_types=lambda: {"fact": {"value": "obj"}})
    population = SimpleNamespace(
        facts={"fact": [{"value": 1}] * 100_001}, instances={},
    )
    try:
        _bound_snapshot(index, population, "python")
    except BackendRefused as error:
        assert error.reason == "resource-limit"
    else:
        raise AssertionError("oversized physical input was accepted")


def test_constraint_disclosure_is_per_call(tmp_path, monkeypatch):
    from gnd.disclosure import DisclosureRefused

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "disclosure.pop.json", model, pair=[(7, "a")], listed=[7],
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="python") as snapshot:
        monkeypatch.setenv("GND_DISCLOSURE", "customer")
        assert snapshot.check_constraints_result(
            constraint_refs=[ref],
        )["verdicts"][0]["verdict"] == "pass"
        try:
            snapshot.check_constraints_result(
                constraint_refs=[ref], unredacted=True,
            )
        except DisclosureRefused:
            pass
        else:
            raise AssertionError("customer mode allowed raw request")
        monkeypatch.setenv("GND_DISCLOSURE", "internal")
        assert snapshot.check_constraints_result(
            constraint_refs=[ref],
        )["status"] == "ok"


def test_public_native_empty_scope_preserves_vacuity(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(tmp_path / "empty.pop.json", model)
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="python") as reference:
        expected = reference.check_constraints_result(constraint_refs=[ref])
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.check_constraints_result(constraint_refs=[ref])
    assert expected["status"] == actual["status"] == "ok"
    assert expected["verdicts"] == actual["verdicts"] == [{
        "constraint_ref": ref, "constraint_type": "uniqueness",
        "modality": "alethic", "verdict": "vacuous", "reason_code": None,
    }]


def test_protected_constraint_result_contains_no_values(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    source = json.loads(model.read_text())
    source["fact_types"][0]["roles"][1]["redact"] = True
    model.write_text(json.dumps(source))
    population = _population_file(
        tmp_path / "protected.pop.json", model,
        pair=[(7, "sensitive"), (7, "sensitive")], listed=[7],
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.check_constraints_result(constraint_refs=[ref])
    assert result["status"] == "ok"
    assert result["verdicts"][0]["verdict"] == "fail"
    assert "sensitive" not in json.dumps(result)
    assert set(result["verdicts"][0]) == {
        "constraint_ref", "constraint_type", "modality", "verdict", "reason_code",
    }


def test_all_native_families_and_raw_prefix(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "all.pop.json", model,
        pair=[(7, "b"), (7, "a"), (7, "a")], listed=[11],
        instance_keys=(7, 11),
    )
    unique = positional_constraint_ref("pair", 0)
    mandatory = positional_constraint_ref("pair", 1)
    subset = positional_constraint_ref(None, 0)
    refs = [subset, mandatory, unique]
    with api.prepare_derivations(model, population) as python:
        expected = python.check_constraints_result(constraint_refs=refs)
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        for cap in (0, 1, 100):
            result = native.check_constraints_result(
                constraint_refs=refs, max_examples=cap, unredacted=True,
            )
            assert result["status"] == "ok", result
            assert [row["constraint_ref"] for row in result["verdicts"]] == refs
            assert [row["verdict"] for row in result["verdicts"]] == [
                row["verdict"] for row in expected["verdicts"]
            ] == ["fail", "fail", "fail"]
            assert [row["violation_count"] for row in result["verdicts"]] == [1, 1, 3]
            assert [row["examples"] for row in result["verdicts"]] == [
                [[7]][:cap], [[11]][:cap],
                [[7, "a"], [7, "a"], [7, "b"]][:cap],
            ]
            assert [row["truncated"] for row in result["verdicts"]] == [
                cap < 1, cap < 1, cap < 3,
            ]
        hidden = native.check_constraints_result(constraint_refs=refs)
        assert hidden["status"] == "ok"
        assert all(set(row) == {
            "constraint_ref", "constraint_type", "modality", "verdict", "reason_code",
        } for row in hidden["verdicts"])


def test_mandatory_roster_and_contributing_fact_scope(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    ref = positional_constraint_ref("pair", 1)
    for name, covered, roster, outcome in (
        ("covered", ["pair", "listed"], (7, 11), "fail"),
        ("missing-roster-key", ["pair", "listed"], None, "pass"),
        ("missing-contributor", ["pair"], (7, 11), "incomplete-coverage"),
    ):
        population = _population_file(
            tmp_path / f"{name}.json", model, pair=[(7, "a")],
            listed=[] if name == "missing-roster-key" else [11],
            covers=covered, instance_keys=roster,
        )
        with api.prepare_derivations(model, population, backend="duckdb") as native:
            result = native.check_constraints_result(constraint_refs=[ref])
        if outcome == "incomplete-coverage":
            assert result["status"] == "refused" and result["reason"] == outcome
            assert result["verdicts"] == []
        else:
            assert result["status"] == "ok", result
            assert result["verdicts"][0]["verdict"] == outcome


def test_mixed_selection_refuses_before_native_execution(tmp_path, monkeypatch):
    from gnd import duckdb_check

    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    unsupported = {
        "id": "unavailable", "type": "textual", "expression": "unavailable",
        "source": "explicit", "status": "confirmed", "modality": "alethic",
        "provenance": {"user_quote": "No native translation."},
    }
    document["constraints"].append(unsupported)
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "mixed.json", model, pair=[(7, "a")], listed=[7],
    )
    def unexpected(*_args, **_kwargs):
        raise AssertionError("native execution began")
    monkeypatch.setattr(duckdb_check, "_evaluate_population", unexpected)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.check_constraints_result(constraint_refs=[
            positional_constraint_ref("pair", 0), positional_constraint_ref(None, 1),
        ])
    assert result["status"] == "refused"
    assert result["reason"] == "unsupported-constraint"
    assert result["verdicts"] == []


def test_deontic_selected_modality_and_python_default(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["fact_types"][0]["constraints"][0]["modality"] = "deontic"
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "warning.json", model,
        pair=[(7, "a"), (7, "a")], listed=[7],
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population) as python:
        reference = python.check_constraints_result(constraint_refs=[ref])
    with api.prepare_derivations(model, population, backend="duckdb") as native:
        actual = native.check_constraints_result(constraint_refs=[ref])
    assert reference["verdicts"] == actual["verdicts"]
    assert actual["verdicts"][0]["modality"] == "deontic"
    assert actual["verdicts"][0]["verdict"] == "warning"


def test_native_large_physical_input_is_bounded(tmp_path):
    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["fact_types"][0]["constraints"] = document["fact_types"][0]["constraints"][:1]
    document["constraints"] = []
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "large.json", model,
        pair=[(key, "a") for key in range(10_000)],
        listed=[], instance_keys=None,
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.check_constraints_result(constraint_refs=[ref])
    assert result["status"] == "ok", result
    assert result["verdicts"][0]["verdict"] == "pass"


def _validate_inventory(rows):
    from gnd.constraint_families import FAMILIES

    engines = {"python", "duckdb", "pyrel", "souffle"}
    cells = {(row["family"], row["engine"]) for row in rows}
    assert len(rows) == len(cells) == len(FAMILIES) * len(engines)
    assert cells == {(family, engine) for family in FAMILIES for engine in engines}
    for row in rows:
        assert set(row) == {
            "family", "engine", "implementation", "status", "qualification",
            "evidence", "owner",
        }
        assert row["status"] in {"delegated", "qualified", "refused", "pending"}
        assert all(type(row[key]) is str and row[key] for key in (
            "implementation", "qualification", "evidence", "owner",
        ))
        if row["engine"] == "python":
            assert row["implementation"] == "checker"
            assert row["status"] == "delegated"
        elif row["engine"] == "duckdb":
            if row["family"] in {"uniqueness", "mandatory", "subset"}:
                assert row["implementation"] == "direct-duckdb"
                assert row["status"] == "qualified"
            else:
                assert row["implementation"] == "none"
                assert row["status"] == "refused"
        elif row["engine"] == "pyrel":
            assert row["status"] in {"pending", "refused"}
            assert row["implementation"] in {
                "pyrel-runtime", "pyrel-generated", "none",
            }
        else:
            assert row["implementation"] == "none"
            assert row["status"] == "refused"
    expected = next(row for row in rows if row["family"] == "subset" and row["engine"] == "duckdb")
    assert expected["qualification"] == "top-level; one fact on each side; exact typed role sequence"


def test_capability_inventory_complete_and_negative_controls():
    from copy import deepcopy
    from pathlib import Path

    path = Path(__file__).parent / "fixtures/rule_backends/capabilities.json"
    rows = json.loads(path.read_text())
    _validate_inventory(rows)
    for mutated in (
        rows + [deepcopy(rows[0])],
        [row for row in rows if row != rows[0]],
    ):
        try:
            _validate_inventory(mutated)
        except AssertionError:
            pass
        else:
            raise AssertionError("invalid inventory accepted")
    changed = deepcopy(rows)
    next(row for row in changed if row["family"] == "subset" and row["engine"] == "duckdb")[
        "qualification"
    ] = "all subset shapes"
    try:
        _validate_inventory(changed)
    except AssertionError:
        pass
    else:
        raise AssertionError("unimplemented shape was advertised")


def test_unsupported_native_datatype_refuses_before_reference(tmp_path, monkeypatch):
    from gnd import duckdb_check

    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["object_types"][1]["primitive"] = "Float"
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "float.json", model, pair=[(7, 1.5)], listed=[7],
    )
    def unexpected(*_args, **_kwargs):
        raise AssertionError("native execution began")
    monkeypatch.setattr(duckdb_check, "_evaluate_population", unexpected)
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.check_constraints_result(constraint_refs=[ref])
    assert result["status"] == "refused"
    assert result["reason"] == "unsupported-shape"
    assert result["verdicts"] == []
