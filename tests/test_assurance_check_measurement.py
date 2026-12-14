"""Public reports and measured work for the approvals benchmark."""
from __future__ import annotations

import cProfile
import importlib.util
import io
import json
import os
import runpy
import subprocess
import sys
from collections import Counter
from contextlib import contextmanager, nullcontext, redirect_stdout
from copy import deepcopy
from functools import cache
from pathlib import Path
from types import FunctionType, GeneratorType, SimpleNamespace
from unittest.mock import patch

import pytest
from support.markdown_sections import section_blocks
from support.public_release_fixture import synthetic_release

from gnd import assurance_transport, checking_service
from gnd.commands import checking

ROOT = Path(__file__).resolve().parents[1]
APPROVALS = ROOT / "src/gnd/examples/approvals"
REPLAY = ROOT / ".gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py"
_SPEC = importlib.util.spec_from_file_location("measure_assurance_check", ROOT / "tools/measure_assurance_check.py")
bench = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bench)


def _approvals():
    model = bench.api.load_model(APPROVALS / "model.orm.yaml")
    pre = bench.api.load_population(APPROVALS / "state.pop.yaml", model=model)
    post = bench.api.load_population(APPROVALS / "claimed-post.pop.yaml", model=model)
    return model, pre, post


def test_generator_example(monkeypatch, capsys):
    page = ROOT / "docs/reference/python-api.md"
    blocks = section_blocks(page.read_text(encoding="utf-8"), "Check a stream of populations")
    (example,) = [b.text for b in blocks if b.kind == "fence" and b.info == "python"]
    code = compile(example, str(page), "exec")
    model, pre, post = _approvals()
    expected = [checking_service.run_check(model, pop).payload for pop in (pre, post)]
    assert expected[0] != expected[1]
    direct, reused, closed = [], [], []
    check = bench.api.check

    def record(*args, **kwargs):
        report = check(*args, **kwargs)
        direct.append(report)
        return report

    class Session(bench.api.EvaluationSession):
        def check(self, population):
            # The session delegates to api.check internally. Count only caller-facing calls.
            with patch.object(bench.api, "check", check):
                report = super().check(population)
            reused.append(report)
            return report

        def close(self):
            super().close()
            closed.append(self)

    monkeypatch.setattr(bench.api, "check", record)
    monkeypatch.setattr(bench.api, "EvaluationSession", Session)
    namespace = {}
    exec(code, namespace)  # noqa: S102 -- the repository's Python API example
    assert isinstance(namespace["candidates"](), GeneratorType)
    assert direct == reused == expected
    assert capsys.readouterr().out.splitlines() == [str(row["exit_code"]) for row in expected]
    assert len(closed) == 1
    with patch.object(Session, "check", side_effect=RuntimeError("interrupted")), pytest.raises(
        RuntimeError, match="interrupted"
    ):
        exec(code, {})  # noqa: S102 -- exercise the example's failure path
    assert len(closed) == 2 and closed[0] is not closed[1]


def _baseline_check(*args, **kwargs):
    """Exercise the full service through the same public benchmark routes."""
    kwargs.pop("report_only")
    return checking_service.run_check(*args, **kwargs)


@contextmanager
def _producer_calls(expected):
    with patch.object(bench._wire, "production_identity", wraps=bench._wire.production_identity) as producer:
        yield
    assert producer.call_count == expected


@pytest.mark.parametrize("route", ["direct", "session"])
def test_measurement_routes(route, capsys):
    args = ["--route", route, "--mode", "installed", "--count", "2", "--candidate"]
    assert bench.main(args) == 0
    timed = json.loads(capsys.readouterr().out)
    assert bench.main([*args, "--profile"]) == 0
    counted = json.loads(capsys.readouterr().out)
    assert timed["checks"] == counted["checks"] == 2
    assert counted["report_sha256"] == timed["report_sha256"]
    assert timed["cold_ms"] > 0 and timed["warm_ms_per_check"] > 0
    assert not Path(timed["import_root"]).is_absolute()
    assert timed["package_version"] == bench.resolve_version()
    assert counted["profile"] == {
        "execution_mints": 2, "full_loads": 0, "roster_by_caller": {}, "roster_total": 0,
    }
    with patch.object(bench.api, "_run_check", _baseline_check), pytest.raises(ValueError, match="producer"):
        bench.main([*args, "--profile"])


