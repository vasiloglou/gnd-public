"""C2 public selection, private adapter boundary and refusal controls."""
from __future__ import annotations

import builtins
import inspect
import json
import multiprocessing
import os
import shutil
import sys
import threading
import time
from pathlib import Path

import pytest

from gnd import api
from gnd import derivation_backend_process as process
from gnd import derivation_backends as backends
from gnd.prepared_derivations import prepare_derivations
from tests.support.derivation_backend_spy import SpyAdapter


def _pair(tmp_path, *, dependency=False, protected=False, covered=True):
    model = tmp_path / "model.orm.json"
    population = tmp_path / "population.json"
    role = {"role_name": "id", "object_type": "item"}
    source_role = dict(role)
    if protected:
        source_role["redact"] = True
    source = {"id": "enabled", "reading": "{Item} is enabled", "roles": [source_role]}
    names = ["upstream", "active"] if dependency else ["active"]
    heads = []
    prior = "enabled"
    for name in names:
        heads.append({
            "id": name, "reading": "{Item} is " + name,
            "roles": [role], "derivation": "derived",
            "derivation_rule": {
                "body": [{"fact_type": prior, "bind": {"id": "$x"}}],
                "head": {"id": "$x"},
            },
        })
        prior = name
    model.write_text(json.dumps({
        "version": 1, "model_id": "backend-api",
        "object_types": [{"id": "item", "name": "Item", "kind": "value",
                          "primitive": "String"}],
        "fact_types": [*heads, source],
    }))
    population.write_text(json.dumps({
        "format_version": 2,
        "population": {"model": model.name, "model_id": "backend-api",
                       "source": "fixture", "covers": ["enabled"] if covered else []},
        "facts": {"enabled": [{"id": "a"}, {"id": "b"}]} if covered else {},
    }))
    return model, population


def test_signatures_and_python_envelope(tmp_path):
    model, population = _pair(tmp_path)
    for function in (api.prepare_derivations, prepare_derivations):
        signature = inspect.signature(function)
        assert tuple(signature.parameters) == (
            "model", "population", "max_input_bytes", "backend", "backend_runtime"
        )
        assert signature.parameters["backend"].kind is inspect.Parameter.KEYWORD_ONLY
        assert signature.parameters["backend"].default == "python"
        assert signature.parameters["backend_runtime"].kind is inspect.Parameter.KEYWORD_ONLY
        assert signature.parameters["backend_runtime"].default is None
    with api.prepare_derivations(model, population) as implicit, api.prepare_derivations(
        model, population, backend="python"
    ) as explicit:
        for names, limit in ((["active"], 3), (["active", "enabled", "missing"], 0)):
            old = implicit.evaluate(fact_types=names, max_rows=limit)
            assert explicit.evaluate(fact_types=names, max_rows=limit) == old
            assert explicit.evaluate_result(fact_types=names, max_rows=limit) == {
                "backend": "python", "status": "ok", "reason": None, "extensions": old
            }


def test_public_missing_runtimes_and_unknown_names_refuse_before_paths(tmp_path, monkeypatch):
    missing = tmp_path / "missing"
    monkeypatch.setitem(sys.modules, "duckdb", None)
    monkeypatch.setattr(shutil, "which", lambda name: None)
    for name in sorted(backends.RESERVED):
        with pytest.raises(backends.BackendRefused) as caught:
            api.prepare_derivations(missing, missing, backend=name)
        assert (caught.value.backend, caught.value.reason) == (name, "missing-runtime")
    class WrongVersion:
        __version__ = "1.5.4"

    monkeypatch.setitem(sys.modules, "duckdb", WrongVersion())
    with pytest.raises(backends.BackendRefused) as caught:
        api.prepare_derivations(missing, missing, backend="duckdb")
    assert caught.value.reason == "missing-runtime"
    for name in ("unregistered", "", None, True):
        with pytest.raises(backends.BackendRefused) as caught:
            api.prepare_derivations(missing, missing, backend=name)
        assert (caught.value.backend, caught.value.reason) == (
            "unknown", "unknown-backend"
        )


def test_default_python_does_not_import_optional_runtimes(tmp_path, monkeypatch):
    model, population = _pair(tmp_path)
    original_import = builtins.__import__

    def trapped(name, *args, **kwargs):
        if name.split(".")[0] in {"duckdb", "relationalai"} or name.startswith(
            "gnd.derivation_backend_"
        ):
            pytest.fail("optional runtime imported by Python selection")
        return original_import(name, *args, **kwargs)

    monkeypatch.setattr(builtins, "__import__", trapped)
    with api.prepare_derivations(model, population) as snapshot:
        assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"


