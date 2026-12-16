"""C1: computed rows from the private isolated PyRel projection."""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

from gnd import api
from gnd import derivation_backend_pyrel as backend
from gnd import derivation_backend_pyrel_worker as worker
from gnd import derivation_backends as backends
from gnd.derivation_backend_pyrel import (
    PyRelAdapter,
    compile_projection,
    execute_projection,
)
from gnd.derivation_backends import BackendRefused, Clause, Component, Plan
from gnd.extensions import _TypedRelation
from tests.support.derivation_backend_cases import materialize

ROOT = Path(__file__).resolve().parents[1]
NATIVE = ROOT / "tutorials/runtimes/.venv/bin/python"


def _pair(tmp_path, *, rows=("a", "b"), claim="wrong", covers=("enabled", "active")):
    tmp_path.mkdir(parents=True, exist_ok=True)
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    role = {"role_name": "id", "object_type": "item"}
    source = {"id": "enabled", "reading": "{Item} is enabled",
              "roles": [role]}
    upstream = {
        "id": "upstream", "reading": "{Item} is upstream", "roles": [role],
        "derivation": "derived",
        "derivation_rule": {
            "body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
            "head": {"id": "$x"},
        },
    }
    active = {
        "id": "active", "reading": "{Item} is active", "roles": [role],
        "derivation": "semiderived",
        "derivation_rule": {
            "body": [{"fact_type": "upstream", "bind": {"id": "$x"}}],
            "head": {"id": "$x"},
        },
    }
    model.write_text(json.dumps({
        "version": 1, "model_id": "pyrel-c1",
        "object_types": [{"id": "item", "name": "Item", "kind": "value",
                          "primitive": "String"}],
        "fact_types": [source, upstream, active],
    }))
    population.write_text(json.dumps({
        "format_version": 2,
        "population": {"model": model.name, "model_id": "pyrel-c1",
                       "source": "fixture", "covers": list(covers)},
        "facts": {
            "enabled": [{"id": value} for value in rows],
            "active": [{"id": claim}],
        },
    }))
    return model, population


def _answer(tmp_path, monkeypatch, *, rows=("a", "b"), claim="wrong"):
    model, population = _pair(tmp_path, rows=rows, claim=claim)
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        return snapshot.evaluate_result(fact_types=["active", "upstream"])


def _expected(rows):
    return {
        "backend": "pyrel", "status": "ok", "reason": None,
        "extensions": [
            {"fact_type": "active", "status": "complete",
             "rows": [{"id": value} for value in rows]},
            {"fact_type": "upstream", "status": "complete",
             "rows": [{"id": value} for value in rows]},
        ],
    }


def test_first_query():
    """Default lane checks selection without optional runtime setup."""
    plan, documents = _manual_plan()
    compiled = compile_projection(plan, documents)
    assert compiled.heads == [{"id": "active", "roles": [["id", "String"]]}]
    assert "active_derived" in compiled.source


@pytest.mark.derivation_oracle
def test_native_two_batches_claims_and_empty(tmp_path, monkeypatch):
    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    first = _answer(tmp_path / "first", monkeypatch, rows=("a", "b"), claim="wrong")
    second = _answer(tmp_path / "second", monkeypatch, rows=(), claim="still-wrong")
    assert first == _expected(("a", "b"))
    assert second == _expected(())
    assert first != second
    for directory, actual in ((tmp_path / "first", first), (tmp_path / "second", second)):
        with api.prepare_derivations(
            directory / "model.orm.json", directory / "population.json"
        ) as python_snapshot:
            python_rows = python_snapshot.evaluate(fact_types=["active", "upstream"])
        assert actual["extensions"] == python_rows
    with pytest.raises(AssertionError):
        assert first == _expected(("wrong",))


