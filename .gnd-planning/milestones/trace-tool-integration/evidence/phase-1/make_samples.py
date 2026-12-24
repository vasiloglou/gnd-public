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

YAML = t.YAML(typ="safe")


def scalars(node):
    if isinstance(node, dict):
        for item in node.values():
            yield from scalars(item)
    elif isinstance(node, list):
        for item in node:
            yield from scalars(item)
    else:
        yield node


# Every value of every population and step used here. IDs and rule names are not in these places.
POPULATIONS = [YAML.load(t.WALK / "pre.pop.yaml"), YAML.load(t.WALK / "post.pop.yaml"), t.TABLE["small_population"],
               YAML.load(t.SESSION / "input/pre.pop.yaml"), t._read(t.DERIVED / "nonnumeric.pop.json")]
WALKS = [t._read(t.WALK / "steps.json")["steps"], t._read(t.SESSION / "candidate/steps.json")["steps"],
         *(steps for steps, _, _ in t.MALFORMED.values())]
FOUND = {str(value) for part in ([p["facts"] for p in POPULATIONS] + [s["bindings"] for walk in WALKS for s in walk])
         for value in scalars(part)}
ANY = "|".join(sorted(map(re.escape, FOUND), key=len, reverse=True))
QUOTED = re.compile(rf"(\\?['\"])(?:{ANY})\1")
BARE = re.compile(rf"(?<=[:,\[] )(?:{'|'.join(v for v in FOUND if v.isdigit() and len(v) > 1)}|True)(?=[,}}\]])|(?<=binds )True")


def mask(text, folder):
    text = text.replace(str(folder), "<tmp>").replace(str(ROOT), "<repo>")
    return BARE.sub("<value>", QUOTED.sub(r"\1<value>\1", text))


def stream(raw, folder, expected):
    """A JSON object is kept whole. Text is cut, but never the line that the table expects."""
    try:
        return mask_values(json.loads(raw), folder)
    except ValueError:
        pass
    kept = [line[:400] for line in mask(raw.decode(), folder).splitlines() if line not in loader_warnings]
    extra = [line for line in kept[40:] if isinstance(expected, str) and expected in line]
    return kept[:40] + extra + ([f"... {len(kept) - 40 - len(extra)} more lines"] if len(kept) > 40 else [])


VALUE_KEYS = {"bindings", "facts", "offending_facts", "witness", "computed_post", "value"}
NAME_KEYS = {"fact_type", "object_type"}


def hide(node):
    """Replace every value below a key that holds fixture data."""
    if isinstance(node, dict):
        return {key: item if key in NAME_KEYS else hide(item) for key, item in node.items()}
    return [hide(item) for item in node] if isinstance(node, list) else node if node is None else "<value>"


def mask_values(node, folder):
    if isinstance(node, dict):
        return {key: hide(item) if key in VALUE_KEYS else mask_values(item, folder) for key, item in node.items()}
    if isinstance(node, list):
        return [mask_values(item, folder) for item in node]
    return mask(node, folder) if isinstance(node, str) else node


loader_warnings = {mask(f"WARNING at {w.path}: {w.message} [{w.rule_id}]", ROOT) for name in ("expense", "derived")
                   for w in t.load_model((t.EXPENSE / "v2_expense.orm.yaml") if name == "expense"
                                         else t.DERIVED / "model.orm.json").warnings}


def command(argv, folder, expected=None):
    result = t.run_main(argv)
    kept = {"argv": ["gnd", *(mask(part, folder) for part in argv)], "exit": result.returncode,
            "stdout": stream(result.stdout, folder, expected and expected[1]),
            "stderr": stream(result.stderr, folder, expected and expected[1])}
    if expected:
        # Compare what is kept, not what was printed.
        assert kept["exit"] == expected[0], kept
        if isinstance(expected[1], dict):
            assert {key: kept["stdout"].get(key) for key in expected[1]} == expected[1], kept
        else:
            assert mask(expected[1], folder) in json.dumps(kept, ensure_ascii=False).replace('\\"', '"'), kept
    return kept


def value(document, folder=ROOT):
    return mask_values(json.loads(json.dumps(document, default=str)), folder)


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

with tempfile.TemporaryDirectory() as name:
    folder = Path(name).resolve()
    samples["check-operations-result"] = {k: value(v, folder) for k, v in t.prepared_results(folder).items()}
    try:
        t.preview_changed_operation(folder)
    except Exception as refused:  # noqa: BLE001 -- the kept type and message are the evidence
        samples["evolve/changed-operation"] = {"error": type(refused).__name__, "message": mask(str(refused), folder)}
    assert samples["evolve/changed-operation"]["error"] == "EvolutionOperationsGatedError"
with tempfile.TemporaryDirectory() as name:
    folder = Path(name).resolve()
    argv, _ = t._arguments(next(row for row in t.CONSUMERS if row["id"] == "conformance"), "control", folder)
    changed = json.dumps(t._read(Path(argv[1]))).replace("pre_draft", "pre_open")
    Path(argv[1]).write_text(changed, encoding="utf-8")
    samples["conformance/changed-operation"] = command(argv, folder, [13, "model-digest-mismatch"])
from gnd.examples.plan_apps.core import Example, check, steps_document

example = Example(ROOT / "src/gnd/examples/plan_apps/course")
for attempt, code in ((1, None), (3, 0)):
    with tempfile.TemporaryDirectory() as name:
        folder = Path(name).resolve()
        steps_file = t._write(folder / "steps.json", steps_document(
            example, t._read(example.folder / f"plans/attempt-{attempt}.steps.json")["steps"]))
        judged = check(example, example.state, steps_file, "gnd", None)
        assert (judged["exit"] == 0) is (code == 0)
        samples[f"plan-app/attempt-{attempt}"] = {"exit": judged["exit"], "checks": [
            {key: row[key] for key in ("where", "check", "status")} for row in judged["failures"]]}

with tempfile.TemporaryDirectory() as name:
    folder = Path(name).resolve()
    subprocess.run([sys.executable, "-m", "pytest", "-q", f"--basetemp={folder / 'base'}",
                    "tests/test_trace_tool_compatibility.py::test_session_keeps_a_denied_walk_and_replays_the_accepted_retry"],
                   cwd=ROOT, capture_output=True, text=True, check=True)
    run = next((folder / "base").rglob("runs/run-0001"))
    samples["session/result"] = value(t._read(run / "result.json"), folder)
    for attempt in ("0001", "0002"):
        samples[f"session/feedback-{attempt}"] = value(t._read(run / f"attempts/{attempt}/feedback.json"), folder)

contract = (ROOT / ".gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md").read_text(encoding="utf-8")
assert [row["id"] for row in t.CONSUMERS if f"`{row['id']}`" not in contract] == []

text = json.dumps({"gnd": "0.7.8", "source": "524e35ca, with the fix for issue 489",
                   "note": "The loader's warnings are left out. Fixture values are masked. JSON is whole; text stops at 40 lines, lines at 400 characters.",
                   "samples": samples}, indent=1, ensure_ascii=False) + "\n"
for local in ("/Users/", "/private/", "/var/folders", "alice", "forty-one", "P5_SECRET"):
    assert local not in text, local
Path(__file__).with_name("samples.json").write_text(text, encoding="utf-8")
print(len(samples), "samples match the table")
