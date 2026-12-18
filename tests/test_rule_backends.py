"""Prepared constraint verdicts over the validated physical population."""
import json

import pytest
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
        assert row["status"] in {"delegated", "qualified", "refused"}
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
            qualified = row["family"] in {
                "uniqueness", "mandatory", "subset", "value", "guarded",
            }
            assert row["status"] == ("qualified" if qualified else "refused")
            assert row["implementation"] == (
                "application-oracle" if qualified else
                ("none" if row["family"] in {"textual", "anchored"} else "pyrel-runtime")
            )
            assert row["owner"] == "C2"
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
    next(row for row in changed if row["family"] == "cardinality" and row["engine"] == "pyrel")[
        "status"
    ] = "qualified"
    with pytest.raises(AssertionError):
        _validate_inventory(changed)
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


@pytest.mark.pyrel_oracle
@pytest.mark.parametrize(
    ("family", "passing"),
    [(family, passing) for family in
     ("uniqueness", "mandatory", "subset", "value", "guarded")
     for passing in (True, False)],
)
def test_pyrel_selected_application_profile(tmp_path, family, passing):
    import os
    from pathlib import Path

    from test_duckdb_bindings import rule

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    pair = [(7, "a"), (8, "b")]
    listed = [7, 8]
    roster = [7, 8]
    if family == "uniqueness":
        if not passing:
            pair.append((7, "a"))
        ref = positional_constraint_ref("pair", 0)
    elif family == "mandatory":
        if not passing:
            pair = [(7, "a")]
        ref = positional_constraint_ref("pair", 1)
    elif family == "subset":
        if not passing:
            listed = [7]
        ref = positional_constraint_ref(None, 0)
    elif family == "value":
        document["constraints"].append(rule(
            "value", object_type="key", allowed=[7, 8] if passing else [7],
        ))
        ref = positional_constraint_ref(None, 1)
    else:
        document["constraints"].append(rule(
            "guarded",
            antecedent=[{"fact_type": "pair", "bind": {
                "key": "$k", "label": "$label",
            }}],
            consequent={"atom": {"fact_type": "listed", "bind": {"key": "$k"}}},
        ))
        if not passing:
            listed = [7]
        ref = positional_constraint_ref(None, 1)
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "pyrel-pop.json", model, pair=pair, listed=listed,
        instance_keys=roster,
    )
    with api.prepare_derivations(model, population, backend="python") as reference:
        expected = reference.check_constraints_result(constraint_refs=[ref])
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as native:
        actual = native.check_constraints_result(constraint_refs=[ref])
    assert expected["status"] == actual["status"] == "ok", actual
    assert actual["verdicts"] == expected["verdicts"]
    assert actual["verdicts"][0]["verdict"] == ("pass" if passing else "fail")
    assert "examples" not in actual["verdicts"][0]


@pytest.mark.pyrel_oracle
@pytest.mark.parametrize("passing", [True, False])
def test_pyrel_derived_guarded_uses_computed_rows(tmp_path, passing):
    import os
    from pathlib import Path

    from test_duckdb_bindings import rule
    from test_pyrel_application_derivations import model_and_population

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    document, source = model_and_population()
    for obj in document["object_types"]:
        obj["name"] = obj["id"].title()
    for fact in document["fact_types"]:
        fact["reading"] = "{Text} has {Number}"
    document["constraints"].append(rule(
        "guarded",
        antecedent=[{"fact_type": "available_result",
                     "bind": {"label": "$x", "score": "$n"}}],
        consequent={"comparison": {"operator": ">=", "left": "$n", "right": 7}},
    ))
    if not passing:
        source["facts"]["raw"][0]["score"] = 5
        source["facts"]["available_result"][0]["score"] = 5
    model = tmp_path / "derived.orm.json"
    model.write_text(json.dumps(document))
    population = tmp_path / "derived.pop.json"
    source["population"].update(model=model.name, source="fixture")
    population.write_text(json.dumps(source))
    ref = positional_constraint_ref(None, 0)
    with api.prepare_derivations(model, population, backend="python") as reference:
        expected = reference.check_constraints_result(constraint_refs=[ref])
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as native:
        actual = native.check_constraints_result(constraint_refs=[ref])
    assert expected["status"] == actual["status"] == "ok", actual
    assert actual["verdicts"] == expected["verdicts"]
    assert actual["verdicts"][0]["verdict"] == ("pass" if passing else "fail")
    if passing:
        source["facts"]["available_result"] = [{"label": "wrong", "score": 7}]
        population.write_text(json.dumps(source))
        with api.prepare_derivations(
            model, population, backend="pyrel", backend_runtime=runtime,
        ) as native:
            mismatch = native.check_constraints_result(constraint_refs=[ref])
        assert mismatch["status"] == "refused" and mismatch["verdicts"] == []
        assert mismatch["reason"] == "derived-claim-mismatch"


