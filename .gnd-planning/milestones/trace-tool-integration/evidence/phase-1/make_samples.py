"""Rewrite samples.json from live runs. Stops if a run disagrees with the consumer table.

Run from the repository root: uv run python <this file>
"""
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[5]
sys.path.insert(0, str(ROOT / "tests"))

import test_trace_tool_compatibility as t

from gnd import api

VALUES = {"alice", "bob", "carol", "forty-one", "WD-9001", "WD-8000", "WD-8003", "c-1", "new", "travel", "urgent",
          "2026-07-30", "draft", "submitted", "approved", "P5_SECRET_APPROVER_271828"}
QUOTED = re.compile("(['\"])(" + "|".join(sorted(map(re.escape, VALUES))) + r")\1")
NUMBERS = re.compile(r"(?<=[:,] )(4[1-5]|500|900|True)(?=[,}\]])|(?<=binds )True")


def mask(text, folder):
    text = text.replace(str(folder), "<tmp>").replace(str(ROOT), "<repo>")
    return NUMBERS.sub("<value>", QUOTED.sub(r"\1<value>\1", text))


def lines(raw, folder):
    kept = [line[:400] for line in mask(raw.decode(), folder).splitlines() if not line.startswith("WARNING at ")]
    return kept[:40] + ([f"... {len(kept) - 40} more lines"] if len(kept) > 40 else [])


def command(argv, folder, expected=None):
    result = t.run_main(argv)
    if expected:
        t.assert_expected(expected, result.returncode, result.stdout, result.stderr)
    return {"argv": ["gnd", *(mask(part, folder) for part in argv)], "exit": result.returncode,
            "stdout": lines(result.stdout, folder), "stderr": lines(result.stderr, folder)}


def value(document, folder=ROOT):
    return json.loads(mask(json.dumps(document, default=str), folder))


samples = {}
for row, variant in t.CASES:
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name).resolve()
        argv, _ = t._arguments(row, variant, folder)
        samples[f"{row['id']}/{variant}"] = command(argv, folder, row[variant])

model, pre, post = (str(t.EXPENSE / "v2_expense.orm.yaml"), str(t.WALK / "pre.pop.yaml"), str(t.WALK / "post.pop.yaml"))
document = t._read(Path(model))
with tempfile.TemporaryDirectory() as name:
    folder = Path(name).resolve()
    for case, (steps, path, rule) in t.MALFORMED.items():
        walk = str(t._write(folder / f"{case}.json", t._steps(document, steps)))
        samples[f"malformed/{case}"] = command(["check", model, "--pre", pre, "--steps", walk, "--post", post], folder,
                                               [3, f"[{rule}]"])
        issues = api.transition(model, pre, walk, post)["issues"]
        samples[f"api.transition/{case}"] = value([{k: row[k] for k in ("path", "rule_id")} for row in issues])
        assert samples[f"api.transition/{case}"] == [{"path": path, "rule_id": rule}]
    for label, extra in (("audit", ["--post", post]), ("plan", [])):
        _, report = t._cli_walk(Path(model), t.WALK / "steps.json", *extra)
        saved = str(t._write(folder / f"{label}.json", report))
        samples[f"coverage-transition/{label}"] = command(["coverage", model, "--transition", saved], folder,
                                                          [3, "transition evidence requires 3"])

loaded, population = t._expense()
other, _ = t._expense()
steps = t._read(t.WALK / "steps.json")
_, receipt = api.check_with_receipt(loaded, population)
session = api.EvaluationSession(loaded)
session.transition(population, steps)
session.transition(population, steps)
samples["evaluation-session/stats"] = value(session.stats())
try:
    api.transition(other, population, steps, pre_receipt=receipt)
except api.ReceiptRefused as refused:
    samples["check-receipt/other-model"] = {"error": "ReceiptRefused", "reason": refused.reason}
reversed_walk = t._steps(document, steps["steps"][::-1])
samples["step-finding"] = value(api.transition(model, pre, reversed_walk)["transition"]["steps"][0]["verdicts"][0])
effect = t._steps(document, [{"op": "clear_tags", "bindings": {"expense": 44}}])
samples["effect-finding"] = value(api.transition(model, pre, effect)["transition"]["steps"][0]["verdicts"][0])

# Session, evolve and prepared checks: run their tests, then keep what the session wrote.
with tempfile.TemporaryDirectory() as name:
    folder = Path(name).resolve()
    tests = ["test_session_keeps_a_denied_walk_and_replays_the_accepted_retry",
             "test_diff_and_evolve_treat_a_changed_operation_differently", "test_prepared_operation_checks_by_backend"]
    done = subprocess.run([sys.executable, "-m", "pytest", "-q", f"--basetemp={folder / 'base'}",
                           *(f"tests/test_trace_tool_compatibility.py::{test}" for test in tests)],
                          cwd=ROOT, capture_output=True, text=True, check=True)
    samples["session-evolve-prepared/tests"] = {"tests": tests, "result": done.stdout.splitlines()[-1].split(" in ")[0]}
    run = next((folder / "base").rglob("runs/run-0001"))
    samples["session/result"] = value(t._read(run / "result.json"), folder)
    for attempt in ("0001", "0002"):
        samples[f"session/feedback-{attempt}"] = value(t._read(run / f"attempts/{attempt}/feedback.json"), folder)

text = json.dumps({"gnd": "0.7.8", "source": "92096d86 plus 3e9a9bae",
                   "note": "Model warnings are left out. Fixture values are masked. Streams stop at 40 lines and lines at 400 characters.",
                   "samples": samples}, indent=1, ensure_ascii=False) + "\n"
for local in ("/Users/", "/private/", "/var/folders", "alice", "forty-one", "P5_SECRET"):
    assert local not in text, local
Path(__file__).with_name("samples.json").write_text(text, encoding="utf-8")
print(len(samples), "samples match the table")
