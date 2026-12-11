"""Measure loaded approvals checks. Run one process per API, mode and batch."""
from __future__ import annotations

import argparse
import cProfile
import hashlib
import json
import platform
import pstats
import sys
import time
from contextlib import ExitStack
from importlib import resources
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gnd import api
from gnd.assurance import _wire, evidence


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def read_profile(profile):
    stats = pstats.Stats(profile).stats

    def entry(function):
        code = function.__code__
        return stats.get((code.co_filename, code.co_firstlineno, code.co_name))

    roster = entry(_wire.production_roster)
    callers = {} if roster is None else {caller[2]: data[1] for caller, data in roster[4].items()}
    return {
        "roster_by_caller": callers,
        "roster_total": sum(callers.values()),
        "full_loads": (entry(evidence._load) or (0, 0))[1],
        "execution_mints": (entry(api._mint_execution) or (0, 0))[1],
    }


def measure(run, count, *, profile):
    start = time.perf_counter_ns()
    first = run()
    cold = time.perf_counter_ns() - start
    if run() != first:
        raise ValueError("warm-up changed the public report")
    profiler = cProfile.Profile() if profile else None
    if profiler:
        profiler.enable()
    start = time.perf_counter_ns()
    for _ in range(count):
        last = run()
    elapsed = time.perf_counter_ns() - start
    if profiler:
        profiler.disable()
    if last != first:
        raise ValueError("repeated check changed the public report")
    result = {"checks": count, "report_sha256": digest(first), "exit_code": first["exit_code"],
              "assurance": first["assurance"]}
    if profiler:
        result["profile"] = read_profile(profiler)
    else:
        result.update(cold_ms=cold / 1e6, warm_ms_per_check=elapsed / count / 1e6)
    return result


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("direct", "session"), required=True)
    parser.add_argument("--mode", choices=("installed", "available"), required=True)
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--profile", action="store_true")
    args = parser.parse_args(argv)
    if args.count < 1:
        parser.error("count must be positive")
    package = resources.files("gnd")
    example = package / "examples" / "approvals"
    model = api.load_model(example / "model.orm.yaml")
    population = api.load_population(example / "state.pop.yaml", model=model)
    with ExitStack() as stack:
        if args.mode == "available":
            # The repository's synthetic authentication control has zero proved rows.
            stack.enter_context(patch.object(sys, "path", [str(Path(__file__).resolve().parents[1] / "tests"), *sys.path]))
            from support.public_release_fixture import synthetic_release

            root, _ = synthetic_release(Path(stack.enter_context(TemporaryDirectory())), package)
            original = resources.files
            stack.enter_context(patch.object(resources, "files", lambda name: root if name == "gnd" else original(name)))
        # Probe availability after the cold measurement to avoid priming the reader.
        session = api.EvaluationSession(model) if args.route == "session" else None

        def run():
            return session.check(population) if session else api.check(model, population)

        row = measure(run, args.count, profile=args.profile)
        available = evidence.load_assurance_evidence().available
        if args.mode == "available" and not available:
            raise ValueError("synthetic positive control failed to authenticate")
        row.update(route=args.route, mode=args.mode, evidence_available=available,
                   python=platform.python_version(), platform=platform.platform(),
                   import_root=str(package), session_setup="outside timed calls")
        print(json.dumps(row, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