def test_pyrel_refuses_uncovered_and_unqualified_without_native(tmp_path, monkeypatch):
    import sys

    from gnd import rule_backend_pyrel, rule_backends

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "incomplete-pyrel.json", model, pair=[(7, "a")],
        listed=[], covers=["pair"],
    )
    def unexpected(*_args, **_kwargs):
        raise AssertionError("native worker launched")
    monkeypatch.setattr(rule_backend_pyrel, "_run_worker", unexpected)
    monkeypatch.setattr(rule_backends, "check_population", unexpected)
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
    assert result["status"] == "refused" and result["verdicts"] == []
    assert result["reason"] == "incomplete-coverage"
    document = json.loads(model.read_text())
    document["fact_types"][0]["roles"][1]["redact"] = True
    model.write_text(json.dumps(document))
    covered = _population_file(
        tmp_path / "protected-pyrel.json", model, pair=[(7, "a")], listed=[7],
    )
    with api.prepare_derivations(
        model, covered, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        protected = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
    assert protected["status"] == "refused" and protected["verdicts"] == []
    assert protected["reason"] == "unsupported-model"


@pytest.mark.parametrize(("payload", "reason"), [
    ('{"schema":1}', "malformed-native-result"),
    ('{"error":"runtime"}', "unsupported-runtime"),
])
def test_pyrel_malformed_worker_output_refuses(tmp_path, monkeypatch, payload, reason):
    import sys

    from gnd import rule_backend_pyrel
    from gnd.derivation_backend_pyrel import _WorkerRun

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "malformed-pyrel.json", model, pair=[(7, "a")], listed=[7],
    )
    def malformed(argv, _directory, _env, _timeout):
        from pathlib import Path
        Path(argv[-1]).write_text(payload)
        return _WorkerRun("succeeded", True, True)
    monkeypatch.setattr(rule_backend_pyrel, "_run_worker", malformed)
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
    assert result["status"] == "refused" and result["verdicts"] == []
    assert result["reason"] == reason


def test_pyrel_native_envelope_rejects_malformed_fields(tmp_path, monkeypatch):
    import sys
    from copy import deepcopy
    from pathlib import Path

    from gnd import rule_backend_pyrel
    from gnd.derivation_backend_pyrel import _WorkerRun

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "protocol-pyrel.json", model, pair=[(7, "a")], listed=[7],
    )
    refs = [positional_constraint_ref("pair", ordinal) for ordinal in (0, 1)]
    cases = (
        ("list-status", lambda response: response["selection"][0].update(status=[])),
        ("dict-status", lambda response: response["selection"][0].update(status={})),
        ("unknown-status", lambda response: response["selection"][0].update(status="unknown")),
        ("wrong-ref", lambda response: response["selection"][0].update(ref="other")),
        ("missing-native-ref", lambda response: response["selection"][0].pop("native_ref")),
        ("duplicate-native-ref", lambda response: response["selection"][1].update(
            native_ref=response["selection"][0]["native_ref"],
        )),
        ("wrong-runtime", lambda response: response.update(runtime={"duckdb": "0"})),
        ("nonstring-digest", lambda response: response.update(digest=[])),
    )

    for name, mutate in cases:
        def malformed(argv, _directory, _env, _timeout, mutate=mutate):
            request = json.loads(Path(argv[-2]).read_text())
            response = {
                "schema": 1, "digest": request["digest"], "runtime": request["runtime"],
                "selection": [{**row, "status": "satisfied"}
                              for row in request["selection"]],
                "computed": {},
            }
            mutate(response)
            Path(argv[-1]).write_text(json.dumps(response))
            return _WorkerRun("succeeded", True, True)

        monkeypatch.setattr(rule_backend_pyrel, "_run_worker", malformed)
        with api.prepare_derivations(
            model, population, backend="pyrel", backend_runtime=sys.executable,
        ) as snapshot:
            result = snapshot.check_constraints_result(constraint_refs=deepcopy(refs))
        assert result["status"] == "refused" and result["verdicts"] == [], name
        assert result["reason"] == (
            "native-unsupported" if name == "unknown-status" else "malformed-native-result"
        ), name


