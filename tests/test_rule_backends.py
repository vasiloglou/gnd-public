"""Prepared constraint and operation verdicts over validated physical populations."""
import json

import pytest
from test_compiled_snapshot_obligations import small_case
from test_duckdb_bindings import fixture

from gnd import api
from gnd.address import positional_constraint_ref
from gnd.compiled_obligations import compiled_entries
from gnd.model import load_model
from gnd.transition import operations_digest, transition_model_identity


def _steps_for(model, operation="record", value="x"):
    return {"steps_schema": 1, "model": "fixture",
            "model_digest": transition_model_identity(model),
            "operations_digest": operations_digest(model.operations),
            "steps": [{"op": operation, "bindings": {"x": value}}]}


def _operation_refs(model):
    step = "$.steps[1].preconditions[id=pre_permitted]"
    standing = compiled_entries(model)[0][1]["locator"]
    return step, standing


def test_prepared_operations_python_and_refusal(tmp_path):
    model_path, population_path = small_case(
        tmp_path, facts={"recorded": [{"value": "a"}],
                         "permitted": [{"value": "b"}]},
    )
    model = load_model(model_path)
    steps = _steps_for(model, value="a")
    pre_ref, standing = _operation_refs(model)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        result = snapshot.check_operations_result(
            steps, locators=[pre_ref, standing], compiled_operations=True,
        )
        assert result["status"] == "ok"
        assert result["kind"] == "operations"
        assert [(row["kind"], row["verdict"]) for row in result["verdicts"]] == [
            ("precondition", "fail"), ("compiled-subset", "fail"),
        ]
        assert snapshot.check_operations_result(
            steps, locators=[standing],
        )["reason"] == "compiled-operations-opt-in-required"
        assert snapshot.check_operations_result(
            steps, locators=["$.steps[2].preconditions[id=pre_permitted]"],
        )["reason"] == "unknown-operation-locator"
        wrong = dict(steps, operations_digest="sha256:" + "0" * 64)
        assert snapshot.check_operations_result(
            wrong, locators=[pre_ref],
        )["reason"] == "invalid-steps"
        bound = dict(steps, steps=[{"op": "record", "bindings": {"x": 2}}])
        assert snapshot.check_operations_result(
            bound, locators=[pre_ref],
        )["reason"] == "invalid-steps"
        assert snapshot.check_operations_result(
            dict(steps, pre_digest="sha256:" + "0" * 64), locators=[pre_ref],
        )["reason"] == "invalid-steps"
        for invalid in ([], [pre_ref, pre_ref], [""], [1], "bad"):
            with pytest.raises(ValueError):
                snapshot.check_operations_result(steps, locators=invalid)
    with pytest.raises(RuntimeError, match="closed"):
        snapshot.check_operations_result(steps, locators=[pre_ref])


def test_prepared_operation_reference_pass_and_vacuous(tmp_path):
    model_path, population_path = small_case(
        tmp_path, facts={"recorded": [{"value": "x"}],
                         "permitted": [{"value": "x"}]},
    )
    model = load_model(model_path)
    pre_ref, standing = _operation_refs(model)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        rows = snapshot.check_operations(
            _steps_for(model), locators=[pre_ref, standing],
            compiled_operations=True,
        )
    assert [row["verdict"] for row in rows] == ["pass", "pass"]
    population_path.write_text(json.dumps({
        "population": {"model": model_path.name, "source": "fixture",
                       "covers": ["recorded", "permitted", "seed", "other"]},
        "facts": {},
    }))
    with api.prepare_derivations(model_path, population_path) as snapshot:
        row, = snapshot.check_operations(
            _steps_for(model), locators=[standing], compiled_operations=True,
        )
    assert row["verdict"] == "vacuous"


@pytest.mark.pyrel_oracle
def test_prepared_pyrel_operations_native(tmp_path):
    import os
    from pathlib import Path

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    for permitted, expected in (([{"value": "a"}], "pass"),
                                ([{"value": "b"}], "fail")):
        model_path, population_path = small_case(
            tmp_path, facts={"recorded": [{"value": "a"}], "permitted": permitted},
        )
        model = load_model(model_path)
        pre_ref, standing = _operation_refs(model)
        with api.prepare_derivations(
            model_path, population_path, backend="pyrel", backend_runtime=runtime,
        ) as snapshot:
            result = snapshot.check_operations_result(
                _steps_for(model, value="a"), locators=[pre_ref, standing],
                compiled_operations=True,
            )
        assert result["status"] == "ok", result["reason"]
        assert [row["verdict"] for row in result["verdicts"]] == [expected, expected]


