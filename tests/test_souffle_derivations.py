"""C1 controls for the private verified Soufflé derivation bridge."""
from __future__ import annotations

import json
import os
import shutil
import signal
import subprocess
import sys
import time
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

import pytest

from gnd import api, derivation_backends
from gnd.derivation_backend_souffle import (
    SouffleAdapter,
    execute_bundle,
    prepare_bundle,
)
from gnd.export.souffle import render_souffle
from gnd.export.souffle_io import verify_souffle_bundle
from gnd.export.souffle_types import DEFAULT_LIMITS

FIXTURE = Path(__file__).parent / "fixtures" / "souffle_integer"


class _HungSouffleWorker:
    """Controlled one-shot supervisor probe with a native-like descendant."""

    supervise_group = True

    def __init__(self, marker):
        self.marker = marker

    def configure_worker(self, root, deadline):
        self.root = root

    def compile(self, _plan, _documents):
        child = subprocess.Popen(
            [sys.executable, "-B", "-c",
             ("import signal,time; signal.signal(signal.SIGTERM, signal.SIG_IGN); "
              "time.sleep(60)")],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        Path(self.marker).write_text(json.dumps({"root": self.root, "pid": child.pid}))
        signal.signal(signal.SIGTERM, signal.SIG_IGN)
        time.sleep(60)

    def close(self):
        pass


class _ExitBeforeFrameWorker:
    """Exit during setup, optionally leaving a child in the worker's session."""

    supervise_group = True

    def __init__(self, marker, descendant):
        self.marker = marker
        self.descendant = descendant

    def configure_worker(self, root, deadline):
        pid = None
        if self.descendant:
            child = subprocess.Popen(
                [sys.executable, "-B", "-c", "import time; time.sleep(5)"],
                stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            )
            pid = child.pid
        Path(self.marker).write_text(json.dumps({"root": root, "pid": pid}))
        os._exit(7)


class _ResistantExitWorker:
    """Leave a ready SIGTERM-resistant descendant when its leader exits 7."""

    supervise_group = True

    def __init__(self, marker):
        self.marker = marker

    def configure_worker(self, root, deadline):
        ready = Path(self.marker).with_suffix(".ready")
        child = subprocess.Popen(
            [sys.executable, "-B", "-c",
             ("import pathlib,signal,sys,time; "
              "signal.signal(signal.SIGTERM, signal.SIG_IGN); "
              "pathlib.Path(sys.argv[1]).write_text('ready'); time.sleep(60)"),
             str(ready)],
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
        )
        limit = time.monotonic() + 2
        while not ready.exists():
            if child.poll() is not None or time.monotonic() >= limit:
                os._exit(8)
            time.sleep(0.01)
        Path(self.marker).write_text(json.dumps({
            "root": root, "pid": child.pid, "group": os.getpgrp(),
        }))
        os._exit(7)


class _CompletedGroupWorker:
    """Return a valid empty payload to exercise parent cleanup on success."""

    supervise_group = True

    def configure_worker(self, root, deadline):
        self.root = root

    def compile(self, _plan, _documents):
        return None

    def execute(self, _compiled, _base):
        return {"relations": {}, "intermediate_rows": 0}

    def close(self):
        pass


def _inputs(tmp_path, *, spans=None, threshold=None):
    tmp_path.mkdir(parents=True, exist_ok=True)
    model = tmp_path / "model.orm.yaml"
    population = tmp_path / "base.pop.json"
    raw_model = (FIXTURE / model.name).read_bytes()
    raw_population = (FIXTURE / population.name).read_bytes()
    if threshold is not None:
        raw_model = raw_model.replace(b"right: 3000", f"right: {threshold}".encode())
    if spans is not None:
        document = json.loads(raw_population)
        document["facts"]["item_spans"] = spans
        raw_population = json.dumps(document).encode()
    model.write_bytes(raw_model)
    population.write_bytes(raw_population)
    return model, population


def _stub(tmp_path, *, csv="s:61\n", version="Version: 2.5\nWord size: 64 bits\n",
          delay=0, extra=False):
    script = tmp_path / ("souffle-stub-" + sha256(repr((csv, version, delay, extra)).encode()).hexdigest()[:12])
    script.write_text(
        "#!" + sys.executable + "\n"
        "import pathlib,sys,time\n"
        f"VERSION={version!r}\nCSV={csv!r}\nDELAY={delay!r}\nEXTRA={extra!r}\n"
        "if '--version' in sys.argv:\n print(VERSION,end='');sys.exit(0)\n"
        "time.sleep(DELAY)\n"
        "out=pathlib.Path(sys.argv[sys.argv.index('-D')+1])\n"
        "(out/'r1.csv').write_text(CSV)\n"
        "if EXTRA: (out/'r2.csv').write_text(CSV)\n"
    )
    script.chmod(0o700)
    return str(script)


def _plan(model, population, monkeypatch, executable):
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=executable)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("item_is_long",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)
    return plan, documents


def _rows(payload):
    return sorted(tuple(row) for row in payload["relations"]["item_is_long"])


def test_yaml_zero_clause_matches_validated_plan(tmp_path, monkeypatch):
    from ruamel.yaml.scalarint import ScalarInt

    from gnd.derivation_backend_souffle_projection import _same_payload

    model, population = _inputs(tmp_path, threshold=0)
    plan, documents = _plan(model, population, monkeypatch, _stub(tmp_path))
    bundle = prepare_bundle(documents, plan)
    try:
        assert bundle.intermediate_rows >= 0
    finally:
        bundle.close()

    literal = {"where": [{"right": ScalarInt(0)}]}
    assert _same_payload(literal, {"where": [{"right": 0}]})
    assert not _same_payload(literal, {"where": [{"right": False}]})
    assert not _same_payload(literal, {"where": [{"right": 0.0}]})


def test_yaml_integer_filter_shape_matches_validated_terms():
    from ruamel.yaml.scalarint import ScalarInt

    from gnd.export.souffle import count_filter_supported
    from gnd.export.souffle_integer import filter_shape_supported

    roles = {"number": (("value", "Integer"),)}
    clause = {
        "body": [{"fact_type": "number", "bind": {"value": "$v"}}],
        "where": [{
            "left": {"fn": "add", "args": ["$v", ScalarInt(1)]},
            "operator": ">=", "right": ScalarInt(0),
        }],
    }
    assert filter_shape_supported(clause, roles)
    clause["where"][0]["left"]["args"][1] = True
    assert not filter_shape_supported(clause, roles)
    clause["where"][0]["left"]["args"][1] = ScalarInt(2**63)
    assert not filter_shape_supported(clause, roles)
    clause["where"][0]["left"]["args"][1] = ScalarInt(1)
    clause["where"][0]["right"] = False
    assert not filter_shape_supported(clause, roles)
    clause["where"][0]["right"] = ScalarInt(2**63)
    assert not filter_shape_supported(clause, roles)
    count = {
        "aggregate": {"fn": "count", "as": "$n"},
        "where": [{"left": "$n", "operator": ">=", "right": ScalarInt(0)}],
    }
    assert count_filter_supported(count)
    count["where"][0]["right"] = False
    assert not count_filter_supported(count)
    count["where"][0]["right"] = ScalarInt(2**63)
    assert not count_filter_supported(count)


@pytest.mark.parametrize("projected", [False, True])
def test_source_clauses_bound_private_work(projected, tmp_path, monkeypatch):
    from gnd.derivation_backend_souffle import _work_bound

    role = lambda name, kind: {"role_name": name, "object_type": kind}
    atom = lambda name, **bind: {"fact_type": name, "bind": bind}
    pair = [role("source", "node"), role("target", "node")]
    forward = {
        "body": [atom("edge", source="$x", target="$y")],
        "head": {"source": "$x", "target": "$y", "enabled": True},
    }
    reverse = {
        "body": [atom("edge", source="$x", target="$y")],
        "head": {"source": "$y", "target": "$x", "enabled": True},
    }
    facts = [
        {"id": "edge", "reading": "{Node} links to {Node}", "roles": pair},
        {"id": "both", "reading": "{Node} links to {Node} with {Flag}",
         "roles": [*pair, role("enabled", "flag")], "derivation": "derived",
         "derivation_rule": {"clauses": [forward, reverse]}},
    ]
    if projected:
        facts.append({"id": "spare", "reading": "{Node} is spare",
                      "roles": [role("source", "node")]})
    model = {
        "version": 1, "model_id": "clause-coverage",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "flag", "name": "Flag", "kind": "value", "primitive": "Boolean"},
        ],
        "fact_types": facts,
    }
    population = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": "clause-coverage",
                       "source": "synthetic", "covers": ["edge"]},
        "facts": {"edge": [
            {"source": "aa", "target": "bb"},
            {"source": "xx", "target": "yy"},
        ]},
    }
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_text(json.dumps(model))
    population_path.write_text(json.dumps(population))
    csv = "".join(
        f"s:{a.encode().hex()}\ts:{b.encode().hex()}\tb:1\n"
        for a, b in (("aa", "bb"), ("bb", "aa"), ("xx", "yy"), ("yy", "xx"))
    )
    tool = _stub(tmp_path, csv=csv)
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        public = snapshot.evaluate_result(fact_types=["both"])
        assert public["status"] == "ok", public
        assert public["extensions"] == [{
            "fact_type": "both", "status": "complete",
            "rows": [{"source": a, "target": b, "enabled": True}
                     for a, b in (("aa", "bb"), ("bb", "aa"),
                                  ("xx", "yy"), ("yy", "xx"))],
        }]
        heads, base = snapshot._selection(("both",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)
    bundle = prepare_bundle(documents, plan)
    try:
        assert bundle.projection.selected is projected
        assert bundle.intermediate_rows == bundle.fit["intermediate_rows"] == 4
        assert len(bundle.plan.components[0].clauses) == 2
    finally:
        bundle.close()

    component = plan.components[0]
    first, second = component.clauses
    def with_clauses(*clauses):
        return replace(plan, components=(replace(component, clauses=clauses),))

    omitted = with_clauses(first)
    assert _work_bound(omitted) == 2
    changed_rule = json.loads(json.dumps(second.rule))
    changed_rule["head"]["target"] = "$y"
    typed_rule = json.loads(json.dumps(first.rule))
    typed_rule["head"]["enabled"] = 1
    typed_source = json.loads(json.dumps(first.source_rule))
    typed_source["clauses"][0]["head"]["enabled"] = 1
    mutations = (
        omitted,
        with_clauses(first, first, second),
        with_clauses(first, replace(second, index=0)),
        with_clauses(first, replace(second, index=True)),
        with_clauses(first, replace(second, head="edge")),
        with_clauses(first, replace(second, rule=first.rule)),
        with_clauses(first, replace(second, rule=changed_rule)),
        with_clauses(replace(first, rule=typed_rule), second),
        with_clauses(replace(first, source_rule=typed_source), second),
        replace(plan, components=(replace(component, heads=("edge",)),)),
    )
    for altered in mutations:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            prepare_bundle(documents, altered)
        assert caught.value.reason == "malformed-result"


def test_source_clause_check_accepts_multi_head_recursion(tmp_path, monkeypatch):
    role = {"role_name": "item", "object_type": "node"}
    def rule(source):
        return {
            "body": [{"fact_type": source, "bind": {"item": "$x"}}],
            "head": {"item": "$x"},
        }

    model = {
        "version": 1, "model_id": "two-head-cycle",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
        ],
        "fact_types": [
            {"id": "seed", "reading": "{Node} is a seed", "roles": [role]},
            {"id": "left", "reading": "{Node} is left", "roles": [role],
             "derivation": "derived",
             "derivation_rule": {"clauses": [rule("seed"), rule("right")]}},
            {"id": "right", "reading": "{Node} is right", "roles": [role],
             "derivation": "derived", "derivation_rule": rule("left")},
        ],
    }
    population = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": "two-head-cycle",
                       "source": "synthetic", "covers": ["seed"]},
        "facts": {"seed": [{"item": "a"}]},
    }
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_text(json.dumps(model))
    population_path.write_text(json.dumps(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("left",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)
    assert len(plan.components) == 1
    assert set(plan.components[0].heads) == {"left", "right"}
    bundle = prepare_bundle(documents, plan)
    try:
        assert len(bundle.plan.components[0].clauses) == 3
        assert bundle.intermediate_rows > 0
    finally:
        bundle.close()


def test_first_query(tmp_path, monkeypatch):
    """Default smoke: native when pinned on PATH, fixed protocol tool otherwise."""
    tool = shutil.which("souffle") or _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    try:
        payload = execute_bundle(bundle, executable=tool)
        assert _rows(payload) == [("a",)]
        assert payload["intermediate_rows"] >= 2
        assert verify_souffle_bundle(bundle.path).exit_code == 0
        assert bundle.files["inputs/model.json"] == model.read_bytes()
        assert bundle.files["inputs/candidate.json"] == population.read_bytes()
        original = render_souffle(
            documents["model"], documents["population"],
            model_format="yaml", candidate_format="json",
        )
        assert bundle.files == original.files
        assert bundle.files["program.dl"].endswith(b"\n")
        assert bundle.files["manifest.json"].endswith(b"\n")
        from support.cli_runner import run_main

        from gnd.export import service as export_service

        cli = run_main(["export", "souffle", str(model), str(population), "--json"])
        expected_cli = json.dumps(
            export_service.export_souffle(model, population),
            ensure_ascii=False, allow_nan=False,
        ) + "\n"
        assert (cli.returncode, cli.stdout) == (0, expected_cli.encode("utf-8"))

        # A different valid program is substituted and its manifest hash repaired.
        alternate = render_souffle(
            documents["model"].replace(b"right: 3000", b"right: 1000"),
            documents["population"], model_format="yaml", candidate_format="json",
        )
        assert alternate.exit_code == 0
        altered_program = alternate.files["program.dl"]
        assert altered_program != bundle.files["program.dl"]
        (bundle.path / "program.dl").write_bytes(altered_program)
        manifest_path = bundle.path / "manifest.json"
        manifest = json.loads(manifest_path.read_bytes())
        record = next(item for item in manifest["files"] if item["path"] == "program.dl")
        record.update(bytes=len(altered_program), sha256=sha256(altered_program).hexdigest())
        manifest_path.write_text(json.dumps(manifest))
        assert verify_souffle_bundle(bundle.path).exit_code == 3
        with pytest.raises(derivation_backends.BackendRefused, match="malformed-result"):
            execute_bundle(bundle, executable=tool)
    finally:
        root = bundle.path.parent
        bundle.close()
        assert not root.exists()


def test_prepared_public_rows_and_disclosure(tmp_path, monkeypatch):
    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"]) == {
            "backend": "souffle", "status": "ok", "reason": None,
            "extensions": [{
                "fact_type": "item_is_long", "status": "complete",
                "rows": [{"item": "a"}],
            }],
        }
        assert snapshot.evaluate_result(fact_types=["item_is_long"], max_rows=0)[
            "extensions"
        ] == [{"fact_type": "item_is_long", "status": "output-limit"}]
    monkeypatch.setenv("GND_DISCLOSURE", "customer")
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"]) == {
            "backend": "souffle", "status": "ok", "reason": None,
            "extensions": [{
                "fact_type": "item_is_long", "status": "complete",
                "rows": [{"item": "a"}],
            }],
        }
    with (
        api.prepare_derivations(model, population, backend="souffle") as snapshot,
        pytest.raises((ValueError, PermissionError)),
    ):
        snapshot.evaluate_result(fact_types=["item_is_long"], unredacted=True)


