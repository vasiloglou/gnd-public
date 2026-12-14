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
from contextlib import redirect_stdout
from copy import deepcopy
from functools import cache
from pathlib import Path
from types import FunctionType, SimpleNamespace
from unittest.mock import patch

import pytest
from support.public_release_fixture import synthetic_release

ROOT = Path(__file__).resolve().parents[1]
REPLAY = ROOT / ".gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py"
_SPEC = importlib.util.spec_from_file_location("measure_assurance_check", ROOT / "tools/measure_assurance_check.py")
bench = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(bench)


@pytest.mark.parametrize("route", ["direct", "session"])
def test_measurement_routes(route, capsys):
    args = ["--route", route, "--mode", "installed", "--count", "2"]
    assert bench.main(args) == 0
    timed = json.loads(capsys.readouterr().out)
    assert bench.main([*args, "--profile"]) == 0
    counted = json.loads(capsys.readouterr().out)
    assert timed["checks"] == counted["checks"] == 2
    assert counted["report_sha256"] == timed["report_sha256"]
    assert timed["cold_ms"] > 0 and timed["warm_ms_per_check"] > 0
    assert not Path(timed["import_root"]).is_absolute()
    assert timed["package_version"] == bench.resolve_version()
    assert counted["profile"]["execution_mints"] == 2


def test_positive_counters(capsys):
    assert bench.main(["--route", "direct", "--mode", "available", "--count", "2", "--profile"]) == 0
    row = json.loads(capsys.readouterr().out)
    assert row["evidence_available"] and row["assurance"]["production_roster_digest"]
    callers = row["profile"]["roster_by_caller"]
    assert callers["_fingerprint"] == callers["production_identity"] == 2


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
    example = ROOT / "src/gnd/examples/approvals"
    model = bench.api.load_model(example / "model.orm.yaml")
    populations = [bench.api.load_population(example / name, model=model)
                   for name in ("state.pop.yaml", "claimed-post.pop.yaml")]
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
        for pop in populations:
            result = session.check(pop)
            direct = bench.api.check(model, pop)
            # Keep public refusal handling, but bypass even a deliberately frozen cache.
            with patch.object(bench.evidence, "_cached_load", bench.evidence._load):
                fresh = bench.api.check(model, pop)
            assert bool(fresh["assurance"]["scope_digest"]) == available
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
    with pytest.raises(ValueError, match="producer"):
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
        with redirect_stdout(io.StringIO()) as output:
            bench.main(["--route", "direct", "--mode", mode, "--count", "1", "--profile"])
        rows[mode] = json.loads(output.getvalue())
    return rows


def _simulate_replay(tmp_path, monkeypatch, reports, edit, *options):
    def child(command, **kwargs):
        if command[0] == "git":
            return "a" * 40
        mode = command[command.index("--mode") + 1]
        count = int(command[command.index("--count") + 1])
        row = deepcopy(reports[mode])
        row.update(route=command[command.index("--route") + 1], checks=count,
                   candidate="--candidate" in command)
        profile = row.pop("profile")
        if "--profile" in command:
            if row["candidate"] and mode == "installed":
                profile.update(roster_by_caller={}, roster_total=0, execution_mints=0)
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
