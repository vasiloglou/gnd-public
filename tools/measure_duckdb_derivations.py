"""Native DuckDB comparison against the frozen prepared-derivations corpus."""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import platform
import resource
import statistics
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager
from pathlib import Path

from gnd import api
from gnd.derivation_backend_duckdb import DuckDBAdapter
from gnd.derivation_backends import _REGISTERED
from tools import measure_prepared_derivations as corpus

GENERATOR_SHA256 = "76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34"
ARMS = ("duckdb_warm_batch", "duckdb_fresh", "python_prepared", "python_repeated")


@contextmanager
def registered():
    previous = _REGISTERED.get("duckdb")
    _REGISTERED["duckdb"] = DuckDBAdapter()
    try:
        yield
    finally:
        if previous is None:
            _REGISTERED.pop("duckdb", None)
        else:
            _REGISTERED["duckdb"] = previous


def _rss():
    value = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return value if sys.platform == "darwin" else value * 1024


def _cumulative_rss(snapshot):
    process = getattr(getattr(snapshot, "_session", None), "_process", None)
    pids = [os.getpid()]
    if process is not None and process.pid is not None and process.is_alive():
        pids.append(process.pid)
    output = subprocess.check_output(
        ["ps", "-o", "rss=", "-p", ",".join(map(str, pids))], text=True
    )
    values = [int(line.strip()) for line in output.splitlines() if line.strip()]
    if len(values) != len(pids):
        raise RuntimeError("incomplete process memory sample")
    return sum(values) * 1024, len(pids)


def _write(report, output):
    output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")


def _evaluate(model, population, names):
    """Split refused batches using fresh sessions after worker invalidation."""
    if not names:
        return []
    started = time.monotonic()
    with api.prepare_derivations(
        model, population, max_input_bytes=corpus.MAX_BYTES, backend="duckdb"
    ) as snapshot:
        result = snapshot.evaluate_result(fact_types=names, max_rows=10000)
    if result["status"] == "ok":
        return result["extensions"]
    if len(names) == 1:
        return [{"fact_type": names[0], "status": "refused",
                 "reason": result["reason"], "seconds": time.monotonic() - started}]
    middle = len(names) // 2
    return (_evaluate(model, population, names[:middle])
            + _evaluate(model, population, names[middle:]))


def _timed(snapshot, names, *, singles=False):
    start = time.monotonic()
    result = []
    if singles:
        for name in names:
            result.extend(snapshot.evaluate(fact_types=[name], max_rows=10000))
    else:
        for offset in range(0, len(names), 64):
            result.extend(snapshot.evaluate(
                fact_types=names[offset:offset + 64], max_rows=10000
            ))
    return result, time.monotonic() - start


def _arm(name, model, population, selected, expected, warm):
    stages = {}
    start = time.monotonic()
    if name == "duckdb_warm_batch":
        answer, stages["evaluate"] = _timed(warm, selected)
        memory_start = time.monotonic()
        cumulative_rss, process_count = _cumulative_rss(warm)
        sampling_seconds = time.monotonic() - memory_start
    else:
        backend = "duckdb" if name == "duckdb_fresh" else "python"
        setup_start = time.monotonic()
        snapshot = api.prepare_derivations(
            model, population, max_input_bytes=corpus.MAX_BYTES, backend=backend
        )
        stages["setup"] = time.monotonic() - setup_start
        try:
            answer, stages["evaluate"] = _timed(
                snapshot, selected, singles=name == "python_repeated"
            )
            memory_start = time.monotonic()
            cumulative_rss, process_count = _cumulative_rss(snapshot)
            sampling_seconds = time.monotonic() - memory_start
        finally:
            close_start = time.monotonic()
            snapshot.close()
            stages["close"] = time.monotonic() - close_start
    corpus.compare(answer, selected, expected)
    return {"arm": name, "seconds": time.monotonic() - start - sampling_seconds,
            "stages_seconds": stages, "answer_sha256": corpus.answer_digest(answer),
            "rss_process_high_water_bytes": _rss(),
            "cumulative_rss_sample_bytes": cumulative_rss,
            "process_count": process_count,
            "process_count_observed_at_sample": process_count,
            "process_count_estimated_for_arm": 2 if name.startswith("duckdb") else 1}