@pytest.mark.parametrize(("csv", "reason"), [
    ("evil\n", "malformed-result"),
    ("s:63\n", "malformed-result"),
    ("n:0:1\n", "malformed-result"),
    ("s:61\ns:61\n", "malformed-result"),
    ("s:61\ts:62\n", "malformed-result"),
])
def test_invalid_native_rows_refuse_without_partial_result(tmp_path, monkeypatch, csv, reason):
    tool = _stub(tmp_path, csv=csv)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    try:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(bundle, executable=tool)
        assert caught.value.reason == reason
    finally:
        bundle.close()


def test_bridge_result_bounds_and_serialization(tmp_path, monkeypatch):
    from gnd import derivation_backend_souffle as bridge

    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    result = {
        "exit_code": 0, "tool": {"version": "2.5", "word_size": 64},
        "extensions": {"item_is_long": [[{"primitive": "String", "value": "a"}]]},
    }
    monkeypatch.setattr(bridge, "run_souffle", lambda *_a, **_k: result)
    try:
        with monkeypatch.context() as patch:
            patch.setattr(bridge, "MAX_RETURNED_CELLS", 0)
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                execute_bundle(bundle)
            assert caught.value.reason == "resource-limit"
        with monkeypatch.context() as patch:
            patch.setattr(bridge, "MAX_OUTPUT_BYTES", 1)
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                execute_bundle(bundle)
            assert caught.value.reason == "resource-limit"
        result["extensions"]["item_is_long"][0][0]["value"] = object()
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(bundle)
        assert caught.value.reason == "malformed-result"
    finally:
        bundle.close()


def test_driver_and_bridge_share_runtime_admission(tmp_path, monkeypatch):
    from tools.measure_souffle_derivations import _runtime_identity

    model, population = _inputs(tmp_path)
    tool = _stub(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    try:
        for version, accepted in (
            ("Version: 2.5 \nWord size: 64 bits\n", True),
            ("Version: 2.6\nWord size: 64 bits\n", False),
            ("Version: 2.5\nWord size: 32 bits\n", False),
        ):
            executable = _stub(tmp_path, version=version)
            if accepted:
                identity = _runtime_identity(Path(executable))
                assert identity["sha256"] == sha256(Path(executable).read_bytes()).hexdigest()
                assert _rows(execute_bundle(bundle, executable=executable)) == [("a",)]
            else:
                with pytest.raises(RuntimeError, match="2.5 64-bit"):
                    _runtime_identity(Path(executable))
                with pytest.raises(derivation_backends.BackendRefused) as caught:
                    execute_bundle(bundle, executable=executable)
                assert caught.value.reason == "missing-runtime"

        unsafe = Path(_stub(tmp_path, version="Version: 2.5\nWord size: 64 bits\n"))
        unsafe.chmod(0o4755)
        with pytest.raises(RuntimeError, match="2.5 64-bit"):
            _runtime_identity(unsafe)
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(bundle, executable=str(unsafe))
        assert caught.value.reason == "execution-failure"
    finally:
        bundle.close()


def test_runtime_identity_rejects_file_drift(tmp_path, monkeypatch):
    from tools import measure_souffle_derivations as measure

    tool = Path(_stub(tmp_path))
    original_run = measure.subprocess.run

    def change_after_version(*args, **kwargs):
        result = original_run(*args, **kwargs)
        tool.write_bytes(tool.read_bytes() + b"# changed after version\n")
        return result

    monkeypatch.setattr(measure.subprocess, "run", change_after_version)
    with pytest.raises(RuntimeError, match="2.5 64-bit"):
        measure._runtime_identity(tool)


def test_missing_tool_width_timeout_and_output_limit(tmp_path, monkeypatch):
    model, population = _inputs(tmp_path)
    tool = _stub(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    try:
        for executable, limits, expected in (
            (str(tmp_path / "absent"), DEFAULT_LIMITS, "missing-runtime"),
            (_stub(tmp_path, version="Version: 2.5\nWord size: 32 bits\n"),
             DEFAULT_LIMITS, "missing-runtime"),
            (_stub(tmp_path, csv="s:61\n" * 100),
             replace(DEFAULT_LIMITS, native_output_bytes=100), "resource-limit"),
        ):
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                execute_bundle(bundle, executable=executable, limits=limits)
            assert caught.value.reason == expected
    finally:
        bundle.close()


def test_public_incompatible_souffle_runtime_refuses_without_rows(tmp_path):
    model, population = _inputs(tmp_path)
    tool = _stub(tmp_path, version="Version: 2.6\nWord size: 64 bits\n")
    with api.prepare_derivations(
        model, population, backend="souffle", backend_runtime=tool,
    ) as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"]) == {
            "backend": "souffle", "status": "refused",
            "reason": "missing-runtime", "extensions": [],
        }
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            snapshot.evaluate(fact_types=["item_is_long"])
        assert caught.value.reason == "missing-runtime"


def test_complete_roster_and_unsupported_filter(tmp_path, monkeypatch):
    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    from dataclasses import replace as update
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(documents, update(plan, heads=()))
    assert caught.value.reason == "unsupported-closure"
    changed = dict(documents)
    changed["model"] = (documents["model"]
                        .replace(b'operator: ">="', b"operator: in")
                        .replace(b"right: 3000", b"right: [2999, 3000]"))
    # The direct exporter owns the unsupported, invalid and work refusal codes.
    unsupported = render_souffle(
        changed["model"], changed["population"],
        model_format="yaml", candidate_format="json",
    )
    assert unsupported.exit_code == 2



def test_wrong_declared_role_refuses_before_publication(tmp_path, monkeypatch):
    from gnd import derivation_backend_souffle as bridge

    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    original = bridge.render_souffle
    def wrong_roles(*args, **kwargs):
        rendered = original(*args, **kwargs)
        assert rendered.exit_code == 0
        symbols = json.loads(rendered.files["symbols.json"])
        relation = next(item for item in symbols["relations"] if item["derived"])
        relation["roles"][0]["name"] = "wrong"
        replacement = json.dumps(symbols).encode()
        rendered.files["symbols.json"] = replacement
        manifest = json.loads(rendered.files["manifest.json"])
        record = next(item for item in manifest["files"] if item["path"] == "symbols.json")
        record.update(bytes=len(replacement), sha256=sha256(replacement).hexdigest())
        rendered.files["manifest.json"] = json.dumps(manifest).encode()
        return rendered
    monkeypatch.setattr(bridge, "render_souffle", wrong_roles)
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(documents, plan)
    assert caught.value.reason == "malformed-result"


def test_wrong_returned_primitive_refuses(tmp_path, monkeypatch):
    from gnd import derivation_backend_souffle as bridge

    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    monkeypatch.setattr(bridge, "run_souffle", lambda *_a, **_k: {
        "exit_code": 0, "tool": {"version": "2.5", "word_size": 64},
        "extensions": {"item_is_long": [[{"primitive": "Integer", "value": "a"}]]},
    })
    try:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(bundle)
        assert caught.value.reason == "malformed-result"
    finally:
        bundle.close()


def test_substituted_valid_bundle_and_unknown_relation(tmp_path, monkeypatch):
    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    first = prepare_bundle(documents, plan)
    second_model, second_population = _inputs(tmp_path / "second", threshold=1000)
    second_plan, second_documents = _plan(
        second_model, second_population, monkeypatch, tool
    )
    second = prepare_bundle(second_documents, second_plan)
    try:
        for name, data in second.files.items():
            target = first.path / name
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        assert verify_souffle_bundle(first.path).exit_code == 0
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(first, executable=tool)
        assert caught.value.reason == "malformed-result"
    finally:
        first.close()
        second.close()

    fresh = prepare_bundle(documents, plan)
    try:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(fresh, executable=_stub(tmp_path, extra=True))
        assert caught.value.reason == "malformed-result"
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            execute_bundle(
                fresh, executable=_stub(tmp_path, delay=2),
                deadline=time.monotonic() + 0.1,
            )
        assert caught.value.reason == "timeout"
    finally:
        root = fresh.path.parent
        fresh.close()
        assert not root.exists()


def test_render_budget_and_unsupported_precedence(tmp_path):
    model, population = _inputs(tmp_path)
    source = model.read_bytes()
    facts = population.read_bytes()
    valid = render_souffle(source, facts, model_format="yaml", candidate_format="json")
    assert valid.exit_code == 0
    cap = valid.counts["emission_visits"]
    assert cap > 1
    at = render_souffle(
        source, facts, model_format="yaml", candidate_format="json",
        limits=replace(DEFAULT_LIMITS, emission_visits=cap),
    )
    past = render_souffle(
        source, facts, model_format="yaml", candidate_format="json",
        limits=replace(DEFAULT_LIMITS, emission_visits=cap - 1),
    )
    assert at.exit_code == 0
    assert (past.exit_code, past.reason) == (4, "work-limit")
    unsupported = source.replace(b"fn: sub", b"fn: mul")
    refused = render_souffle(
        unsupported, facts, model_format="yaml", candidate_format="json",
    )
    assert refused.exit_code == 2
    exhausted = render_souffle(
        unsupported, facts, model_format="yaml", candidate_format="json",
        limits=replace(DEFAULT_LIMITS, emission_visits=1),
    )
    assert (exhausted.exit_code, exhausted.reason) == (4, "work-limit")


@pytest.mark.derivation_oracle
@pytest.mark.parametrize(("end", "expected"), [(2999, []), (3000, [("edge",)])])
def test_native_integer_edge_and_empty_head(tmp_path, monkeypatch, end, expected):
    tool = shutil.which("souffle")
    assert tool, "the selected native lane requires Soufflé 2.5 on PATH"
    model, population = _inputs(
        tmp_path, spans=[{"item": "edge", "start": 0, "end": end}],
    )
    plan, documents = _plan(model, population, monkeypatch, tool)
    bundle = prepare_bundle(documents, plan)
    try:
        assert _rows(execute_bundle(bundle, executable=tool)) == expected
    finally:
        bundle.close()


@pytest.mark.derivation_oracle
def test_native_complete_join_cycle_count_and_negation(tmp_path, monkeypatch):
    tool = shutil.which("souffle")
    assert tool, "the selected native lane requires Soufflé 2.5 on PATH"
    role = lambda name, kind: {"role_name": name, "object_type": kind}
    atom = lambda name, **bind: {"fact_type": name, "bind": bind}
    pair = [role("source", "node"), role("target", "node")]
    model_document = {
        "version": 1, "model_id": "souffle-complete",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "count", "name": "Count", "kind": "value", "primitive": "Integer"},
        ],
        "fact_types": [
            {"id": "edge", "reading": "{Node} links to {Node}", "roles": pair},
            {"id": "blocked", "reading": "{Node} is blocked",
             "roles": [role("target", "node")]},
            {"id": "reach", "reading": "{Node} reaches {Node}", "roles": pair,
             "derivation": "derived", "derivation_rule": {"clauses": [
                 {"body": [atom("edge", source="$x", target="$y")],
                  "head": {"source": "$x", "target": "$y"}},
                 {"body": [atom("edge", source="$x", target="$z"),
                           atom("reach", source="$z", target="$y")],
                  "head": {"source": "$x", "target": "$y"}},
             ]}},
            {"id": "clear", "reading": "{Node} can reach {Node}", "roles": pair,
             "derivation": "derived", "derivation_rule": {
                 "body": [atom("reach", source="$x", target="$y")],
                 "negate": [atom("blocked", target="$y")],
                 "head": {"source": "$x", "target": "$y"},
             }},
            {"id": "degree", "reading": "{Node} has {Count} outgoing",
             "roles": [role("source", "node"), role("count", "count")],
             "derivation": "derived", "derivation_rule": {
                 "body": [atom("edge", source="$x", target="$y")],
                 "aggregate": {"fn": "count", "of": "$y", "over": ["$y"],
                               "as": "$n"},
                 "head": {"source": "$x", "count": "$n"},
             }},
            {"id": "degree_copy", "reading": "{Node} has copied {Count}",
             "roles": [role("source", "node"), role("count", "count")],
             "derivation": "derived", "derivation_rule": {
                 "body": [atom("degree", source="$x", count="$n")],
                 "head": {"source": "$x", "count": "$n"},
             }},
            {"id": "branch", "reading": "{Node} branches",
             "roles": [role("source", "node")],
             "derivation": "derived", "derivation_rule": {
                 "body": [atom("degree", source="$x", count="$n")],
                 "where": [{"left": "$n", "operator": ">=", "right": 2}],
                 "head": {"source": "$x"},
             }},
            {"id": "spare", "reading": "{Node} has a spare edge",
             "roles": [role("source", "node")],
             "derivation": "derived", "derivation_rule": {
                 "body": [atom("edge", source="$x", target="$y")],
                 "head": {"source": "$x"},
             }},
        ],
    }
    population_document = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": "souffle-complete",
                       "source": "synthetic", "covers": ["edge", "blocked"]},
        "facts": {
            "edge": [{"source": a, "target": b} for a, b in
                     [("A", "B"), ("A", "C"), ("B", "C"), ("C", "D")]],
            "blocked": [{"target": "C"}],
        },
    }
    model = tmp_path / "model.orm.json"
    population = tmp_path / "base.pop.json"
    model.write_text(json.dumps(model_document))
    population.write_text(json.dumps(population_document))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    heads = ("reach", "clear", "degree", "degree_copy", "branch")
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        selected, base = snapshot._selection(heads)
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            selected, base, "souffle",
        )
        documents = dict(snapshot._documents)
        native = snapshot.evaluate_result(fact_types=list(heads))
    assert native["status"] == "ok", native["reason"]
    expected = {
        "reach": {("A", "B"), ("A", "C"), ("A", "D"),
                  ("B", "C"), ("B", "D"), ("C", "D")},
        "clear": {("A", "B"), ("A", "D"), ("B", "D"), ("C", "D")},
        "degree": {("A", 2), ("B", 1), ("C", 1)},
        "degree_copy": {("A", 2), ("B", 1), ("C", 1)},
        "branch": {("A",)},
    }
    assert set(plan.heads) == set(expected)
    for item in native["extensions"]:
        names = [name for name, _primitive in plan.roles[item["fact_type"]]]
        assert item["status"] == "complete"
        assert {tuple(row[name] for name in names) for row in item["rows"]} == expected[
            item["fact_type"]
        ]
    bundle = prepare_bundle(documents, plan)
    try:
        payload = execute_bundle(bundle, executable=tool)
        for head, rows in expected.items():
            assert set(map(tuple, payload["relations"][head])) == rows
    finally:
        bundle.close()


