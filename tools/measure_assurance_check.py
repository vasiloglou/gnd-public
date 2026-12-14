"""Measure loaded approvals checks. Run one process per API, mode and batch."""
from __future__ import annotations

import argparse
import cProfile
import hashlib
import json
import math
import platform
import pstats
import sys
import time
from contextlib import ExitStack
from dataclasses import fields
from importlib import resources
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from gnd import api, resolve_version
from gnd.artifacts import is_sha256_hex
from gnd.assurance import _wire, evidence

ROSTER_OWNERS = {
    cProfile.label(function.__code__): function.__name__
    for function in (_wire.production_identity, evidence._fingerprint, evidence._load)
}


def digest(value):
    raw = json.dumps(value, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(raw).hexdigest()


def read_profile(profile):
    stats = pstats.Stats(profile).stats

    def entry(function):
        return stats.get(cProfile.label(function.__code__))

    roster = entry(_wire.production_roster)
    callers = {}
    total = 0
    if roster:
        total = roster[1]
        for key, data in roster[4].items():
            # Preserve the full pstats caller identity without publishing file paths.
            label = ROSTER_OWNERS.get(key) or f"other:{key[2]}:{digest(key)}"
            callers[label] = data[0]  # cProfile caller entries put total calls first.
    if sum(callers.values()) != total:
        raise ValueError("roster callers do not account for the measured total")
    return {
        "roster_by_caller": callers,
        "roster_total": total,
        "full_loads": (entry(evidence._load) or (0, 0))[1],
        "execution_mints": (entry(api._mint_execution) or (0, 0))[1],
    }


def measure(run, count, *, profile):
    start = time.perf_counter_ns()
    first = run()
    cold = time.perf_counter_ns() - start
    if run() != first:
        raise ValueError("warm-up changed the public report")
    if profile:
        with cProfile.Profile() as profiler:
            samples = [run() for _ in range(count)]
    else:
        start = time.perf_counter_ns()
        samples = [run() for _ in range(count)]
        elapsed = time.perf_counter_ns() - start
    if not samples or len(samples) != count:
        raise ValueError("incomplete measurement batch")
    if any(sample != first for sample in samples):
        raise ValueError("repeated check changed the public report")
    result = {"checks": len(samples), "report_sha256": digest(first), "exit_code": first["exit_code"],
              "assurance": first["assurance"]}
    if profile:
        result["profile"] = read_profile(profiler)
    else:
        result.update(cold_ms=cold / 1e6, warm_ms_per_check=elapsed / len(samples) / 1e6)
    return result


def public_import_root(package):
    """Keep checkout paths relative and omit the private prefix of external installs."""
    path = Path(package).resolve()
    if path.parent.name in {"site-packages", "dist-packages"}:
        return str(Path(path.parent.name) / path.name)
    if path.is_relative_to(Path.cwd()):
        return str(path.relative_to(Path.cwd()))
    return str(Path("external") / path.name)


def validate_profile(profile, checks, available, candidate):
    if not isinstance(profile, dict) or not profile:
        raise ValueError("missing profile")
    walks = profile.get("roster_by_caller")
    if not isinstance(walks, dict) or walks.keys() - ROSTER_OWNERS.values():
        raise ValueError("missing or unknown roster caller")
    counters = [profile.get(key) for key in ("roster_total", "execution_mints", "full_loads")]
    if any(type(n) is not int or n < 0 for n in (*counters, *walks.values())):
        raise ValueError("invalid profile counters")
    producer_required = available or not candidate
    if walks.get("production_identity", 0) != (checks if producer_required else 0):
        raise ValueError("unexpected producer walk count")
    if profile["execution_mints"] not in ({checks} if producer_required else {0, checks}):
        raise ValueError("unexpected execution mint count")
    if walks.get("_fingerprint", 0) != (checks if available else 0):
        raise ValueError("unexpected fingerprint walk count")
    if walks.get("_load", 0) != profile["full_loads"] or (not available and profile["full_loads"]):
        raise ValueError("inconsistent full evidence loads")
    if sum(walks.values()) != profile["roster_total"]:
        raise ValueError("inconsistent roster total")


def validate_row(row, route, mode, count, profile, candidate):
    """Check both the child's own observations and each job received by replay."""
    if (
        not isinstance(row, dict)
        or row.get("route") != route
        or row.get("mode") != mode
        or row.get("candidate") is not candidate
        or type(row.get("checks")) is not int
        or row["checks"] != count
        or count < 1
    ):
        raise ValueError("wrong job labels or check count")
    for key in ("package_version", "import_root", "python", "platform"):
        if not isinstance(row.get(key), str) or not row[key].strip():
            raise ValueError(f"missing installation metadata: {key}")
    if row.get("session_setup") != "outside timed calls":
        raise ValueError("incorrect session setup")
    if type(row.get("exit_code")) is not int or row["exit_code"] != 0:
        raise ValueError("unexpected exit code")
    if not is_sha256_hex(row.get("report_sha256")):
        raise ValueError("invalid report result or hash")
    available = mode == "available"
    block = row.get("assurance")
    if row.get("evidence_available") is not available or not isinstance(block, dict):
        raise ValueError("wrong evidence availability")
    for field in fields(_wire.CorrespondenceDigests):
        value = block.get(field.name)
        if field.name not in block or (not is_sha256_hex(value) if available else value is not None):
            raise ValueError("assurance projection disagrees with availability")
    scopes = block.get("uncovered_applicable_scope_ids")
    if not isinstance(scopes, list) or not scopes or block.get("semantic_decision") != "accept":
        raise ValueError("missing scope or incorrect decision")
    timings = ("cold_ms", "warm_ms_per_check")
    if profile:
        if any(key in row for key in timings):
            raise ValueError("timing in a profile job")
        validate_profile(row.get("profile"), count, available, candidate)
    else:
        if "profile" in row:
            raise ValueError("profile in a timing job")
        for key in timings:
            value = row.get(key)
            if type(value) not in (float, int) or not math.isfinite(value) or value <= 0:
                raise ValueError(f"missing or invalid {key}")


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--route", choices=("direct", "session"), required=True)
    parser.add_argument("--mode", choices=("installed", "available"), required=True)
    parser.add_argument("--count", type=int, default=200)
    parser.add_argument("--profile", action="store_true")
    parser.add_argument("--candidate", action="store_true",
                        help="require zero producer walks on installed checks without evidence")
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
        row.update(route=args.route, mode=args.mode, evidence_available=available,
                   python=platform.python_version(), platform=platform.platform(),
                   import_root=public_import_root(package), package_version=resolve_version(),
                   candidate=args.candidate, session_setup="outside timed calls")
        validate_row(row, args.route, args.mode, args.count, args.profile, args.candidate)
        print(json.dumps(row, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