@pytest.mark.pyrel_oracle
def test_prepared_pyrel_dynamic_intermediate(tmp_path):
    import os
    from pathlib import Path

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    fixtures = Path(__file__).parent / "fixtures/pyrel-rules-plans/review"
    model_path = fixtures / "steps.orm.json"
    pre_path = fixtures / "j1.pre.json"
    steps = json.loads((fixtures / "j1.steps.json").read_text())
    locator = "$.steps[2].dynamic_rules[0]"
    for value, expected in ((1, "fail"), (4, "pass")):
        chosen = json.loads(json.dumps(steps))
        chosen["steps"][1]["bindings"]["before"] = value
        if value == 1:
            chosen["steps"].append(
                {"op": "set_step", "bindings": {"recipe": "r1", "before": 4}}
            )
        with api.prepare_derivations(
            model_path, pre_path, backend="pyrel", backend_runtime=runtime,
        ) as snapshot:
            result = snapshot.check_operations_result(chosen, locators=[locator])
        assert result["status"] == "ok", result["reason"]
        assert result["verdicts"][0]["verdict"] == expected


def test_operation_capability_inventory():
    from pathlib import Path

    inventory = json.loads(
        (Path(__file__).parent / "fixtures/rule_backends/operation-capabilities.json").read_text()
    )
    kinds = {"precondition", "dynamic-rule", "compiled-subset", "effect-check",
             "dynamic-derived", "uncovered", "opaque-or-unsupported-type"}
    engines = {"python", "duckdb", "pyrel", "souffle"}
    assert {(row["kind"], row["engine"]) for row in inventory} == {
        (kind, engine) for kind in kinds for engine in engines
    }
    assert len(inventory) == len(kinds) * len(engines)
    assert all(row["owner"] and row["qualification"] and row["evidence"] for row in inventory)


def test_operation_compiled_uncovered_and_warning(tmp_path):
    model_path, population_path = small_case(
        tmp_path, modality="deontic",
        facts={"recorded": [{"value": "a"}], "permitted": []},
    )
    model = load_model(model_path)
    pre_ref, standing = _operation_refs(model)
    with api.prepare_derivations(model_path, population_path) as snapshot:
        rows = snapshot.check_operations(
            _steps_for(model, value="a"), locators=[pre_ref, standing],
            compiled_operations=True,
        )
    assert [row["verdict"] for row in rows] == ["warning", "warning"]
    population_path.write_text(json.dumps({
        "population": {"model": model_path.name, "source": "fixture",
                       "covers": ["recorded", "seed", "other"]},
        "facts": {"recorded": [{"value": "a"}]},
    }))
    with api.prepare_derivations(model_path, population_path) as snapshot:
        row, = snapshot.check_operations(
            _steps_for(model, value="a"), locators=[standing],
            compiled_operations=True,
        )
    assert row["verdict"] == "unchecked"
    assert row["reason_code"] == "compiled-obligation-uncovered"


@pytest.mark.pyrel_oracle
def test_prepared_pyrel_compiled_vacuous_and_uncovered(tmp_path):
    import os
    from pathlib import Path

    runtime = os.environ.get("GND_PYREL_RULE_RUNTIME")
    assert runtime and Path(runtime).is_file(), "set GND_PYREL_RULE_RUNTIME for native selection"
    model_path, population_path = small_case(tmp_path, facts={})
    model = load_model(model_path)
    _pre_ref, standing = _operation_refs(model)
    with api.prepare_derivations(
        model_path, population_path, backend="pyrel", backend_runtime=runtime,
    ) as snapshot:
        result = snapshot.check_operations_result(
            _steps_for(model), locators=[standing], compiled_operations=True,
        )
    assert result["status"] == "ok", result["reason"]
    assert result["verdicts"][0]["verdict"] == "vacuous"
    population_path.write_text(json.dumps({
        "population": {"model": model_path.name, "source": "fixture",
                       "covers": ["recorded", "seed", "other"]},
        "facts": {"recorded": [{"value": "a"}]},
    }))
    with api.prepare_derivations(
        model_path, population_path, backend="pyrel", backend_runtime=runtime,
    ) as snapshot:
        result = snapshot.check_operations_result(
            _steps_for(model), locators=[standing], compiled_operations=True,
        )
    assert result["status"] == "refused"
    assert result["verdicts"] == []