def _native_stages(model_path, population_path, names):
    """Measure physical ingest, SQL compilation, execution, and result decoding."""
    from gnd.derivation_backends import build_plan, validate_output
    from gnd.extensions import _base_relations, _prepare_opaque_base
    from gnd.model import derivation_dependencies, load_model
    from gnd.model_index import ModelIndex
    from gnd.population import load_population

    model = load_model(model_path)
    population = load_population(
        population_path, model=model, max_input_bytes=corpus.MAX_BYTES
    )
    base, _affected = _prepare_opaque_base(
        model, _base_relations(model, population), population=population
    )
    dependencies = derivation_dependencies(model.model_dump())
    reachable = set(names)
    pending = list(names)
    while pending:
        for dependency in dependencies.get(pending.pop(), ()):
            if dependency not in reachable:
                reachable.add(dependency)
                pending.append(dependency)
    selected_base = {name: relation for name, relation in base.items()
                     if name in reachable}
    plan = build_plan(
        model, ModelIndex.for_model(model), dependencies, reachable,
        selected_base, "duckdb"
    )
    needed = set().union(*dependencies.values()) if dependencies else set()
    loaded = {name: relation for name, relation in base.items() if name in needed}
    adapter = DuckDBAdapter()
    start = time.monotonic()
    session = adapter.prepare(loaded, dependencies)
    ingest = time.monotonic() - start
    try:
        original_compile = session._compile_clause
        compile_seconds = 0.0
        compiled = 0

        def timed_compile(*arguments):
            nonlocal compile_seconds, compiled
            start = time.monotonic()
            try:
                return original_compile(*arguments)
            finally:
                compile_seconds += time.monotonic() - start
                compiled += 1

        session._compile_clause = timed_compile
        original_collect = session._collect_head
        collect_decode_seconds = 0.0

        def timed_collect(*arguments):
            nonlocal collect_decode_seconds
            start = time.monotonic()
            try:
                return original_collect(*arguments)
            finally:
                collect_decode_seconds += time.monotonic() - start

        session._collect_head = timed_collect
        start = time.monotonic()
        payload = session.run(plan, 10000)
        run_seconds = time.monotonic() - start
        start = time.monotonic()
        validate_output(payload, plan, "duckdb")
        validation_seconds = time.monotonic() - start
    finally:
        session.close()
    return {"ingest_seconds": ingest, "compile_seconds": compile_seconds,
            "compiled_clauses": compiled,
            "execute_seconds": run_seconds - compile_seconds - collect_decode_seconds,
            "collect_decode_seconds": collect_decode_seconds,
            "validation_seconds": validation_seconds}


def _crossover(model, population, names, warm):
    sizes = [size for size in (1, 2, 4, 8, 16, 20) if size <= len(names)]
    if len(names) not in sizes:
        sizes.append(len(names))
    samples = []
    with api.prepare_derivations(
        model, population, max_input_bytes=corpus.MAX_BYTES
    ) as reference:
        for size in sizes:
            chosen = names[:size]
            for repetition in range(3):
                native, native_seconds = _timed(warm, chosen)
                python, python_seconds = _timed(reference, chosen)
                if corpus.answer_digest(native) != corpus.answer_digest(python):
                    raise AssertionError("crossover answer disagreement")
                samples.append({"size": size, "repetition": repetition,
                                "duckdb_seconds": native_seconds,
                                "python_seconds": python_seconds})
    winner = next((
        size for size in sizes if statistics.median(
            row["duckdb_seconds"] for row in samples if row["size"] == size
        ) < statistics.median(
            row["python_seconds"] for row in samples if row["size"] == size
        )
    ), None)
    return samples, winner if winner is not None else "none measured"


