"""The checked-in paper example works independently of the repository layout."""
import hashlib
import json
import os
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / "examples/layered-vocabularies"
ANSWERS = ROOT / ".gnd-planning/milestones/nested-includes/evidence/NI4/expected.json"


def test_public_walkthrough_from_a_fresh_directory(tmp_path):
    case = tmp_path / "example"
    shutil.copytree(EXAMPLE, case)
    def snapshot():
        return {p.relative_to(case): hashlib.sha256(p.read_bytes()).hexdigest()
                for p in case.rglob("*") if p.is_file()}
    before = snapshot()
    env = {**os.environ, "PATH": os.pathsep.join((str(Path(sys.executable).parent), os.environ["PATH"]))}
    run = subprocess.run([sys.executable, str(case / "walkthrough.py")], cwd=tmp_path,
                         capture_output=True, env=env, check=False, text=True)
    assert run.returncode == 0, run.stderr
    observed = json.loads(run.stdout)
    expected = json.loads(ANSWERS.read_bytes())
    owners = expected.pop("declaring_paths")
    all_owners = observed.pop("declaring_paths")
    assert {name: all_owners[name] for name in owners} == owners
    assert observed == expected
    assert snapshot() == before
