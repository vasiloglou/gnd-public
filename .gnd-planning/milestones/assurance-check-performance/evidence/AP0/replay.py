"""Replay from the repository root with the selected revision's Python."""
import argparse
import json
import subprocess
import sys
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("output", type=Path)
parser.add_argument("--reverse", action="store_true")
args = parser.parse_args()
revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
routes = ["direct", "session"]
if args.reverse:
    routes.reverse()
jobs = [(route, "installed", 200, False) for _ in range(5) for route in routes]
jobs += [(route, "available", 3, False) for _ in range(3) for route in routes]
jobs += [(route, mode, 30 if mode == "installed" else 3, True)
         for route in routes for mode in ("installed", "available")]
jobs += [(route, "installed", 200, True) for route in routes]
with args.output.open("x") as stream:
    for route, mode, count, profile in jobs:
        command = [sys.executable, "tools/measure_assurance_check.py", "--route", route,
                   "--mode", mode, "--count", str(count)]
        if profile:
            command.append("--profile")
        row = json.loads(subprocess.check_output(command))
        assert row["checks"] == count and row["route"] == route and row["mode"] == mode
        assert row["evidence_available"] == (mode == "available")
        assert ("profile" in row) == profile
        row["runtime_revision"] = revision
        # The JSONL is public. Record the module's repository-relative import root.
        row["import_root"] = str(Path(row["import_root"]).resolve().relative_to(Path.cwd().resolve()))
        print(json.dumps(row, sort_keys=True), file=stream, flush=True)