def test_empty_head_and_incomplete_coverage_are_distinct(tmp_path, monkeypatch):
    tool = _stub(tmp_path, csv="")
    model, population = _inputs(tmp_path, spans=[])
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"])["extensions"] == [
            {"fact_type": "item_is_long", "status": "complete", "rows": []}
        ]
    document = json.loads(population.read_bytes())
    document["population"]["covers"] = []
    document["facts"] = {}
    population.write_text(json.dumps(document))
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"])["extensions"] == [
            {"fact_type": "item_is_long", "status": "unavailable",
             "reason": "incomplete-coverage"}
        ]


def test_preflight_refusals_never_invoke_tool(tmp_path, monkeypatch):
    from gnd import derivation_backend_souffle as bridge

    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    plan, documents = _plan(model, population, monkeypatch, tool)
    calls = []
    monkeypatch.setattr(bridge, "run_souffle", lambda *a, **k: calls.append((a, k)))
    changed = dict(documents)
    changed["model"] = (documents["model"]
                        .replace(b'operator: ">="', b"operator: in")
                        .replace(b"right: 3000", b"right: [2999, 3000]"))
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(changed, plan)
    assert caught.value.reason == "malformed-result"
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(
            documents, plan, limits=replace(DEFAULT_LIMITS, emission_visits=1)
        )
    assert caught.value.reason == "resource-limit"
    assert calls == []


def test_unlisted_export_code_is_value_free():
    from gnd.derivation_backend_souffle import _refusal

    assert _refusal(1).reason == "malformed-result"
    assert [_refusal(code).reason for code in (2, 3, 4)] == [
        "unsupported-feature", "malformed-result", "resource-limit"
    ]


def test_count_copy_uses_supplying_relation_bound():
    from gnd.derivation_backend_souffle import _work_bound
    from gnd.derivation_backends import Clause, Component, Plan
    from gnd.extensions import _TypedRelation

    edge = _TypedRelation(
        "edge", (("source", "String"), ("target", "String")),
        (("A", "B"), ("B", "C")),
    )
    degree = {
        "body": [{"fact_type": "edge",
                  "bind": {"source": "$x", "target": "$y"}}],
        "aggregate": {"fn": "count", "of": "$y", "over": ["$y"], "as": "$n"},
        "head": {"source": "$x", "count": "$n"},
    }
    copied = {
        "body": [{"fact_type": "degree",
                  "bind": {"source": "$x", "count": "$n"}}],
        "head": {"source": "$x", "count": "$n"},
    }
    plan = Plan(
        ("degree", "degree_copy"),
        (Component(("degree",), (Clause("degree", 0, ("aggregate",),
                                        degree, degree),)),
         Component(("degree_copy",), (Clause("degree_copy", 0, ("positive",),
                                             copied, copied),))),
        {"degree": (("source", "String"), ("count", "Integer")),
         "degree_copy": (("source", "String"), ("count", "Integer"))},
        {"edge": edge},
    )
    assert _work_bound(plan) == 10
    bad_copy = dict(copied, body=[
        {"fact_type": "unknown", "bind": {"source": "$x", "count": "$n"}}
    ])
    bad_clause = replace(plan.components[1].clauses[0], rule=bad_copy)
    bad_component = replace(plan.components[1], clauses=(bad_clause,))
    bad_plan = replace(plan, components=(plan.components[0], bad_component))
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        _work_bound(bad_plan)
    assert caught.value.reason == "unsupported-feature"


def test_aggregate_bound_sums_swapped_count_roles_before_join():
    from gnd.derivation_backend_souffle import _work_bound
    from gnd.derivation_backends import Clause, Component, Plan
    from gnd.extensions import _TypedRelation

    rows = tuple((number, number) for number in range(2, 502))
    base = _TypedRelation("base", (("x", "Integer"), ("y", "Integer")), rows)
    other = _TypedRelation("other", (("x", "Integer"),), tuple((n,) for n in range(500)))
    clauses = []
    for ordinal, head in enumerate((
        {"left": "$x", "right": "$n"},
        {"left": "$n", "right": "$x"},
    )):
        rule = {
            "body": [{"fact_type": "base", "bind": {"x": "$x", "y": "$y"}}],
            "aggregate": {"fn": "count", "of": "$y", "over": ["$y"], "as": "$n"},
            "head": head,
        }
        clauses.append(Clause("grouped", ordinal, ("aggregate",), rule, rule))
    join = {
        "body": [
            {"fact_type": "grouped", "bind": {"left": "$a", "right": "$b"}},
            {"fact_type": "other", "bind": {"x": "$c"}},
        ],
        "head": {"left": "$a"},
    }
    plan = Plan(
        ("grouped", "joined"),
        (Component(("grouped",), tuple(clauses)),
         Component(("joined",), (Clause("joined", 0, ("positive",), join, join),))),
        {"grouped": (("left", "Integer"), ("right", "Integer")),
         "joined": (("left", "Integer"),)},
        {"base": base, "other": other},
    )
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        _work_bound(plan)
    assert caught.value.reason == "resource-limit"


