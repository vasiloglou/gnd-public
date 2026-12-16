"""Reproducible synthetic comparison for prepared derivations.

The corpus and expected answers are built independently of GND evaluation. Timing
uses a fixed 20-head subset; the later correctness sweep covers all 200 heads.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import multiprocessing
import platform
import random
import resource
import statistics
import sys
import tempfile
import time
from concurrent.futures import ProcessPoolExecutor, as_completed
from importlib.metadata import version
from pathlib import Path

from gnd import api, extensions
from gnd.model import derivation_dependencies, load_model
from gnd.population import load_population

SEED = 443
MAX_BYTES = 64 * 1024 * 1024
MIX = {"join": 60, "anti": 40, "filter": 40, "aggregate": 30, "exact": 20, "recursive": 10}
TIMED = {"join": 6, "anti": 4, "filter": 4, "aggregate": 3, "exact": 2, "recursive": 1}
SCALES = {"small": (6200, 5), "large": (620000, 3)}
ARM_NAMES = ("cold", "combined", "prepared_singles", "prepared_batch")
LATENCY_KINDS = {
    "cold": "cold_whole_question",
    "combined": "combined_full_20_pipeline",
    "prepared_singles": "prepared_single_evaluate",
    "prepared_batch": "prepared_batch_evaluate",
}
MODEL_ID = "urn:gnd-measure:prepared-443@1"
CORE = ("subject", "link", "blocked", "number", "term", "edge", "category", "marker")
AUX = tuple(f"archive_{index:02d}" for index in range(65))


def encoded(value):
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode()


def digest(value):
    return hashlib.sha256(value).hexdigest()


def role(object_type, name):
    return {"object_type": object_type, "role_name": name}


def fact(name, reading, roles, rule=None):
    row = {"id": name, "reading": reading, "roles": roles}
    if rule is not None:
        row.update(derivation="derived", derivation_rule=rule)
    return row


def atom(name, **bindings):
    return {"fact_type": name, "bind": bindings}


def head_name(family, index):
    return f"q_{family}_{index:02d}"


def question(family, index):
    name = head_name(family, index)
    if family == "join":
        if index < 2:
            # A one-to-one join scans two large asserted relations. A tiny
            # selector changes cardinality without changing join fanout.
            body = [atom("archive_00", id="$i", target="$t"),
                    atom("archive_01", id="$i"), atom("category", id="$t")]
            if index == 0:
                body.append(atom("marker", id="$t"))
            rule = {"body": body, "head": {"target": "$t"}}
            roles = [role("node", "target")]
            reading = f"{{Node}} has measured archive join {index}"
        else:
            body = [atom("link", id="$i", target="$t")]
            body.append(atom("marker", id="$i") if index % 2 == 0
                        else atom("eligible", id="$i"))
            body.append(atom("category", id="$t"))
            rule = {"body": body, "head": {"id": "$i", "target": "$t"}}
            if index % 3 == 0:
                rule["where"] = [{"operator": "=", "left": "$t",
                                  "right": f"n{index % 12:02d}"}]
            roles = [role("node", "id"), role("node", "target")]
            reading = f"{{Node:id}} has measured join {index} to {{Node:target}}"
    elif family == "anti":
        rule = {
            "body": [atom("eligible", id="$i")],
            "negate": [atom("blocked", id="$i")],
            "head": {"id": "$i"},
        }
        if index % 4 == 0:
            rule["body"].append(atom("marker", id="$i"))
        roles = [role("node", "id")]
        reading = f"{{Node}} has measured anti result {index}"
    elif family == "filter":
        rule = {
            "body": [atom("number", id="$i", value="$v")],
            "where": [{"operator": ">=", "left": "$v",
                       "right": 18 if index >= 35 else index % 13}],
            "head": {"id": "$i"},
        }
        roles = [role("node", "id")]
        reading = f"{{Node}} has measured filter result {index}"
    elif family == "aggregate":
        rule = {
            "body": [atom("number", id="$i", value="$v")],
            "where": [{"operator": ">=", "left": "$n", "right": index % 3}],
            "aggregate": {
                "fn": "count", "of": "$v", "over": ["$v"], "as": "$n",
                "domain": atom("subject", id="$i"),
            },
            "head": {"id": "$i", "n": "$n"},
        }
        roles = [role("node", "id"), role("integer", "n")]
        reading = f"{{Node}} has measured count {index} {{Integer}}"
    elif family == "exact":
        rule = {
            "body": [atom("term", id="$i", value="$v")],
            "head": {"id": "$i", "result": {
                "fn": "add", "args": ["$v", index + 1],
            }},
        }
        roles = [role("node", "id"), role("integer", "result")]
        reading = f"{{Node}} has measured exact result {index} {{Integer}}"
    else:
        rule = {
            "body": [atom("reach", id="$i", target="$t")],
            "head": {"id": "$i", "target": "$t"},
        }
        if index:
            rule["body"].append(atom("marker", id="$i"))
        roles = [role("node", "id"), role("node", "target")]
        reading = f"{{Node:id}} has measured recursive result {index} {{Node:target}}"
    return fact(name, reading, roles, rule)


def base_facts():
    return [
        fact("subject", "{Node} is a measured subject", [role("node", "id")]),
        fact("link", "{Node:id} links to {Node:target}", [role("node", "id"), role("node", "target")]),
        fact("blocked", "{Node} is measured blocked", [role("node", "id")]),
        fact("number", "{Node} has measured value {Integer}", [role("node", "id"), role("integer", "value")]),
        fact("term", "{Node} has measured term {Integer}", [role("node", "id"), role("integer", "value")]),
        fact("edge", "{Node:id} has edge to {Node:target}", [role("node", "id"), role("node", "target")]),
        fact("category", "{Node} is measured category", [role("node", "id")]),
        fact("marker", "{Node} is measured marker", [role("node", "id")]),
        *(fact(name, f"{{Node:id}} in {name} targets {{Node:target}}" if name == "archive_00"
               else f"{{Node}} is archived in {name}",
               [role("node", "id"), role("node", "target")] if name == "archive_00"
               else [role("node", "id")]) for name in AUX),
    ]


def prerequisites():
    return [
        fact("eligible", "{Node} is measured eligible", [role("node", "id")], {
            "body": [atom("subject", id="$i")], "head": {"id": "$i"},
        }),
        fact("reach", "{Node:id} can reach {Node:target}",
             [role("node", "id"), role("node", "target")], {
                 "clauses": [
                     {"body": [atom("edge", id="$i", target="$t")],
                      "head": {"id": "$i", "target": "$t"}},
                     {"body": [atom("edge", id="$i", target="$m"),
                               atom("reach", id="$m", target="$t")],
                      "head": {"id": "$i", "target": "$t"}},
                 ],
             }),
    ]


def heads():
    return [head_name(family, index) for family, count in MIX.items() for index in range(count)]


def timed_heads():
    return [head_name(family, index) for family, count in TIMED.items() for index in range(count)]


def model_document(selected):
    lookup = {head_name(family, index): (family, index)
              for family, count in MIX.items() for index in range(count)}
    if len(selected) != len(set(selected)) or set(selected) - lookup.keys():
        raise ValueError("invalid head selection")
    candidates = prerequisites() + [question(*lookup[name]) for name in selected]
    dependencies = derivation_dependencies({"fact_types": candidates})
    required = set(selected)
    pending = list(selected)
    while pending:
        for dependency in dependencies.get(pending.pop(), ()):
            if dependency in dependencies and dependency not in required:
                required.add(dependency)
                pending.append(dependency)
    facts = base_facts() + [item for item in candidates if item["id"] in required]
    if any(item.get("redact") or any(role.get("redact") for role in item["roles"])
           for item in facts):
        raise AssertionError("synthetic model must be unprotected")
    return {
        "version": 2,
        "model_id": MODEL_ID,
        "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"},
        ],
        "fact_types": facts,
        "constraints": [],
        "rejected_proposals": [],
    }


def population_document(total):
    if total < 200:
        raise ValueError("scale needs at least 200 rows")
    subject = [{"id": f"n{i:02d}"} for i in range(12)]
    link = [{"id": f"n{i:02d}", "target": f"n{(i + step) % 12:02d}"}
            for i in range(12) for step in range(1, 5)]
    facts = {
        "subject": subject,
        "link": link,
        "blocked": [{"id": f"n{i:02d}"} for i in (2, 5, 9)],
        "number": ([{"id": f"n{i:02d}", "value": (i * 3) % 17}
                    for i in range(12)]
                   + [{"id": "n00", "value": value} for value in range(1, 13)]),
        "term": [{"id": f"n{i:02d}", "value": i * 7 - 13} for i in range(12)],
        "edge": [{"id": f"n{i:02d}", "target": f"n{i + 1:02d}"} for i in range(5)],
        "category": subject[:],
        "marker": [{"id": f"n{i:02d}"} for i in (0, 1, 3, 4)],
    }
    remaining = total - sum(map(len, facts.values()))
    for slot, name in enumerate(AUX):
        count = remaining // len(AUX) + (slot < remaining % len(AUX))
        facts[name] = [
            ({"id": f"record-{index:06d}-namespace-{index % 97:02d}-sequence-{index // 97:05d}",
              "target": f"n{index % 12:02d}"} if slot == 0 else
             {"id": f"record-{index:06d}-namespace-{index % 97:02d}-sequence-{index // 97:05d}"})
            for index in range(count)
        ]
        random.Random(SEED + slot).shuffle(facts[name])
    assert len(facts) == 73
    assert sum(map(len, facts.values())) == total
    return {
        "format_version": 2,
        "population": {
            "model": "combined.orm.json", "model_id": MODEL_ID,
            "source": "synthetic", "covers": list(facts),
        },
        "instances": {},
        "facts": facts,
    }


def expected_answers(population):
    facts = population["facts"]
    subjects = {row["id"] for row in facts["subject"]}
    blocked = {row["id"] for row in facts["blocked"]}
    markers = {row["id"] for row in facts["marker"]}
    categories = {row["id"] for row in facts["category"]}
    links = {(row["id"], row["target"]) for row in facts["link"]}
    numbers = facts["number"]
    terms = facts["term"]
    reach = {(row["id"], row["target"]) for row in facts["edge"]}
    while True:
        grown = reach | {(left, end) for left, middle in reach
                         for start, end in reach if middle == start}
        if grown == reach:
            break
        reach = grown
    answers = {}
    for family, count in MIX.items():
        for index in range(count):
            name = head_name(family, index)
            if family == "join":
                if index < 2:
                    paired = {row["id"] for row in facts["archive_01"]}
                    rows = [{"target": target} for target in {
                        row["target"] for row in facts["archive_00"]
                        if row["id"] in paired and row["target"] in categories
                        and (index == 1 or row["target"] in markers)
                    }]
                else:
                    source = markers if index % 2 == 0 else subjects
                    rows = [{"id": left, "target": right} for left, right in links
                            if left in source and right in categories
                            and (index % 3 != 0 or right == f"n{index % 12:02d}")]
            elif family == "anti":
                source = subjects & markers if index % 4 == 0 else subjects
                rows = [{"id": value} for value in source - blocked]
            elif family == "filter":
                rows = [{"id": value} for value in {
                    row["id"] for row in numbers
                    if row["value"] >= (18 if index >= 35 else index % 13)
                }]
            elif family == "aggregate":
                rows = [{"id": value, "n": count_value} for value in subjects
                        if (count_value := len({
                            row["value"] for row in numbers if row["id"] == value
                        })) >= index % 3]
            elif family == "exact":
                rows = [{"id": row["id"], "result": row["value"] + index + 1}
                        for row in terms]
            else:
                source = subjects if index == 0 else markers
                rows = [{"id": left, "target": right} for left, right in reach
                        if left in source]
            answers[name] = {"fact_type": name, "status": "complete",
                             "rows": sorted(rows, key=typed_key)}
    return answers


def typed_key(value):
    if isinstance(value, dict):
        return ("dict", tuple(sorted((key, typed_key(item)) for key, item in value.items())))
    if isinstance(value, list):
        return ("list", tuple(typed_key(item) for item in value))
    return (type(value).__name__, str(value))


def answer_digest(items):
    canonical = [dict(item, rows=sorted(item["rows"], key=typed_key))
                 if "rows" in item else item for item in items]
    return digest(encoded(canonical))


class ComparisonError(AssertionError):
    def __init__(self, head, message):
        super().__init__(f"{message} at {head}")
        self.head = head


def compare(actual, selected, expected):
    if len(actual) != len(selected):
        raise AssertionError(f"answer count {len(actual)} != {len(selected)}")
    for item, name in zip(actual, selected, strict=True):
        wanted = expected[name]
        if item.get("fact_type") != name or item.get("status") != wanted["status"]:
            raise ComparisonError(name, "head/status mismatch")
        if set(item) != set(wanted):
            raise ComparisonError(name, "answer shape mismatch")
        if "rows" in wanted:
            got_rows = sorted(map(typed_key, item["rows"]))
            want_rows = sorted(map(typed_key, wanted["rows"]))
            if got_rows != want_rows:
                raise ComparisonError(name, "row mismatch")
        elif item.get("reason") != wanted.get("reason"):
            raise ComparisonError(name, "reason mismatch")


def project_relations(relations, selected, max_rows=10000):
    """Apply one ordered row budget to complete synthetic relations."""
    remaining = max_rows
    result = []
    unavailable = getattr(relations, "unavailable", {})
    for name in selected:
        relation = relations.get(name)
        item = {"fact_type": name, "status": "unavailable"}
        if name in unavailable:
            item["reason"] = unavailable[name].reason
        elif relation is None:
            item["reason"] = "missing-relation"
        elif not relation.covered:
            item["reason"] = "incomplete-coverage"
        elif len(relation.rows) > remaining:
            item["status"] = "output-limit"
        else:
            names = tuple(role_name for role_name, _primitive in relation.roles)
            item["status"] = "complete"
            item["rows"] = [
                dict(zip(names, row, strict=True)) for row in relation.rows
            ]
            remaining -= len(relation.rows)
        result.append(item)
    return result


def _loaded_pair(model_path, population_path):
    model = load_model(model_path)
    population = load_population(population_path, model=model, max_input_bytes=MAX_BYTES)
    if not set(CORE + AUX).issubset(population.covers):
        raise AssertionError("synthetic base coverage changed")
    return model, population


def full_answers(model_path, population_path, selected):
    model, population = _loaded_pair(model_path, population_path)
    relations = extensions._calculate_prepared_relations(
        model, extensions._base_relations(model, population)
    )
    return project_relations(relations, selected)


def dispatch_answers(model_path, population_path, selected):
    model, population = _loaded_pair(model_path, population_path)
    relations, _verdicts = extensions._evaluate_derivations_dispatch(model, population)
    return project_relations(relations, selected)


def _rss_bytes():
    # Darwin ru_maxrss is bytes; Linux reports KiB.
    raw = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return raw if sys.platform == "darwin" else raw * 1024


def _stage(stages, name, function):
    start = time.monotonic()
    result = function()
    stages[name] = stages.get(name, 0.0) + time.monotonic() - start
    return result


def timed_full(model_path, population_path, selected):
    stages = {}
    start = time.monotonic()
    model = _stage(stages, "model_load", lambda: load_model(model_path))
    population = _stage(stages, "population_load", lambda: load_population(
        population_path, model=model, max_input_bytes=MAX_BYTES
    ))
    base = _stage(stages, "base", lambda: extensions._base_relations(model, population))
    relations = _stage(stages, "calculate", lambda: extensions._calculate_prepared_relations(model, base))
    result = _stage(stages, "project", lambda: project_relations(relations, selected))
    model = population = base = relations = None
    elapsed = time.monotonic() - start
    stages["unattributed"] = max(0.0, elapsed - sum(stages.values()))
    return result, stages, elapsed


def timed_prepared(model_path, population_path, selected, batch):
    stages = {}
    start = time.monotonic()
    snapshot = _stage(stages, "setup", lambda: api.prepare_derivations(
        model_path, population_path, max_input_bytes=MAX_BYTES
    ))
    try:
        if batch:
            result = _stage(stages, "evaluate", lambda: snapshot.evaluate(
                fact_types=selected, max_rows=10000
            ))
            latencies = [stages["evaluate"]]
        else:
            result = []
            latencies = []
            for name in selected:
                query_start = time.monotonic()
                result.extend(snapshot.evaluate(fact_types=[name], max_rows=10000))
                elapsed = time.monotonic() - query_start
                latencies.append(elapsed)
            stages["evaluate"] = sum(latencies)
    finally:
        _stage(stages, "teardown", snapshot.close)
    return result, stages, time.monotonic() - start, latencies


def arm_run(arm, paths, population_path, selected, expected):
    start = time.monotonic()
    stages = {}
    latencies = []
    if arm == "cold":
        result = []
        for name in selected:
            rows, sample, elapsed = timed_full(paths[name], population_path, [name])
            result.extend(rows)
            latencies.append(elapsed)
            for stage, value in sample.items():
                stages[stage] = stages.get(stage, 0.0) + value
    elif arm == "combined":
        result, stages, elapsed = timed_full(paths["timed"], population_path, selected)
        latencies = [elapsed]
    else:
        result, stages, _elapsed, latencies = timed_prepared(
            paths["timed"], population_path, selected, arm == "prepared_batch"
        )
    total = time.monotonic() - start
    compare(result, selected, expected)
    return {
        "arm": arm, "seconds": total, "stages_seconds": stages,
        "latency_kind": LATENCY_KINDS[arm],
        "query_latencies_seconds": latencies,
        "rss_process_high_water_bytes": _rss_bytes(),
        "row_counts": [len(item.get("rows", ())) for item in result],
        "status_counts": {status: sum(item["status"] == status for item in result)
                          for status in sorted({item["status"] for item in result})},
        "answer_sha256": answer_digest(result),
    }


def reference_job(arguments):
    model_path, population_path, name = arguments
    return name, full_answers(model_path, population_path, [name])[0]


def nearest_p95(samples):
    ordered = sorted(samples)
    return ordered[math.ceil(0.95 * len(ordered)) - 1]


def summarize(samples, repetitions):
    if len(samples) != repetitions * len(ARM_NAMES):
        raise ValueError("incomplete timing samples")
    by_arm = {arm: [item for item in samples if item["arm"] == arm] for arm in ARM_NAMES}
    if any(len(rows) != repetitions for rows in by_arm.values()):
        raise ValueError("unbalanced timing arms")
    for index in range(repetitions):
        group = samples[index * 4:index * 4 + 4]
        expected_order = ARM_NAMES if index % 2 == 0 else ARM_NAMES[::-1]
        if tuple(item["arm"] for item in group) != expected_order or any(
            item["repetition"] != index for item in group
        ):
            raise ValueError("unpaired timing repetition")
    for sample in samples:
        if (sample["latency_kind"] != LATENCY_KINDS[sample["arm"]]
                or not math.isfinite(sample["seconds"]) or sample["seconds"] < 0
                or not sample["query_latencies_seconds"]
                or any(not math.isfinite(value) or value < 0
                       for value in sample["query_latencies_seconds"])
                or any(not math.isfinite(value) or value < 0
                       for value in sample["stages_seconds"].values())):
            raise ValueError("invalid timing sample")
    result = {}
    for arm, rows in by_arm.items():
        stages = sorted({key for row in rows for key in row["stages_seconds"]})
        result[arm] = {
            "median_seconds": statistics.median(row["seconds"] for row in rows),
            "stage_median_seconds": {
                key: statistics.median(row["stages_seconds"].get(key, 0.0) for row in rows)
                for key in stages
            },
            "p95_latency_kind": LATENCY_KINDS[arm],
            "p95_latency_seconds": nearest_p95([
                value for row in rows for value in row["query_latencies_seconds"]
            ]),
            "rss_process_high_water_bytes": max(
                row["rss_process_high_water_bytes"] for row in rows
            ),
        }
    result["threshold_met"] = (
        result["prepared_batch"]["median_seconds"] < result["cold"]["median_seconds"]
    )
    return result


def os_cpu_count():
    import os
    return os.cpu_count()


def run(scale, output):
    if scale not in SCALES:
        raise ValueError(scale)
    total, repetitions = SCALES[scale]
    started = time.monotonic()
    deadline = started + (4 * 3600 if scale == "large" else 3600)
    population = population_document(total)
    expected = expected_answers(population)
    if (set(population["population"]["covers"]) != set(CORE + AUX)
            or any(answer["status"] != "complete" for answer in expected.values())):
        raise AssertionError("synthetic corpus must be fully covered and complete")
    selected = timed_heads()
    all_heads = heads()
    if len(all_heads) != 200 or len(selected) != 20:
        raise AssertionError("head inventory changed")
    report = {
        "version": 1, "scale": scale, "seed": SEED, "base_rows": total,
        "asserted_types": 73, "mix": MIX, "timed_mix": TIMED,
        "selected_heads": selected, "all_heads": all_heads,
        "max_join_fanout": 4, "max_recursive_depth": 5,
        "workload_definitions": {
            "join_fanout": "At most four link targets per subject. Archive identifier joins have at most one match.",
            "recursive_depth": "Five edges in the longest directed edge chain.",
            "rss": "Process cumulative high water, not memory attributed to an arm.",
            "seed": "Seed plus archive slot shuffles asserted row order.",
        },
        "max_input_bytes": MAX_BYTES, "repetitions": repetitions,
        "process_count_timing": 1, "reference_workers": 4,
        "platform": {
            "system": platform.system(), "machine": platform.machine(),
            "python": platform.python_version(), "processor": platform.processor(),
            "logical_cpus": os_cpu_count(), "gnd_version": version("get-nick-done"),
        },
        "samples": [], "correctness": {}, "complete": False,
    }
    output = Path(output)
    def save():
        report["elapsed_seconds"] = time.monotonic() - started
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="gnd-prepared-measure-") as directory:
        root = Path(directory)
        population_bytes = encoded(population)
        if len(population_bytes) > MAX_BYTES:
            raise ValueError("population exceeds explicit input limit")
        population_path = root / "population.json"
        population_path.write_bytes(population_bytes)
        paths = {}
        for name in [*all_heads, "timed", "all"]:
            chosen = all_heads if name == "all" else selected if name == "timed" else [name]
            path = root / f"{name}.orm.json"
            path.write_bytes(encoded(model_document(chosen)))
            paths[name] = path
        report["population_bytes"] = len(population_bytes)
        report["population_sha256"] = digest(population_bytes)
        report["model_sha256"] = {name: digest(paths[name].read_bytes())
                                  for name in ("timed", "all")}
        report["individual_model_sha256"] = digest(encoded({
            name: digest(paths[name].read_bytes()) for name in all_heads
        }))
        report["tool_sha256"] = digest(Path(__file__).read_bytes())
        report["expected_sha256"] = digest(encoded(expected))
        save()
        phase = "timing"
        diagnostic_head = None
        try:
            # Alternating forward/reverse arm order fixes pairing before observation.
            for repetition in range(repetitions):
                if time.monotonic() > deadline:
                    raise TimeoutError("comparison deadline")
                order = ARM_NAMES if repetition % 2 == 0 else ARM_NAMES[::-1]
                for arm in order:
                    phase = arm
                    sample = arm_run(arm, paths, population_path, selected, expected)
                    sample["repetition"] = repetition
                    report["samples"].append(sample)
                    save()
            phase = "summary"
            report["summary"] = summarize(report["samples"], repetitions)
            save()
            if time.monotonic() > deadline:
                raise TimeoutError("comparison deadline")
            # Untimed 200-head full dispatch and prepared calls are serial.
            phase = "combined_correctness"
            combined = full_answers(paths["all"], population_path, all_heads)
            compare(combined, all_heads, expected)
            report["correctness"]["combined_sha256"] = answer_digest(combined)
            phase = "full_dispatch"
            dispatched = dispatch_answers(paths["all"], population_path, all_heads)
            compare(dispatched, all_heads, expected)
            report["correctness"]["full_dispatch_sha256"] = answer_digest(dispatched)
            phase = "prepared_correctness"
            with api.prepare_derivations(
                paths["all"], population_path, max_input_bytes=MAX_BYTES
            ) as snapshot:
                singles = [snapshot.evaluate(fact_types=[name], max_rows=10000)[0]
                           for name in all_heads]
                batches = [
                    item for start_index in range(0, len(all_heads), 64)
                    for item in snapshot.evaluate(
                        fact_types=all_heads[start_index:start_index + 64], max_rows=10000
                    )
                ]
                repeated = snapshot.evaluate(fact_types=selected, max_rows=10000)
                compare(repeated, selected, expected)
            compare(singles, all_heads, expected)
            compare(batches, all_heads, expected)
            report["correctness"].update({
                "prepared_singles_sha256": answer_digest(singles),
                "prepared_batches_sha256": answer_digest(batches),
                "prepared_repeated_sha256": answer_digest(repeated),
            })
            save()
            if time.monotonic() > deadline:
                raise TimeoutError("comparison deadline")
            # Spawn workers only after every timed arm has finished.
            phase = "individual_references"
            references = {}
            context = multiprocessing.get_context("spawn")
            with ProcessPoolExecutor(max_workers=4, mp_context=context) as pool:
                jobs = [pool.submit(reference_job, (paths[name], population_path, name))
                        for name in all_heads]
                for future in as_completed(jobs):
                    name, answer = future.result()
                    diagnostic_head = name if name in all_heads else None
                    compare([answer], [name], expected)
                    diagnostic_head = None
                    references[name] = answer
                    report["correctness"]["individual_count"] = len(references)
                    save()
                    if time.monotonic() > deadline:
                        raise TimeoutError("comparison deadline")
            ordered = [references[name] for name in all_heads]
            compare(ordered, all_heads, expected)
            report["correctness"]["individual_sha256"] = answer_digest(ordered)
            report["complete"] = True
        except Exception as error:
            report["error"] = type(error).__name__
            candidate_head = getattr(error, "head", diagnostic_head)
            report["error_context"] = {
                "phase": phase,
                "head": candidate_head if candidate_head in all_heads else None,
            }
            save()
            raise
        save()
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", choices=tuple(SCALES), required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(argv)
    try:
        result = run(options.scale, options.out)
    except Exception as error:  # noqa: BLE001 - keep CLI failure output path-free
        print(json.dumps({
            "complete": False,
            "error_type": type(error).__name__,
            "result_saved": options.out.exists(),
        }), file=sys.stderr)
        return 1
    print(json.dumps({
        "scale": options.scale, "complete": result["complete"],
        "threshold_met": result["summary"]["threshold_met"],
        "output": str(options.out),
    }))
    return 0 if result["complete"] and result["summary"]["threshold_met"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