def test_public_adapter_lifetime_and_explicit_runtime_paths(tmp_path, monkeypatch):
    from gnd.derivation_backend_duckdb import DuckDBAdapter
    from gnd.derivation_backend_pyrel import PyRelAdapter
    from gnd.derivation_backend_souffle import SouffleAdapter

    model, population = _pair(tmp_path)
    monkeypatch.setattr(DuckDBAdapter, "runtime_available", lambda self: True)
    with (
        api.prepare_derivations(model, population, backend="duckdb") as first,
        api.prepare_derivations(model, population, backend="duckdb") as second,
    ):
        assert isinstance(first._adapter, DuckDBAdapter)
        assert isinstance(second._adapter, DuckDBAdapter)
        assert first._adapter is not second._adapter
    executable = tmp_path / "runtime"
    executable.write_text("#!/bin/sh\nexit 0\n")
    executable.chmod(0o700)
    for backend, adapter_type in (("pyrel", PyRelAdapter), ("souffle", SouffleAdapter)):
        with api.prepare_derivations(
            model, population, backend=backend, backend_runtime=executable,
        ) as snapshot:
            assert isinstance(snapshot._adapter, adapter_type)
        for invalid in ("relative", tmp_path / "missing", b"/bad", True):
            with pytest.raises(backends.BackendRefused) as caught:
                api.prepare_derivations(model, population, backend=backend, backend_runtime=invalid)
            assert caught.value.reason == "missing-runtime"
    for backend in ("python", "duckdb"):
        with pytest.raises(ValueError, match="backend_runtime"):
            api.prepare_derivations(model, population, backend=backend, backend_runtime=executable)


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("backend", ["duckdb", "pyrel", "souffle"])
def test_native_public_backend_without_private_registration(tmp_path, backend):
    import duckdb

    assert not backends._REGISTERED
    assert duckdb.__version__ == "1.5.5"
    runtime = None
    if backend == "pyrel":
        runtime = Path(__file__).resolve().parents[1] / "tutorials/runtimes/.venv-pyrel-250/bin/python"
        assert runtime.is_file()
    elif backend == "souffle":
        runtime = shutil.which("souffle")
        assert runtime
    model, population = _pair(tmp_path, dependency=True)
    with api.prepare_derivations(model, population) as reference:
        expected = reference.evaluate(fact_types=["active", "upstream"])
    with api.prepare_derivations(
        model, population, backend=backend, backend_runtime=runtime,
    ) as snapshot:
        for _ in range(2):
            assert snapshot.evaluate_result(fact_types=["active", "upstream"]) == {
                "backend": backend, "status": "ok", "reason": None, "extensions": expected,
            }



