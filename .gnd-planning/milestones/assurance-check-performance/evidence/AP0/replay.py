"""Replay from the repository root with the selected revision's Python."""

import argparse
import json
import subprocess
import sys
from pathlib import Path


def jobs(routes):
    for mode, checks, batches in (("installed", 200, 5), ("available", 3, 3)):
        for batch in range(1, batches + 1):
            for route in routes:
                yield route, mode, checks, False, batch
    for route in routes:
        yield route, "installed", 30, True, 1
        yield route, "available", 3, True, 1
    for route in routes:
        yield route, "installed", 200, True, 1


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("output", type=Path)
    parser.add_argument("--reverse", action="store_true")
    parser.add_argument("--candidate", action="store_true")
    args = parser.parse_args()
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], text=True).strip()
    tools = Path.cwd() / "tools"
    sys.path.insert(0, str(tools))
    try:
        from measure_assurance_check import public_import_root, validate_row
    finally:
        sys.path.pop(0)

    routes = ("session", "direct") if args.reverse else ("direct", "session")
    rows = []
    controls = {}
    origins = set()
    with args.output.open("x") as stream:
        for route, mode, count, profile, batch in jobs(routes):
            command = [sys.executable, str(tools / "measure_assurance_check.py"),
                       "--route", route, "--mode", mode, "--count", str(count)]
            if profile:
                command.append("--profile")
            if args.candidate:
                command.append("--candidate")
            row = json.loads(subprocess.check_output(command))
            validate_row(row, route, mode, count, profile, args.candidate)
            report = row["report_sha256"], row["assurance"]
            if controls.setdefault(mode, report) != report:
                raise ValueError(f"inconsistent public reports for {mode}")
            row["import_root"] = public_import_root(row["import_root"])
            origins.add((row["import_root"], row["package_version"], row["python"], row["platform"]))
            row["batch"] = batch
            row["benchmark_revision"] = revision
            if Path(row["import_root"]).is_relative_to("src"):
                row["runtime_revision"] = revision
            rows.append(row)
        if len(rows) != 22 or len(origins) != 1:
            raise ValueError("incomplete replay or inconsistent installation")
        if len({report_hash for report_hash, _ in controls.values()}) != 2:
            raise ValueError("evidence modes must have distinct public reports")
        for row in rows:
            print(json.dumps(row, sort_keys=True), file=stream)


if __name__ == "__main__":
    main()