@pytest.mark.parametrize("route", ["direct", "session"])
def test_positive_counters(route, capsys):
    args = ["--route", route, "--mode", "available", "--count", "2", "--profile", "--candidate"]
    assert bench.main(args) == 0
    row = json.loads(capsys.readouterr().out)
    assert row["evidence_available"] and row["assurance"]["production_roster_digest"]
    callers = row["profile"]["roster_by_caller"]
    assert callers["_fingerprint"] == callers["production_identity"] == 2
    assert row["profile"]["full_loads"] == 0


def test_absent_reports_preserve_scope_and_per_call_bindings():
    model, pre, post = _approvals()
    session = bench.api.EvaluationSession(model)
    identities = []
    for pop in (pre, post):
        control = checking_service.run_check(model, pop)
        assert control.execution.production_roster_digest
        assert control.payload["assurance"]["uncovered_applicable_scope_ids"]
        assert control.payload["assurance"]["scope_digest"] is None
        with (
            patch.object(checking_service, "load_assurance_evidence",
                         wraps=checking_service.load_assurance_evidence) as read,
            patch.object(checking_service, "derive_assurance_scope",
                         wraps=checking_service.derive_assurance_scope) as derive,
            _producer_calls(0),
        ):
            assert bench.api.check(model, pop) == session.check(pop) == control.payload
        assert read.call_count == derive.call_count == 2
        direct, reused = (call.args[0] for call in derive.call_args_list)
        assert direct is not reused and direct == reused
        assert direct.production_roster_digest is None
        assert direct.complete and direct.trace == control.execution.trace
        assert direct.input_scope_ids == control.execution.input_scope_ids
        identities.append(direct.identity)
    assert identities[0] != identities[1]


@pytest.mark.parametrize("available", [False, True])
def test_report_only_service_returns_no_execution(available, tmp_path, monkeypatch):
    model, pre, _ = _approvals()
    if available:
        package, _ = synthetic_release(tmp_path, ROOT / "src/gnd")
        monkeypatch.setattr(bench.evidence.resources, "files", lambda _name: package)
    for run in (checking_service.run_check_raw, checking_service.run_check):
        control = run(model, pre)
        assert control.execution.production_roster_digest
        assert bool(control.payload["assurance"]["scope_digest"]) is available
        report = run(model, pre, report_only=True)
        assert report.execution is None
        assert report.payload == control.payload and report.json_text == control.json_text
    if available:
        with patch.object(bench._wire, "production_identity", return_value="0" * 64):
            mismatch = bench.api.check(model, pre)["assurance"]
        assert mismatch["scope_digest"] is None
        assert mismatch["uncovered_applicable_scope_ids"] == (
            control.payload["assurance"]["uncovered_applicable_scope_ids"]
        )
        assert bench.api.check(model, pre) == control.payload


def test_explicit_consumers_retain_fresh_producer_binding():
    model, pre, post = _approvals()
    session = bench.api.EvaluationSession(model)
    control = checking_service.run_check(model, pre)
    digest = control.execution.production_roster_digest
    assert digest and control.payload["assurance"]["scope_digest"] is None
    steps = json.loads((APPROVALS / "approve-41.steps.json").read_text())
    with _producer_calls(1):
        payload, receipt = bench.api.check_with_receipt(model, pre)
        assert payload == control.payload and receipt.reusable
    with _producer_calls(1):
        payload, receipt = session.check_with_receipt(pre)
        assert payload == control.payload and receipt.reusable
    with _producer_calls(1):
        transition = bench.api._run_transition(model, pre, steps, post, pre_receipt=receipt)
        assert transition.execution.production_roster_digest == digest
        assert transition.execution.surface == "transition"
    with _producer_calls(1):
        extended = bench.api.check_with_extensions(model, pre, fact_types=list(pre.facts))
        assert extended["report"] == control.payload
    with (
        _producer_calls(1),
        patch.object(assurance_transport, "prepare_execution") as prepare,
        patch.object(checking.report_module, "emit"),
    ):
        assert checking._cmd_check(
            str(APPROVALS / "model.orm.yaml"), str(APPROVALS / "state.pop.yaml"), "json"
        ) == 0
        prepare.assert_called_once()
        assert prepare.call_args.args[0].production_roster_digest == digest
    with _producer_calls(0):
        payload, feedback = session.check_with_feedback(pre, attempt=1)
        assert payload == control.payload and feedback["exit_code"] == payload["exit_code"]


def test_reject_empty_batch():
    with pytest.raises(SystemExit) as error:
        bench.main(["--route", "direct", "--mode", "installed", "--count", "0"])
    assert error.value.code == 2


def test_session_matches_fresh_across_populations_and_evidence_changes(tmp_path, monkeypatch):
    for member in ("_assurance_evidence/semantics.md", "assurance/core.py"):
        _check_evidence_changes(tmp_path / Path(member).stem, monkeypatch, member)


