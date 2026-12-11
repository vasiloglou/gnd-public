"""Public reports and measured work for the approvals benchmark."""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import measure_assurance_check as bench  # noqa: E402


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