@pytest.mark.parametrize(("status", "reason"), [
    ("failed", "native-error"),
    ("cleanup-failed", "native-error"),
    ("timed-out", "deadline-exceeded"),
    ("spawn-failed", "unsupported-runtime"),
])
def test_pyrel_worker_failure_is_value_free(tmp_path, monkeypatch, status, reason):
    import sys

    from gnd import rule_backend_pyrel
    from gnd.derivation_backend_pyrel import _WorkerRun

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "worker-failure.json", model, pair=[(7, "a")], listed=[7],
    )
    monkeypatch.setattr(
        rule_backend_pyrel, "_run_worker",
        lambda *_args: _WorkerRun(status, True, status != "cleanup-failed"),
    )
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
    assert result["status"] == "refused" and result["verdicts"] == []
    assert result["reason"] == reason


def test_pyrel_missing_runtime_package_refuses(tmp_path):
    import sys

    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "missing-package.json", model, pair=[(7, "a")], listed=[7],
    )
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
    assert result["status"] == "refused" and result["verdicts"] == []
    assert result["reason"] == "unsupported-runtime"


def test_pyrel_computed_digest_must_be_string(monkeypatch):
    import sys
    import time
    from pathlib import Path
    from types import SimpleNamespace

    from gnd import rule_backend_pyrel
    from gnd.derivation_backend_pyrel import _WorkerRun
    from gnd.derivation_backends import BackendRefused

    prepared = (
        {"fact_types": [{"id": "computed", "derivation": "derived"}]},
        {"facts": {"computed": []}},
        [{"ref": "selected", "native_ref": "native", "family": "guarded",
          "modality": "alethic"}],
    )

    def malformed(argv, _directory, _env, _timeout):
        request = json.loads(Path(argv[-2]).read_text())
        Path(argv[-1]).write_text(json.dumps({
            "schema": 1, "digest": request["digest"], "runtime": request["runtime"],
            "selection": [{**request["selection"][0], "status": "satisfied"}],
            "computed": {"computed": []},
        }))
        return _WorkerRun("succeeded", True, True)

    monkeypatch.setattr(rule_backend_pyrel, "_run_worker", malformed)
    adapter = SimpleNamespace(interpreter=sys.executable, runtime_available=lambda: True)
    with pytest.raises(BackendRefused) as refused:
        rule_backend_pyrel.evaluate_selected(
            prepared, adapter, deadline=time.monotonic() + 5,
        )
    assert refused.value.reason == "malformed-native-result"


def test_duckdb_native_reason_must_be_scalar():
    from gnd.derivation_backends import BackendRefused
    from gnd.rule_backends import _native_rows

    base = {
        "constraint_ref": "selected", "constraint_type": "uniqueness",
        "modality": "alethic", "verdict": "unchecked",
    }
    for reason in ([], {}):
        with pytest.raises(BackendRefused) as refused:
            _native_rows(
                [{**base, "reason_code": reason}], ["selected"], {}, {}, None, "duckdb",
            )
        assert refused.value.reason == "malformed-native-result"


@pytest.mark.pyrel_oracle
def test_pyrel_covered_empty_uniqueness_is_native_vacuous(tmp_path):
    import os
    from pathlib import Path

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    model, _database, _bindings = fixture(tmp_path)
    population = _population_file(
        tmp_path / "empty-pyrel.json", model, pair=[], listed=[],
    )
    ref = positional_constraint_ref("pair", 0)
    with api.prepare_derivations(model, population, backend="python") as reference:
        expected = reference.check_constraints_result(constraint_refs=[ref])
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as native:
        actual = native.check_constraints_result(constraint_refs=[ref])
    assert actual["status"] == expected["status"] == "ok", actual
    assert actual["verdicts"] == expected["verdicts"]
    assert actual["verdicts"][0]["verdict"] == "vacuous"