def test_frozen_reader_is_detected(tmp_path, monkeypatch):
    # An indefinitely cached first positive passed the original mutation test.
    frozen = cache(bench.evidence._cached_load)
    monkeypatch.setattr(bench.evidence, "_cached_load", frozen)
    with pytest.raises(AssertionError, match="disagrees with fresh evidence"):
        _check_evidence_changes(tmp_path, monkeypatch, "_assurance_evidence/semantics.md")
    assert frozen.cache_info().hits > 0


def _check_evidence_changes(tmp_path, monkeypatch, member):
    model, pre, post = _approvals()
    session = bench.api.EvaluationSession(model)
    package, _ = synthetic_release(tmp_path, ROOT / "src/gnd")
    monkeypatch.setattr(bench.evidence.resources, "files", lambda _name: package)
    member = package / member
    original = member.read_bytes()
    before = member.stat()
    changed = bytearray(original)
    changed[0] ^= 1
    decisions = []
    for available, data in ((True, original), (False, changed), (True, original)):
        member.write_bytes(data)
        os.utime(member, ns=(before.st_atime_ns, before.st_mtime_ns))
        now = member.stat()
        assert now.st_mtime_ns == before.st_mtime_ns and now.st_size == before.st_size
        current = []
        for pop in (pre, post):
            # Bypass report-only dispatch and the cache, even when deliberately frozen.
            with patch.object(bench.evidence, "_cached_load", bench.evidence._load):
                fresh = checking_service.run_check(model, pop).payload
            assert bool(fresh["assurance"]["scope_digest"]) == available
            with _producer_calls(2 if available else 0):
                result = session.check(pop)
                direct = bench.api.check(model, pop)
                assert result == direct == fresh, "public report disagrees with fresh evidence"
            current.append((fresh["exit_code"], fresh["assurance"]["semantic_decision"]))
        decisions.append(current)
    assert decisions[0] == decisions[1] == decisions[2]


@pytest.mark.parametrize("mode", ["installed", "available"])
def test_reject_broken_producer(mode, monkeypatch):
    if mode == "installed":
        identity = bench._wire.production_identity()
        monkeypatch.setattr(bench._wire, "production_identity", lambda: identity)
    else:
        read = bench.read_profile

        def suppress_producer(profiler):
            profile = read(profiler)
            profile["roster_total"] -= profile["roster_by_caller"].pop("production_identity")
            return profile

        monkeypatch.setattr(bench, "read_profile", suppress_producer)
    args = ["--route", "direct", "--mode", mode, "--count", "3", "--profile"]
    with patch.object(bench.api, "_run_check", _baseline_check), pytest.raises(ValueError, match="producer"):
        bench.main(args)
    if mode == "installed":
        assert bench.main([*args, "--candidate"]) == 0
    else:
        with pytest.raises(ValueError, match="producer"):
            bench.main([*args, "--candidate"])


@pytest.mark.parametrize("profile", [False, True])
def test_reject_changed_middle_report(profile):
    report = {"exit_code": 0, "assurance": {}}
    checks = iter([report, report, report, dict(report, exit_code=1), report])
    with pytest.raises(ValueError, match="report"):
        bench.measure(lambda: next(checks), 3, profile=profile)


def test_reject_false_availability(monkeypatch):
    monkeypatch.setattr(
        bench.evidence, "load_assurance_evidence", lambda: SimpleNamespace(available=True)
    )
    with pytest.raises(ValueError, match="availab"):
        bench.main(["--route", "session", "--mode", "installed", "--count", "1"])


@pytest.fixture(scope="module")
def reports():
    """Real short controls for simulated child processes. Never run a timed replay in tests."""
    rows = {}
    for mode in ("installed", "available"):
        for candidate in (False, True):
            route = nullcontext() if candidate else patch.object(bench.api, "_run_check", _baseline_check)
            flags = ["--candidate"] if candidate else []
            with route, redirect_stdout(io.StringIO()) as output:
                bench.main(["--route", "direct", "--mode", mode, "--count", "1", "--profile", *flags])
            rows[mode, candidate] = json.loads(output.getvalue())
        assert rows[mode, False]["report_sha256"] == rows[mode, True]["report_sha256"]
    return rows


