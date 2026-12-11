"""Public reports and measured work for the approvals benchmark."""
from __future__ import annotations

import importlib.util
import json
from pathlib import Path

import pytest
from support.public_release_fixture import synthetic_release

ROOT = Path(__file__).resolve().parents[1]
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
    example = ROOT / "src/gnd/examples/approvals"
    model = bench.api.load_model(example / "model.orm.yaml")
    populations = [bench.api.load_population(example / name, model=model)
                   for name in ("state.pop.yaml", "claimed-post.pop.yaml")]
    session = bench.api.EvaluationSession(model)
    package, _ = synthetic_release(tmp_path, ROOT / "src/gnd")
    monkeypatch.setattr(bench.evidence.resources, "files", lambda _name: package)
    member = package / "assurance/core.py"
    original = member.read_bytes()
    for available, data in ((True, original), (False, original + b"\n"), (True, original)):
        member.write_bytes(data)
        for pop in populations:
            result = session.check(pop)
            assert bool(result["assurance"]["scope_digest"]) == available
            assert result == bench.api.check(model, pop)