def test_missing_runtime_and_injected_success_retain_original_bytes(tmp_path, monkeypatch):
    model, population = _pair(tmp_path)
    monkeypatch.setitem(backends._REGISTERED, "duckdb", SpyAdapter("missing"))
    with pytest.raises(backends.BackendRefused) as caught:
        api.prepare_derivations(model, population, backend="duckdb")
    assert caught.value.reason == "missing-runtime"
    monkeypatch.setitem(backends._REGISTERED, "duckdb", SpyAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot._documents["model"] == model.read_bytes()
        assert snapshot._documents["population"] == population.read_bytes()
        model.write_text("invalid replacement model")
        population.write_text("invalid replacement population")
        expected = [{"fact_type": "active", "status": "complete",
                     "rows": [{"id": "a"}, {"id": "b"}]}]
        assert snapshot.evaluate_result(fact_types=["active"]) == {
            "backend": "duckdb", "status": "ok", "reason": None,
            "extensions": expected,
        }
        assert snapshot.evaluate_result(
            fact_types=["active", "missing"], max_rows=0
        )["extensions"] == [
            {"fact_type": "active", "status": "output-limit"},
            {"fact_type": "missing", "status": "unavailable",
             "reason": "unsupported-head"},
        ]
    assert snapshot._documents is None


def test_dependency_support_refuses_whole_request_without_python_fallback(
    tmp_path, monkeypatch
):
    model, population = _pair(tmp_path, dependency=True)
    adapter = SpyAdapter(unsupported_head="upstream")
    monkeypatch.setitem(backends._REGISTERED, "duckdb", adapter)
    from gnd import prepared_derivations as service

    monkeypatch.setattr(service, "_calculate_prepared_relations",
                        lambda *args, **kwargs: pytest.fail("Python fallback"))
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.evaluate_result(fact_types=["active", "missing"])
        assert result == {"backend": "duckdb", "status": "refused",
                          "reason": "unsupported-feature", "extensions": []}
        with pytest.raises(backends.BackendRefused) as caught:
            snapshot.evaluate(fact_types=["active"])
        assert caught.value.reason == "unsupported-feature"
        assert snapshot.evaluate_result(fact_types=["missing"])["extensions"] == [
            {"fact_type": "missing", "status": "unavailable",
             "reason": "unsupported-head"}
        ]


def test_disclosure_and_coverage_precede_optional_support(tmp_path, monkeypatch):
    adapter = SpyAdapter(unsupported_kind="positive")
    monkeypatch.setitem(backends._REGISTERED, "duckdb", adapter)
    monkeypatch.setenv("GND_DISCLOSURE", "customer")
    model, population = _pair(tmp_path, protected=True)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"], max_rows=0) == {
            "backend": "duckdb", "status": "ok", "reason": None,
            "extensions": [{"fact_type": "active", "status": "protected"}],
        }
    model, population = _pair(tmp_path, covered=False)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"], max_rows=0)[
            "extensions"
        ] == [{"fact_type": "active", "status": "unavailable",
               "reason": "incomplete-coverage"}]
        with pytest.raises(ValueError):
            snapshot.evaluate_result(fact_types=[])
    with pytest.raises(RuntimeError, match="closed"):
        snapshot.evaluate_result(fact_types=["active"])


@pytest.mark.parametrize("mode,reason", [
    ("duplicate", "malformed-result"),
    ("extra", "malformed-result"),
    ("missing-head", "malformed-result"),
    ("wrong-type", "malformed-result"),
    ("wrong-arity", "malformed-result"),
    ("work-limit", "resource-limit"),
    ("close-failure", "close-failure"),
    ("hang-compile", "timeout"),
    ("hang-after-partial", "timeout"),
    ("hang-close", "timeout"),
    ("die-compile", "execution-failure"),
])
def test_optional_failures_are_closed_and_next_request_isolated(
    tmp_path, monkeypatch, mode, reason
):
    model, population = _pair(tmp_path)
    adapter = SpyAdapter(mode)
    monkeypatch.setitem(backends._REGISTERED, "duckdb", adapter)
    monkeypatch.setattr(process, "DEADLINE_SECONDS", 3.0)
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        result = snapshot.evaluate_result(fact_types=["active"])
        assert result == {"backend": "duckdb", "status": "refused",
                          "reason": reason, "extensions": []}
        adapter.mode = "ok"
        assert snapshot.evaluate(fact_types=["active"])[0]["status"] == "complete"


def test_python_adapter_dispatches_reference_cases(tmp_path, monkeypatch):
    from gnd import prepared_derivations as service
    from tests.test_prepared_derivations import _prepared_pair

    calls = []
    original = backends.PythonAdapter.execute
    calculator = service._calculate_prepared_relations

    def dispatched(self, model, base, heads, current_calculator):
        assert current_calculator is hooked
        calls.append(frozenset(heads))
        return original(self, model, base, heads, current_calculator)

    def hooked(model, base, *, heads):
        return calculator(model, base, heads=heads)

    monkeypatch.setattr(backends.PythonAdapter, "execute", dispatched)
    monkeypatch.setattr(service, "_calculate_prepared_relations", hooked)
    model, population = _pair(tmp_path)
    cases = [(model, population, "active")]
    model, population = _prepared_pair(tmp_path, opaque=True)
    cases.append((model, population, "active"))
    root = Path(__file__).parent / "fixtures"
    cases.extend([
        (root / "fu1-term-reasons/models/terms.orm.yaml",
         root / "fu1-term-reasons/populations/mod-zero.pop.yaml", "out_mod"),
        (root / "pyrel-rules-derivations/registrar-semiderived.orm.json",
         root / "pyrel-rules-derivations/registrar-semiderived-all-passed.population.json",
         "prerequisite_chain"),
        (root / "v70-phase4/recursive.orm.yaml",
         root / "v70-phase4/recursive.pop.json", "reaches"),
    ])
    for model, population, head in cases:
        with api.prepare_derivations(model, population) as implicit, api.prepare_derivations(
            model, population, backend="python"
        ) as explicit:
            assert isinstance(explicit._adapter, backends.PythonAdapter)
            assert implicit.evaluate(fact_types=[head]) == explicit.evaluate(
                fact_types=[head]
            )
    assert len(calls) == 2 * len(cases)