def test_operation_native_disagreement_and_disclosure(tmp_path, monkeypatch):
    import sys

    from gnd import rule_backend_pyrel_operations
    from gnd.derivation_backends import BackendRefused

    model_path, population_path = small_case(
        tmp_path, facts={"recorded": [{"value": "a"}],
                         "permitted": [{"value": "b"}]},
    )
    model = load_model(model_path)
    pre_ref, _standing = _operation_refs(model)
    monkeypatch.setattr(rule_backend_pyrel_operations, "evaluate_operations",
                        lambda *_args: ["pass"])
    with api.prepare_derivations(
        model_path, population_path, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_operations_result(
            _steps_for(model, value="a"), locators=[pre_ref],
        )
        assert result == {"backend": "pyrel", "kind": "operations",
                          "status": "refused", "reason": "native-disagreement",
                          "verdicts": []}
        with pytest.raises(BackendRefused):
            snapshot.check_operations(_steps_for(model, value="a"), locators=[pre_ref])
        monkeypatch.setenv("GND_DISCLOSURE", "customer")
        with pytest.raises(ValueError, match="unredacted=True"):
            snapshot.check_operations_result(
                _steps_for(model, value="a"), locators=[pre_ref], unredacted=True,
            )


@pytest.mark.parametrize(
    ("facts", "instances", "limit"),
    [({}, {"token": ["a"]}, "_MAX_CELLS"),
     ({"recorded": [{"value": "a"}]}, {}, "_MAX_STRING_BYTES")],
)
def test_operation_retained_states_budget(facts, instances, limit, monkeypatch):
    from types import SimpleNamespace

    from gnd import operation_backends
    from gnd.derivation_backends import BackendRefused

    state = SimpleNamespace(facts=facts, instances=instances)

    def repeated(_model, _pre, _steps, *, state_observer):
        state_observer(0, state)
        state_observer(1, state)
        raise AssertionError("retained state budget was not enforced")

    monkeypatch.setattr(operation_backends, limit, 1)
    monkeypatch.setattr(operation_backends.transition, "_evaluate_to_state", repeated)
    with pytest.raises(BackendRefused) as refused:
        operation_backends._reference(None, None, [{}], [], {}, "pyrel")
    assert refused.value.reason == "resource-limit"


def test_operation_native_preflights_duplicate_pre_state(tmp_path, monkeypatch):
    import sys

    from gnd import operation_backends

    model_path, population_path = small_case(
        tmp_path, facts={"recorded": [{"value": "a"}, {"value": "a"}]},
    )
    model = load_model(model_path)
    pre_ref, _standing = _operation_refs(model)

    def unexpected(*_args):
        raise AssertionError("reference walk began before native shape admission")

    monkeypatch.setattr(operation_backends, "_reference", unexpected)
    with api.prepare_derivations(
        model_path, population_path, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        result = snapshot.check_operations_result(_steps_for(model), locators=[pre_ref])
    assert result["status"] == "refused"
    assert result["reason"] == "duplicate-physical-row"
    assert result["verdicts"] == []


def test_operation_native_rejects_out_of_plan_row():
    from types import SimpleNamespace

    from gnd.rule_backend_pyrel_operations_worker import _evaluate

    check = {"op": "record", "kind": "precondition", "locator": "preconditions[id=pre]",
             "modality": "alethic", "key": "selected"}
    locator = "$.steps[1].preconditions[id=pre]"
    selection = {"locator": locator, "operation": "record", "step": 1,
                 "kind": "precondition", "modality": "alethic"}
    module = SimpleNamespace(STEP_CHECKS=[check], COMPILED=[])
    request = {"plan": [["record", {}]], "states": [{}, {}], "selection": [selection]}
    with pytest.raises(ValueError):
        _evaluate(module, request, {"selected": [[2]]})


def test_operation_foreign_backends_refuse(tmp_path):
    import sys

    model_path, population_path = small_case(tmp_path, facts={})
    model = load_model(model_path)
    pre_ref, _standing = _operation_refs(model)
    for backend in ("duckdb", "souffle"):
        options = {"backend_runtime": sys.executable} if backend == "souffle" else {}
        with api.prepare_derivations(
            model_path, population_path, backend=backend, **options,
        ) as snapshot:
            result = snapshot.check_operations_result(
                _steps_for(model), locators=[pre_ref],
            )
        assert result["status"] == "refused"
        assert result["reason"] == "unsupported-operation-backend"
        assert result["verdicts"] == []


def test_operation_native_malformed_and_spawn_errors(tmp_path, monkeypatch):
    import sys
    from pathlib import Path
    from types import SimpleNamespace

    from gnd import rule_backend_pyrel_operations

    model_path, population_path = small_case(
        tmp_path, facts={"recorded": [{"value": "a"}],
                         "permitted": [{"value": "a"}]},
    )
    model = load_model(model_path)
    pre_ref, _standing = _operation_refs(model)

    def malformed(argv, _directory, _env, _timeout):
        request = json.loads(Path(argv[-2]).read_text())
        Path(argv[-1]).write_text(json.dumps({
            "schema": 1, "digest": request["digest"], "runtime": request["runtime"],
            "selection": [{**request["selection"][0], "verdict": "unproved"}],
        }))
        return SimpleNamespace(status="succeeded", process_group_cleaned=True)

    with api.prepare_derivations(
        model_path, population_path, backend="pyrel", backend_runtime=sys.executable,
    ) as snapshot:
        monkeypatch.setattr(rule_backend_pyrel_operations, "_run_worker", malformed)
        result = snapshot.check_operations_result(
            _steps_for(model, value="a"), locators=[pre_ref],
        )
        assert result["status"] == "refused"
        assert result["reason"] == "malformed-native-result"
        assert result["verdicts"] == []
        def unavailable(*_args):
            raise OSError("sensitive worker path")
        monkeypatch.setattr(rule_backend_pyrel_operations, "_run_worker", unavailable)
        result = snapshot.check_operations_result(
            _steps_for(model, value="a"), locators=[pre_ref],
        )
        assert result["reason"] == "unsupported-runtime"
        assert "sensitive" not in str(result)


def test_prepared_compiled_work_limit(tmp_path):
    model_path, population_path = small_case(tmp_path, facts={})
    document = json.loads(model_path.read_text())
    original = document["operations"][0]["preconditions"][0]
    document["operations"][0]["preconditions"] = [
        {**original, "id": f"pre_permitted_{number}"} for number in range(20)
    ]
    model_path.write_text(json.dumps(document))
    population_path.write_text(json.dumps({
        "population": {"model": model_path.name, "source": "fixture",
                       "covers": ["recorded", "permitted", "seed", "other"]},
        "facts": {"recorded": [{"value": f"token_{number}"} for number in range(5001)]},
    }))
    model = load_model(model_path)
    entries = compiled_entries(model)
    assert len(entries) == 20
    last = entries[-1][1]["locator"]
    with api.prepare_derivations(model_path, population_path) as snapshot:
        row, = snapshot.check_operations(
            _steps_for(model, value="extra"), locators=[last],
            compiled_operations=True,
        )
    assert row["verdict"] == "unchecked"
    assert row["reason_code"] == "compiled-obligation-work-limit"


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


def test_native_batches_preserve_typed_rows_and_partial_tail(monkeypatch):
    import time
    from contextlib import contextmanager
    from types import SimpleNamespace
    from unittest.mock import Mock

    import duckdb

    from gnd import duckdb_check

    roles = {"key": "Integer", "label": "String", "active": "Boolean"}
    index = SimpleNamespace(role_object_types=lambda: {"pair": roles},
                            primitive=lambda obj, *, variant: obj)
    expected = [(i, f"quoted '雪' 🐝\n{i}", bool(i % 2)) for i in range(999)]
    expected.extend([(-(2**63), "", False), (2**63 - 1, '"null"', True), expected[0]])
    population = SimpleNamespace(
        facts={"pair": [dict(zip(roles, row, strict=True)) for row in expected]},
        instances={"Integer": [row[0] for row in expected]},
    )
    connect = duckdb.connect

    @contextmanager
    def tracked(*args, **kwargs):
        with connect(*args, **kwargs) as db:
            connection = Mock(wraps=db)
            yield connection
            connection.executemany.assert_not_called()
            inserts = [call for call in connection.execute.call_args_list
                       if call.args[0].startswith("INSERT")]
            assert len(inserts) == 4  # One full batch and one tail for each table.

    def inspect(execute, index, bindings, limit, hide, selected):
        facts = bindings["facts"]["pair"]["table"]
        roster = bindings["instances"]["Integer"]["table"]
        assert execute(f"SELECT * FROM {facts} ORDER BY rowid").fetchall() == expected
        assert execute(f"SELECT * FROM {roster} ORDER BY rowid").fetchall() == [
            (row[0],) for row in expected
        ]
        return []

    monkeypatch.setattr(duckdb, "connect", tracked)
    monkeypatch.setattr(duckdb_check, "_evaluate", inspect)
    duckdb_check._evaluate_population(index, population, [], {"pair"}, {"Integer"},
                                      deadline=time.monotonic() + 5)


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
