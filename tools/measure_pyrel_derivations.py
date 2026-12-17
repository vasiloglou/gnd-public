"""Explicit PyRel derivation measurement on the frozen prepared corpus.

Run with --scale small, --scale large, or --scale both. This is an opt-in heavy
measurement; ordinary derivation_oracle tests use a bounded sample.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import multiprocessing.process
import resource
import sys
import tempfile
import time
from pathlib import Path
from unittest.mock import patch

if __package__:
    from tools import measure_prepared_derivations as corpus
else:
    import measure_prepared_derivations as corpus

from gnd import api, derivation_backends
from gnd.derivation_backend_pyrel import RUNTIME, PyRelAdapter, _work_bound
from gnd.derivation_backends import (
    MAX_RETURNED_CELLS,
    BackendRefused,
    build_plan,
    check_compile_budget,
    check_support,
)

ROOT = Path(__file__).resolve().parents[1]
INTERPRETER = ROOT / "tutorials/runtimes/.venv-pyrel-250/bin/python"
ALLOWED_REFUSALS = {"unsupported-feature", "resource-limit", "timeout"}
REFERENCE_GROUP_SIZE = 64


def _digest(data):
    return hashlib.sha256(data).hexdigest()


def _rows(actual, selected, expected):
    corpus.compare(actual, selected, expected)


def _sample(model_path, population_path, selected, backend):
    started = time.monotonic()
    snapshot = api.prepare_derivations(
        model_path, population_path, max_input_bytes=corpus.MAX_BYTES,
        backend=backend,
    )
    prepared = time.monotonic()
    try:
        answer = snapshot.evaluate_result(fact_types=selected, max_rows=10000)
    finally:
        snapshot.close()
    finished = time.monotonic()
    return answer, {
        "total_seconds": finished - started,
        "preparation_seconds": prepared - started,
        "evaluation_and_cleanup_seconds": finished - prepared,
    }


def _counted_compiler_start(process, original_start, counts):
    counts["compiler_launch_attempts"] += 1
    original_start(process)
    counts["compiler_launches"] += 1
    counts["compiler_input_transfers"] += 1


def _observed_events(path):
    """Count lifecycle events emitted by the private controller process."""
    allowed = {
        "worker_request_written", "worker_launch_attempt",
        "worker_returned_timed-out", "worker_returned_spawn-failed",
        "worker_returned_succeeded", "worker_returned_failed",
        "worker_returned_cleanup-failed", "worker_started",
        "worker_input_read", "worker_response_written", "worker_output_read",
    }
    counts = {}
    if path.exists():
        for event in path.read_text(encoding="ascii").splitlines():
            if event.startswith("timing:"):
                continue
            if event not in allowed:
                raise AssertionError("unknown worker lifecycle event")
            counts[event] = counts.get(event, 0) + 1
    return counts


def _observed_timeline(path):
    """Retain timestamped milestones, including those before a killed worker."""
    allowed = {
        "controller_launch", "controller_return", "module_loaded",
        "main_started", "input_read", "runtime_checked", "program_compiled",
        "program_build_started",
        "model_created", "relations_declared", "base_staged", "rules_defined",
        "selection_started", "selection_completed", "program_built",
        "response_written",
    }
    timeline = []
    if path.exists():
        for line in path.read_text(encoding="ascii").splitlines():
            if not line.startswith("timing:"):
                continue
            record = json.loads(line.removeprefix("timing:"))
            if (not isinstance(record, dict) or set(record) != {"stage", "monotonic_ns"}
                    or record["stage"] not in allowed
                    or type(record["monotonic_ns"]) is not int
                    or record["monotonic_ns"] < 0):
                raise AssertionError("invalid worker timing event")
            timeline.append(record)
    return timeline


def _admitted_timed(snapshot, timed):
    """Classify timed heads without starting either native process."""
    admitted = []
    rejected = []
    for head in timed:
        try:
            heads, base = snapshot._selection([head])
            plan = build_plan(
                snapshot._model, snapshot._index, snapshot._dependencies,
                heads, base, "pyrel",
            )
            check_support(snapshot._adapter, plan, "pyrel")
            check_compile_budget(plan, "pyrel")
            facts = {
                name: snapshot._index.fact_type(name) for name in plan.base
            }
            _, sizes = _work_bound(plan, facts)
            if sum(sizes[name] * len(plan.roles[name]) for name in plan.heads) > MAX_RETURNED_CELLS:
                raise BackendRefused("pyrel", "resource-limit")
        except BackendRefused as error:
            rejected.append({"head": head, "reason": error.reason})
        else:
            admitted.append(head)
    return admitted, rejected


def _python_reference(model_path, population_path, all_heads, expected):
    """Read all ordered heads through one preparation and bounded public requests."""
    started = time.monotonic()
    by_head = {}
    groups = []
    with api.prepare_derivations(
        model_path, population_path, max_input_bytes=corpus.MAX_BYTES,
        backend="python",
    ) as snapshot:
        for offset in range(0, len(all_heads), REFERENCE_GROUP_SIZE):
            group = all_heads[offset:offset + REFERENCE_GROUP_SIZE]
            group_started = time.monotonic()
            result = snapshot.evaluate_result(fact_types=group, max_rows=10000)
            if result["status"] != "ok":
                raise AssertionError(f"Python reference refused at offset {offset}")
            _rows(result["extensions"], group, expected)
            by_head.update((item["fact_type"], item) for item in result["extensions"])
            groups.append({"head_ids": group, "seconds": time.monotonic() - group_started})
    if set(by_head) != set(all_heads) or len(by_head) != len(all_heads):
        raise AssertionError("Python reference missed an ordered head")
    return by_head, time.monotonic() - started, groups


def run(scale, output):
    total, repeats = corpus.SCALES[scale]
    if not INTERPRETER.is_file():
        raise RuntimeError("missing pinned PyRel interpreter")
    versions = {
        package: importlib.metadata.version(package)
        for package in ("get-nick-done",)
    }
    population = corpus.population_document(total)
    expected = corpus.expected_answers(population)
    all_heads = corpus.heads()
    timed = corpus.timed_heads()
    if len(all_heads) != 200 or len(timed) != 20 or len(population["facts"]) != 73:
        raise AssertionError("frozen corpus inventory changed")
    report = {
        "schema": 1, "complete": False, "scale": scale,
        "base_rows": total, "asserted_types": 73, "seed": corpus.SEED,
        "all_heads": all_heads, "timed_heads": timed,
        "recursive_chain_depth_by_head": {
            corpus.head_name("recursive", index): 5
            for index in range(corpus.MIX["recursive"])
        },
        "versions": {
            **versions, **RUNTIME,
            "interpreter": str(INTERPRETER),
        },
        "limits": {
            "deadline_seconds": 5, "intermediate_rows": 100000,
            "returned_cells": 100000, "encoded_bytes": 8 * 1024 * 1024,
            "max_rows_per_call": 10000,
        },
        "generator_sha256": _digest(Path(corpus.__file__).read_bytes()),
        "expected_sha256": _digest(corpus.encoded(expected)),
        "coverage": {}, "samples": [], "missed_deadlines": 0,
        "deadline_misses": [], "python_reference_groups": [],
        "completed_native_batches": 0, "public_evaluation_calls": 0,
        "native_attempts": [], "observed_counts": {
            "compiler_launch_attempts": 0, "compiler_launches": 0,
            "compiler_input_transfers": 0,
        },
    }
    output = Path(output)

    def save():
        report["observed_counts"]["worker_events"] = _observed_events(events_path)
        report["observed_counts"]["timeline"] = _observed_timeline(events_path)
        # These nominal operations describe successful generated programs,
        # not internal PyRel copies or activities in incomplete attempts.
        completed = report["completed_native_batches"]
        report["structural_estimates"] = {
            "nominal_compiler_and_worker_processes": 2 * completed,
            "nominal_boundary_handoffs": 2 * completed,
            "nominal_program_builds": completed,
            "nominal_data_stagings": completed,
            "nominal_selected_heads": sum(
                len(attempt["head_ids"]) for attempt in report["native_attempts"]
                if attempt["status"] == "ok"
            ),
        }
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-measure-") as directory:
        root = Path(directory)
        model_path = root / "model.orm.json"
        population_path = root / "population.json"
        events_path = root / "worker-events.log"
        model_data = corpus.encoded(corpus.model_document(all_heads))
        population_data = corpus.encoded(population)
        model_path.write_bytes(model_data)
        population_path.write_bytes(population_data)
        report["model_sha256"] = _digest(model_data)
        report["population_sha256"] = _digest(population_data)
        report["population_bytes"] = len(population_data)
        save()

        python_by_head, reference_time, groups = _python_reference(
            model_path, population_path, all_heads, expected
        )
        report["python_reference_seconds"] = reference_time
        report["python_reference_groups"] = groups
        derivation_backends._REGISTERED["pyrel"] = PyRelAdapter(
            INTERPRETER, event_path=str(events_path),
        )
        original_start = multiprocessing.process.BaseProcess.start

        def counted_start(process):
            _counted_compiler_start(
                process, original_start, report["observed_counts"],
            )

        try:
            with api.prepare_derivations(
                model_path, population_path,
                max_input_bytes=corpus.MAX_BYTES, backend="pyrel",
            ) as snapshot:
                supported_timed, preflight_omissions = _admitted_timed(snapshot, timed)
            report["preflight_omitted_timed_heads"] = preflight_omissions
            report["supported_timed_heads"] = supported_timed
            if len(supported_timed) != 15 or len(preflight_omissions) != 5:
                raise AssertionError("frozen 15-head native timing selection changed")
            # The first comparable batch precedes every native coverage launch.
            with patch.object(multiprocessing.process.BaseProcess, "start", counted_start):
                report["public_evaluation_calls"] += 1
                first_result, first_timings = _sample(
                    model_path, population_path, supported_timed, "pyrel"
                )
            report["native_attempts"].append({
                "stage": "first-fresh", "head_ids": supported_timed,
                "status": first_result["status"],
                "reason": first_result.get("reason"), **first_timings,
            })
            report["first_comparable_fresh_launch"] = {
                "head_ids": supported_timed, "status": first_result["status"],
                "reason": first_result.get("reason"), **first_timings,
            }
            if (first_result.get("reason") == "timeout"
                    or first_timings["total_seconds"] >= 5):
                report["missed_deadlines"] += 1
                report["deadline_misses"].append({
                    "stage": "first-fresh", "head_ids": supported_timed,
                    "reason": first_result.get("reason"),
                    "total_seconds": first_timings["total_seconds"],
                })
            if first_result["status"] == "ok":
                _rows(first_result["extensions"], supported_timed, expected)
                report["completed_native_batches"] += 1
            save()
            # One public preparation keeps model/population validation out of
            # repeated per-head correctness calls. Every result remains visible.
            with api.prepare_derivations(
                model_path, population_path,
                max_input_bytes=corpus.MAX_BYTES, backend="pyrel",
            ) as snapshot:
                for head in all_heads:
                    report["public_evaluation_calls"] += 1
                    start = time.monotonic()
                    with patch.object(
                        multiprocessing.process.BaseProcess, "start", counted_start,
                    ):
                        result = snapshot.evaluate_result(
                            fact_types=[head], max_rows=10000
                        )
                    elapsed = time.monotonic() - start
                    report["native_attempts"].append({
                        "stage": "coverage", "head_ids": [head],
                        "status": result["status"], "reason": result.get("reason"),
                        "evaluation_seconds": elapsed,
                    })
                    if result["status"] == "refused":
                        reason = result["reason"]
                        report["coverage"][head] = {
                            "status": "refused", "reason": reason,
                            "seconds": elapsed,
                        }
                        if reason == "timeout":
                            report["missed_deadlines"] += 1
                            report["deadline_misses"].append({
                                "stage": "coverage", "head_ids": [head],
                            })
                        if reason not in ALLOWED_REFUSALS:
                            save()
                            raise AssertionError(f"unexpected native refusal: {head}: {reason}")
                    else:
                        _rows(result["extensions"], [head], expected)
                        _rows([python_by_head[head]], [head], expected)
                        report["coverage"][head] = {
                            "status": "supported", "seconds": elapsed,
                            "answer_sha256": corpus.answer_digest(result["extensions"]),
                        }
                        report["completed_native_batches"] += 1
                    save()
            report["first_coverage_result"] = {
                "head": all_heads[0], **report["coverage"][all_heads[0]],
            }
            first_qualified = next(
                (head for head in all_heads
                 if report["coverage"][head]["status"] == "supported"
                 or report["coverage"][head].get("reason") == "timeout"),
                None,
            )
            if first_qualified is not None:
                report["first_qualified_coverage_attempt"] = {
                    "head": first_qualified, **report["coverage"][first_qualified],
                }
            report["omitted_timed_heads"] = [
                {"head": head, "reason": report["coverage"][head]["reason"]}
                for head in timed if head not in supported_timed
            ]
            if report["omitted_timed_heads"] != preflight_omissions:
                raise AssertionError("timed admission changed after first launch")
            for index in range(repeats):
                arms = ("python", "pyrel") if index % 2 == 0 else ("pyrel", "python")
                for arm in arms:
                    if arm == "pyrel":
                        report["public_evaluation_calls"] += 1
                    if arm == "pyrel":
                        with patch.object(
                            multiprocessing.process.BaseProcess, "start", counted_start,
                        ):
                            result, timings = _sample(
                                model_path, population_path, supported_timed, arm
                            )
                        report["native_attempts"].append({
                            "stage": "timed", "repetition": index,
                            "head_ids": supported_timed, "status": result["status"],
                            "reason": result.get("reason"), **timings,
                        })
                    else:
                        result, timings = _sample(
                            model_path, population_path, supported_timed, arm
                        )
                    if arm == "pyrel" and (
                        result.get("reason") == "timeout" or timings["total_seconds"] >= 5
                    ):
                        report["missed_deadlines"] += 1
                        report["deadline_misses"].append({
                            "stage": "timed", "repetition": index,
                            "arm": arm, "head_ids": supported_timed,
                            "reason": result.get("reason"),
                            "total_seconds": timings["total_seconds"],
                        })
                    sample = {
                        "repetition": index, "arm": arm, **timings,
                        "status": result["status"], "reason": result.get("reason"),
                    }
                    if result["status"] == "ok":
                        _rows(result["extensions"], supported_timed, expected)
                        sample["answer_sha256"] = corpus.answer_digest(
                            result["extensions"]
                        )
                        if arm == "pyrel":
                            report["completed_native_batches"] += 1
                    elif arm == "python":
                        raise AssertionError(f"Python timed reference refused: {result['reason']}")
                    report["samples"].append(sample)
                    save()
        finally:
            derivation_backends._REGISTERED.pop("pyrel", None)
        report["repetitions"] = repeats
        report["later_fresh_launch_seconds"] = [
            sample["total_seconds"] for sample in report["samples"]
            if sample["arm"] == "pyrel"
        ]
        if report["completed_native_batches"] > report["public_evaluation_calls"]:
            raise AssertionError("completed batches exceed observed public calls")
        report["memory"] = {
            "parent_peak": resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            "children_peak": resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss,
            "unit": "bytes" if sys.platform == "darwin" else "KiB",
        }
        report["complete"] = (
            report["missed_deadlines"] == 0
            and all(attempt["status"] == "ok"
                    for attempt in report["native_attempts"]
                    if attempt["stage"] in {"first-fresh", "timed"})
            and len(report["samples"]) == 2 * repeats
            and len(report["coverage"]) == len(all_heads)
        )
        save()
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", choices=(*corpus.SCALES, "both"), required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(argv)
    scales = tuple(corpus.SCALES) if options.scale == "both" else (options.scale,)
    for scale in scales:
        destination = options.out
        if len(scales) > 1:
            destination = options.out.with_name(
                f"{options.out.stem}-{scale}{options.out.suffix}"
            )
        try:
            result = run(scale, destination)
            if not result["complete"]:
                return 1
        except (
            RuntimeError, AssertionError, ValueError, OSError, KeyError,
            importlib.metadata.PackageNotFoundError,
        ) as error:
            print(json.dumps({
                "scale": scale, "complete": False,
                "error": type(error).__name__,
                "result_saved": destination.exists(),
            }), file=sys.stderr)
            return 1
        print(json.dumps({"scale": scale, "complete": True, "output": str(destination)}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
