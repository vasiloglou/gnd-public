"""Explicit PyRel derivation measurement on the frozen prepared corpus.

Run with --scale small, --scale large, or --scale both. This is an opt-in heavy
measurement; ordinary derivation_oracle tests use a bounded sample.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import resource
import sys
import tempfile
import time
from pathlib import Path

import measure_prepared_derivations as corpus

from gnd import api, derivation_backends
from gnd.derivation_backend_pyrel import PyRelAdapter

ROOT = Path(__file__).resolve().parents[1]
INTERPRETER = ROOT / "tutorials/runtimes/.venv/bin/python"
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
            **versions, "relationalai": "1.30.1", "duckdb": "1.5.5",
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

    }
    output = Path(output)

    def save():
        # These are contract-derived counts; public calls and completed batches
        # are observed at their call sites.
        completed = report["completed_native_batches"]
        report["structural_counts"] = {
            "processes_per_completed_native_batch": 2,
            "transfer_copies_per_completed_native_batch": 2,
            "completed_input_transfer_copies": 2 * completed,
            "completed_controller_launches": completed,
            "worker_launches": completed,
            "program_creations": completed,
            "data_stagings": completed,
            "engine_initializations": completed,
            "compute_invocations": completed,
        }
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")

    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-measure-") as directory:
        root = Path(directory)
        model_path = root / "model.orm.json"
        population_path = root / "population.json"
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
        derivation_backends._REGISTERED["pyrel"] = PyRelAdapter(INTERPRETER)
        try:
            # One public preparation keeps model/population validation out of
            # repeated per-head correctness calls. Every result remains visible.
            with api.prepare_derivations(
                model_path, population_path,
                max_input_bytes=corpus.MAX_BYTES, backend="pyrel",
            ) as snapshot:
                for head in all_heads:
                    report["public_evaluation_calls"] += 1
                    start = time.monotonic()
                    result = snapshot.evaluate_result(
                        fact_types=[head], max_rows=10000
                    )
                    elapsed = time.monotonic() - start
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
            supported_timed = [
                head for head in timed
                if report["coverage"][head]["status"] == "supported"
            ]
            report["supported_timed_heads"] = supported_timed
            report["omitted_timed_heads"] = [
                {"head": head, "reason": report["coverage"][head]["reason"]}
                for head in timed if head not in supported_timed
            ]
            if not supported_timed:
                raise AssertionError("no native timed heads")
            # Use the same heads and preparation path for first and later fresh launches.
            report["public_evaluation_calls"] += 1
            first_result, first_timings = _sample(
                model_path, population_path, supported_timed, "pyrel"
            )
            if first_result["status"] != "ok":
                if first_result["reason"] == "timeout":
                    report["missed_deadlines"] += 1
                    report["deadline_misses"].append({
                        "stage": "first-fresh", "head_ids": supported_timed,
                    })
                save()
                raise AssertionError(f"first fresh batch refused: {first_result['reason']}")
            _rows(first_result["extensions"], supported_timed, expected)
            report["completed_native_batches"] += 1
            report["first_comparable_fresh_launch"] = {
                "head_ids": supported_timed, **first_timings,
            }
            save()
            for index in range(repeats):
                arms = ("python", "pyrel") if index % 2 == 0 else ("pyrel", "python")
                for arm in arms:
                    if arm == "pyrel":
                        report["public_evaluation_calls"] += 1
                    result, timings = _sample(
                        model_path, population_path, supported_timed, arm
                    )
                    if result["status"] != "ok":
                        if result["reason"] == "timeout":
                            report["missed_deadlines"] += 1
                            report["deadline_misses"].append({
                                "stage": "timed", "repetition": index,
                                "arm": arm, "head_ids": supported_timed,
                            })
                        save()
                        raise AssertionError(
                            f"timed batch refused: {arm}: {result['reason']}"
                        )
                    _rows(result["extensions"], supported_timed, expected)
                    if arm == "pyrel":
                        report["completed_native_batches"] += 1
                    report["samples"].append({
                        "repetition": index, "arm": arm, **timings,
                        "answer_sha256": corpus.answer_digest(result["extensions"]),
                    })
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
        report["complete"] = report["missed_deadlines"] == 0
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
