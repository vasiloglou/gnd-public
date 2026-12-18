"""Measure the private verified Soufflé bridge on the frozen prepared corpus.

Use --scale small or --scale large explicitly for the full 200-head census.
The bounded smoke mode is for the derivation_oracle test, not a fit claim.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import platform
import resource
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from gnd import api, derivation_backends
from gnd.derivation_backend_souffle import SouffleAdapter, execute_bundle, prepare_bundle
from gnd.export.souffle_runtime import (
    NativeFailure,
    assert_executable_unchanged,
    executable_fingerprint,
    supports_runtime_version,
)
from tools import measure_prepared_derivations as corpus


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _rss(who=resource.RUSAGE_SELF):
    amount = resource.getrusage(who).ru_maxrss
    return amount if sys.platform == "darwin" else amount * 1024


def _runtime_identity(tool: Path) -> dict:
    tool = tool.resolve()
    try:
        digest, expected_identity = executable_fingerprint(tool)
        version = subprocess.run(
            [str(tool), "--version"], capture_output=True, check=False, timeout=5
        )
        assert_executable_unchanged(tool, expected_identity)
        output = (version.stdout + version.stderr).decode("utf-8")
        if version.returncode or not supports_runtime_version(output):
            raise RuntimeError("Soufflé 2.5 64-bit is required")
    except (NativeFailure, OSError, UnicodeError, subprocess.SubprocessError):
        raise RuntimeError("Soufflé 2.5 64-bit is required") from None
    return {"path": str(tool), "sha256": digest, "version": "2.5", "word_size": 64}


def _rows(item):
    return len(item.get("rows", ()))


def _compare(item, name, expected):
    corpus.compare([item], [name], expected)


def run(scale: str, output: Path, *, smoke: bool = False) -> dict:
    if scale not in corpus.SCALES:
        raise ValueError(scale)
    found = shutil.which("souffle")
    if found is None:
        raise RuntimeError("Soufflé 2.5 64-bit is required")
    tool = str(Path(found).resolve())
    before = _runtime_identity(Path(tool))
    total, repeats = corpus.SCALES[scale]
    population = corpus.population_document(total)
    expected = corpus.expected_answers(population)
    all_heads = corpus.heads()
    timed = corpus.timed_heads()
    if len(all_heads) != 200 or len(timed) != 20:
        raise AssertionError("frozen question inventory changed")
    selected = [corpus.head_name(family, 2 if family == "join" else 0)
                for family in corpus.MIX] if smoke else all_heads
    repeats = 1 if smoke else repeats
    report = {
        "version": 1, "scale": scale, "smoke": smoke,
        "souffle_executable": tool,
        "runtime_identity": {"before": before, "after": None, "matches": None},
        "platform": {
            "system": platform.system(), "machine": platform.machine(),
            "python": platform.python_version(),
        },
        "generator_sha256": _sha(Path(corpus.__file__).read_bytes()),
        "population_sha256": _sha(corpus.encoded(population)),
        "expected_sha256": _sha(corpus.encoded(expected)),
        "base_rows": total, "asserted_types": 73,
        "all_heads": all_heads, "timed_heads": timed,
        "selected_heads": selected, "repetitions": repeats,
        "limits": vars(SouffleAdapter().limits),
        "process_count": None,
        "process_count_gap": (
            "No OS process census; private calls launch version and engine children "
            "sequentially, while public calls also spawn a worker. Engine descendants "
            "are not counted."
        ),
        "memory_gap": (
            "RSS values are cumulative high-water marks. Driver children exclude "
            "the engine launched by a public worker; no per-case or total peak "
            "resident set is available."
        ),
        "startup_gap": (
            "Private Popen launch durations are observed. Public worker startup "
            "and engine initialization are included in wall time but not isolated."
        ),
        "cases": {}, "samples": [], "complete": False,
    }
    output = Path(output)
    def save():
        output.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    with tempfile.TemporaryDirectory(prefix="gnd-souffle-measure-") as directory:
        root = Path(directory)
        model = root / "all.orm.json"
        candidate = root / "population.json"
        model.write_bytes(corpus.encoded(corpus.model_document(all_heads)))
        candidate.write_bytes(corpus.encoded(population))
        report["model_sha256"] = _sha(model.read_bytes())
        report["population_bytes"] = candidate.stat().st_size
        monkey = derivation_backends._REGISTERED.get("souffle")
        derivation_backends._REGISTERED["souffle"] = SouffleAdapter(executable=tool)
        try:
            with (
                api.prepare_derivations(model, candidate, backend="python",
                                        max_input_bytes=corpus.MAX_BYTES) as reference,
                api.prepare_derivations(model, candidate, backend="souffle",
                                        max_input_bytes=corpus.MAX_BYTES) as native,
            ):
                for name in all_heads:
                    if name not in selected:
                        report["cases"][name] = {"status": "omitted-smoke"}
                        continue
                    began = time.monotonic()
                    heads, base = native._selection((name,))
                    plan = derivation_backends.build_plan(
                        native._model, native._index, native._dependencies,
                        heads, base, "souffle",
                    )
                    bundle = None
                    setup_seconds = None
                    stage = "preparation"
                    private_status = "not-run"
                    try:
                        bundle = prepare_bundle(dict(native._documents), plan)
                        setup_seconds = time.monotonic() - began
                        stage = "execution"
                        payload = execute_bundle(bundle, executable=tool)
                        private_status = "fit"
                        stage = "private-comparison"
                        private_item = {
                            "fact_type": name, "status": "complete",
                            "rows": [
                                dict(zip((role for role, _ in plan.roles[name]), row, strict=True))
                                for row in payload["relations"][name]
                            ],
                        }
                        _compare(private_item, name, expected)
                        stage = "public"
                        result = native.evaluate_result(fact_types=[name], max_rows=10000)
                        if result["status"] == "refused":
                            if result["reason"] == "timeout":
                                case = {
                                    "status": "refused", "reason": "timeout",
                                    "private_status": "fit", "public_status": "refused",
                                }
                            else:
                                case = {
                                    "status": "mismatch", "reason": "public-refusal-after-private-fit",
                                    "private_status": "fit", "public_status": "refused",
                                    "public_reason": result["reason"],
                                }
                        else:
                            item = result["extensions"][0]
                            reference_item = reference.evaluate(fact_types=[name], max_rows=10000)[0]
                            _compare(reference_item, name, expected)
                            _compare(item, name, expected)
                            corpus.compare([item], [name], {name: reference_item})
                            case = {
                                "status": "fit", "rows": _rows(item),
                                "private_status": "fit", "public_status": "ok",
                            }
                    except derivation_backends.BackendRefused as error:
                        private_status = "refused"
                        result = native.evaluate_result(fact_types=[name], max_rows=10000)
                        if result["status"] == "refused" and result["reason"] == error.reason:
                            case = {
                                "status": "refused", "reason": error.reason,
                                "private_status": "refused", "public_status": "refused",
                            }
                        else:
                            case = {
                                "status": "mismatch", "reason": "private-public-refusal",
                                "private_status": "refused", "private_reason": error.reason,
                                "public_status": result["status"],
                                "public_reason": result["reason"],
                            }
                    except AssertionError:
                        case = {
                            "status": "mismatch", "reason": "answer-disagreement",
                            "private_status": private_status, "public_status": "unknown",
                        }
                    finally:
                        if bundle is not None:
                            bundle.close()
                    case["stage"] = stage
                    case["setup_seconds"] = setup_seconds
                    case["fit"] = dict(bundle.fit) if bundle is not None else None
                    case["startup_seconds"] = (
                        bundle.fit.get("runtime_seconds", {}).get("process_launch_total")
                        if bundle is not None else None
                    )
                    case["native_child_launches"] = (
                        bundle.fit.get("runtime_seconds", {}).get("native_child_launches")
                        if bundle is not None else None
                    )
                    case["tool_identity_matches_before"] = (
                        bundle.fit.get("tool", {}).get("sha256") == before["sha256"]
                        if bundle is not None and bundle.fit.get("tool") else None
                    )
                    case["rss_driver_high_water_bytes"] = _rss()
                    case["rss_direct_children_high_water_bytes"] = _rss(resource.RUSAGE_CHILDREN)
                    case["seconds"] = time.monotonic() - began
                    report["cases"][name] = case
                    save()
                for repetition in range(repeats):
                    for name in timed:
                        if name not in selected or report["cases"][name]["status"] != "fit":
                            continue
                        # Alternate order to pair Python and native under both
                        # warm-cache directions.
                        order = ("python", "souffle") if repetition % 2 == 0 else ("souffle", "python")
                        for arm in order:
                            began = time.monotonic()
                            snapshot = reference if arm == "python" else native
                            outcome = snapshot.evaluate_result(
                                fact_types=[name], max_rows=10000
                            )
                            sample = {
                                "head": name, "repetition": repetition, "arm": arm,
                                "seconds": time.monotonic() - began,
                                "rss_process_high_water_bytes": _rss(),
                                "rss_direct_children_high_water_bytes": _rss(
                                    resource.RUSAGE_CHILDREN
                                ),
                                "process_count": None,
                                "startup_seconds": None,
                                "status": outcome["status"],
                            }
                            if outcome["status"] == "refused":
                                sample["reason"] = outcome["reason"]
                            else:
                                item = outcome["extensions"][0]
                                try:
                                    _compare(item, name, expected)
                                except AssertionError:
                                    sample["status"] = "mismatch"
                                    sample["reason"] = "answer-disagreement"
                                else:
                                    sample["rows"] = _rows(item)
                            report["samples"].append(sample)
                            save()
        finally:
            if monkey is None:
                derivation_backends._REGISTERED.pop("souffle", None)
            else:
                derivation_backends._REGISTERED["souffle"] = monkey
    statuses = [item["status"] for item in report["cases"].values()]
    report["fit_count"] = statuses.count("fit")
    report["refused_count"] = statuses.count("refused")
    report["omitted_count"] = statuses.count("omitted-smoke")
    report["mismatch_count"] = statuses.count("mismatch") + sum(
        item["status"] == "mismatch" for item in report["samples"]
    )
    report["timed_refusal_count"] = sum(
        item["status"] == "refused" for item in report["samples"]
    )
    after = _runtime_identity(Path(tool))
    report["runtime_identity"]["after"] = after
    report["runtime_identity"]["matches"] = before == after
    report["complete"] = (
        not smoke and not report["omitted_count"] and report["fit_count"] > 0
        and not report["mismatch_count"] and not report["timed_refusal_count"]
        and report["runtime_identity"]["matches"]
        and all(
            case["tool_identity_matches_before"]
            for case in report["cases"].values() if case["status"] == "fit"
        )
    )
    save()
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--scale", choices=tuple(corpus.SCALES), required=True)
    parser.add_argument("--out", type=Path, required=True)
    options = parser.parse_args(argv)
    try:
        result = run(options.scale, options.out)
    except Exception as error:  # noqa: BLE001 - CLI prints only the error type
        print(json.dumps({"complete": False, "error": type(error).__name__,
                          "output": str(options.out)}), file=sys.stderr)
        return 1
    print(json.dumps({"complete": result["complete"], "fit": result["fit_count"],
                      "refused": result["refused_count"], "output": str(options.out)}))
    return 0 if result["complete"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