def test_count_helper_anchor_scan_is_charged_before_native_launch():
    from gnd.derivation_backend_souffle import _work_bound
    from gnd.derivation_backends import Clause, Component, Plan
    from gnd.extensions import _TypedRelation

    rule = {
        "body": [{"fact_type": "sample",
                  "bind": {"group": "$g", "value": "$v"}}],
        "aggregate": {"fn": "count", "of": "$v", "over": ["$v"], "as": "$n"},
        "head": {"group": "$g", "count": "$n"},
    }
    roles = (("group", "String"), ("value", "String"))
    def plan_with(size):
        sample = _TypedRelation(
            "sample", roles, tuple(("g", f"v{i}") for i in range(size))
        )
        return Plan(
            ("counted",),
            (Component(("counted",),
                       (Clause("counted", 0, ("aggregate",), rule, rule),)),),
            {"counted": (("group", "String"), ("count", "Integer"))},
            {"sample": sample},
        )

    # The exporter emits an outer c0 anchor and an inner c0 count scan.
    assert _work_bound(plan_with(315)) == 315 * 315 + 2 * 315
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        _work_bound(plan_with(316))
    assert caught.value.reason == "resource-limit"


def test_count_values_circulating_in_positive_component_are_bounded():
    from gnd.derivation_backend_souffle import _work_bound
    from gnd.derivation_backends import Clause, Component, Plan
    from gnd.extensions import _TypedRelation
    from gnd.model import _rule_derivation_unstratified

    nodes = tuple(f"n{i}" for i in range(10))
    counted_from_sample = {
        "body": [{"fact_type": "sample",
                  "bind": {"source": "$x", "value": "$y"}}],
        "aggregate": {"fn": "count", "of": "$y", "over": ["$y"], "as": "$n"},
        "head": {"source": "$x", "count": "$n"},
    }
    counted_from_relay = {
        "body": [{"fact_type": "relay",
                  "bind": {"source": "$x", "count": "$n"}}],
        "head": {"source": "$x", "count": "$n"},
    }
    relay = {
        "body": [
            {"fact_type": "step", "bind": {"source": "$x", "target": "$z"}},
            {"fact_type": "counted", "bind": {"source": "$z", "count": "$n"}},
        ],
        "head": {"source": "$x", "count": "$n"},
    }
    joined = {
        "body": [
            {"fact_type": "relay", "bind": {"source": "$x", "count": "$n"}},
            {"fact_type": "other",
             "bind": {name: f"$v{i}" for i, name in enumerate("abcd")}},
        ],
        "head": {"source": "$x"},
    }
    # Aggregate edges leave the SCC, while counted and relay form a positive
    # cycle. The model's stratification rule therefore admits this shape.
    model = {"fact_types": [
        {"id": "sample"}, {"id": "step"}, {"id": "other"},
        {"id": "counted", "derivation": "derived", "derivation_rule": {
            "clauses": [counted_from_sample, counted_from_relay]}},
        {"id": "relay", "derivation": "derived", "derivation_rule": relay},
        {"id": "joined", "derivation": "derived", "derivation_rule": joined},
    ]}
    assert _rule_derivation_unstratified(model) == []
    sample_roles = (("source", "String"), ("value", "String"))
    step_roles = (("source", "String"), ("target", "String"))
    other_roles = tuple((name, "String") for name in "abcd")
    pair_roles = (("source", "String"), ("count", "Integer"))
    sample = _TypedRelation(
        "sample", sample_roles,
        tuple((node, f"v{value}") for i, node in enumerate(nodes)
              for value in range(1 + (i >= 5))),
    )
    step = _TypedRelation(
        "step", step_roles,
        tuple((node, nodes[(i + 1) % len(nodes)]) for i, node in enumerate(nodes)),
    )
    other = _TypedRelation(
        "other", other_roles,
        tuple(tuple(nodes[index // (10 ** place) % 10] for place in range(4))
              for index in range(6000)),
    )
    components = (
        Component(("counted", "relay"), (
            Clause("counted", 0, ("aggregate", "recursive"),
                   counted_from_sample, model["fact_types"][3]["derivation_rule"]),
            Clause("counted", 1, ("recursive",),
                   counted_from_relay, model["fact_types"][3]["derivation_rule"]),
            Clause("relay", 0, ("recursive",), relay, relay),
        )),
        Component(("joined",), (Clause("joined", 0, ("positive",), joined, joined),)),
    )
    plan = Plan(
        ("counted", "relay", "joined"), components,
        {"counted": pair_roles, "relay": pair_roles,
         "joined": (("source", "String"),)},
        {"sample": sample, "step": step, "other": other},
    )
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        _work_bound(plan)
    assert caught.value.reason == "resource-limit"

    small = replace(plan, base={
        "sample": _TypedRelation("sample", sample_roles,
                                 (("n0", "v0"), ("n0", "v1"))),
        "step": _TypedRelation("step", step_roles,
                               (("n0", "n1"), ("n1", "n0"))),
        "other": _TypedRelation("other", other_roles,
                                (("n0", "n0", "n0", "n0"),)),
    })
    assert _work_bound(small) <= derivation_backends.MAX_INTERMEDIATE_ROWS

    internal = dict(counted_from_sample, body=[
        *counted_from_sample["body"],
        {"fact_type": "relay", "bind": {"source": "$x", "count": "$prior"}},
    ])
    clauses = (replace(components[0].clauses[0], rule=internal),
               *components[0].clauses[1:])
    unproved = replace(small, components=(
        replace(components[0], clauses=clauses), components[1],
    ))
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        _work_bound(unproved)
    assert caught.value.reason == "resource-limit"


def test_aggregate_does_not_inflate_independent_recursive_domain():
    from gnd.derivation_backend_souffle import _work_bound
    from gnd.derivation_backends import Clause, Component, Plan
    from gnd.extensions import _TypedRelation

    base = _TypedRelation(
        "base", (("name", "String"), ("value", "Integer")),
        (("a", 1), ("b", 2)),
    )
    aggregate = {
        "body": [{"fact_type": "base",
                  "bind": {"name": "$x", "value": "$n"}}],
        "aggregate": {"fn": "count", "of": "$n", "over": ["$n"], "as": "$c"},
        "head": {"name": "$x", "count": "$c"},
    }
    recursive = {
        "body": [{"fact_type": "closure",
                  "bind": {"name": "$x", "value": "$n"}}],
        "head": {"name": "$x", "value": "$n"},
    }
    plan = Plan(
        ("counted", "closure"),
        (Component(("counted",),
                   (Clause("counted", 0, ("aggregate",), aggregate, aggregate),)),
         Component(("closure",),
                   (Clause("closure", 0, ("recursive",), recursive, recursive),))),
        {"counted": (("name", "String"), ("count", "Integer")),
         "closure": (("name", "String"), ("value", "Integer"))},
        {"base": base},
    )
    assert _work_bound(plan) <= derivation_backends.MAX_INTERMEDIATE_ROWS


def test_worker_group_and_parent_root_reaped_after_hang(tmp_path):
    from gnd import derivation_backend_process as process

    marker = tmp_path / "child.json"
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        process.execute(_HungSouffleWorker(marker), None, {}, "souffle", deadline=1.5)
    assert caught.value.reason == "timeout"
    record = json.loads(marker.read_text())
    assert not Path(record["root"]).exists()
    limit = time.monotonic() + 2
    while time.monotonic() < limit:
        try:
            os.kill(record["pid"], 0)
        except ProcessLookupError:
            break
        time.sleep(0.01)
    else:
        pytest.fail("worker descendant survived group cleanup")


@pytest.mark.parametrize("descendant", [False, True])
def test_worker_exit_before_frame_reaps_group_without_masking_failure(tmp_path, descendant):
    from gnd import derivation_backend_process as process

    marker = tmp_path / "exited-worker.json"
    unrelated = subprocess.Popen(
        [sys.executable, "-B", "-c", "import time; time.sleep(5)"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        began = time.monotonic()
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            process.execute(
                _ExitBeforeFrameWorker(marker, descendant), None, {}, "souffle",
                deadline=1.5,
            )
        assert caught.value.reason == "execution-failure"
        assert time.monotonic() - began < 3
        record = json.loads(marker.read_text())
        assert not Path(record["root"]).exists()
        assert unrelated.poll() is None
        if descendant:
            limit = time.monotonic() + 2
            while time.monotonic() < limit:
                try:
                    os.kill(record["pid"], 0)
                except ProcessLookupError:
                    break
                time.sleep(0.01)
            else:
                pytest.fail("worker descendant survived group cleanup")
        else:
            assert record["pid"] is None
    finally:
        if unrelated.poll() is None:
            unrelated.kill()
        unrelated.wait()


def test_ready_resistant_descendant_is_gone_before_root_cleanup(tmp_path):
    from gnd import derivation_backend_process as process

    marker = tmp_path / "resistant-worker.json"
    unrelated = subprocess.Popen(
        [sys.executable, "-B", "-c", "import time; time.sleep(5)"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            process.execute(
                _ResistantExitWorker(marker), None, {}, "souffle", deadline=1.5,
            )
        assert caught.value.reason == "execution-failure"
        record = json.loads(marker.read_text())
        assert not Path(record["root"]).exists()
        assert unrelated.poll() is None
        limit = time.monotonic() + 2
        while time.monotonic() < limit:
            try:
                os.killpg(record["group"], 0)
            except ProcessLookupError:
                break
            except PermissionError:
                pass  # Darwin may briefly report EPERM for a reaped group.
            time.sleep(0.01)
        else:
            pytest.fail("worker group survived cleanup")
    finally:
        if unrelated.poll() is None:
            unrelated.kill()
        unrelated.wait()


@pytest.mark.parametrize("survives", [False, True])
def test_group_cleanup_waits_within_one_allowance(monkeypatch, survives):
    from types import SimpleNamespace

    from gnd import derivation_backend_process as process

    clock = [0.0]
    events = []
    probes = [0]

    class ReapedLeader:
        pid = 12345

        def join(self, timeout):
            events.append(("join", timeout))

        def is_alive(self):
            return False

    class Private:
        def cleanup(self):
            events.append(("remove", clock[0]))

    def killpg(group, sig):
        assert group == 12345
        events.append(("signal", sig))
        if sig == 0:
            probes[0] += 1
            if probes[0] == 1:
                raise PermissionError
            if not survives and clock[0] >= 0.04:
                raise ProcessLookupError

    def sleep(seconds):
        assert 0 < seconds <= 0.01
        clock[0] += seconds

    monkeypatch.setattr(process, "os", SimpleNamespace(killpg=killpg))
    monkeypatch.setattr(
        process, "time",
        SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep),
    )
    failed = process._cleanup_worker(
        ReapedLeader(), SimpleNamespace(is_set=lambda: True), Private(),
    )
    assert failed is survives
    removed = [value for kind, value in events if kind == "remove"]
    assert len(removed) == 1
    if survives:
        assert removed[0] == process.CLEANUP_SECONDS
    else:
        assert 0.04 <= removed[0] < process.CLEANUP_SECONDS
    assert [value for kind, value in events if kind == "signal" and value != 0] == [
        signal.SIGTERM, signal.SIGKILL,
    ]


def test_private_cleanup_error_is_reported(monkeypatch):
    from types import SimpleNamespace

    from gnd import derivation_backend_process as process

    class ReapedLeader:
        pid = 12345

        def join(self, _timeout):
            pass

        def is_alive(self):
            return False

    class Private:
        def cleanup(self):
            raise OSError("controlled removal failure")

    def no_group(_group, _sig):
        raise ProcessLookupError

    monkeypatch.setattr(process, "os", SimpleNamespace(killpg=no_group))
    assert process._cleanup_worker(
        ReapedLeader(), SimpleNamespace(is_set=lambda: True), Private(),
    )


def test_disappeared_group_receives_no_second_signal(monkeypatch):
    from types import SimpleNamespace

    from gnd import derivation_backend_process as process

    signals = []
    present = [True]

    def killpg(_group, sig):
        if sig == 0 and not present[0]:
            raise ProcessLookupError
        if sig != 0:
            signals.append(sig)
            present[0] = False

    class ReapedLeader:
        pid = 12345

        def join(self, _timeout):
            pass

        def is_alive(self):
            return False

    monkeypatch.setattr(process, "os", SimpleNamespace(killpg=killpg))
    assert not process._cleanup_worker(
        ReapedLeader(), SimpleNamespace(is_set=lambda: True), None,
    )
    assert signals == [signal.SIGTERM]


@pytest.mark.parametrize("original_failure", [False, True])
def test_cleanup_failure_preserves_refusal_precedence(tmp_path, monkeypatch, original_failure):
    from gnd import derivation_backend_process as process

    cleanup = process._cleanup_worker

    def failing_cleanup(*args):
        cleanup(*args)
        return True

    monkeypatch.setattr(process, "_cleanup_worker", failing_cleanup)
    if original_failure:
        adapter = _ExitBeforeFrameWorker(tmp_path / "failed-worker.json", False)
        plan = None
    else:
        adapter = _CompletedGroupWorker()
        plan = derivation_backends.Plan((), (), {}, {})
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        process.execute(adapter, plan, {}, "souffle", deadline=1.5)
    assert caught.value.reason == (
        "execution-failure" if original_failure else "close-failure"
    )


def test_partial_worker_frame_obeys_deadline():
    from multiprocessing import Pipe

    from gnd.derivation_backend_process import _receive

    reader, writer = Pipe(duplex=False)
    try:
        os.write(writer.fileno(), b"\x00\x00\x00\x04ab")
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            _receive(reader, time.monotonic() + 0.02, "souffle")
        assert caught.value.reason == "timeout"
    finally:
        reader.close()
        writer.close()


def test_adapter_uses_outer_deadline_at_4999_and_5000_ms(tmp_path, monkeypatch):
    from types import SimpleNamespace

    from gnd import derivation_backend_souffle as bridge

    clock = [4.999]
    seen = []
    monkeypatch.setattr(bridge, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(
        bridge, "prepare_bundle",
        lambda *_args, **kwargs: seen.append(("compile", kwargs)) or SimpleNamespace(close=lambda: None),
    )
    monkeypatch.setattr(
        bridge, "execute_bundle",
        lambda *_args, **kwargs: seen.append(("execute", kwargs)) or {},
    )
    adapter = SouffleAdapter()
    adapter.configure_worker(str(tmp_path), 5.0)
    try:
        bundle = adapter.compile(None, {})
        assert adapter.execute(bundle, {}) == {}
        assert seen[1][1]["deadline"] == 5.0
        assert seen[1][1]["worker_group"] is True
        clock[0] = 5.0
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            adapter.execute(bundle, {})
        assert caught.value.reason == "timeout"
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            adapter.compile(None, {})
        assert caught.value.reason == "timeout"
        assert len(seen) == 2
    finally:
        adapter.close()


def test_export_refusal_codes_remain_distinct():
    from ruamel.yaml import YAML

    model = YAML(typ="safe").load((FIXTURE / "model.orm.yaml").read_bytes())
    population = (FIXTURE / "base.pop.json").read_bytes()
    rule = model["fact_types"][1]["derivation_rule"]
    model["constraints"] = [{
        "id": "interval", "type": "guarded", "modality": "alethic",
        "source": "explicit", "status": "confirmed", "antecedent": rule["body"],
        "consequent": {"any_of": [
            {"comparison": {"left": "$a", "operator": ">=", "right": 1}},
            {"comparison": {"left": "$b", "operator": "=", "right": 0}},
        ]},
        "provenance": {"user_quote": "Start after zero or end at zero."},
    }]
    raw = json.dumps(model).encode()
    result = render_souffle(raw, population, model_format="json", candidate_format="json")
    assert (result.exit_code, result.reason, result.files) == (
        2, "guarded-disjunction-unsupported", {}
    )
    invalid = raw.replace(b'"args": ["$b", "$a"]', b'"args": []')
    assert invalid != raw
    result = render_souffle(
        invalid, population, model_format="json", candidate_format="json"
    )
    assert (result.exit_code, result.reason, result.files) == (
        3, "input-invalid", {}
    )


def test_exact_emission_visit_boundary():
    role = {"role_name": "x", "object_type": "x"}
    facts = [{"id": "base", "reading": "{X} is base", "roles": [role]}]
    for number in range(2):
        prior = "base" if number == 0 else "h0"
        facts.append({
            "id": f"h{number}", "reading": "{X} is head",
            "roles": [role], "derivation": "derived",
            "derivation_rule": {
                "body": [{"fact_type": prior, "bind": {"x": "$x"}}],
                "head": {"x": "$x"},
            },
        })
    model = {
        "version": 1, "model_id": "visit-boundary",
        "object_types": [
            {"id": "x", "name": "X", "kind": "value", "primitive": "String"}
        ],
        "fact_types": facts,
    }
    population = {
        "format_version": 2,
        "population": {
            "model": "model.orm.json", "model_id": "visit-boundary",
            "source": "synthetic", "covers": ["base"],
        },
        "facts": {"base": [{"x": str(value)} for value in range(12)]},
    }
    raw_model, raw_population = json.dumps(model).encode(), json.dumps(population).encode()
    enough = render_souffle(
        raw_model, raw_population, model_format="json", candidate_format="json",
        limits=replace(DEFAULT_LIMITS, emission_visits=36),
    )
    short = render_souffle(
        raw_model, raw_population, model_format="json", candidate_format="json",
        limits=replace(DEFAULT_LIMITS, emission_visits=35),
    )
    assert enough.exit_code == 0
    assert enough.counts["emission_visits"] == 36
    assert (short.exit_code, short.reason, short.files) == (4, "work-limit", {})


def test_deadline_at_4999_and_5000_milliseconds(monkeypatch):
    from types import SimpleNamespace

    from gnd import derivation_backend_souffle as bridge

    clock = [4.999]
    calls = []
    bundle = SimpleNamespace(
        path=Path("unused"), files={}, heads=("head",),
        roles={"head": (("item", "String"),)}, intermediate_rows=0,
    )
    monkeypatch.setattr(bridge, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    monkeypatch.setattr(
        bridge, "verify_souffle_bundle",
        lambda _path, limits: SimpleNamespace(exit_code=0, files={}),
    )
    def run(*_args, **_kwargs):
        calls.append(1)
        return {
            "exit_code": 0, "tool": {"version": "2.5", "word_size": 64},
            "extensions": {"head": [[{"primitive": "String", "value": "a"}]]},
        }
    monkeypatch.setattr(bridge, "run_souffle", run)
    assert execute_bundle(bundle, deadline=5.0)["relations"] == {"head": [["a"]]}
    clock[0] = 5.0
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        execute_bundle(bundle, deadline=5.0)
    assert caught.value.reason == "timeout"
    assert calls == [1]


def test_sigterm_unwinds_worker_bundle(tmp_path):
    import subprocess

    marker = tmp_path / "bundle-path"
    code = """
import pathlib, signal, sys, tempfile
from types import SimpleNamespace
from gnd import derivation_backend_souffle as bridge

directory = tempfile.TemporaryDirectory(dir=sys.argv[2])
bridge.prepare_bundle = lambda *_a, **_k: SimpleNamespace(close=directory.cleanup)
adapter = bridge.SouffleAdapter()
adapter.compile(None, {})
pathlib.Path(sys.argv[1]).write_text(directory.name)
try:
    signal.pause()
finally:
    adapter.close()
"""
    child = subprocess.Popen(
        [sys.executable, "-B", "-c", code, str(marker), str(tmp_path)],
        stdout=subprocess.DEVNULL, stderr=subprocess.PIPE,
    )
    try:
        limit = time.monotonic() + 5
        while not marker.exists() and child.poll() is None and time.monotonic() < limit:
            time.sleep(0.01)
        assert marker.exists(), child.stderr.read().decode() if child.poll() is not None else ""
        bundle_path = Path(marker.read_text())
        assert bundle_path.exists()
        child.terminate()
        assert child.wait(timeout=5) == 1
        assert not bundle_path.exists()
    finally:
        if child.poll() is None:
            child.kill()
            child.wait(timeout=5)
        child.stderr.close()


def test_deadline_after_verification(monkeypatch):
    from types import SimpleNamespace

    from gnd import derivation_backend_souffle as bridge

    clock = [4.9]
    bundle = SimpleNamespace(path=Path("unused"), files={}, heads=(), roles={},
                             intermediate_rows=0)
    monkeypatch.setattr(bridge, "time", SimpleNamespace(monotonic=lambda: clock[0]))
    def verify(_path, *, limits):
        clock[0] = 5.0
        return SimpleNamespace(exit_code=0, files={})
    monkeypatch.setattr(bridge, "verify_souffle_bundle", verify)
    monkeypatch.setattr(bridge, "run_souffle",
                        lambda *_a, **_k: pytest.fail("ran after deadline"))
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        execute_bundle(bundle, deadline=5.0)
    assert caught.value.reason == "timeout"


def test_public_membership_refuses_before_worker(tmp_path, monkeypatch):
    from gnd import derivation_backend_process as process

    tool = _stub(tmp_path)
    model, population = _inputs(tmp_path)
    source = model.read_bytes()
    model.write_bytes(
        source.replace(b'operator: ">="', b"operator: in")
              .replace(b"right: 3000", b"right: [2999, 3000]")
    )
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    monkeypatch.setattr(
        process, "execute",
        lambda *_args, **_kwargs: pytest.fail("worker invoked after refusal"),
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        assert snapshot.evaluate_result(fact_types=["item_is_long"]) == {
            "backend": "souffle", "status": "refused",
            "reason": "unsupported-feature", "extensions": [],
        }


@pytest.mark.derivation_oracle
def test_native_projected_generator_matrix(tmp_path, monkeypatch):
    """A public selection must execute real projected clauses and typed rows."""
    from tools import measure_prepared_derivations as corpus

    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    names = ["q_join_02", "q_anti_00", "q_filter_00", "q_recursive_00"]
    model = tmp_path / "all.orm.json"
    population = tmp_path / "base.pop.json"
    document = corpus.population_document(6200)
    expected = corpus.expected_answers(document)
    model.write_bytes(corpus.encoded(corpus.model_document(corpus.heads())))
    population.write_bytes(corpus.encoded(document))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(
        model, population, backend="souffle", max_input_bytes=corpus.MAX_BYTES
    ) as snapshot:
        heads, base = snapshot._selection((names[0],))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        bundle = prepare_bundle(dict(snapshot._documents), plan)
        try:
            assert bundle.projection.selected
            assert bundle.fit["input_rows"] < 6200
            assert "q_anti_00" not in bundle.files["inputs/model.json"].decode()
            assert verify_souffle_bundle(bundle.path).exit_code == 0
            original = bundle.projection
            bundle.projection = replace(original, identity="0" * 64)
            with pytest.raises(derivation_backends.BackendRefused, match="malformed-result"):
                execute_bundle(bundle, executable=tool)
            bundle.projection = original
            assert set(map(tuple, execute_bundle(bundle, executable=tool)["relations"][names[0]])) == {
                tuple(row[key] for key in ("id", "target")) for row in expected[names[0]]["rows"]
            }
        finally:
            bundle.close()
        for name in names:
            result = snapshot.evaluate_result(fact_types=[name], max_rows=10000)
            assert result["status"] == "ok", result
            corpus.compare(result["extensions"], [name], expected)
        # Domain count and expression arithmetic remain explicit unsupported cases.
        for name in ("q_aggregate_00", "q_exact_00"):
            result = snapshot.evaluate_result(fact_types=[name])
            assert result["status"] == "refused"
            assert result["reason"] == "unsupported-feature"


@pytest.mark.derivation_oracle
def test_projected_irrelevant_and_required_oversize(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    model = tmp_path / "all.orm.json"
    population = tmp_path / "base.pop.json"
    document = corpus.population_document(6200)
    document["facts"]["archive_00"] = [
        {"id": f"overflow-{index:06d}", "target": f"n{index % 12:02d}"}
        for index in range(260001)
    ]
    expected = corpus.expected_answers(document)
    model.write_bytes(corpus.encoded(corpus.model_document(corpus.heads())))
    population.write_bytes(corpus.encoded(document))
    assert population.stat().st_size > 10 * 1024 * 1024
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(
        model, population, backend="souffle", max_input_bytes=corpus.MAX_BYTES
    ) as snapshot:
        irrelevant = snapshot.evaluate_result(fact_types=["q_join_02"], max_rows=10000)
        assert irrelevant["status"] == "ok", irrelevant
        corpus.compare(irrelevant["extensions"], ["q_join_02"], expected)
        required = snapshot.evaluate_result(fact_types=["q_join_00"])
        assert required == {
            "backend": "souffle", "status": "refused",
            "reason": "resource-limit", "extensions": [],
        }


def test_projected_native_ceiling_equality_and_overflow(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model = tmp_path / "combined.orm.json"
    population = tmp_path / "combined.pop.json"
    document = corpus.population_document(200)
    # The large negative input survives projection even though positive work
    # and returned rows stay small.
    document["facts"]["blocked"] = [{"id": f"blocked-{i:03d}"} for i in range(1000)]
    document["facts"]["link"] = [
        {"id": f"link-{i:03d}", "target": f"n{i % 12:02d}"}
        for i in range(500)
    ]
    model.write_bytes(corpus.encoded(corpus.model_document(
        ["q_anti_00", "q_join_02"])))
    population.write_bytes(corpus.encoded(document))
    tool = _stub(tmp_path)
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        for name in ("q_anti_00", "q_join_02"):
            heads, base = snapshot._selection((name,))
            plan = derivation_backends.build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies,
                heads, base, "souffle",
            )
            documents = dict(snapshot._documents)
            baseline = prepare_bundle(documents, plan)
            try:
                assert baseline.projection.selected
                assert baseline.fit["input_rows"] == baseline.projection.input_rows
                assert baseline.fit["encoded_cells"] == baseline.projection.encoded_cells
                if name == "q_anti_00":
                    assert baseline.projection.input_rows >= 1000
                    assert baseline.intermediate_rows < baseline.projection.input_rows
                ceilings = {
                    "input_rows": baseline.projection.input_rows,
                    "encoded_cells": baseline.projection.encoded_cells,
                }
                projected = baseline.projection
            finally:
                baseline.close()
            for field, boundary in ceilings.items():
                at_limit = prepare_bundle(
                    documents, plan,
                    limits=replace(DEFAULT_LIMITS, **{field: boundary}),
                )
                at_limit.close()
                with pytest.raises(derivation_backends.BackendRefused) as caught:
                    prepare_bundle(
                        documents, plan,
                        limits=replace(DEFAULT_LIMITS, **{field: boundary - 1}),
                    )
                assert caught.value.reason == "resource-limit"
            document_bytes = max(len(projected.model), len(projected.population))
            at_limit = render_souffle(
                projected.model, projected.population,
                model_format=projected.model_format,
                candidate_format=projected.population_format,
                limits=replace(DEFAULT_LIMITS, document_bytes=document_bytes),
            )
            assert at_limit.exit_code == 0
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                prepare_bundle(
                    documents, plan,
                    limits=replace(DEFAULT_LIMITS, document_bytes=document_bytes - 1),
                )
            assert caught.value.reason == "resource-limit"


def test_original_model_byte_overage_is_resource_limit(tmp_path, monkeypatch):
    model, population = _inputs(tmp_path)
    # Padding valid YAML makes the input document the largest bundle file,
    # isolating its equality boundary from the bundle verifier's file cap.
    model.write_bytes(model.read_bytes() + b"\n" * 12000)
    plan, documents = _plan(model, population, monkeypatch, _stub(tmp_path))
    boundary = len(model.read_bytes())
    at_limit = prepare_bundle(
        documents, plan,
        limits=replace(DEFAULT_LIMITS, document_bytes=boundary),
    )
    at_limit.close()
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(
            documents, plan,
            limits=replace(DEFAULT_LIMITS, document_bytes=boundary - 1),
        )
    assert caught.value.reason == "resource-limit"


@pytest.mark.parametrize("head", ["q_aggregate_00", "q_filter_00"])
@pytest.mark.parametrize("size", [1, 9000])
def test_filter_shape_precedes_join_work(tmp_path, monkeypatch, head, size):
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document([head])
    clause = next(fact for fact in model["fact_types"] if fact["id"] == head)["derivation_rule"]
    if head == "q_aggregate_00":
        clause["aggregate"].pop("domain")
    clause["body"].append(corpus.atom("archive_01", id="$i"))
    clause["where"] = [{"left": "$i", "operator": "=", "right": "n01"}]
    document = corpus.population_document(6200)
    document["facts"]["archive_01"] = [
        {"id": f"foo-{index:05d}"} for index in range(size)
    ]
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(document))
    tool = _stub(tmp_path)
    monkeypatch.setitem(derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool))
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection((head,))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies, heads, base, "souffle"
        )
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            prepare_bundle(dict(snapshot._documents), plan)
        assert caught.value.reason == "unsupported-feature"
        assert snapshot.evaluate_result(fact_types=[head])["reason"] == "unsupported-feature"
        # Supported filters on the same join still reach the work bound.
        if head == "q_aggregate_00":
            clause["where"] = [{"left": "$n", "operator": ">=", "right": 0}]
        else:
            clause["where"] = [{
                "left": {"fn": "add", "args": ["$v", 1]},
                "operator": ">=", "right": 1,
            }]
        model_path.write_bytes(corpus.encoded(model))
        with api.prepare_derivations(model_path, population_path, backend="souffle") as valid:
            heads, base = valid._selection((head,))
            supported = derivation_backends.build_plan(
                valid._model, valid._index, valid._dependencies, heads, base, "souffle"
            )
            if size == 1:
                bundle = prepare_bundle(dict(valid._documents), supported)
                bundle.close()
            else:
                with pytest.raises(derivation_backends.BackendRefused) as limit:
                    prepare_bundle(dict(valid._documents), supported)
                assert limit.value.reason == "resource-limit"


def test_selected_clause_kinds_are_source_bound(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model = tmp_path / "model.orm.json"
    population = tmp_path / "base.pop.json"
    model.write_bytes(corpus.encoded(corpus.model_document(["q_filter_00", "q_recursive_00"])))
    population.write_bytes(corpus.encoded(corpus.population_document(200)))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=_stub(tmp_path))
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        for head in ("q_filter_00", "q_recursive_00"):
            heads, base = snapshot._selection((head,))
            plan = derivation_backends.build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies, heads, base, "souffle"
            )
            component = plan.components[0]
            clause = component.clauses[0]
            forged = replace(clause, kinds=("positive",))
            changed = replace(plan, components=(
                replace(component, clauses=(forged, *component.clauses[1:])),
            ))
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                prepare_bundle(dict(snapshot._documents), changed)
            assert caught.value.reason == "malformed-result"


def _phase7_case(tmp_path, monkeypatch, *, size, case):
    """Build the round-ten conflicting-join controls from validated inputs."""
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(["q_filter_00"])
    head = next(f for f in model["fact_types"] if f["id"] == "q_filter_00")
    rule = head["derivation_rule"]
    rule["body"].append(corpus.atom("archive_01", id="$i"))
    population = corpus.population_document(6200)
    population["facts"]["archive_01"] = [
        {"id": f"overflow-{i:05d}"} for i in range(size)
    ]
    extreme = (1 << 63) - 1
    expressions = {
        "neg-min": {"fn": "neg", "args": [-(1 << 63)]},
        "abs-min": {"fn": "abs", "args": [-(1 << 63)]},
        "add-max": {"fn": "add", "args": [extreme, 1]},
        "sub-min": {"fn": "sub", "args": [-(1 << 63), 1]},
        "nested": {"fn": "sub", "args": [
            {"fn": "neg", "args": [-(1 << 63)]}, 1]},
        "boundary": {"fn": "add", "args": [extreme, 0]},
        "boundary-neg": {"fn": "neg", "args": [-extreme]},
        "boundary-abs": {"fn": "abs", "args": [-extreme]},
        "boundary-sub": {"fn": "sub", "args": [-(1 << 63), 0]},
        "data-overflow": {"fn": "add", "args": ["$v", 1]},
    }
    if case in expressions:
        rule["where"] = [{"left": "$v", "operator": ">=", "right": expressions[case]}]
    if case == "data-overflow":
        population["facts"]["number"][0]["value"] = extreme
    if case == "fractional":
        rule.pop("where")
        next(f for f in model["fact_types"] if f["id"] == "number")["reading"] = (
            "{Node} has measured value {Integer}"
        )
        next(o for o in model["object_types"] if o["id"] == "integer")["primitive"] = "Number"
        population["facts"]["number"][0]["value"] = 1.5
    if case == "guarded":
        model["constraints"].append({
            "id": "phase7_guard", "type": "guarded", "modality": "alethic",
            "source": "explicit", "status": "confirmed",
            "antecedent": [corpus.atom("number", id="$i", value="$v")],
            "consequent": {"any_of": [
                {"comparison": {"left": "$v", "operator": ">=", "right": 1}},
                {"comparison": {"left": "$v", "operator": "<=", "right": 2}},
            ]},
            "provenance": {"user_quote": "A value meets either bound."},
        })
    model_path = tmp_path / "combined.orm.json"
    population_path = tmp_path / "combined.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(population))
    adapter = SouffleAdapter(executable=_stub(tmp_path))
    monkeypatch.setitem(derivation_backends._REGISTERED, "souffle", adapter)
    return model_path, population_path


@pytest.mark.parametrize("size", [1, 9000])
@pytest.mark.parametrize("case", [
    "neg-min", "abs-min", "add-max", "sub-min", "nested",
    "data-overflow", "fractional", "guarded",
])
def test_phase7_unsupported_precedes_conflicting_join(tmp_path, monkeypatch, size, case):
    model, population = _phase7_case(tmp_path, monkeypatch, size=size, case=case)
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_filter_00",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            prepare_bundle(dict(snapshot._documents), plan)
        assert caught.value.reason == "unsupported-feature"
        result = snapshot.evaluate_result(fact_types=["q_filter_00"])
        assert result["status"] == "refused"
        assert result["reason"] == "unsupported-feature"


@pytest.mark.parametrize("case", ["boundary", "boundary-neg", "boundary-abs", "boundary-sub"])
@pytest.mark.parametrize("size,reason", [(1, None), (9000, "resource-limit")])
def test_phase7_supported_range_preserves_work_limit(tmp_path, monkeypatch, size, reason, case):
    model, population = _phase7_case(tmp_path, monkeypatch, size=size, case=case)
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_filter_00",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        if reason is None:
            bundle = prepare_bundle(dict(snapshot._documents), plan)
            bundle.close()
        else:
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                prepare_bundle(dict(snapshot._documents), plan)
            assert caught.value.reason == reason
            assert snapshot.evaluate_result(fact_types=["q_filter_00"])["reason"] == reason


def test_phase7_typed_preflight_precedes_compile_budget(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(["q_filter_00"])
    head = next(f for f in model["fact_types"] if f["id"] == "q_filter_00")
    original = head["derivation_rule"]
    clauses = [
        {"body": original["body"],
         "where": [{"left": "$v", "operator": ">=", "right": index}]}
        for index in range(1025)
    ]
    model_path = tmp_path / "combined.orm.json"
    population_path = tmp_path / "combined.pop.json"
    population_path.write_bytes(corpus.encoded(corpus.population_document(6200)))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    for unsupported in (True, False):
        last = dict(clauses[-1])
        last["body"] = [*original["body"], corpus.atom("link", id="$i", target="$t")]
        last["where"] = [
            {"left": "$i", "operator": "=", "right": "$t"}
        ] if unsupported else [{"left": "$v", "operator": ">=", "right": 1024}]
        head["derivation_rule"] = {"head": original["head"], "clauses": [*clauses[:-1], last]}
        model_path.write_bytes(corpus.encoded(model))
        expected = "unsupported-feature" if unsupported else "resource-limit"
        with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
            heads, base = snapshot._selection(("q_filter_00",))
            plan = derivation_backends.build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies,
                heads, base, "souffle",
            )
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                prepare_bundle(dict(snapshot._documents), plan)
            assert caught.value.reason == expected
            assert snapshot.evaluate_result(fact_types=["q_filter_00"])["reason"] == expected


@pytest.mark.parametrize("forgery", ["empty-base-name", "empty-base-primitive",
                                    "derived-name", "derived-primitive"])
def test_phase7_private_roles_match_validated_source(tmp_path, monkeypatch, forgery):
    model, population = _inputs(tmp_path, spans=[])
    plan, documents = _plan(model, population, monkeypatch, _stub(tmp_path))
    baseline = prepare_bundle(documents, plan)
    baseline.close()
    if forgery.startswith("empty-base"):
        name = next(name for name, relation in plan.base.items()
                    if not relation.rows and relation.roles)
        relation = plan.base[name]
        role, primitive = relation.roles[0]
        changed = ("forged", primitive) if forgery.endswith("name") else (role, "Boolean")
        altered = replace(plan, base={
            **plan.base, name: replace(relation, roles=(changed, *relation.roles[1:]))
        })
    else:
        name = plan.heads[0]
        role, primitive = plan.roles[name][0]
        changed = ("forged", primitive) if forgery.endswith("name") else (role, "Boolean")
        altered = replace(plan, roles={
            **plan.roles, name: (changed, *plan.roles[name][1:])
        })
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(documents, altered)
    assert caught.value.reason == "malformed-result"


def test_phase7_duplicate_head_base_roles_match_empty_validated_source(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(["q_filter_00"])
    population = corpus.population_document(200)
    population["facts"]["number"] = []
    model_path = tmp_path / "combined.orm.json"
    population_path = tmp_path / "combined.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=_stub(tmp_path))
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_filter_00",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)

    head = "q_filter_00"
    assert head in plan.roles and head in plan.base
    assert plan.roles[head] == plan.base[head].roles
    assert not plan.base["number"].rows
    baseline = prepare_bundle(documents, plan)
    baseline.close()

    altered = replace(plan, base={
        **plan.base, head: replace(plan.base[head], roles=(("forged", "String"),))
    })
    assert altered.roles[head] == plan.roles[head]
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        prepare_bundle(documents, altered)
    assert caught.value.reason == "malformed-result"


def test_unsupported_operation_precedes_excessive_work(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(
        ["q_join_00", "q_join_02", "q_exact_00", "q_aggregate_00"])
    for fact in model["fact_types"]:
        if fact["id"] in {"q_exact_00", "q_aggregate_00"}:
            fact["derivation_rule"]["body"].append(
                corpus.atom("archive_01", id="$i")
            )
    document = corpus.population_document(6200)
    document["facts"]["archive_01"] = [
        {"id": f"overflow-{i:05d}"} for i in range(9000)
    ]
    assert len(document["facts"]["term"]) * len(document["facts"]["archive_01"]) > 100000
    assert len(document["facts"]["number"]) * len(document["facts"]["archive_01"]) > 100000
    model_path = tmp_path / "combined.orm.json"
    population_path = tmp_path / "combined.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(document))
    tool = _stub(tmp_path)
    adapter = SouffleAdapter(executable=tool)
    monkeypatch.setitem(derivation_backends._REGISTERED, "souffle", adapter)
    with api.prepare_derivations(
        model_path, population_path, backend="souffle"
    ) as snapshot:
        documents = dict(snapshot._documents)
        for name, reason in (
            ("q_join_00", "resource-limit"),
            ("q_exact_00", "unsupported-feature"),
            ("q_aggregate_00", "unsupported-feature"),
        ):
            heads, base = snapshot._selection((name,))
            plan = derivation_backends.build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies,
                heads, base, "souffle",
            )
            if reason == "unsupported-feature":
                with pytest.raises(derivation_backends.BackendRefused) as caught:
                    derivation_backends.check_support(adapter, plan, "souffle")
                assert caught.value.reason == reason
            with pytest.raises(derivation_backends.BackendRefused) as caught:
                prepare_bundle(documents, plan)
            assert caught.value.reason == reason
            if name == "q_exact_00":
                stale = json.loads(documents["model"])
                head = next(
                    fact for fact in stale["fact_types"] if fact["id"] == name
                )
                head["derivation_rule"]["head"]["result"]["args"][1] += 1
                with pytest.raises(derivation_backends.BackendRefused) as caught:
                    prepare_bundle(
                        {**documents, "model": corpus.encoded(stale)}, plan
                    )
                assert caught.value.reason == "malformed-result"
        heads, base = snapshot._selection(("q_join_02",))
        supported = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        derivation_backends.check_support(adapter, supported, "souffle")
        bundle = prepare_bundle(documents, supported)
        bundle.close()


def test_projection_guarded_constraint_scope(tmp_path, monkeypatch):
    from gnd.derivation_backend_souffle_projection import project
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(corpus.heads())
    model["constraints"].append({
        "id": "link_category_guard", "type": "guarded",
        "modality": "alethic", "source": "explicit", "status": "confirmed",
        "antecedent": [corpus.atom("link", id="$i", target="$t")],
        "consequent": {"atom": corpus.atom("category", id="$t")},
        "provenance": {"user_quote": "Links imply categories."},
    })
    model_path = tmp_path / "all.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(corpus.population_document(6200)))
    tool = _stub(tmp_path)
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        projected = project(dict(snapshot._documents), plan, DEFAULT_LIMITS)
        assert b"link_category_guard" in projected.model
        heads, base = snapshot._selection(("q_filter_00",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            project(dict(snapshot._documents), plan, DEFAULT_LIMITS)
        assert caught.value.reason == "unsupported-closure"



def test_projection_retains_selected_constraint_and_refuses_crossing_scope(
    tmp_path, monkeypatch,
):
    from gnd.derivation_backend_souffle_projection import project
    from tools import measure_prepared_derivations as corpus

    model = tmp_path / "all.orm.json"
    population = tmp_path / "base.pop.json"
    model.write_bytes(corpus.encoded(corpus.model_document(corpus.heads())))
    population.write_bytes(corpus.encoded(corpus.population_document(6200)))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)

    inline = json.loads(documents["model"])
    local = {
        "type": "uniqueness", "roles": ["id"], "modality": "alethic",
        "source": "explicit", "status": "confirmed",
        "provenance": {"user_quote": "Identifiers are unique."},
    }
    for fact in inline["fact_types"]:
        if fact["id"] in {"link", "archive_00"}:
            fact["constraints"] = [local]
    projected = project(
        {**documents, "model": corpus.encoded(inline)}, plan, DEFAULT_LIMITS
    )
    retained = {fact["id"]: fact for fact in json.loads(projected.model)["fact_types"]}
    assert retained["link"]["constraints"] == [local]
    assert "archive_00" not in retained

    def subset(right):
        return {
            "id": "scope", "type": "subset", "modality": "alethic",
            "source": "explicit", "status": "confirmed",
            "subset_role_seq": [{"fact_type": "link", "role": "id"}],
            "superset_role_seq": [{"fact_type": right, "role": "id"}],
            "provenance": {"user_quote": "Scoped link IDs."},
        }

    source = json.loads(documents["model"])
    source["constraints"] = [subset("marker")]
    projected = project({**documents, "model": corpus.encoded(source)}, plan, DEFAULT_LIMITS)
    assert json.loads(projected.model)["constraints"] == [subset("marker")]
    source["constraints"] = [subset("archive_01")]
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        project({**documents, "model": corpus.encoded(source)}, plan, DEFAULT_LIMITS)
    assert caught.value.reason == "unsupported-closure"
    source["constraints"] = [subset("archive_01")]
    source["constraints"][0]["subset_role_seq"][0]["fact_type"] = "archive_00"
    assert json.loads(project(
        {**documents, "model": corpus.encoded(source)}, plan, DEFAULT_LIMITS
    ).model)["constraints"] == []


def test_projection_direct_boundary_and_branch_controls(tmp_path, monkeypatch):
    from io import StringIO

    from ruamel.yaml import YAML

    from gnd.derivation_backend_souffle_projection import project
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(corpus.heads())
    population = corpus.population_document(6200)
    model_path = tmp_path / "all.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)

    def refused(source, reason):
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            project(source, plan, DEFAULT_LIMITS)
        assert caught.value.reason == reason

    refused({**documents, "model": b"a: [unclosed",
             "model_format": ".yaml"}, "malformed-result")
    refused({**documents, "population": corpus.encoded({**population, "facts": []})},
            "malformed-result")

    asserted = json.loads(documents["population"])
    asserted["facts"]["q_anti_00"] = [{"id": "n00"}]
    refused({**documents, "population": corpus.encoded(asserted)},
            "unsupported-closure")
    asserted["facts"]["q_anti_00"] = []
    assert project({**documents, "population": corpus.encoded(asserted)},
                   plan, DEFAULT_LIMITS).selected

    guarded = json.loads(documents["model"])
    link = next(fact for fact in guarded["fact_types"] if fact["id"] == "link")
    link["constraints"] = [{"type": "guarded"}]
    refused({**documents, "model": corpus.encoded(guarded)}, "unsupported-closure")

    selected_rows = json.loads(documents["population"])
    selected_rows["facts"]["link"][0]["target"] = "changed-target"
    refused({**documents, "population": corpus.encoded(selected_rows)},
            "malformed-result")

    changed = json.loads(documents["model"])
    question = next(fact for fact in changed["fact_types"] if fact["id"] == "q_join_02")
    question["derivation_rule"]["body"][0]["bind"]["id"] = "$changed"
    refused({**documents, "model": corpus.encoded(changed)}, "malformed-result")
    alternative = json.loads(documents["model"])
    question = next(fact for fact in alternative["fact_types"] if fact["id"] == "q_join_02")
    question["derivation_rule"]["where"] = [
        {"left": "$t", "operator": "=", "right": "n01"}
    ]
    refused({**documents, "model": corpus.encoded(alternative)}, "malformed-result")
    model_path.write_bytes(corpus.encoded(alternative))
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        edited_plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        assert project(dict(snapshot._documents), edited_plan, DEFAULT_LIMITS).selected

    yaml = YAML(typ="safe")
    model_stream = StringIO()
    population_stream = StringIO()
    # Decode independent JSON rows so shared generator objects cannot emit YAML aliases.
    yaml.dump(json.loads(documents["model"]), model_stream)
    yaml.dump(json.loads(documents["population"]), population_stream)
    projected = project({
        "model": model_stream.getvalue().encode(),
        "population": population_stream.getvalue().encode(),
        "model_format": ".yaml", "population_format": ".yaml",
    }, plan, DEFAULT_LIMITS)
    assert projected.selected
    assert projected.model_format == projected.population_format == "json"
    assert b"q_anti_00" not in projected.model


@pytest.mark.derivation_oracle
def test_native_projection_excludes_unrelated_instances(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    model = corpus.model_document(["q_join_02"])
    model["object_types"].append({
        "id": "unrelated", "name": "Unrelated", "kind": "value",
        "primitive": "String",
    })
    population = corpus.population_document(6200)
    population["instances"]["unrelated"] = ["x" * 30000 + str(i) for i in range(400)]
    expected = corpus.expected_answers(population)["q_join_02"]["rows"]
    model_path = tmp_path / "all.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(population))
    assert population_path.stat().st_size > DEFAULT_LIMITS.document_bytes
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(
        model_path, population_path, backend="souffle",
        max_input_bytes=corpus.MAX_BYTES,
    ) as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        bundle = prepare_bundle(dict(snapshot._documents), plan)
        try:
            projected_model = json.loads(bundle.projection.model)
            projected_population = json.loads(bundle.projection.population)
            assert bundle.projection.selected
            assert "unrelated" not in {
                item["id"] for item in projected_model["object_types"]
            }
            assert "unrelated" not in projected_population["instances"]
            assert bundle.fit["input_rows"] < 6200
            actual = execute_bundle(bundle, executable=tool)["relations"]["q_join_02"]
            assert {tuple(row) for row in actual} == {
                (row["id"], row["target"]) for row in expected
            }
        finally:
            bundle.close()


def test_projection_retains_inherited_object_references(tmp_path, monkeypatch):
    from gnd.derivation_backend_souffle_projection import project
    from tools import measure_prepared_derivations as corpus

    model = corpus.model_document(["q_join_02"])
    node = next(item for item in model["object_types"] if item["id"] == "node")
    node.pop("primitive")
    node["kind"] = "entity"
    node["reference"] = {"mode": "popular", "value_type": "node_key"}
    model["object_types"].extend([
        {"id": "node_key", "name": "NodeKey", "kind": "value", "primitive": "String"},
        {"id": "special_node", "name": "SpecialNode", "kind": "entity",
         "subtype_of": ["node"], "inherits_reference": True},
        {"id": "unrelated", "name": "Unrelated", "kind": "value",
         "primitive": "String"},
    ])
    link = next(fact for fact in model["fact_types"] if fact["id"] == "link")
    link["roles"][0]["object_type"] = "special_node"
    link["reading"] = "{SpecialNode:id} links to {Node:target}"
    population = corpus.population_document(6200)
    population["instances"] = {
        "special_node": [f"n{i:02d}" for i in range(12)],
        "unrelated": ["outside"],
    }
    model_path = tmp_path / "all.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_bytes(corpus.encoded(model))
    population_path.write_bytes(corpus.encoded(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("q_join_02",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        projected = project(dict(snapshot._documents), plan, DEFAULT_LIMITS)
    selected_model = json.loads(projected.model)
    selected_population = json.loads(projected.population)
    assert {item["id"] for item in selected_model["object_types"]} == {
        "special_node", "node", "node_key",
    }
    assert selected_population["instances"] == {
        "special_node": [f"n{i:02d}" for i in range(12)],
    }


def test_projection_refuses_excluded_objectifier(tmp_path, monkeypatch):
    from ruamel.yaml import YAML

    from gnd.derivation_backend_souffle_projection import project

    fixture = Path(__file__).parent / "fixtures/rmap/cases/17-objectification/model.yaml"
    model = YAML(typ="safe").load(fixture.read_bytes())
    model["fact_types"].append({
        "id": "enrolment_report",
        "reading": "{Enrolment} is reported",
        "roles": [{"object_type": "enrolment", "role_name": "enrolment"}],
        "derivation": "derived",
        "storage": "computed",
        "derivation_rule": {
            "body": [{"fact_type": "enrolment_for_student",
                      "bind": {"enrolment": "$e", "student": "$s"}}],
            "head": {"enrolment": "$e"},
        },
    })
    population = {
        "format_version": 2,
        "population": {"model": "all.orm.json", "source": "fixture",
                       "covers": [fact["id"] for fact in model["fact_types"]
                                  if not fact.get("derivation")]},
        "instances": {},
        "facts": {},
    }
    model_path = tmp_path / "all.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_text(json.dumps(model))
    population_path.write_text(json.dumps(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle",
        SouffleAdapter(executable=_stub(tmp_path)),
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("enrolment_report",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            project(dict(snapshot._documents), plan, DEFAULT_LIMITS)
    assert caught.value.reason == "unsupported-closure"


@pytest.mark.derivation_oracle
def test_benchmark(tmp_path):
    """Bounded native smoke; the separate CLI performs both full scales."""
    from tools.measure_souffle_derivations import run

    report = run("small", tmp_path / "souffle-small-smoke.json", smoke=True)
    assert len(report["all_heads"]) == 200
    assert len(report["timed_heads"]) == 20
    assert len(report["cases"]) == 200
    assert report["fit_count"] >= 3
    assert report["omitted_count"] == 194
    assert report["samples"]
    assert report["runtime_identity"]["matches"]
    assert report["runtime_identity"]["before"]["sha256"]
    assert report["process_count"] is None and report["process_count_gap"]
    assert report["memory_gap"] and report["startup_gap"]
    assert all(sample["status"] in {"ok", "refused"} for sample in report["samples"])
    assert all(
        "setup_seconds" in case and "fit" in case and "stage" in case
        for case in report["cases"].values() if case["status"] != "omitted-smoke"
    )
    assert all(
        case["rss_driver_high_water_bytes"] >= 0
        and case["rss_direct_children_high_water_bytes"] >= 0
        for case in report["cases"].values() if case["status"] != "omitted-smoke"
    )
    assert report["mismatch_count"] == report["timed_refusal_count"] == 0
    assert not report["complete"]


@pytest.mark.derivation_oracle
def test_benchmark_records_public_and_timed_deadlines(tmp_path, monkeypatch):
    from gnd.prepared_derivations import PreparedDerivations
    from tools.measure_souffle_derivations import run

    original = PreparedDerivations.evaluate_result
    calls = {}

    def timed(self, *, fact_types, max_rows=1000, unredacted=False):
        name = fact_types[0]
        if self._backend == "souffle":
            calls[name] = calls.get(name, 0) + 1
            if name == "q_join_02" and calls[name] == 1:
                return {"backend": "souffle", "status": "refused",
                        "reason": "timeout", "extensions": []}
            if name == "q_anti_00" and calls[name] == 2:
                return {"backend": "souffle", "status": "refused",
                        "reason": "timeout", "extensions": []}
        return original(
            self, fact_types=fact_types, max_rows=max_rows, unredacted=unredacted
        )

    monkeypatch.setattr(PreparedDerivations, "evaluate_result", timed)
    report = run("small", tmp_path / "deadline-smoke.json", smoke=True)
    case = report["cases"]["q_join_02"]
    assert case["status"] == "refused"
    assert case["reason"] == "timeout"
    assert case["private_status"] == "fit" and case["public_status"] == "refused"
    assert case["fit"]["input_rows"] > 0 and case["stage"] == "public"
    assert any(
        sample["head"] == "q_anti_00" and sample["arm"] == "souffle"
        and sample["status"] == "refused" and sample["reason"] == "timeout"
        for sample in report["samples"]
    )
    assert report["timed_refusal_count"] >= 1
    assert not report["complete"]


@pytest.mark.derivation_oracle
def test_native_projection_renamed_symbol_and_role_order(tmp_path, monkeypatch):
    from tools import measure_prepared_derivations as corpus

    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    name = "q_join_02"
    model_document = corpus.model_document([name])
    population_document = corpus.population_document(6200)
    connection = next(fact for fact in model_document["fact_types"] if fact["id"] == "link")
    connection["id"] = "connection"
    connection["roles"] = list(reversed(connection["roles"]))
    connection["reading"] = "{Node:target} is linked from {Node:id}"
    question = next(fact for fact in model_document["fact_types"] if fact["id"] == name)
    question["roles"] = list(reversed(question["roles"]))
    question["reading"] = "{Node:target} has renamed join from {Node:id}"
    question["derivation_rule"]["body"][0]["fact_type"] = "connection"
    population_document["facts"]["connection"] = population_document["facts"].pop("link")
    population_document["population"]["covers"] = [
        "connection" if fact == "link" else fact
        for fact in population_document["population"]["covers"]
    ]
    expected = corpus.expected_answers(corpus.population_document(6200))
    model = tmp_path / "renamed.orm.json"
    population = tmp_path / "renamed.pop.json"
    model.write_bytes(corpus.encoded(model_document))
    population.write_bytes(corpus.encoded(population_document))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection((name,))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        bundle = prepare_bundle(dict(snapshot._documents), plan)
        try:
            assert bundle.projection.selected
        finally:
            bundle.close()
        result = snapshot.evaluate_result(fact_types=[name], max_rows=10000)
    assert result["status"] == "ok", result
    corpus.compare(result["extensions"], [name], expected)


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("endpoint", [-(2**63), 2**63 - 1])
def test_native_bridge_signed_endpoints(tmp_path, monkeypatch, endpoint):
    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    model, population = _inputs(
        tmp_path, threshold=0,
        spans=[{"item": "edge", "start": endpoint, "end": endpoint}],
    )
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        plan, documents = _plan(model, population, monkeypatch, tool)
        bundle = prepare_bundle(documents, plan)
        try:
            assert _rows(execute_bundle(bundle, executable=tool)) == [("edge",)]
        finally:
            bundle.close()
        result = snapshot.evaluate_result(fact_types=["item_is_long"])
    assert result["status"] == "ok", result
    assert result["extensions"][0]["rows"] == [{"item": "edge"}]


@pytest.mark.derivation_oracle
@pytest.mark.parametrize("endpoint", [-(2**63) - 1, 2**63])
def test_native_bridge_one_over_refuses(tmp_path, monkeypatch, endpoint):
    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    model, population = _inputs(
        tmp_path, threshold=0,
        spans=[{"item": "edge", "start": endpoint, "end": endpoint}],
    )
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("item_is_long",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            prepare_bundle(dict(snapshot._documents), plan)
        assert caught.value.reason == "unsupported-feature"
        result = snapshot.evaluate_result(fact_types=["item_is_long"])
    assert result["status"] == "refused"
    assert result["reason"] == "unsupported-feature"


@pytest.mark.derivation_oracle
def test_native_three_proofs_count_two_distinct_values(tmp_path, monkeypatch):
    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    role = lambda name, kind: {"role_name": name, "object_type": kind}
    model = {
        "version": 1, "model_id": "three-proofs",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"},
        ],
        "fact_types": [
            {"id": "sample", "reading": "{Node:subject} has {Node:value} via {Node:path}",
             "roles": [role("subject", "node"), role("value", "node"), role("path", "node")]},
            {"id": "counted", "reading": "{Node} has {Integer} distinct values",
             "roles": [role("subject", "node"), role("n", "integer")],
             "derivation": "derived", "derivation_rule": {
                 "body": [{"fact_type": "sample", "bind": {
                     "subject": "$s", "value": "$v", "path": "$p"}}],
                 "aggregate": {"fn": "count", "of": "$v", "over": ["$v"], "as": "$n"},
                 "where": [{"left": "$n", "operator": "=", "right": 2}],
                 "head": {"subject": "$s", "n": "$n"},
             }},
        ],
    }
    population = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": "three-proofs",
                       "source": "synthetic", "covers": ["sample"]},
        "facts": {"sample": [
            {"subject": "A", "value": "red", "path": "p1"},
            {"subject": "A", "value": "red", "path": "p2"},
            {"subject": "A", "value": "blue", "path": "p3"},
        ]},
    }
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_text(json.dumps(model))
    population_path.write_text(json.dumps(population))
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        heads, base = snapshot._selection(("counted",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        bundle = prepare_bundle(dict(snapshot._documents), plan)
        try:
            assert execute_bundle(bundle, executable=tool)["relations"]["counted"] == [["A", 2]]
        finally:
            bundle.close()
        result = snapshot.evaluate_result(fact_types=["counted"])
    assert result["status"] == "ok", result
    assert result["extensions"][0]["rows"] == [{"subject": "A", "n": 2}]


@pytest.mark.derivation_oracle
def test_native_numeric_order_in_whole_model_filter(tmp_path, monkeypatch):
    tool = shutil.which("souffle")
    assert tool, "Soufflé 2.5 64-bit is required"
    model, population = _inputs(
        tmp_path, threshold=10,
        spans=[{"item": "two", "start": 0, "end": 2},
               {"item": "ten", "start": 0, "end": 10}],
    )
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
        result = snapshot.evaluate_result(fact_types=["item_is_long"])
    assert result["status"] == "ok", result
    assert result["extensions"] == [{
        "fact_type": "item_is_long", "status": "complete",
        "rows": [{"item": "ten"}],
    }]