def _simulate_replay(tmp_path, monkeypatch, reports, edit, *options):
    def child(command, **kwargs):
        if command[0] == "git":
            return "a" * 40
        mode = command[command.index("--mode") + 1]
        count = int(command[command.index("--count") + 1])
        row = deepcopy(reports[mode, "--candidate" in command])
        row.update(route=command[command.index("--route") + 1], checks=count)
        profile = row.pop("profile")
        if "--profile" in command:
            profile["roster_by_caller"] = {
                caller: walks * count for caller, walks in profile["roster_by_caller"].items()
            }
            for key in ("roster_total", "execution_mints", "full_loads"):
                profile[key] *= count
            row["profile"] = profile
        else:
            row.update(cold_ms=2.0, warm_ms_per_check=1.0)
        edit(row)
        return json.dumps(row).encode()

    output = tmp_path / "measurements.jsonl"
    monkeypatch.setattr(subprocess, "check_output", child)
    monkeypatch.setattr(sys, "argv", [str(REPLAY), str(output), *options])
    runpy.run_path(str(REPLAY), run_name="__main__")
    return [json.loads(line) for line in output.read_text().splitlines()]


@pytest.mark.parametrize("defect", [
    "empty", "empty_profile", "missing_warm", "nonfinite", "mixed", "checks", "route",
    "availability", "projection", "hash", "producer", "fingerprint", "loads", "total", "mints",
])
def test_reject_bad_replay(tmp_path, monkeypatch, reports, defect):
    def edit(row):
        profile = row.get("profile")
        if defect == "empty":
            if profile is None:
                del row["cold_ms"], row["warm_ms_per_check"]
            else:
                row["profile"] = {}
        elif profile is None:
            if defect == "missing_warm":
                del row["warm_ms_per_check"]
            elif defect == "nonfinite":
                row["cold_ms"] = float("nan")
        elif row["mode"] == "available" and row["route"] == "session":
            if defect == "empty_profile":
                row["profile"] = {}
            elif defect == "mixed":
                row["cold_ms"] = 1
            elif defect == "checks":
                row["checks"] -= 1
            elif defect == "route":
                row["route"] = "direct"
            elif defect == "availability":
                row["evidence_available"] = 1
            elif defect == "projection":
                row["assurance"]["scope_digest"] = None
            elif defect == "hash":
                row["report_sha256"] = "0" * 64
            elif defect in {"producer", "fingerprint"}:
                caller = "production_identity" if defect == "producer" else "_fingerprint"
                profile["roster_total"] -= profile["roster_by_caller"].pop(caller)
            elif defect == "loads":
                profile["full_loads"] = 1
            elif defect == "total":
                profile["roster_total"] += 1
            elif defect == "mints":
                profile["execution_mints"] = False

    with pytest.raises(ValueError):
        _simulate_replay(tmp_path, monkeypatch, reports, edit)


def test_replay_candidate(tmp_path, monkeypatch, reports):
    rows = _simulate_replay(tmp_path, monkeypatch, reports, lambda row: None, "--candidate", "--reverse")
    assert len(rows) == 22 and rows[0]["route"] == "session"
    assert all(row["candidate"] for row in rows)
    for route in ("direct", "session"):
        assert Counter(
            (r["mode"], r["checks"], "profile" in r) for r in rows if r["route"] == route
        ) == {
            ("installed", 200, False): 5, ("available", 3, False): 3,
            ("installed", 30, True): 1, ("available", 3, True): 1, ("installed", 200, True): 1,
        }


def test_replay_external_wheel(tmp_path, monkeypatch, reports):
    def wheel(row):
        row.update(import_root="/private/cache/python/site-packages/gnd", package_version="0.7.1")

    rows = _simulate_replay(tmp_path, monkeypatch, reports, wheel)
    assert len(rows) == 22
    for row in rows:
        assert row["import_root"] == "site-packages/gnd" and row["package_version"] == "0.7.1"
        assert "/private/" not in json.dumps(row)
        assert row["benchmark_revision"] == "a" * 40 and row.get("runtime_revision") is None


def test_profile_distinguishes_callers(tmp_path):
    def invoke():
        return bench._wire.production_roster(tmp_path)

    def caller(filename):
        code = invoke.__code__.replace(co_name="production_identity", co_filename=filename)
        return FunctionType(code, globals(), closure=invoke.__closure__)

    one, two = caller("one.py"), caller("two.py")
    with cProfile.Profile() as profiler:
        one()
        two()
        two()
    profile = bench.read_profile(profiler)
    assert profile["roster_total"] == 3
    assert sorted(profile["roster_by_caller"].values()) == [1, 2]
    assert "production_identity" not in profile["roster_by_caller"]


def test_profile_rejects_unattributed_walk(tmp_path):
    profiler = cProfile.Profile()
    profiler.runcall(bench._wire.production_roster, tmp_path)
    with pytest.raises(ValueError, match="roster"):
        bench.read_profile(profiler)
