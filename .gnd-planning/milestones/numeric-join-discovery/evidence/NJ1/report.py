"""Audit a complete NJ1 A/A run and render its workload, noise and resource results."""

import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from pathlib import Path

from calibrate import grade
from fixtures import add_replay, fixture, replicas


def audit_fixture(spec, certificate):
    """Reconstruct the unit witnesses and augmented contradiction outside the timer."""
    data, expected = fixture(spec["shape"], spec["width"], spec["keys"], spec["seed"])
    add_replay(data, expected, spec["replay_seed"])
    raw = json.dumps(data, separators=(",", ":")).encode()
    if hashlib.sha256(raw).hexdigest() != spec["input_sha256"] or expected != certificate:
        raise ValueError(f"Independent fixture or certificate mismatch for {spec['id']}")


def summarize(directory):
    manifest = json.loads((directory / "manifest.json").read_text())
    cert_bytes = (directory / "certificates.json").read_bytes()
    assert hashlib.sha256(cert_bytes).hexdigest() == manifest["certificate_sha256"]
    certs = json.loads(cert_bytes)
    grouped = defaultdict(list)
    for line in (directory / "attempts.jsonl").read_text().splitlines():
        row = json.loads(line)
        grouped[row["id"]].append(row)
    counts = defaultdict(Counter)
    status_counts = Counter()
    stats = []
    roster = manifest["replicas"]
    expected = {f"{g}-{s}-{w}-{n}-{r}" for g, s, w, n, r in replicas()}
    assert len(roster) == len(expected) == len(grouped)
    assert {r["id"] for r in roster} == set(grouped) == set(certs) == expected
    saved = json.loads((directory / "scores.json").read_text())
    for spec in roster:
        name, group = spec["id"], spec["group"]
        assert spec["mandatory"] == (group in ("narrow", "wide"))
        rows = grouped[name]
        assert [(r["pair"], r["lane"]) for r in rows] == [
            (p, lane) for p, order in enumerate(manifest["order"]) for lane in order
        ]
        cert = certs[name]
        if "runtime" in manifest:
            audit_fixture(spec, cert)
        for r in rows:
            if r["status"] == "complete":
                assert r["exit"] == 0 and min(r["peak_bytes"], r["wall_ns"]) > 0
                answer = r["answer"]
                if "runtime" in manifest:
                    assert answer["sparse"]["complete"] is True
                    if answer["sparse"]["path"] != "enumerate":
                        assert (answer["sparse"]["rank"], answer["sparse"]["augmented_rank"]) == (
                            cert["rank"],
                            cert["augmented_rank"],
                        )
                assert answer["support"] == cert["support"] and answer["direct"] == cert["direct"]
                assert answer["sparse"]["coefficients"] == cert["coefficients"]
                assert answer["replay"] == cert["replay"]
                assert r["peak_bytes"] <= manifest["caps"]["rss_bytes"]
                assert r["wall_ns"] <= manifest["caps"]["wall_ns"]
        score = grade(rows, spec["mandatory"])
        assert score == saved[name]
        counts[group][score["status"]] += 1
        status_counts.update(r["status"] for r in rows)
        if "normalized" in score:
            stats.append((score["normalized"], name, score["a_ns"], score["b_ns"]))
    worst = max(stats)
    counts_total = Counter()
    for by_group in counts.values():
        counts_total.update(by_group)
    status = (
        "passed" if counts_total["pass"] + counts_total["unavailable"] == len(roster) else "failed"
    )
    lines = [
        f"# NJ1 A/A calibration {status}",
        "",
        f"{len(roster)} replicas, {sum(status_counts.values())} cold comparator invocations. "
        f"Run outcomes: {dict(status_counts)}.",
        "",
        "| Replica class | Passed | Failed | Statistic unavailable |",
        "|---|---:|---:|---:|",
    ]
    for group in ("narrow", "wide", "decision", "descriptive"):
        c = counts[group]
        lines.append(f"| {group} | {c['pass']} | {c['failed']} | {c['unavailable']} |")
    lines.extend(
        [
            "",
            f"The largest normalized lane difference was {worst[0]:.3f} on "
            f"`{worst[1]}`. Its A and B medians were {worst[2] / 1e6:.3f} ms and "
            f"{worst[3] / 1e6:.3f} ms. The inclusive threshold is 1.000.",
            "",
        ]
    )
    if any(ratio > 1 for ratio, *_ in stats):
        lines.extend(
            [
                "## Above-threshold replicas",
                "",
                "| Replica | A median (ms) | B median (ms) | Difference / allowance |",
                "|---|---:|---:|---:|",
            ]
        )
        for ratio, name, a, b in sorted(stats, reverse=True):
            if ratio > 1:
                lines.append(f"| {name} | {a / 1e6:.3f} | {b / 1e6:.3f} | {ratio:.3f} |")
    lines.extend(
        [
            "",
            "## Decision workloads",
            "",
            "| Cell | Completed runs | Median cold wall time (s) | Median sparse search including reduction and verification (ms) |",
            "|---|---:|---:|---:|",
        ]
    )
    for cell in ("S1", "S2", "C1", "C2"):
        complete = [
            r
            for spec in roster
            if spec["shape"] == cell
            for r in grouped[spec["id"]]
            if r["status"] == "complete"
        ]
        if complete:
            wall = statistics.median(r["wall_ns"] for r in complete)
            search = statistics.median(
                sum(r["answer"]["sparse"][k] for k in ("search_ns", "reduction_ns", "verify_ns"))
                for r in complete
            )
            lines.append(f"| {cell} | {len(complete)} | {wall / 1e9:.3f} | {search / 1e6:.1f} |")
        else:
            lines.append(f"| {cell} | 0 | unavailable | unavailable |")
    peak = max(r["peak_bytes"] for rs in grouped.values() for r in rs)
    lines.extend(
        [
            "",
            f"The largest observed process-tree peak was {peak / 2**20:.2f} MiB. "
            "The raw records retain stage timings, selected search paths and checker verdicts. "
            "[Manifest](manifest.json) · [Independent certificates](certificates.json) · "
            "[Raw cold runs](attempts.jsonl) · [Per-replica decisions](scores.json)",
            "",
        ]
    )
    return "\n".join(lines)


if __name__ == "__main__":
    print(summarize(Path(sys.argv[1])))