def _group_setup_probe():
    """Measure the existing per-group SQL table lifecycle directly."""
    import duckdb

    from gnd.derivation_backend_duckdb_numeric import native_fold

    connection = duckdb.connect(":memory:")
    samples = []
    try:
        for count in (1, 10, 100):
            started = time.monotonic()
            for _ in range(count):
                value, failure = native_fold(connection, "count", "Integer", [7, 7])
                if failure is not None or value != 2:
                    raise AssertionError("group probe mismatch")
            samples.append({"groups": count, "seconds": time.monotonic() - started})
    finally:
        connection.close()
    return samples


def driver_invocation(scale, output):
    """Record the exact full-run command and destination for its ledger."""
    return [
        sys.executable, str(Path(__file__).resolve()),
        "--scale", scale, "--out", str(Path(output).resolve()),
    ]


def run(scale, output):
    if scale not in corpus.SCALES:
        raise ValueError(scale)
    import duckdb

    if duckdb.__version__ != "1.5.5":
        raise RuntimeError("DuckDB 1.5.5 required")
    generator_hash = hashlib.sha256(Path(corpus.__file__).read_bytes()).hexdigest()
    if generator_hash != GENERATOR_SHA256:
        raise RuntimeError("frozen generator changed")
    total, repeats = corpus.SCALES[scale]
    all_heads = corpus.heads()
    fixed = corpus.timed_heads()
    if len(all_heads) != 200 or len(set(all_heads)) != 200 or len(fixed) != 20:
        raise RuntimeError("frozen question inventory changed")
    population = corpus.population_document(total)
    expected = corpus.expected_answers(population)
    if len(population["facts"]) != 73 or sum(map(len, population["facts"].values())) != total:
        raise RuntimeError("frozen population inventory changed")
    if set(expected) != set(all_heads):
        raise RuntimeError("frozen expected answers changed")
    report = {
        "version": 1, "scale": scale, "base_rows": total,
        "fact_types": len(population["facts"]), "questions": len(all_heads),
        "all_heads": all_heads, "fixed_timed_heads": fixed,
        "generator_seed": corpus.SEED, "generator_model_id": corpus.MODEL_ID,
        "generator_sha256": generator_hash,
        "driver_invocation": driver_invocation(scale, output),
        "duckdb_version": duckdb.__version__,
        "platform": {"system": platform.system(), "machine": platform.machine(),
                     "python": platform.python_version()},
        "worker": {"threads": 1, "memory_limit": "256MB",
                   "deadline_seconds": 5, "max_intermediate_rows": 100000},
        "measurement_units": {"time": "seconds", "memory": "bytes",
                              "process_count": "processes"},
        "memory_observation": (
            "cumulative_rss_sample_bytes is one post-evaluation RSS sample of "
            "the observed live PIDs; it is not worker peak memory. "
            "rss_process_high_water_bytes is the driver process high-water mark."
        ),
        "process_observation": (
            "process_count_observed_at_sample counts live PIDs at the RSS sample; "
            "process_count_estimated_for_arm is the expected arm topology, "
            "not an observed launch or peak-process census."
        ),
        "expected_sha256": corpus.digest(corpus.encoded(expected)),
        "outcomes": {}, "samples": [], "complete": False,
    }
    output = Path(output)
    _write(report, output)
    with tempfile.TemporaryDirectory(prefix="gnd-duckdb-derivations-") as directory:
        root = Path(directory)
        model_path = root / "combined.orm.json"
        population_path = root / "population.json"
        model_bytes = corpus.encoded(corpus.model_document(all_heads))
        population_bytes = corpus.encoded(population)
        model_path.write_bytes(model_bytes)
        population_path.write_bytes(population_bytes)
        report["model_sha256"] = corpus.digest(model_bytes)
        report["population_sha256"] = corpus.digest(population_bytes)
        report["input_bytes"] = len(population_bytes)
        _write(report, output)
        python_answers = corpus.full_answers(model_path, population_path, all_heads)
        corpus.compare(python_answers, all_heads, expected)
        python_by_name = {item["fact_type"]: item for item in python_answers}
        report["python_full_sha256"] = corpus.answer_digest(python_answers)
        _write(report, output)
        with registered():
            try:
                for offset in range(0, len(all_heads), 64):
                    names = all_heads[offset:offset + 64]
                    for answer in _evaluate(model_path, population_path, names):
                        name = answer["fact_type"]
                        if answer["status"] == "complete":
                            corpus.compare([answer], [name], expected)
                            corpus.compare([answer], [name], python_by_name)
                        report["outcomes"][name] = {
                            "status": answer["status"],
                            "reason": answer.get("reason"),
                            "answer_sha256": corpus.answer_digest([answer])
                            if answer["status"] == "complete" else None,
                        }
                    _write(report, output)
                if set(report["outcomes"]) != set(all_heads):
                    raise AssertionError("missing question outcomes")
                report["unexpected_outcomes"] = {
                    name: outcome["reason"] or outcome["status"]
                    for name, outcome in report["outcomes"].items()
                    if outcome["status"] != "complete"
                }
                supported = [name for name in fixed
                             if report["outcomes"][name]["status"] == "complete"]
                report["timed_supported_heads"] = supported
                report["timed_omissions"] = {
                    name: report["outcomes"][name]["reason"]
                    for name in fixed if name not in supported
                }
                _write(report, output)
                if supported:
                    report["per_group_setup_samples"] = _group_setup_probe()
                    report["native_stages"] = _native_stages(
                        model_path, population_path, supported
                    )
                    with api.prepare_derivations(
                        model_path, population_path,
                        max_input_bytes=corpus.MAX_BYTES, backend="duckdb"
                    ) as warm:
                        _timed(warm, supported)
                        for repetition in range(repeats):
                            order = ARMS if repetition % 2 == 0 else ARMS[::-1]
                            for arm in order:
                                sample = _arm(
                                    arm, model_path, population_path,
                                    supported, expected, warm
                                )
                                sample["repetition"] = repetition
                                report["samples"].append(sample)
                                _write(report, output)
                        crossover_samples, crossover = _crossover(
                            model_path, population_path, supported, warm
                        )
                    report["crossover_samples"] = crossover_samples
                    report["summary"] = {
                        arm: statistics.median(
                            sample["seconds"] for sample in report["samples"]
                            if sample["arm"] == arm
                        ) for arm in ARMS
                    }
                    warm_native = statistics.median(
                        sample["stages_seconds"]["evaluate"]
                        for sample in report["samples"]
                        if sample["arm"] == "duckdb_warm_batch"
                    )
                    warm_python = statistics.median(
                        sample["stages_seconds"]["evaluate"]
                        for sample in report["samples"]
                        if sample["arm"] == "python_prepared"
                    )
                    report["summary"]["warm_evaluate_median_seconds"] = {
                        "duckdb": warm_native, "python": warm_python
                    }
                    report["summary"]["acceleration_claim"] = (
                        not report["unexpected_outcomes"]
                        and len(supported) == len(fixed)
                        and warm_native < warm_python
                    )
                    report["summary"]["crossover"] = crossover
                    report["summary"]["max_cumulative_rss_sample_bytes"] = max(
                        sample["cumulative_rss_sample_bytes"]
                        for sample in report["samples"]
                    )
                else:
                    report["summary"] = {"acceleration_claim": False,
                                         "crossover": "none; no supported timed heads"}
                report["complete"] = not report["unexpected_outcomes"]
            except BaseException as error:
                report["error"] = type(error).__name__
                _write(report, output)
                raise
    _write(report, output)
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", choices=tuple(corpus.SCALES), required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(argv)
    result = run(options.scale, options.out)
    print(json.dumps({"complete": result["complete"], "out": str(options.out),
                      "acceleration_claim": result["summary"]["acceleration_claim"]}))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
