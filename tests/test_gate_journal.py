"""Part 1a of the runtime gate: the mechanics, with a TEST DOUBLE of the checker.

Nothing here shows that the gate enforces a policy. That needs milestone 21's
evaluator and ``test_runtime_monitor.py`` (part 1b).
"""
from __future__ import annotations

import pytest
from gate_scenarios import SCENARIOS, Run

from gnd import gate


def test_without_a_checker_no_session_opens_and_nothing_runs(tmp_path):
    with pytest.raises(gate.CheckerUnavailable):
        gate.Gate.open(tmp_path / "S1", object(), object(), session="S1")
    assert list(tmp_path.iterdir()) == []


@pytest.fixture
def double():
    import gate_double
    with gate_double.installed():
        yield gate_double


CASES = [(name, True, mode) for name, row in SCENARIOS.items() for mode in row.get("modes", ["threads"])]
CASES += [(name, False, "threads") for name, row in SCENARIOS.items() if "without_rule_types" in row]


@pytest.mark.parametrize(("name", "rule_types", "mode"), CASES)
def test_scenario(double, tmp_path, name, rule_types, mode):
    Run(SCENARIOS[name], tmp_path, rule_types=rule_types, mode=mode).play()
