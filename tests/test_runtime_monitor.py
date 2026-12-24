"""The runtime gate with the REAL checker of trace rules (part 1b).

The expected decisions were committed before any checker ran on them.
"""
from __future__ import annotations

import pytest
from gate_scenarios import SCENARIOS, Run

CASES = [(name, mode) for name, row in SCENARIOS.items() for mode in row.get("modes", ["threads"])]


@pytest.mark.parametrize(("name", "mode"), CASES)
def test_scenario(tmp_path, name, mode):
    Run(SCENARIOS[name], tmp_path, "real", mode=mode).play()


def test_a_compliant_session_may_have_an_exit_code_that_is_not_zero(tmp_path):
    """A state rule over a computed relation has nothing to judge before the first cancellation."""
    run = Run(SCENARIOS["compliant_session_exits_four"], tmp_path, "real")
    run.play()
    log = run.gate.log()
    assert run.gate._checker.judge(log, None, 1_000_000)["exit_code"] != 0