def test_multiclause_plan_keeps_shared_head_and_original_rule(tmp_path):
    model, population = _pair(tmp_path)
    document = json.loads(model.read_text())
    rule = {
        "head": {"id": "$x"},
        "clauses": [
            {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}]},
            {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}]},
        ],
    }
    document["fact_types"][0]["derivation_rule"] = rule
    model.write_text(json.dumps(document))
    # The plan test uses the validated model's own structured clause reader.
    with api.prepare_derivations(model, population) as snapshot:
        heads, base = snapshot._selection(["active"])
        plan = backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "duckdb",
        )
    clauses = [clause for component in plan.components
               for clause in component.clauses if clause.head == "active"]
    assert len(clauses) == 2
    assert all(clause.rule["head"] == {"id": "$x"} for clause in clauses)
    assert all(clause.source_rule == rule for clause in clauses)
    assert "negation" in backends._kinds(
        {"negate": [{"fact_type": "blocked", "bind": {"id": "$x"}}]},
        recursive=False,
    )


def test_unsupported_role_refuses_before_optional_execute(tmp_path, monkeypatch):
    model, population = _pair(tmp_path)
    document = json.loads(model.read_text())
    document["object_types"][0]["primitive"] = "Rational"
    model.write_text(json.dumps(document))
    source = json.loads(population.read_text())
    source["facts"]["enabled"] = []
    population.write_text(json.dumps(source))
    monkeypatch.setitem(backends._REGISTERED, "duckdb", SpyAdapter())
    monkeypatch.setattr(process, "execute",
                        lambda *args, **kwargs: pytest.fail("unsupported role executed"))
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"]) == {
            "backend": "duckdb", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }


def test_closure_error_keeps_selected_backend(tmp_path, monkeypatch):
    model, population = _pair(tmp_path)
    monkeypatch.setitem(backends._REGISTERED, "duckdb", SpyAdapter())
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        heads, base = snapshot._selection(["active"])
        monkeypatch.setattr(backends, "derivation_strata",
                            lambda _document: [("active", "another")])
        with pytest.raises(backends.BackendRefused) as caught:
            backends.build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies,
                heads, base, "duckdb",
            )
    assert (caught.value.backend, caught.value.reason) == (
        "duckdb", "unsupported-closure"
    )


def test_timed_out_worker_is_reaped(tmp_path, monkeypatch):
    model, population = _pair(tmp_path)
    monkeypatch.setitem(backends._REGISTERED, "duckdb", SpyAdapter("hang-close"))
    monkeypatch.setattr(process, "DEADLINE_SECONDS", 1.0)
    before = {child.pid for child in multiprocessing.active_children()}
    with api.prepare_derivations(model, population, backend="duckdb") as snapshot:
        assert snapshot.evaluate_result(fact_types=["active"])["reason"] == "timeout"
    after = {child.pid for child in multiprocessing.active_children()}
    assert after == before


@pytest.mark.parametrize("backend", ["duckdb", "pyrel", "souffle"])
@pytest.mark.parametrize("reason,owner", [
    ("unsupported-precision", "duckdb"),
    ("unsupported-closure", "souffle"),
])
def test_worker_refusal_is_scoped_to_its_backend(backend, reason, owner):
    error = backends.BackendRefused(backend, reason)
    expected = reason if backend == owner else "execution-failure"
    assert process._worker_reason(error) == expected
    assert process._accepted_error({"error": reason}, backend) == (backend == owner)


def test_snapshot_receive_times_out_on_partial_frame():
    reader, writer = multiprocessing.Pipe(duplex=True)
    session = process.SnapshotSession()
    session._connection = reader
    watchdog = threading.Timer(0.5, writer.close)
    watchdog.start()
    try:
        # A worker can announce a frame then stall before completing it.
        os.write(writer.fileno(), (32).to_bytes(4, "big") + b"{")
        end = time.monotonic() + 0.05
        with pytest.raises(backends.BackendRefused) as caught:
            session._receive("duckdb", end)
        assert caught.value.reason == "timeout"
    finally:
        watchdog.cancel()
        watchdog.join()
        writer.close()
        session.close()