@pytest.mark.pyrel_oracle
def test_pyrel_deontic_warning_and_customer_omission(tmp_path, monkeypatch):
    import os
    from pathlib import Path

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["fact_types"][0]["constraints"][0]["modality"] = "deontic"
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "warning-pyrel.json", model,
        pair=[(7, "a"), (7, "a")], listed=[7],
    )
    monkeypatch.setenv("GND_DISCLOSURE", "customer")
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as snapshot:
        result = snapshot.check_constraints_result(
            constraint_refs=[positional_constraint_ref("pair", 0)],
        )
        assert result["status"] == "ok", result
        row = result["verdicts"][0]
        assert row["verdict"] == "warning" and row["modality"] == "deontic"
        assert "examples" not in row and "violation_count" not in row
        from gnd.disclosure import DisclosureRefused
        with pytest.raises(DisclosureRefused):
            snapshot.check_constraints_result(
                constraint_refs=[positional_constraint_ref("pair", 0)],
                unredacted=True,
            )


@pytest.mark.pyrel_oracle
def test_pyrel_selected_rules_ignore_unrelated_textual_warning(tmp_path, monkeypatch):
    import os
    from pathlib import Path

    from gnd.model import load_model

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["fact_types"][0]["constraints"][0]["modality"] = "deontic"
    document["constraints"].append({
        "id": "unavailable", "type": "textual", "expression": "unavailable",
        "source": "explicit", "status": "confirmed", "modality": "alethic",
        "provenance": {"user_quote": "No native translation."},
    })
    model.write_text(json.dumps(document))
    assert load_model(model).warnings
    population = _population_file(
        tmp_path / "selected-with-warning.json", model,
        pair=[(7, "a"), (7, "a")], listed=[7],
    )
    unique = positional_constraint_ref("pair", 0)
    subset = positional_constraint_ref(None, 0)
    selections = ([unique], [subset, unique])
    with api.prepare_derivations(model, population, backend="python") as reference:
        expected = [reference.check_constraints_result(constraint_refs=refs)
                    for refs in selections]
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as native:
        actual = [native.check_constraints_result(constraint_refs=refs)
                  for refs in selections]
    for refs, wanted, observed in zip(selections, expected, actual, strict=True):
        assert observed["status"] == wanted["status"] == "ok", observed
        assert observed["verdicts"] == wanted["verdicts"]
        assert [row["constraint_ref"] for row in observed["verdicts"]] == refs
    assert [(row["constraint_type"], row["modality"], row["verdict"])
            for row in actual[1]["verdicts"]] == [
                ("subset", "alethic", "pass"),
                ("uniqueness", "deontic", "warning"),
            ]

    from gnd import rule_backend_pyrel, rule_backends

    def unexpected(*_args, **_kwargs):
        raise AssertionError("native worker or reference check began")

    monkeypatch.setattr(rule_backend_pyrel, "_run_worker", unexpected)
    monkeypatch.setattr(rule_backends, "check_population", unexpected)
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=runtime,
    ) as native:
        mixed = native.check_constraints_result(constraint_refs=[
            unique, positional_constraint_ref(None, 1),
        ])
    assert mixed["status"] == "refused" and mixed["verdicts"] == []
    assert mixed["reason"] == "unsupported-shape"


def test_pyrel_mixed_unsupported_refuses_before_worker(tmp_path, monkeypatch):
    import sys

    from gnd import rule_backend_pyrel, rule_backends

    model, _database, _bindings = fixture(tmp_path)
    document = json.loads(model.read_text())
    document["constraints"].append({
        "id": "unavailable", "type": "textual", "expression": "unavailable",
        "source": "explicit", "status": "confirmed", "modality": "alethic",
        "provenance": {"user_quote": "No native translation."},
    })
    model.write_text(json.dumps(document))
    population = _population_file(
        tmp_path / "mixed-pyrel.json", model, pair=[(7, "a")], listed=[7],
    )
    def unexpected(*_args, **_kwargs):
        raise AssertionError("native worker launched")
    monkeypatch.setattr(rule_backend_pyrel, "_run_worker", unexpected)
    monkeypatch.setattr(rule_backends, "check_population", unexpected)
    with api.prepare_derivations(
        model, population, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        unknown = snapshot.check_constraints_result(constraint_refs=["named-id"])
        mixed = snapshot.check_constraints_result(constraint_refs=[
            positional_constraint_ref("pair", 0), positional_constraint_ref(None, 1),
        ])
    assert unknown["reason"] == "unknown-constraint" and unknown["verdicts"] == []
    assert mixed["status"] == "refused" and mixed["verdicts"] == []
    assert mixed["reason"] == "unsupported-shape"
