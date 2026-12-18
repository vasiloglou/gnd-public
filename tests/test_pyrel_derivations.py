"""C1: computed rows from the private isolated PyRel projection."""
from __future__ import annotations

import ast
import asyncio
import hashlib
import json
import subprocess
import sys
import time
from pathlib import Path
from types import SimpleNamespace

import pytest

from gnd import api
from gnd import derivation_backend_process as dispatch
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
NATIVE = ROOT / "tutorials/runtimes/.venv-pyrel-250/bin/python"
OLD_NATIVE = ROOT / "tutorials/runtimes/.venv/bin/python"


class _StallingCompiler(PyRelAdapter):
    def compile(self, plan, documents):
        time.sleep(2)
        return super().compile(plan, documents)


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
    config = next(
        node for node in ast.walk(ast.parse(compiled.source))
        if isinstance(node, ast.Call)
        and isinstance(node.func, ast.Name) and node.func.id == "Config"
    )
    assert {keyword.arg: ast.literal_eval(keyword.value) for keyword in config.keywords} == {
        "connections": {"local": {"type": "duckdb", "path": ":memory:"}},
        "default_connection": "local",
        "deployment": {
            "identity": {"internal_schema": "gnd_internal"},
            "public_schema": "gnd_projection",
            "auto_deploy": True,
        },
    }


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
def test_native_candidate_pin_is_installed():
    assert NATIVE.is_file(), "PyRel 2.5 interpreter is required in native lane"
    actual = subprocess.run(
        [str(NATIVE), "-I", "-c",
         ("import importlib.metadata as m, json; "
          "print(json.dumps({p: m.version(p) for p in ('relationalai', 'duckdb')}))")],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    assert json.loads(actual.stdout) == {
        "relationalai": "2.5.0", "duckdb": "1.5.6",
    }


@pytest.mark.derivation_oracle
def test_native_old_tutorial_pin_refuses_without_fallback(tmp_path, monkeypatch):
    assert OLD_NATIVE.is_file(), "historical tutorial interpreter is required in native lane"
    actual = subprocess.run(
        [str(OLD_NATIVE), "-I", "-c",
         ("import importlib.metadata as m, json; "
          "print(json.dumps({p: m.version(p) for p in ('relationalai', 'duckdb')}))")],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    assert json.loads(actual.stdout) == {
        "relationalai": "1.30.1", "duckdb": "1.5.5",
    }
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    request = {
        "schema": 1, "runtime": worker.RUNTIME, "source": projection.source,
        "base": projection.base, "heads": projection.heads,
        "work_bound": projection.work_bound,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    input_path = tmp_path / "old-pair-input.json"
    output_path = tmp_path / "old-pair-output.json"
    input_path.write_bytes(worker._encoded(request))
    subprocess.run(
        [str(OLD_NATIVE), "-I", str(backend.WORKER), str(input_path), str(output_path)],
        cwd=tmp_path, capture_output=True, check=True, timeout=5,
    )
    assert json.loads(output_path.read_text()) == {"error": "missing-runtime"}

    model, population = _pair(tmp_path, rows=("a",), claim="wrong")
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(OLD_NATIVE))
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        answer = snapshot.evaluate_result(fact_types=["active"])
    assert answer == {
        "backend": "pyrel", "status": "refused",
        "reason": "execution-failure", "extensions": [],
    }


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


def test_tagged_json_compiles_without_yaml_parser(monkeypatch):
    plan, documents = _manual_plan()
    documents["model_format"] = ".json"

    def refuse_yaml(_text):
        raise AssertionError("tagged JSON must not reach the YAML parser")

    monkeypatch.setattr(backend, "_parse_document", refuse_yaml)
    assert compile_projection(plan, documents).base == {"enabled": [["a"]]}


def test_yaml_and_untagged_models_still_compile():
    from io import StringIO

    from ruamel.yaml import YAML

    plan, documents = _manual_plan()
    stream = StringIO()
    YAML().dump(json.loads(documents["model"]), stream)
    yaml_bytes = stream.getvalue().encode()
    assert b"object_types:" in yaml_bytes

    for format_tag in (".yaml", None):
        source = {**documents, "model": yaml_bytes}
        if format_tag is not None:
            source["model_format"] = format_tag
        assert compile_projection(plan, source).base == {"enabled": [["a"]]}

    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(plan, {**documents, "model": yaml_bytes, "model_format": ".json"})


def test_tagged_json_refuses_malformed_and_nonfinite_model():
    plan, documents = _manual_plan()
    raw = documents["model"]
    invalid = (
        raw[:-1] + b', "model_id": "duplicate"}',
        raw[:-1] + b', "unused_metadata": NaN}',
        raw + b" trailing",
        b"[]",
    )
    for candidate in invalid:
        with pytest.raises(BackendRefused, match="unsupported-feature"):
            compile_projection(
                plan, {**documents, "model": candidate, "model_format": ".json"}
            )


def test_tagged_json_preserves_unused_metadata_limits():
    plan, documents = _manual_plan()
    model = json.loads(documents["model"])

    model["unused_metadata"] = 1 << 4096
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(
            plan, {**documents, "model": json.dumps(model).encode(), "model_format": ".json"}
        )

    nested = 0
    for _ in range(65):
        nested = [nested]
    model["unused_metadata"] = nested
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(
            plan, {**documents, "model": json.dumps(model).encode(), "model_format": ".json"}
        )

    model["unused_metadata"] = [0] * 1_000_000
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(
            plan, {**documents, "model": json.dumps(model).encode(), "model_format": ".json"}
        )


def test_compiler_groups_matching_primitive_signatures_without_losing_heads():
    plan, documents = _manual_plan()
    model = json.loads(documents["model"])
    renamed = {
        "id": "renamed", "reading": "{Item} renamed",
        "roles": [{"role_name": "other", "object_type": "item"}],
        "derivation": "derived",
        "derivation_rule": {
            "body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
            "head": {"other": "$x"},
        },
    }
    model["fact_types"].append(renamed)
    rule = renamed["derivation_rule"]
    plan = Plan(
        ("active", "renamed"),
        (*plan.components, Component(
            ("renamed",), (Clause("renamed", 0, ("positive",), rule, rule),),
        )),
        {**plan.roles, "renamed": (("other", "String"),)},
        plan.base,
    )
    projection = compile_projection(plan, {
        **documents, "model": json.dumps(model).encode(),
    })
    assert projection.source.count(".select(*__gnd_vars).to_df()") == 1
    assert "active_derived" in projection.source
    assert "renamed_derived" in projection.source
    assert projection.heads == [
        {"id": "active", "roles": [["id", "String"]]},
        {"id": "renamed", "roles": [["other", "String"]]},
    ]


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
        "runtime": {"relationalai": "2.5.0", "duckdb": "1.5.6"},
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
    ("old-version", "malformed-result"),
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
            return SimpleNamespace(status="timed-out", spawned=True, process_group_cleaned=True)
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
        elif fault == "old-version":
            response["runtime"] = {"relationalai": "1.30.1", "duckdb": "1.5.5"}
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
            spawned=True, process_group_cleaned=True,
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


@pytest.mark.parametrize("installed", [
    {"relationalai": "1.30.1", "duckdb": "1.5.5"},
    {"relationalai": "2.5.0", "duckdb": "1.5.5"},
    {"relationalai": "1.30.1", "duckdb": "1.5.6"},
])
def test_worker_rejects_version_mismatch_before_generated_code(monkeypatch, installed):
    request = {
        "schema": 1, "runtime": worker.RUNTIME,
        "source": "raise AssertionError('generated code ran')\n",
        "base": {}, "heads": [], "work_bound": 0,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    monkeypatch.setattr(worker.importlib.metadata, "version", installed.__getitem__)
    with pytest.raises(worker.MissingRuntime):
        worker.run(request)


def test_worker_rejects_old_requested_pair_before_lookup(monkeypatch):
    request = {
        "schema": 1, "runtime": {"relationalai": "1.30.1", "duckdb": "1.5.5"},
        "source": "raise AssertionError('generated code ran')\n",
        "base": {}, "heads": [], "work_bound": 0,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    monkeypatch.setattr(
        worker.importlib.metadata, "version",
        lambda _name: pytest.fail("distribution lookup preceded request refusal"),
    )
    with pytest.raises(ValueError, match="runtime request"):
        worker.run(request)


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


@pytest.mark.parametrize(
    "change", ["float", "aggregate", "membership", "domain", "computed-operand", "rounding"]
)
def test_unproved_rule_forms_are_refused(change):
    plan, documents = _manual_plan()
    rule = dict(plan.components[0].clauses[0].rule)
    if change == "float":
        rule["head"] = {"id": 1.25}
    elif change == "aggregate":
        rule["aggregate"] = {"fn": "sum", "of": "$x", "over": [], "as": "$n"}
    elif change == "membership":
        rule["where"] = [{"left": "$x", "operator": "in", "right": ["a"]}]
    elif change == "domain":
        rule["aggregate"] = {
            "fn": "count", "of": "$x", "over": [], "as": "$n",
            "domain": {"fact_type": "enabled", "bind": {"id": "$x"}},
        }
    elif change == "computed-operand":
        rule["aggregate"] = {
            "fn": "count", "of": {"fn": "add", "args": ["$x", 1]},
            "over": [], "as": "$n",
        }
    else:
        rule["head"] = {"id": {"fn": "div", "args": [1, 2]}}
    clause = Clause("active", 0, ("positive",), rule, rule)
    changed = Plan(plan.heads, (Component(("active",), (clause,)),), plan.roles, plan.base)
    if change != "aggregate":
        assert not PyRelAdapter(sys.executable).supports("positive", clause)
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


def test_exited_leader_eperm_probe_is_reaped(tmp_path, monkeypatch):
    env = {
        "PATH": backend.os.defpath, "HOME": str(tmp_path),
        "TMPDIR": str(tmp_path), "RAI_BUILD_DIR": str(tmp_path / "build"),
    }
    real_killpg = backend.os.killpg
    probes = []

    def transient_eperm(pgid, signal_number):
        if signal_number == 0 and not probes:
            probes.append(pgid)
            raise PermissionError(1, "leader not yet reaped")
        return real_killpg(pgid, signal_number)

    monkeypatch.setattr(backend.os, "killpg", transient_eperm)
    result = backend._run_worker(
        (sys.executable, "-I", "-c", "pass"), str(tmp_path), env, 1.0,
    )
    assert probes and result.status == "succeeded"
    assert result.process_group_cleaned


@pytest.mark.parametrize("stall_at_start", [True, False])
def test_direct_parent_timeout_reaps_worker_and_next_call_is_clean(
    tmp_path, monkeypatch, stall_at_start,
):
    plan, documents = _manual_plan()
    started = tmp_path / "started"
    late = tmp_path / "late"
    slow = tmp_path / "slow.py"
    slow.write_text(
        "import os, time\n"
        + ("time.sleep(0.8)\n" if stall_at_start else "")
        + f"open({str(started)!r}, 'w').write(os.getcwd())\n"
        + ("" if stall_at_start else "time.sleep(0.8)\n")
        + f"open({str(late)!r}, 'w').write('late')\n"
    )
    private_dirs = []
    real_run = backend._run_worker

    def observed_run(argv, directory, env, timeout):
        private_dirs.append(directory)
        return real_run(argv, directory, env, timeout)

    monkeypatch.setattr(backend, "_run_worker", observed_run)
    monkeypatch.setattr(
        dispatch, "_compile_pyrel_bounded",
        lambda *_args: compile_projection(plan, documents),
    )
    monkeypatch.setattr(backend, "WORKER", slow)
    adapter = PyRelAdapter(sys.executable)
    before = time.monotonic()
    with pytest.raises(BackendRefused) as caught:
        dispatch.execute(adapter, plan, documents, "pyrel", deadline=0.3)
    assert caught.value.reason == "timeout"
    assert time.monotonic() - before < 1.5
    assert private_dirs and not Path(private_dirs[0]).exists()
    if not stall_at_start:
        assert started.exists()
    time.sleep(0.8)
    assert not late.exists()

    fast = tmp_path / "fast.py"
    fast.write_text(
        "import json, sys\n"
        "request = json.load(open(sys.argv[1]))\n"
        "head = request['heads'][0]\n"
        "response = {'schema': 1, 'digest': request['digest'], "
        "'runtime': request['runtime'], 'heads': "
        "[{'id': head['id'], 'roles': head['roles'], 'rows': [['a']]}], "
        "'intermediate_rows': request['work_bound']}\n"
        "json.dump(response, open(sys.argv[2], 'w'))\n"
    )
    monkeypatch.setattr(backend, "WORKER", fast)

    async def in_running_loop():
        return dispatch.execute(adapter, plan, documents, "pyrel", deadline=1.0)

    result = asyncio.run(in_running_loop())
    assert set(result) == {"active"}
    assert result["active"].roles == (("id", "String"),)
    assert result["active"].rows == (("a",),)


def test_deadline_boundary_includes_decode_and_validation(monkeypatch):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    clock = [10.0]
    monkeypatch.setattr(
        backend, "time", SimpleNamespace(monotonic=lambda: clock[0]),
    )

    def fake_run(argv, _directory, _env, remaining):
        assert remaining == 5.0
        request = json.loads(Path(argv[-2]).read_text())
        Path(argv[-1]).write_text(json.dumps(_response(request)))
        clock[0] = target
        return SimpleNamespace(status="succeeded", process_group_cleaned=True)

    monkeypatch.setattr(backend, "_run_worker", fake_run)
    for target, reason in ((15.0 - 1e-6, None), (15.0, "timeout")):
        clock[0] = 10.0
        if reason is None:
            assert execute_projection(
                projection, plan, interpreter=sys.executable,
            )["relations"] == {"active": [["a"]]}
        else:
            with pytest.raises(BackendRefused) as caught:
                execute_projection(projection, plan, interpreter=sys.executable)
            assert caught.value.reason == reason


def test_exited_root_cannot_orphan_group_or_stop_unrelated_process(tmp_path, monkeypatch):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    late = tmp_path / "late"
    child_code = (
        "import time; from pathlib import Path; time.sleep(0.7); "
        f"Path({str(late)!r}).write_text('late')"
    )
    script = tmp_path / "root.py"
    script.write_text(
        "import json, subprocess, sys\n"
        "request = json.load(open(sys.argv[1]))\n"
        "head = request['heads'][0]\n"
        "response = {'schema': 1, 'digest': request['digest'], "
        "'runtime': request['runtime'], 'heads': "
        "[{'id': head['id'], 'roles': head['roles'], 'rows': [['a']]}], "
        "'intermediate_rows': request['work_bound']}\n"
        "json.dump(response, open(sys.argv[2], 'w'))\n"
        f"subprocess.Popen([sys.executable, '-I', '-c', {child_code!r}])\n"
    )
    private_dirs = []
    real_run = backend._run_worker

    def observed_run(argv, directory, env, timeout):
        private_dirs.append(directory)
        return real_run(argv, directory, env, timeout)

    monkeypatch.setattr(backend, "WORKER", script)
    monkeypatch.setattr(backend, "_run_worker", observed_run)
    unrelated = subprocess.Popen(
        [sys.executable, "-I", "-c", "import time; time.sleep(2)"],
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    try:
        with pytest.raises(BackendRefused) as caught:
            execute_projection(projection, plan, interpreter=sys.executable, deadline=time.monotonic() + 1.2)
        assert caught.value.reason == "execution-failure"
        assert private_dirs and not Path(private_dirs[0]).exists()
        assert unrelated.poll() is None
        time.sleep(0.8)
        assert not late.exists()
    finally:
        unrelated.terminate()
        unrelated.wait(timeout=2)


def test_parent_deadline_covers_compilation_and_closes_adapter(monkeypatch):
    plan, documents = _manual_plan()
    adapter = PyRelAdapter(sys.executable)
    clock = [10.0]
    closed = []

    def slow_compile(_adapter, _plan, _documents, _backend, _end):
        clock[0] = 15.0
        return compile_projection(plan, documents)

    monkeypatch.setattr(dispatch, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(dispatch, "_compile_pyrel_bounded", slow_compile)
    monkeypatch.setattr(adapter, "close", lambda: closed.append(True))
    with pytest.raises(BackendRefused) as caught:
        dispatch.execute(adapter, plan, documents, "pyrel", deadline=5.0)
    assert caught.value.reason == "timeout"
    assert closed == [True]


def test_stalled_compiler_is_interrupted_before_native_launch(tmp_path):
    plan, documents = _manual_plan()
    adapter = _StallingCompiler(sys.executable)
    started = time.monotonic()
    with pytest.raises(BackendRefused) as caught:
        dispatch.execute(adapter, plan, documents, "pyrel", deadline=0.3)
    assert caught.value.reason == "timeout"
    assert time.monotonic() - started < 1.5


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
    for function, admitted in (("count", True), ("sum", True), ("min", True), ("max", True)):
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


def _fragment_pair(tmp_path, *, empty=False, edges=None):
    """One model shared by the hand-answer and Python/native controls."""
    tmp_path.mkdir(parents=True, exist_ok=True)
    edges = [("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")] if edges is None else edges

    def role(name, kind="node"):
        return {"role_name": name, "object_type": kind}

    def atom(name, **bind):
        return {"fact_type": name, "bind": bind}

    def fact(name, roles, rule=None):
        reading = " ".join(
            f"{{{field['object_type'].title()}:{field['role_name']}}}"
            for field in roles
        ) + f" {name}"
        item = {"id": name, "reading": reading, "roles": roles}
        if rule is not None:
            item.update(derivation="derived", derivation_rule=rule)
        return item

    facts = [
        fact("seed", [role("id")]),
        fact("chosen", [role("id")]),
        fact("blocked", [role("id")]),
        fact("link", [role("source"), role("target")]),
        fact("sample", [role("group"), role("id")]),
        fact("count_sample", [role("group"), role("id")]),
        fact("path", [role("id"), role("route")]),
        fact("worth", [role("id"), role("value", "integer")]),
        fact("edge", [role("start"), role("end")]),
        fact("selected", [role("dest")], {
            "body": [atom("link", source="$x", target="$y"), atom("chosen", id="$x")],
            "head": {"dest": "$y"},
        }),
        fact("either", [role("id")], {
            "clauses": [
                {"body": [atom("seed", id="$x")], "head": {"id": "$x"}},
                {"body": [atom("chosen", id="$x")], "head": {"id": "$x"}},
            ],
        }),
        fact("allowed", [role("id")], {
            "body": [atom("seed", id="$x")],
            "negate": [atom("blocked", id="$x")], "head": {"id": "$x"},
        }),
        fact("large", [role("id")], {
            "body": [atom("worth", id="$x", value="$v")],
            "where": [{"left": "$v", "operator": ">=", "right": 7}],
            "head": {"id": "$x"},
        }),
        fact("tally", [role("group"), role("n", "integer")], {
            "body": [atom("count_sample", group="$g", id="$i"),
                     atom("path", id="$i", route="$route"),
                     atom("worth", id="$i", value="$v")],
            "aggregate": {"fn": "count", "of": "$v", "over": ["$i"], "as": "$n"},
            "where": [{"left": "$n", "operator": "=", "right": 2}],
            "head": {"group": "$g", "n": "$n"},
        }),
        *[
            fact(name, [role("group"), role("n", "integer")], {
                "body": [atom("sample", group="$g", id="$i"),
                         atom("worth", id="$i", value="$v")],
                "aggregate": {"fn": fn, "of": "$v", "over": ["$i"], "as": "$n"},
                "head": {"group": "$g", "n": "$n"},
            })
            for name, fn in (("total", "sum"), ("minimum", "min"), ("maximum", "max"))
        ],
        fact("reach", [role("origin"), role("destination")], {
            "clauses": [
                {"body": [atom("edge", start="$a", end="$z")],
                 "head": {"origin": "$a", "destination": "$z"}},
                {"body": [atom("edge", start="$a", end="$m"),
                          atom("reach", origin="$m", destination="$z")],
                 "head": {"origin": "$a", "destination": "$z"}},
            ],
        }),
    ]
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    model.write_text(json.dumps({
        "version": 1, "model_id": "pyrel-c2",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"},
        ],
        "fact_types": facts,
    }))
    rows = {
        "seed": [{"id": "a"}, {"id": "b"}],
        "chosen": [{"id": "a"}],
        "blocked": [{"id": "b"}],
        "link": [{"source": "a", "target": "x"}, {"source": "b", "target": "y"}],
        "sample": [{"group": "g", "id": name} for name in ("i1", "i2", "i3")],
        "count_sample": [{"group": group, "id": name}
                         for group, name in (("g", "i1"), ("g", "i2"), ("h", "i1"))],
        "path": [{"id": name, "route": route}
                 for name, route in (("i1", "p1"), ("i1", "p2"), ("i2", "p3"))],
        "worth": [{"id": name, "value": value}
                  for name, value in (("i1", 7), ("i2", 7), ("i3", 9))],
        "edge": [{"start": left, "end": right} for left, right in edges],
    }
    if empty:
        rows = {name: [] for name in rows}
    population.write_text(json.dumps({
        "format_version": 2,
        "population": {"model": model.name, "model_id": "pyrel-c2",
                       "source": "fixture", "covers": list(rows)},
        "facts": rows,
    }))
    return model, population


def _copied_edge_pair(tmp_path, *, derivation, edges, alternate=False):
    model, population = _fragment_pair(tmp_path, edges=edges)
    document = json.loads(model.read_text())
    edge = next(fact for fact in document["fact_types"] if fact["id"] == "edge")
    arc = {**edge, "id": "arc", "reading": edge["reading"].replace("edge", "arc")}
    edge["derivation"] = derivation
    edge["derivation_rule"] = {
        "body": [{"fact_type": "arc", "bind": {"start": "$a", "end": "$z"}}],
        "head": {"start": "$a", "end": "$z"},
    }
    document["fact_types"].append(arc)
    if alternate:
        reach = next(fact for fact in document["fact_types"] if fact["id"] == "reach")
        reach["derivation_rule"]["clauses"] = [
            {
                "body": [{"fact_type": "edge", "bind": {"start": "$x", "end": "$z"}}],
                "head": {"origin": "$x", "destination": "$z"},
            },
            {
                "body": [
                    {"fact_type": "reach",
                     "bind": {"origin": "$x", "destination": "$m"}},
                    {"fact_type": "edge",
                     "bind": {"start": "$m", "end": "$z"}},
                ],
                "head": {"origin": "$x", "destination": "$z"},
            },
        ]
    model.write_text(json.dumps(document))

    data = json.loads(population.read_text())
    data["facts"]["arc"] = data["facts"]["edge"]
    data["population"]["covers"].append("arc")
    if derivation == "derived":
        del data["facts"]["edge"]
        data["population"]["covers"].remove("edge")
    elif edges:
        # The claim overlaps the copy, but does not prove its asserted origin.
        data["facts"]["edge"] = [data["facts"]["arc"][0]]
    population.write_text(json.dumps(data))
    return model, population


def _recursive_plan(model, population, *, include_copy=False):
    document = json.loads(model.read_text())
    source = next(fact["derivation_rule"] for fact in document["fact_types"]
                  if fact["id"] == "reach")
    clauses = tuple(
        Clause("reach", index, ("positive", "recursive"), part, source)
        for index, part in enumerate(source["clauses"])
    )
    edge_roles = (("start", "String"), ("end", "String"))
    reach_roles = (("origin", "String"), ("destination", "String"))
    data = json.loads(population.read_text())["facts"]
    base = {
        "edge": _TypedRelation(
            "edge", edge_roles,
            tuple((row["start"], row["end"]) for row in data.get("edge", ())),
        ),
    }
    if "arc" in data:
        base["arc"] = _TypedRelation(
            "arc", edge_roles,
            tuple((row["start"], row["end"]) for row in data["arc"]),
        )
    roles = {"reach": reach_roles}
    if include_copy:
        roles["edge"] = edge_roles
    return Plan(
        ("reach",), (Component(("reach",), clauses),), roles, base,
    )


def _native_and_python(model, population, heads, monkeypatch):
    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        native = snapshot.evaluate_result(fact_types=heads)
    with api.prepare_derivations(model, population) as snapshot:
        reference = snapshot.evaluate_result(fact_types=heads)
    assert native["status"] == "ok", native
    assert native["extensions"] == reference["extensions"]
    return native["extensions"]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("empty", [False, True], ids=["populated", "empty-typed"])
def test_native_distinct_over_count_through_both_apis(tmp_path, monkeypatch, empty):
    model, population = _fragment_pair(tmp_path, empty=empty)
    source = json.loads(model.read_text())
    facts = json.loads(population.read_text())["facts"]
    if not empty:
        proofs = [
            (sample["group"], sample["id"], path["route"], worth["value"])
            for sample in facts["count_sample"]
            for path in facts["path"] if path["id"] == sample["id"]
            for worth in facts["worth"] if worth["id"] == sample["id"]
        ]
        assert [proof for proof in proofs if proof[0] == "g"] == [
            ("g", "i1", "p1", 7), ("g", "i1", "p2", 7), ("g", "i2", "p3", 7),
        ]
        assert [proof for proof in proofs if proof[0] == "h"] == [
            ("h", "i1", "p1", 7), ("h", "i1", "p2", 7),
        ]
    rule = next(fact["derivation_rule"] for fact in source["fact_types"]
                if fact["id"] == "tally")
    base = {
        name: _TypedRelation(name, roles, tuple(
            tuple(row[role] for role, _ in roles) for row in facts[name]
        ))
        for name, roles in {
            "count_sample": (("group", "String"), ("id", "String")),
            "path": (("id", "String"), ("route", "String")),
            "worth": (("id", "String"), ("value", "Integer")),
        }.items()
    }
    plan = Plan(
        ("tally",),
        (Component(("tally",), (Clause("tally", 0, ("positive", "aggregate", "filter"),
                                      rule, rule),)),),
        {"tally": (("group", "String"), ("n", "Integer"))}, base,
    )
    projection = compile_projection(plan, {"model": model.read_bytes()})
    expected_rows = [] if empty else [["g", 2]]
    assert execute_projection(projection, plan, interpreter=NATIVE)["relations"] == {
        "tally": expected_rows,
    }
    assert _native_and_python(model, population, ["tally"], monkeypatch) == [{
        "fact_type": "tally", "status": "complete",
        "rows": [] if empty else [{"group": "g", "n": 2}],
    }]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("case", ["populated", "one-empty", "empty-typed"])
def test_native_tagged_selection_keeps_renamed_joins_and_independent_empty_heads(
    tmp_path, monkeypatch, case,
):
    model, population = _fragment_pair(tmp_path, empty=case == "empty-typed")
    if case == "one-empty":
        document = json.loads(population.read_text())
        document["facts"]["link"] = []
        population.write_text(json.dumps(document))
    heads = ["selected", "either", "allowed", "large"]
    actual = _native_and_python(model, population, heads, monkeypatch)
    assert [item["fact_type"] for item in actual] == heads
    expected = {
        "selected": [{"dest": "x"}],
        "either": [{"id": "a"}, {"id": "b"}],
        "allowed": [{"id": "a"}],
        "large": [{"id": "i1"}, {"id": "i2"}, {"id": "i3"}],
    }
    for item in actual:
        assert item["status"] == "complete"
        rows = expected[item["fact_type"]]
        if case == "empty-typed" or (case == "one-empty" and item["fact_type"] == "selected"):
            rows = []
        assert sorted(item["rows"], key=lambda row: json.dumps(row, sort_keys=True)) == (
            sorted(rows, key=lambda row: json.dumps(row, sort_keys=True))
        )


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("empty", [False, True], ids=["populated", "empty-typed"])
def test_native_mandatory_nonrecursive_fragment(tmp_path, monkeypatch, empty):
    model, population = _fragment_pair(tmp_path, empty=empty)
    batches = [
        ["selected", "either", "allowed", "large"],
        ["tally", "total", "minimum", "maximum"],
    ]
    actual = [
        item for heads in batches
        for item in _native_and_python(model, population, heads, monkeypatch)
    ]
    expected = {
        "selected": [{"dest": "x"}],
        "either": [{"id": "a"}, {"id": "b"}],
        "allowed": [{"id": "a"}],
        "large": [{"id": "i1"}, {"id": "i2"}, {"id": "i3"}],
        "tally": [{"group": "g", "n": 2}],
        "total": [{"group": "g", "n": 23}],
        "minimum": [{"group": "g", "n": 7}],
        "maximum": [{"group": "g", "n": 9}],
    }
    for item in actual:
        assert item["status"] == "complete"
        assert sorted(item["rows"], key=lambda row: json.dumps(row, sort_keys=True)) == (
            [] if empty else sorted(expected[item["fact_type"]],
                                    key=lambda row: json.dumps(row, sort_keys=True))
        )


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("extra,expected", [
    ([], {"a": "bcde", "b": "cde", "c": "de", "d": "e"}),
    ([("e", "c")], {"a": "bcde", "b": "cde", "c": "cde", "d": "cde", "e": "cde"}),
], ids=["four-edge-four-hop", "cycle"])
def test_native_linear_transitive_closure(tmp_path, monkeypatch, extra, expected):
    model, population = _fragment_pair(
        tmp_path, edges=[("a", "b"), ("b", "c"), ("c", "d"), ("d", "e"), *extra]
    )
    actual = _native_and_python(model, population, ["reach"], monkeypatch)
    assert actual == [{
        "fact_type": "reach", "status": "complete",
        "rows": sorted(
            ({"origin": start, "destination": end}
             for start, ends in expected.items() for end in ends),
            key=lambda row: (row["origin"], row["destination"]),
        ),
    }]
    assert {"origin": "a", "destination": "e"} in actual[0]["rows"]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("direction,renamed", [
    ("right", False), ("left", True), ("right", True),
], ids=["right-linear", "renamed-left-linear", "renamed-right-linear"])
def test_native_equivalent_linear_closures(tmp_path, monkeypatch, direction, renamed):
    model, population = _fragment_pair(
        tmp_path, edges=[("a", "b"), ("b", "c"), ("c", "d"), ("d", "e")]
    )
    document = json.loads(model.read_text())
    rule = next(fact["derivation_rule"] for fact in document["fact_types"]
                if fact["id"] == "reach")
    if renamed:
        rule["clauses"][0] = {
            "body": [{"fact_type": "edge", "bind": {"start": "$x", "end": "$y"}}],
            "head": {"origin": "$x", "destination": "$y"},
        }
    if direction == "right":
        atoms = [
            {"fact_type": "reach", "bind": {"origin": "$a", "destination": "$m"}},
            {"fact_type": "edge", "bind": {"start": "$m", "end": "$z"}},
        ]
    else:
        atoms = [
            {"fact_type": "edge", "bind": {"start": "$a", "end": "$m"}},
            {"fact_type": "reach", "bind": {"origin": "$m", "destination": "$z"}},
        ]
    rule["clauses"][1] = {
        "body": atoms, "head": {"origin": "$a", "destination": "$z"},
    }
    model.write_text(json.dumps(document))
    adapter = PyRelAdapter(NATIVE)
    for index, clause in enumerate(rule["clauses"]):
        assert adapter.supports("recursive", Clause("reach", index, ("recursive",), clause, rule))
    actual = _native_and_python(model, population, ["reach"], monkeypatch)
    assert actual == [{
        "fact_type": "reach", "status": "complete",
        "rows": [
            {"origin": start, "destination": end}
            for start, ends in (("a", "bcde"), ("b", "cde"), ("c", "de"), ("d", "e"))
            for end in ends
        ],
    }]


@pytest.mark.derivation_oracle
def test_native_empty_recursive_relation(tmp_path, monkeypatch):
    model, population = _fragment_pair(tmp_path, empty=True)
    assert _native_and_python(model, population, ["reach"], monkeypatch) == [
        {"fact_type": "reach", "status": "complete", "rows": []}
    ]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("edges,expected", [
    ([("a", "b")], {("a", "b")}),
    ([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
     {("a", "b"), ("a", "c"), ("a", "d"), ("b", "d"), ("c", "d")}),
], ids=["singleton", "overlapping-paths"])
def test_native_asserted_edge_closure(tmp_path, monkeypatch, edges, expected):
    model, population = _fragment_pair(tmp_path, edges=edges)
    actual = _native_and_python(model, population, ["reach"], monkeypatch)
    assert actual[0]["status"] == "complete"
    rows = actual[0]["rows"]
    assert len(rows) == len(expected)
    assert {(row["origin"], row["destination"]) for row in rows} == expected


@pytest.mark.parametrize("derivation", ["derived", "semiderived"])
@pytest.mark.parametrize("edges,alternate", [
    ([], False),
    ([("a", "b")], False),
    ([("a", "b"), ("b", "a")], False),
    ([("a", "b"), ("b", "c")], True),
    ([(str(index), str(index + 1)) for index in range(50)], False),
], ids=["empty", "singleton", "cycle", "renamed-alternate-order", "over-limit-chain"])
def test_recursive_copy_refused_before_native(
    tmp_path, monkeypatch, derivation, edges, alternate,
):
    model, population = _copied_edge_pair(
        tmp_path, derivation=derivation, edges=edges, alternate=alternate,
    )
    if len(edges) == 50:
        assert 51**2 * 50 > 100_000
    plan = _recursive_plan(model, population)
    with pytest.raises(BackendRefused) as caught:
        compile_projection(plan, {"model": model.read_bytes()})
    assert caught.value.reason == "unsupported-feature"

    # This refusal test must run without the optional PyRel environment.
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(sys.executable))

    def unexpected_native(_adapter, _fields, _plan, **_kwargs):
        pytest.fail("native worker launch reached")

    monkeypatch.setattr(PyRelAdapter, "execute_compiled_projection", unexpected_native)
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        assert snapshot.evaluate_result(fact_types=["reach"]) == {
            "backend": "pyrel", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }


@pytest.mark.parametrize("derivation", ["derived", "semiderived"])
def test_recursive_edge_model_proof_survives_inconsistent_plan(
    tmp_path, derivation,
):
    model, population = _copied_edge_pair(
        tmp_path, derivation=derivation, edges=[("a", "b")],
    )
    plan = _recursive_plan(model, population)
    assert "edge" not in plan.roles
    assert "edge" in plan.base
    with pytest.raises(BackendRefused) as caught:
        compile_projection(plan, {"model": model.read_bytes()})
    assert caught.value.reason == "unsupported-feature"


def test_recursive_plan_head_cannot_masquerade_as_asserted_edge(tmp_path):
    model, population = _fragment_pair(tmp_path, edges=[("a", "b")])
    plan = _recursive_plan(model, population, include_copy=True)
    with pytest.raises(BackendRefused) as caught:
        compile_projection(plan, {"model": model.read_bytes()})
    assert caught.value.reason == "unsupported-feature"


def test_asserted_recursive_work_bound_refuses_long_chain(tmp_path):
    edges = [(str(index), str(index + 1)) for index in range(50)]
    model, population = _fragment_pair(tmp_path, edges=edges)
    plan = _recursive_plan(model, population)
    with pytest.raises(BackendRefused) as caught:
        compile_projection(plan, {"model": model.read_bytes()})
    assert caught.value.reason == "resource-limit"


def test_recursive_admission_refuses_nonlinear_and_negative():
    plan, documents = _manual_plan()
    direct = {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
              "head": {"id": "$x"}}
    for extension in (
        {"body": [{"fact_type": "active", "bind": {"id": "$x"}},
                  {"fact_type": "active", "bind": {"id": "$x"}}],
         "head": {"id": "$x"}},
        {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
         "negate": [{"fact_type": "active", "bind": {"id": "$x"}}],
         "head": {"id": "$x"}},
    ):
        source = {"clauses": [direct, extension]}
        clauses = tuple(Clause("active", index, ("positive", "recursive"),
                               item, source) for index, item in enumerate(source["clauses"]))
        assert not PyRelAdapter(sys.executable).supports("recursive", clauses[1])
        changed = Plan(plan.heads, (Component(("active",), clauses),), plan.roles, plan.base)
        with pytest.raises(BackendRefused, match="unsupported-feature"):
            compile_projection(changed, documents)


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("value", [-(2**63), 2**63 - 1])
def test_native_integer_endpoints_remain_exact(value):
    roles = (("n", "Integer"),)
    rule = {"body": [{"fact_type": "source", "bind": {"n": "$n"}}],
            "head": {"n": "$n"}}
    plan = Plan(
        ("copy",), (Component(("copy",), (Clause("copy", 0, ("positive",), rule, rule),)),),
        {"copy": roles}, {"source": _TypedRelation("source", roles, ((value,),))},
    )
    document = {
        "version": 1, "model_id": "pyrel-c2-boundary",
        "object_types": [{"id": "integer", "name": "Integer", "kind": "value",
                          "primitive": "Integer"}],
        "fact_types": [
            {"id": "source", "reading": "source",
             "roles": [{"role_name": "n", "object_type": "integer"}]},
            {"id": "copy", "reading": "copy",
             "roles": [{"role_name": "n", "object_type": "integer"}],
             "derivation": "derived", "derivation_rule": rule},
        ],
    }
    projection = compile_projection(plan, {"model": json.dumps(document).encode()})
    assert execute_projection(projection, plan, interpreter=NATIVE)["relations"] == {
        "copy": [[value]]
    }


def test_integer_arithmetic_overflow_refuses_before_launch():
    roles = (("n", "Integer"),)
    rule = {
        "body": [{"fact_type": "source", "bind": {"n": "$n"}}],
        "head": {"n": {"fn": "add", "args": ["$n", 1]}},
    }
    plan = Plan(
        ("copy",), (Component(("copy",), (Clause("copy", 0, ("positive",), rule, rule),)),),
        {"copy": roles},
        {"source": _TypedRelation("source", roles, ((2**63 - 1,),))},
    )
    document = {
        "version": 1, "model_id": "pyrel-c2-overflow",
        "object_types": [{"id": "integer", "name": "Integer", "kind": "value",
                          "primitive": "Integer"}],
        "fact_types": [
            {"id": name, "reading": name,
             "roles": [{"role_name": "n", "object_type": "integer"}],
             **({"derivation": "derived", "derivation_rule": rule} if name == "copy" else {})}
            for name in ("source", "copy")
        ],
    }
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(plan, {"model": json.dumps(document).encode()})


@pytest.mark.derivation_oracle
def test_benchmark(tmp_path, monkeypatch, capsys):
    """Bounded default sample; the separate driver selects both heavy scales."""
    import time

    from tools import measure_prepared_derivations as corpus

    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    head = "q_filter_00"
    population = corpus.population_document(6200)
    expected = corpus.expected_answers(population)
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "population.json"
    model_path.write_bytes(corpus.encoded(corpus.model_document([head])))
    population_path.write_bytes(corpus.encoded(population))
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
    samples = []
    for launch in range(2):
        started = time.monotonic()
        with api.prepare_derivations(
            model_path, population_path, backend="pyrel"
        ) as snapshot:
            prepared = time.monotonic()
            result = snapshot.evaluate_result(fact_types=[head])
        finished = time.monotonic()
        assert result["status"] == "ok", result
        corpus.compare(result["extensions"], [head], expected)
        sample = {
            "launch": launch + 1, "total_seconds": finished - started,
            "preparation_seconds": prepared - started,
            "evaluation_and_cleanup_seconds": finished - prepared,
        }
        samples.append(sample)
        assert sample["total_seconds"] < 5, samples
    with capsys.disabled():
        print(json.dumps({"case": head, "rows": 6200, "samples": samples}))


def test_worker_counts_distinct_output_cells(monkeypatch):
    monkeypatch.setattr(
        worker.importlib.metadata, "version", lambda name: worker.RUNTIME[name]
    )
    request = {
        "schema": 1, "runtime": worker.RUNTIME,
        "source": "def build(payload):\n    return {'h': [(1,)] * 100001}\n",
        "base": {}, "heads": [{"id": "h", "roles": [["n", "Integer"]]}],
        "work_bound": 1,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    result = worker.run(request)
    assert result["heads"] == [
        {"id": "h", "roles": [["n", "Integer"]], "rows": [[1]]}
    ]


def test_isolated_interpreter_without_pyrel_refuses():
    import importlib.metadata

    with pytest.raises(importlib.metadata.PackageNotFoundError):
        importlib.metadata.version("relationalai")
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    with pytest.raises(BackendRefused) as caught:
        execute_projection(projection, plan, interpreter=sys.executable)
    assert caught.value.reason == "missing-runtime"


def test_sum_overflow_refuses_before_launch():
    roles = (("n", "Integer"),)
    rule = {
        "body": [{"fact_type": "source", "bind": {"n": "$n"}}],
        "head": {"n": "$n"},
    }
    document = {
        "version": 1, "model_id": "pyrel-c2-sum-overflow",
        "object_types": [{"id": "integer", "name": "Integer", "kind": "value",
                          "primitive": "Integer"}],
        "fact_types": [
            {"id": name, "reading": name,
             "roles": [{"role_name": "n", "object_type": "integer"}],
             **({"derivation": "derived", "derivation_rule": rule} if name == "copy" else {})}
            for name in ("source", "copy")
        ],
    }
    summed = {
        "body": rule["body"],
        "aggregate": {"fn": "sum", "of": "$n", "over": [], "as": "$total"},
        "head": {"n": "$total"},
    }
    sum_plan = Plan(
        ("copy",),
        (Component(("copy",), (Clause("copy", 0, ("positive", "aggregate"),
                                     summed, summed),)),),
        {"copy": roles},
        {"source": _TypedRelation("source", roles, ((2**63 - 1,), (1,)))},
    )
    document["fact_types"][1]["derivation_rule"] = summed
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        compile_projection(sum_plan, {"model": json.dumps(document).encode()})


def _integer_join_plan(
    left, right, *, term="$n", where=None, aggregate=None, repeated=False,
):
    roles = (("group", "String"), ("n", "Integer"))
    names = ("left", "right", "left") if repeated else ("left", "right")
    rule = {
        "body": [
            {"fact_type": name, "bind": {"group": "$g", "n": "$n"}}
            for name in names
        ],
        "head": {"group": "$g", "n": term},
    }
    if where is not None:
        rule["where"] = [where]
    if aggregate is not None:
        rule["aggregate"] = aggregate
    kinds = ("positive", "aggregate") if aggregate is not None else ("positive",)
    left_rows = tuple(("g", value) for value in left)
    right_rows = tuple(("g", value) for value in right)
    plan = Plan(
        ("joined",),
        (Component(("joined",), (Clause("joined", 0, kinds, rule, rule),)),),
        {"joined": roles},
        {
            "left": _TypedRelation("left", roles, left_rows),
            "right": _TypedRelation("right", roles, right_rows),
        },
    )
    document = {
        "version": 1, "model_id": "pyrel-integer-join",
        "object_types": [
            {"id": "group", "name": "Group", "kind": "value",
             "primitive": "String"},
            {"id": "integer", "name": "Integer", "kind": "value",
             "primitive": "Integer"},
        ],
        "fact_types": [
            {
                "id": name, "reading": name,
                "roles": [
                    {"role_name": "group", "object_type": "group"},
                    {"role_name": "n", "object_type": "integer"},
                ],
                **({"derivation": "derived", "derivation_rule": rule}
                   if name == "joined" else {}),
            }
            for name in ("left", "right", "joined")
        ],
    }
    return plan, {"model": json.dumps(document).encode()}


@pytest.mark.parametrize(
    "left,right,term,where,aggregate,repeated",
    [
        (
            (2**63 - 1,), (1,), {"fn": "add", "args": ["$n", 1]},
            None, None, False,
        ),
        (
            (1,), (-(2**63),), {"fn": "sub", "args": ["$n", 1]},
            None, None, False,
        ),
        (
            (2**63 - 1,), (1,), "$n",
            {"left": {"fn": "add", "args": ["$n", 1]},
             "operator": ">", "right": 0},
            None, True,
        ),
        (
            (2**63 - 1,), (1,), "$total", None,
            {"fn": "sum", "of": "$n", "over": [], "as": "$total"}, False,
        ),
        (
            (2**63 - 1,), (2**63 - 1,), {"fn": "add", "args": ["$n", 1]},
            None, None, False,
        ),
    ],
    ids=[
        "disjoint-add-high", "disjoint-sub-low", "repeated-filter",
        "disjoint-grouped-sum", "real-overflow",
    ],
)
def test_integer_join_refuses_unproved_arithmetic(
    left, right, term, where, aggregate, repeated,
):
    plan, documents = _integer_join_plan(
        left, right, term=term, where=where, aggregate=aggregate,
        repeated=repeated,
    )
    with pytest.raises(BackendRefused) as caught:
        compile_projection(plan, documents)
    assert caught.value.reason == "unsupported-feature"


def test_integer_join_touching_intervals_compile():
    plan, documents = _integer_join_plan(
        (0, 1), (1, 2), term={"fn": "add", "args": ["$n", 1]},
    )
    projection = compile_projection(plan, documents)
    assert projection.base["left"] == [["g", 0], ["g", 1]]
    assert projection.base["right"] == [["g", 1], ["g", 2]]


@pytest.mark.derivation_oracle
def test_native_integer_join_touching_intervals():
    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
    plan, documents = _integer_join_plan(
        (0, 1), (1, 2), term={"fn": "add", "args": ["$n", 1]},
    )
    projection = compile_projection(plan, documents)
    assert execute_projection(projection, plan, interpreter=NATIVE)["relations"] == {
        "joined": [["g", 2]],
    }


def test_integer_interval_operations_and_overflow():
    from gnd.derivation_backend_pyrel import SIGNED_MIN, _term_interval

    variables = {"$a": (-3, 2), "$b": (4, 5)}
    cases = [
        ({"fn": "sub", "args": ["$a", "$b"]}, (-8, -2)),
        ({"fn": "mul", "args": ["$a", "$b"]}, (-15, 10)),
        ({"fn": "neg", "args": ["$a"]}, (-2, 3)),
        ({"fn": "abs", "args": ["$a"]}, (0, 3)),
        ({"fn": "abs", "args": ["$b"]}, (4, 5)),
    ]
    for term, expected in cases:
        assert _term_interval(term, variables) == expected
    for fn in ("neg", "abs"):
        with pytest.raises(BackendRefused, match="unsupported-feature"):
            _term_interval({"fn": fn, "args": [SIGNED_MIN]}, {})


@pytest.mark.parametrize("change", ["domain-aggregate", "unsupported-recursion"])
def test_static_refusal_precedes_controller_start(tmp_path, monkeypatch, change):
    if change == "domain-aggregate":
        from tools import measure_prepared_derivations as corpus

        head = corpus.head_name("aggregate", 0)
        model = tmp_path / "model.orm.json"
        population = tmp_path / "population.json"
        model.write_bytes(corpus.encoded(corpus.model_document([head])))
        population.write_bytes(corpus.encoded(corpus.population_document(6200)))
        max_input_bytes = corpus.MAX_BYTES
    else:
        model, population = _fragment_pair(tmp_path)
        document = json.loads(model.read_text())
        reach = next(fact for fact in document["fact_types"] if fact["id"] == "reach")
        extension = reach["derivation_rule"]["clauses"][1]
        # Every head variable remains bound, but this is not a path extension.
        extension["body"][1]["bind"] = {"origin": "$a", "destination": "$z"}
        model.write_text(json.dumps(document))
        head = "reach"
        max_input_bytes = None
    # This refusal test must run without the optional PyRel environment.
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(sys.executable))
    monkeypatch.setattr(
        "gnd.derivation_backend_process.execute",
        lambda *_args, **_kwargs: pytest.fail("controller launched"),
    )
    with api.prepare_derivations(
        model, population, backend="pyrel", max_input_bytes=max_input_bytes,
    ) as snapshot:
        assert snapshot.evaluate_result(fact_types=[head]) == {
            "backend": "pyrel", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }


def test_recursive_atom_order_and_preflight():
    roles = {"reach": (("origin", "String"), ("destination", "String"))}
    base = {"edge": _TypedRelation(
        "edge", (("start", "String"), ("end", "String")), (("a", "b"), ("b", "c"))
    )}
    direct = {"body": [{"fact_type": "edge",
                        "bind": {"start": "$a", "end": "$z"}}],
              "head": {"origin": "$a", "destination": "$z"}}
    edge = {"fact_type": "edge", "bind": {"start": "$a", "end": "$m"}}
    reach = {"fact_type": "reach", "bind": {"origin": "$m", "destination": "$z"}}
    for atoms in ([edge, reach], [reach, edge]):
        extension = {"body": atoms, "head": direct["head"]}
        source = {"clauses": [direct, extension]}
        clauses = tuple(Clause("reach", index, ("positive", "recursive"),
                               part, source) for index, part in enumerate(source["clauses"]))
        plan = Plan(("reach",), (Component(("reach",), clauses),), roles, base)
        assert PyRelAdapter(sys.executable).supports("recursive", clauses[1])
        assert backend._recursive_edge(
            plan.components[0], plan, {"edge": {"derivation": "asserted"}},
        ) == "edge"
    nonlinear = {"clauses": [direct, {"body": [reach, reach], "head": direct["head"]}]}
    clause = Clause("reach", 1, ("positive", "recursive"), nonlinear["clauses"][1], nonlinear)
    assert not PyRelAdapter(sys.executable).supports("recursive", clause)
    reversed_roles = {"reach": tuple(reversed(roles["reach"]))}
    plan = Plan(("reach",), (Component(("reach",), clauses),), reversed_roles, base)
    with pytest.raises(BackendRefused, match="unsupported-feature"):
        backend._recursive_edge(
            plan.components[0], plan, {"edge": {"derivation": "asserted"}},
        )


def test_worker_resource_refusal_transport(tmp_path, monkeypatch):
    request = tmp_path / "request.json"
    response = tmp_path / "response.json"
    request.write_text("{}")
    def refuse(_request, *, trace=None):
        raise worker.ResourceLimit

    monkeypatch.setattr(worker, "run", refuse)
    events = tmp_path / "events.log"
    monkeypatch.setattr(
        sys, "argv", ["worker", str(request), str(response), str(events)],
    )
    assert worker.main() == 0
    assert json.loads(response.read_text()) == {"error": "resource-limit"}
    lines = events.read_text().splitlines()
    assert [line for line in lines if not line.startswith("timing:")] == [
        "worker_started", "worker_input_read", "worker_response_written",
    ]
    assert [json.loads(line.removeprefix("timing:"))["stage"]
            for line in lines if line.startswith("timing:")] == [
        "module_loaded", "main_started", "input_read", "response_written",
    ]


def test_worker_trace_keeps_build_milestones_and_typed_rows(monkeypatch):
    monkeypatch.setattr(
        worker.importlib.metadata, "version", lambda name: worker.RUNTIME[name],
    )
    plan, documents = _manual_plan()
    source = compile_projection(plan, documents).source
    milestones = [
        "model_created", "relations_declared", "base_staged",
        "rules_defined", "selection_started", "selection_completed",
    ]
    assert [source.index(f"__gnd_trace({stage!r})") for stage in milestones] == sorted(
        source.index(f"__gnd_trace({stage!r})") for stage in milestones
    )
    request = {
        "schema": 1, "runtime": worker.RUNTIME,
        "source": (
            "def build(payload):\n"
            "    __gnd_trace('selection_started')\n"
            "    __gnd_trace('selection_completed')\n"
            "    return {'h': [(1,)]}\n"
        ),
        "base": {}, "heads": [{"id": "h", "roles": [["n", "Integer"]]}],
        "work_bound": 1,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    stages = []
    result = worker.run(request, trace=stages.append)
    assert result["heads"][0]["rows"] == [[1]]
    assert stages == [
        "runtime_checked", "program_compiled", "program_build_started",
        "selection_started", "selection_completed", "program_built",
    ]


def test_measurement_driver_invocation_forms():
    from tools import measure_prepared_derivations as corpus
    from tools import measure_pyrel_derivations as measurement

    assert measurement.corpus is corpus
    assert backend.RUNTIME == worker.RUNTIME == {
        "relationalai": "2.5.0", "duckdb": "1.5.6",
    }
    assert measurement.INTERPRETER == NATIVE
    for invocation in (
        [str(ROOT / "tools/measure_pyrel_derivations.py")],
        ["-m", "tools.measure_pyrel_derivations"],
    ):
        completed = subprocess.run(
            [sys.executable, "-B", *invocation, "--help"],
            cwd=ROOT, capture_output=True, text=True, check=False,
        )
        assert completed.returncode == 0, completed.stderr
        assert "--scale" in completed.stdout


def test_measurement_timeline_keeps_incomplete_attempts(tmp_path):
    from tools import measure_pyrel_derivations as measurement

    events = tmp_path / "events.log"
    events.write_text(
        'worker_launch_attempt\n'
        'timing:{"stage":"controller_launch","monotonic_ns":100}\n'
        'worker_started\n'
        'timing:{"stage":"module_loaded","monotonic_ns":150}\n'
        'timing:{"stage":"selection_started","monotonic_ns":200}\n'
        'worker_returned_timed-out\n'
        'timing:{"stage":"controller_return","monotonic_ns":300}\n'
    )
    assert measurement._observed_events(events) == {
        "worker_launch_attempt": 1, "worker_started": 1,
        "worker_returned_timed-out": 1,
    }
    assert measurement._observed_timeline(events) == [
        {"stage": "controller_launch", "monotonic_ns": 100},
        {"stage": "module_loaded", "monotonic_ns": 150},
        {"stage": "selection_started", "monotonic_ns": 200},
        {"stage": "controller_return", "monotonic_ns": 300},
    ]
    events.write_text('timing:{"stage":"unknown","monotonic_ns":1}\n')
    with pytest.raises(AssertionError, match="invalid worker timing event"):
        measurement._observed_timeline(events)


def test_measurement_event_counts_include_refused_attempts(tmp_path):
    from tools import measure_prepared_derivations as corpus
    from tools import measure_pyrel_derivations as measurement

    assert measurement.corpus is corpus

    events = tmp_path / "events.log"
    events.write_text(
        "worker_request_written\nworker_launch_attempt\n"
        "worker_returned_timed-out\nworker_request_written\n"
        "worker_launch_attempt\nworker_returned_succeeded\nworker_started\n"
        "worker_output_read\n"
    )
    assert measurement._observed_events(events) == {
        "worker_request_written": 2,
        "worker_launch_attempt": 2,
        "worker_returned_timed-out": 1,
        "worker_returned_succeeded": 1,
        "worker_started": 1,
        "worker_output_read": 1,
    }


def test_worker_lifecycle_events_on_refusals(tmp_path, monkeypatch):
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    events = tmp_path / "worker-events.log"
    outcomes = (
        SimpleNamespace(status="timed-out", spawned=True, process_group_cleaned=True),
        SimpleNamespace(status="spawn-failed", spawned=False, process_group_cleaned=True),
    )
    for outcome in outcomes:
        monkeypatch.setattr(backend, "_run_worker", lambda *_args, result=outcome: result)
        with pytest.raises(BackendRefused):
            execute_projection(
                projection, plan, interpreter=sys.executable, event_path=str(events),
            )
    lines = events.read_text().splitlines()
    assert [line for line in lines if not line.startswith("timing:")] == [
        "worker_request_written", "worker_launch_attempt",
        "worker_returned_timed-out",
        "worker_request_written", "worker_launch_attempt",
        "worker_returned_spawn-failed",
    ]
    assert [json.loads(line.removeprefix("timing:"))["stage"]
            for line in lines if line.startswith("timing:")] == [
        "controller_launch", "controller_return",
        "controller_launch", "controller_return",
    ]


def test_compiler_start_counts_success_and_failure(tmp_path):
    from tools import measure_pyrel_derivations as measurement

    counts = {
        "compiler_launch_attempts": 0,
        "compiler_launches": 0,
        "compiler_input_transfers": 0,
    }
    measurement._counted_compiler_start(None, lambda _process: None, counts)

    def failed(_process):
        raise OSError("spawn failed")

    with pytest.raises(OSError, match="spawn failed"):
        measurement._counted_compiler_start(None, failed, counts)
    assert counts == {
        "compiler_launch_attempts": 2,
        "compiler_launches": 1,
        "compiler_input_transfers": 1,
    }


def test_measurement_reference_groups_and_error_path(tmp_path, monkeypatch, capsys):
    from tools import measure_pyrel_derivations as measurement

    heads = [f"h{index}" for index in range(200)]
    requests = []
    closed = []

    class Snapshot:
        def __enter__(self):
            return self

        def __exit__(self, *_args):
            closed.append(True)

        def evaluate_result(self, *, fact_types, max_rows):
            requests.append(list(fact_types))
            assert max_rows == 10000
            return {"status": "ok", "extensions": [
                {"fact_type": head, "status": "complete", "rows": []}
                for head in fact_types
            ]}

    monkeypatch.setattr(measurement.api, "prepare_derivations", lambda *_a, **_kw: Snapshot())
    monkeypatch.setattr(measurement, "_rows", lambda actual, selected, expected: (
        len(actual) == len(selected) or pytest.fail("incomplete reference group")
    ))
    by_head, elapsed, groups = measurement._python_reference(
        tmp_path / "model", tmp_path / "population", heads, {}
    )
    assert requests == [heads[:64], heads[64:128], heads[128:192], heads[192:]]
    assert [group["head_ids"] for group in groups] == requests
    assert list(by_head) == heads and elapsed >= 0 and closed == [True]

    def missing_runtime(*_args):
        raise RuntimeError("missing pinned PyRel interpreter")

    monkeypatch.setattr(measurement, "run", missing_runtime)
    assert measurement.main(["--scale", "small", "--out", str(tmp_path / "out.json")]) == 1
    failure = json.loads(capsys.readouterr().err)
    assert failure == {
        "scale": "small", "complete": False, "error": "RuntimeError",
        "result_saved": False,
    }


def test_work_bound_equality_is_admitted():
    plan, documents = _manual_plan(
        base_rows=tuple((str(index),) for index in range(100_000))
    )
    assert compile_projection(plan, documents).work_bound == 100_000