@pytest.mark.derivation_oracle
def test_native_frozen_semiderived_hand_answer(tmp_path, monkeypatch):
    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    case = materialize("semi", tmp_path / "frozen")
    expected = json.loads(
        (ROOT / "tests/fixtures/derivation_backends/expected.json").read_text()
    )["semi"]
    assert expected == [["a"]]
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
    with api.prepare_derivations(case["model"], case["population"], backend="pyrel") as snapshot:
        actual = snapshot.evaluate_result(fact_types=[case["head"]])
    assert actual == {
        "backend": "pyrel", "status": "ok", "reason": None,
        "extensions": [{
            "fact_type": case["head"], "status": "complete",
            "rows": [{"subject": row[0]} for row in expected],
        }],
    }


def test_incomplete_coverage_stays_unavailable(tmp_path, monkeypatch):
    model, population = _pair(tmp_path, rows=(), covers=("active",))
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(sys.executable))
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        actual = snapshot.evaluate_result(fact_types=["active", "upstream"])
    assert actual == {
        "backend": "pyrel", "status": "ok", "reason": None,
        "extensions": [
            {"fact_type": head, "status": "unavailable", "reason": "incomplete-coverage"}
            for head in ("active", "upstream")
        ],
    }


def _manual_plan(*, base_rows=(("a",),)):
    rule = {
        "body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
        "head": {"id": "$x"},
    }
    plan = Plan(
        ("active",),
        (Component(("active",), (Clause("active", 0, ("positive",), rule, rule),)),),
        {"active": (("id", "String"),)},
        {"enabled": _TypedRelation("enabled", (("id", "String"),), tuple(base_rows))},
    )
    document = {
        "version": 1, "model_id": "pyrel-manual",
        "object_types": [{"id": "item", "name": "Item", "kind": "value",
                          "primitive": "String"}],
        "fact_types": [
            {"id": "enabled", "reading": "{Item} enabled",
             "roles": [{"role_name": "id", "object_type": "item"}]},
            {"id": "active", "reading": "{Item} active",
             "roles": [{"role_name": "id", "object_type": "item"}],
             "derivation": "derived", "derivation_rule": rule},
        ],
    }
    return plan, {"model": json.dumps(document).encode(), "population": b"{}"}


def test_compile_selects_computed_relation_and_bounds_fanout():
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    assert projection.work_bound == 1
    assert projection.base == {"enabled": [["a"]]}
    assert "active_derived" in projection.source
    assert "select(*__gnd_vars)" in projection.source
    assert "claimed" not in projection.source
    large, _ = _manual_plan(base_rows=tuple((str(i),) for i in range(100_001)))
    with pytest.raises(BackendRefused, match="resource-limit"):
        compile_projection(large, documents)


def _response(request, *, rows=None):
    return {
        "schema": 1, "digest": request["digest"],
        "runtime": {"relationalai": "1.30.1", "duckdb": "1.5.5"},
        "heads": [{"id": "active", "roles": [["id", "String"]],
                   "rows": [["a"]] if rows is None else rows}],
        "intermediate_rows": 1,
    }


