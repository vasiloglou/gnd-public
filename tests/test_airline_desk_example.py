"""The shipped airline desk example: call orders that its policy forbids stay blocked."""

from __future__ import annotations

import shutil
import subprocess
import sys
from pathlib import Path

import pytest

EXAMPLE = Path(__file__).resolve().parents[1] / "src/gnd/examples/airline_desk"
HEAD = "import sys; sys.path.insert(0, 'airline_desk'); from desk import *; g = open_session('S'); "


def desk(folder: Path, calls: str) -> list[str]:
    """Run some attempts in a new process, as the tutorial does, and return 'operation decision' of each."""
    if not (folder / "airline_desk").exists():
        shutil.copytree(EXAMPLE, folder / "airline_desk", ignore=shutil.ignore_patterns("__pycache__"))
    process = subprocess.run([sys.executable, "-c", HEAD + calls], cwd=folder, capture_output=True, text=True, check=False)
    assert process.returncode == 0, process.stderr
    return [" ".join(line.replace(":", "").split()[i] for i in (0, 2)) for line in process.stdout.splitlines()]


@pytest.mark.parametrize(("runs", "last"), [
    (["attempt(g, 'c1', change_flights, 'R4', itinerary='F600')"], "change_flights block"),
    (["attempt(g, 'c1', look_up, 'R4'); attempt(g, 'c2', change_flights, 'R4', itinerary='F600')",
      "attempt(g, 'c3', look_up, 'R4'); attempt(g, 'c4', cancel_reservation, 'R4')"], "cancel_reservation block"),
    (["attempt(g, 'c1', look_up, 'R1'); attempt(g, 'c2', update_bags, 'R1', bags=4)",
      "attempt(g, 'c3', look_up, 'R1'); attempt(g, 'c4', update_bags, 'R1', bags=3)"], "update_bags block"),
    (["attempt(g, 'c1', look_up, 'R1'); attempt(g, 'c2', update_bags, 'R1', bags=4)",
      "attempt(g, 'c3', update_bags, 'R1', bags=5)"], "update_bags block"),
    (["attempt(g, 'c1', look_up, 'R1'); attempt(g, 'c2', update_bags, 'R1', bags=4)",
      "attempt(g, 'c3', look_up, 'R1'); attempt(g, 'c4', update_bags, 'R1', bags=4)"], "update_bags allow"),
    (["attempt(g, 'c1', hours_since_booking, 'R3'); attempt(g, 'c2', cancel_reservation, 'R3')"],
     "cancel_reservation block"),
    (["attempt(g, 'c1', look_up, 'R2')", "attempt(g, 'c2', cancel_reservation, 'R2')"], "cancel_reservation allow"),
], ids=["a change without a look", "a change of flights does not hide a flown flight", "bags removed after a restart",
        "an old look does not serve twice", "the same number of bags", "a reason without a look",
        "evidence from an earlier run"])
def test_the_gate_holds_across_runs_of_the_agent(tmp_path: Path, runs: list[str], last: str) -> None:
    seen = [desk(tmp_path, calls) for calls in runs]
    assert seen[-1][-1] == last, seen
    # Everything before the last call was allowed, so the last decision is about that call alone.
    assert all(line.endswith(" allow") for run in seen for line in run if line is not seen[-1][-1]), seen


def test_the_log_of_the_ungated_agent_breaks_three_calls(tmp_path: Path) -> None:
    process = subprocess.run([sys.executable, "-m", "gnd", "check", str(EXAMPLE / "model.orm.yaml"), "--pre",
                              str(EXAMPLE / "start.pop.yaml"), "--steps", str(EXAMPLE / "ungated.log.json")],
                             capture_output=True, text=True, check=False)
    fails = [line.split()[1:4] for line in process.stdout.splitlines() if line.strip().startswith("FAIL")]
    assert process.returncode == 1
    assert fails == [["a_reason_to_cancel", "at", "c3"], ["bags_only_grow", "at", "c5"],
                     ["look_before_cancelling", "at", "c6"], ["never_after_flown", "at", "c6"]]