@pytest.mark.parametrize("fault,reason", [
    ("duplicate", "malformed-result"),
    ("partial", "malformed-result"),
    ("extra-head", "malformed-result"),
    ("missing-head", "malformed-result"),
    ("wrong-digest", "malformed-result"),
    ("column-order", "malformed-result"),
    ("wrong-cell", "malformed-result"),
    ("wrong-version", "malformed-result"),
    ("worker-malformed", "malformed-result"),
    ("worker-missing-runtime", "missing-runtime"),
    ("worker-resource-limit", "resource-limit"),
    ("cell-over", "resource-limit"),
    ("oversize", "resource-limit"),
    ("failed-exit", "execution-failure"),
    ("timeout", "timeout"),
])
def test_wire_faults_refuse_without_fallback(tmp_path, monkeypatch, fault, reason):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    seen = []

    def fake_run(argv, directory, env, timeout):
        seen.append((argv, directory, env, timeout))
        if fault == "timeout":
            return SimpleNamespace(status="timed-out", process_group_cleaned=True)
        request = json.loads(Path(argv[-2]).read_text())
        response = _response(request)
        if fault == "extra-head":
            response["heads"].append({"id": "extra", "roles": [], "rows": []})
        elif fault == "missing-head":
            response["heads"] = []
        elif fault == "wrong-digest":
            response["digest"] = "0" * 64
        elif fault == "column-order":
            response["heads"][0]["roles"] = [["other", "String"]]
        elif fault == "wrong-cell":
            response["heads"][0]["rows"] = [[7]]
        elif fault == "wrong-version":
            response["runtime"]["duckdb"] = "0"
        elif fault == "cell-over":
            response["heads"][0]["rows"] = [[str(index)] for index in range(100_001)]
        if fault.startswith("worker-"):
            response = {"error": fault.removeprefix("worker-")}
        raw = json.dumps(response).encode()
        if fault == "duplicate":
            raw = raw.replace(b'"schema": 1', b'"schema": 1, "schema": 1', 1)
        elif fault == "partial":
            raw = raw[:len(raw) // 2]
        elif fault == "oversize":
            raw = b" " * (8 * 1024 * 1024 + 1)
        Path(argv[-1]).write_bytes(raw)
        return SimpleNamespace(
            status="failed" if fault == "failed-exit" else "succeeded",
            process_group_cleaned=True,
        )

    monkeypatch.setattr(backend, "_run_worker", fake_run)
    with pytest.raises(BackendRefused) as caught:
        execute_projection(projection, plan, interpreter=sys.executable)
    assert caught.value.reason == reason
    assert seen and seen[0][0][1] == "-I"
    assert set(seen[0][2]) == {"PATH", "HOME", "TMPDIR", "RAI_BUILD_DIR"}
    assert not Path(seen[0][0][-2]).exists()
    assert not Path(seen[0][0][-1]).exists()


def test_unknown_interpreter_refuses_before_launch(monkeypatch):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    monkeypatch.setattr(backend, "_run_worker", lambda *args: pytest.fail("launched"))
    with pytest.raises(BackendRefused) as caught:
        execute_projection(projection, plan, interpreter="unknown")
    assert caught.value.reason == "missing-runtime"


@pytest.mark.derivation_oracle
def test_native_typed_cells_and_inert_names():
    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    roles = (("n", "Integer"), ("flag", "Boolean"), ("text", "String"))
    rule = {
        "body": [{"fact_type": "s-λ", "bind": {
            "n": "$n", "flag": "$flag", "text": "$text",
        }}],
        "head": {"n": "$n", "flag": "$flag", "text": "$text"},
    }
    value = (2**53 + 1, True, "line one\nλ, : \"quoted\"")
    plan = Plan(
        ("h-λ",),
        (Component(("h-λ",), (Clause("h-λ", 0, ("positive",), rule, rule),)),),
        {"h-λ": roles},
        {"s-λ": _TypedRelation("s-λ", roles, (value,))},
    )
    objects = [
        {"id": name, "name": name, "kind": "value", "primitive": primitive}
        for name, primitive in (("number", "Integer"), ("yesno", "Boolean"),
                                ("words", "String"))
    ]
    fields = [
        {"role_name": role, "object_type": obj}
        for role, obj in (("n", "number"), ("flag", "yesno"), ("text", "words"))
    ]
    document = {
        "version": 1, "model_id": "pyrel-c1-types",
        "object_types": objects,
        "fact_types": [
            {"id": "s-λ", "reading": "first\nsource", "roles": fields},
            {"id": "h-λ", "reading": "computed, not claimed", "roles": fields,
             "derivation": "derived", "derivation_rule": rule},
        ],
    }
    projection = compile_projection(plan, {
        "model": json.dumps(document).encode(), "population": b"{}",
    })
    actual = execute_projection(projection, plan, interpreter=NATIVE)
    assert actual["relations"] == {"h-λ": [list(value)]}


def test_worker_version_and_import_failures_are_distinct(monkeypatch):
    request = {
        "schema": 1, "runtime": worker.RUNTIME,
        "source": "def build(payload):\n    import missing_pyrel_test_module\n",
        "base": {}, "heads": [], "work_bound": 0,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    monkeypatch.setattr(worker.importlib.metadata, "version", lambda _name: "0")
    with pytest.raises(worker.MissingRuntime):
        worker.run(request)
    monkeypatch.setattr(
        worker.importlib.metadata, "version", lambda name: worker.RUNTIME[name]
    )
    with pytest.raises(ModuleNotFoundError, match="missing_pyrel_test_module"):
        worker.run(request)
    request["source"] = "def build(payload):\n    return {'h': [('not-an-integer',)]}\n"
    request["heads"] = [{"id": "h", "roles": [["value", "Integer"]]}]
    request["digest"] = hashlib.sha256(worker._encoded({
        key: value for key, value in request.items() if key != "digest"
    })).hexdigest()
    with pytest.raises(worker.MalformedResult, match="inexact integer"):
        worker.run(request)


def test_worker_emits_bounded_malformed_result(monkeypatch):
    captured = []

    def malformed(_request):
        raise worker.MalformedResult("bad computed row")

    monkeypatch.setattr(worker, "_read", lambda _path: {})
    monkeypatch.setattr(worker, "run", malformed)
    monkeypatch.setattr(worker.Path, "write_bytes", lambda _path, data: captured.append(data))
    monkeypatch.setattr(worker.sys, "argv", ["worker", "/input", "/output"])
    assert worker.main() == 0
    assert captured == [b'{"error":"malformed-result"}']


def test_integer_outside_signed_range_is_refused_before_launch():
    plan, documents = _manual_plan()
    base = _TypedRelation("enabled", (("id", "Integer"),), ((2**63,),))
    integer_plan = Plan(plan.heads, plan.components, plan.roles, {"enabled": base})
    with pytest.raises(BackendRefused) as caught:
        compile_projection(integer_plan, documents)
    assert caught.value.reason == "unsupported-feature"


def test_doubled_definitions_compile_within_phase_budget():
    import time

    plan, documents = _manual_plan()
    clause = plan.components[0].clauses[0]
    sizes = []
    for count in (32, 64):
        rule = {"head": clause.rule["head"], "clauses": [clause.rule] * count}
        clauses = tuple(
            Clause("active", index, ("positive",), clause.rule, rule)
            for index in range(count)
        )
        expanded = Plan(plan.heads, (Component(("active",), clauses),),
                        plan.roles, plan.base)
        start = time.monotonic()
        projection = compile_projection(expanded, documents)
        sizes.append(len(projection.source))
        assert time.monotonic() - start < 5
    assert sizes[1] > sizes[0]


def test_returned_cells_are_bounded_before_engine_work():
    plan, documents = _manual_plan(
        base_rows=tuple((str(index), str(index)) for index in range(50_001))
    )
    roles = (("id", "String"), ("other", "String"))
    source = _TypedRelation("enabled", roles, plan.base["enabled"].rows)
    rule = {
        "body": [{"fact_type": "enabled", "bind": {"id": "$x", "other": "$y"}}],
        "head": {"id": "$x", "other": "$y"},
    }
    expanded = Plan(
        plan.heads,
        (Component(("active",), (Clause("active", 0, ("positive",), rule, rule),)),),
        {"active": roles}, {"enabled": source},
    )
    document = json.loads(documents["model"])
    for fact in document["fact_types"]:
        fact["roles"].append({"role_name": "other", "object_type": "item"})
        if fact["id"] == "active":
            fact["derivation_rule"] = rule
    with pytest.raises(BackendRefused) as caught:
        compile_projection(expanded, {"model": json.dumps(document).encode()})
    assert caught.value.reason == "resource-limit"


def test_high_fanout_is_refused_before_small_projection():
    plan, documents = _manual_plan()
    body = [
        {"fact_type": name, "bind": {"id": "$x"}}
        for name in ("left", "right")
    ]
    rule = {"body": body, "head": {"id": "$x"}}
    clause = Clause("active", 0, ("positive",), rule, rule)
    rows = tuple((str(index),) for index in range(400))
    fanout = Plan(
        plan.heads, (Component(("active",), (clause,)),), plan.roles,
        {name: _TypedRelation(name, (("id", "String"),), rows)
         for name in ("left", "right")},
    )
    with pytest.raises(BackendRefused) as caught:
        compile_projection(fanout, documents)
    assert caught.value.reason == "resource-limit"


def test_generated_program_has_an_independent_byte_cap():
    plan, documents = _manual_plan()
    rule = {
        "body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
        "head": {"id": "λ" * 1_000_000},
    }
    enlarged = Plan(
        plan.heads,
        (Component(("active",), (Clause("active", 0, ("positive",), rule, rule),)),),
        plan.roles, plan.base,
    )
    with pytest.raises(BackendRefused) as caught:
        compile_projection(enlarged, documents)
    assert caught.value.reason == "resource-limit"


@pytest.mark.parametrize("fact_id", ["active_derived", "payload"])
def test_generated_namespace_collision_is_refused(fact_id):
    plan, documents = _manual_plan()
    document = json.loads(documents["model"])
    document["fact_types"].append({
        "id": fact_id, "reading": "extra source",
        "roles": [{"role_name": "id", "object_type": "item"}],
    })
    source = _TypedRelation(fact_id, (("id", "String"),), (("intruder",),))
    changed = Plan(plan.heads, plan.components, plan.roles, {**plan.base, fact_id: source})
    with pytest.raises(BackendRefused) as caught:
        compile_projection(changed, {"model": json.dumps(document).encode()})
    assert caught.value.reason == "unsupported-feature"


@pytest.mark.parametrize("change", ["float", "aggregate", "membership"])
def test_unproved_rule_forms_are_refused(change):
    plan, documents = _manual_plan()
    rule = dict(plan.components[0].clauses[0].rule)
    if change == "float":
        rule["head"] = {"id": 1.25}
    elif change == "aggregate":
        rule["aggregate"] = {"fn": "sum", "of": "$x", "over": [], "as": "$n"}
    else:
        rule["where"] = [{"left": "$x", "operator": "in", "right": ["a"]}]
    clause = Clause("active", 0, ("positive",), rule, rule)
    changed = Plan(plan.heads, (Component(("active",), (clause,)),), plan.roles, plan.base)
    with pytest.raises(BackendRefused) as caught:
        compile_projection(changed, documents)
    assert caught.value.reason == "unsupported-feature"


@pytest.mark.parametrize("change,reason", [
    ("recursive", "unsupported-feature"),
    ("multi-head", "unsupported-feature"),
    ("heads", "resource-limit"),
    ("clauses", "resource-limit"),
])
def test_structural_limits_refuse_before_lowering(monkeypatch, change, reason):
    plan, documents = _manual_plan()
    component = plan.components[0]
    if change == "recursive":
        clause = component.clauses[0]
        component = Component(component.heads, (
            Clause(clause.head, clause.index, ("recursive",), clause.rule, clause.source_rule),
        ))
    elif change == "multi-head":
        component = Component(("active", "other"), component.clauses)
    elif change == "heads":
        monkeypatch.setattr(backend, "MAX_HEADS", 0)
    else:
        monkeypatch.setattr(backend, "MAX_CLAUSES", 0)
    changed = Plan(plan.heads, (component,), plan.roles, plan.base)
    with pytest.raises(BackendRefused) as caught:
        compile_projection(changed, documents)
    assert caught.value.reason == reason


def test_digest_is_included_in_request_byte_limit(monkeypatch):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    unsigned = {
        "schema": 1, "runtime": backend.RUNTIME, "source": projection.source,
        "base": projection.base, "heads": projection.heads,
        "work_bound": projection.work_bound,
    }
    monkeypatch.setattr(backend, "MAX_OUTPUT_BYTES", len(backend._json_bytes(unsigned)) + 32)
    projection = backend.Projection(
        projection.source, {"enabled": [["x" * 32]]},
        projection.heads, projection.work_bound,
    )
    monkeypatch.setattr(backend, "_run_worker", lambda *args: pytest.fail("launched"))
    with pytest.raises(BackendRefused) as caught:
        execute_projection(projection, plan, interpreter=sys.executable)
    assert caught.value.reason == "resource-limit"


def test_stalled_worker_process_group_is_reaped(tmp_path):
    env = {
        "PATH": backend.os.defpath, "HOME": str(tmp_path),
        "TMPDIR": str(tmp_path), "RAI_BUILD_DIR": str(tmp_path / "build"),
    }
    result = backend._run_worker(
        (sys.executable, "-I", "-c", "import time; time.sleep(10)"),
        str(tmp_path), env, 0.5,
    )
    assert result.status == "timed-out"
    assert result.spawned
    assert result.process_group_cleaned


def test_worker_bounded_read_and_duplicate_rejection(tmp_path, monkeypatch):
    path = tmp_path / "input.json"
    path.write_bytes(b'{"base":{"source":1,"source":2}}')
    with pytest.raises(ValueError, match="duplicate"):
        worker._read(path)
    monkeypatch.setattr(worker, "MAX_BYTES", 12)
    with pytest.raises(worker.ResourceLimit):
        worker._read(path)


@pytest.mark.parametrize("fault,expected", [
    ("missing-runtime", b'{"error":"missing-runtime"}'),
    ("resource-limit", b'{"error":"resource-limit"}'),
])
def test_worker_main_emits_typed_error_envelopes(tmp_path, monkeypatch, fault, expected):
    captured = []
    monkeypatch.setattr(worker, "_read", lambda _path: {})
    failure = worker.MissingRuntime if fault == "missing-runtime" else worker.ResourceLimit

    def fail(_request):
        raise failure

    monkeypatch.setattr(worker, "run", fail)
    monkeypatch.setattr(worker.Path, "write_bytes", lambda _path, data: captured.append(data))
    monkeypatch.setattr(worker.sys, "argv", ["worker", str(tmp_path / "in"), str(tmp_path / "out")])
    assert worker.main() == 0
    assert captured == [expected]


def test_supports_uses_normalized_aggregate():
    plan, _documents = _manual_plan()
    clause = plan.components[0].clauses[0]
    adapter = PyRelAdapter(sys.executable)
    assert adapter.supports("positive", clause)
    assert not adapter.supports("recursive", clause)
    for function, admitted in (("count", True), ("sum", False)):
        source = {**clause.rule, "aggregate": {
            "fn": function, "of": "$x", "over": [], "as": "$n",
        }}
        selected = Clause("active", 0, ("aggregate",), clause.rule, source)
        assert adapter.supports("aggregate", selected) is admitted


@pytest.mark.parametrize("kind", ["negation", "filter", "aggregate"])
def test_admitted_rule_forms_compile_through_shared_lowering(kind):
    plan, documents = _manual_plan()
    rule = dict(plan.components[0].clauses[0].rule)
    if kind == "negation":
        rule["negate"] = [{"fact_type": "enabled", "bind": {"id": "$x"}}]
        marker = "not_("
    elif kind == "filter":
        rule["where"] = [{"left": "$x", "operator": "=", "right": "a"}]
        marker = " == "
    else:
        rule["head"] = {"id": "$x", "n": "$n"}
        rule["aggregate"] = {"fn": "count", "of": "$x", "over": [], "as": "$n"}
        marker = "aggregates.count("
        document = json.loads(documents["model"])
        document["object_types"].append({
            "id": "number", "name": "Number", "kind": "value", "primitive": "Integer",
        })
        document["fact_types"][1]["roles"].append({
            "role_name": "n", "object_type": "number",
        })
        document["fact_types"][1]["derivation_rule"] = rule
        documents = {"model": json.dumps(document).encode()}
    clause = Clause("active", 0, (kind,), rule, rule)
    roles = (
        {"active": (("id", "String"), ("n", "Integer"))}
        if kind == "aggregate" else plan.roles
    )
    changed = Plan(plan.heads, (Component(("active",), (clause,)),), roles, plan.base)
    assert PyRelAdapter(sys.executable).supports(kind, clause)
    projection = compile_projection(changed, documents)
    assert marker in projection.source
