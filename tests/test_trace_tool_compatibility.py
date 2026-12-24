"""What each existing GND consumer does with a walk and with a rule it does not know.

Expectations are observations of current behaviour, including its gaps. A repair
updates the row here and in the compatibility contract of milestone 20.
"""

from __future__ import annotations

import ast
import copy
import hashlib
import importlib.util
import json
import os
import pickle
import re
import sys
from pathlib import Path
from typing import Any

import pytest
from ruamel.yaml import YAML
from support.cli_runner import run_main, run_process
from support.repository import REPO_ROOT
from test_ir3_pyrel_includes import built, case  # noqa: F401 -- include-root fixtures

from gnd import api
from gnd.incremental_state import ReuseRefused
from gnd.model import load_model
from gnd.population import load_population, load_population_bytes
from gnd.transition import operations_digest, transition_model_identity
from gnd.vocabulary import reading_text

FIXTURES = REPO_ROOT / "tests/fixtures"
EXPENSE = FIXTURES / "public-transition-trace/expense"
WALK = EXPENSE / "walks/clean-walk"
DERIVED = FIXTURES / "compiled-snapshot"
COMPOSITION = REPO_ROOT / "src/gnd/examples/composition"
SESSION = FIXTURES / "public-walk-floor/session"
TABLE = json.loads((FIXTURES / "trace-compatibility/consumers.json").read_text(encoding="utf-8"))
CONSUMERS = TABLE["consumers"]
UNKNOWN = {"session_rules": [{"id": "read_before_cancel"}]}


def _read(path: Path) -> Any:
    return json.loads(path.read_text(encoding="utf-8"))


def _write(path: Path, document: Any) -> Path:
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _base(name: str) -> tuple[dict, Path | dict]:
    """The model document and the population of one named control."""
    if name == "expense":
        return _read(EXPENSE / "v2_expense.orm.yaml"), WALK / "pre.pop.yaml"
    if name == "derived":
        return _read(DERIVED / "model.orm.json"), DERIVED / "nonnumeric.pop.json"
    if name == "composition":
        return json.loads(json.dumps(YAML(typ="safe").load(COMPOSITION / "model.orm.yaml"), default=str)), {}
    model = copy.deepcopy(TABLE["small_model"])
    if name == "operation-free":
        del model["operations"]
        del model["constraints"]
    return model, TABLE["small_population"]


def _probe(document: dict, variant: str) -> dict:
    changed = copy.deepcopy(document)
    if variant == "A":
        changed.update(copy.deepcopy(UNKNOWN))
    elif variant == "B":
        changed["operations"][0].update(copy.deepcopy(UNKNOWN))
    return changed


def _steps(document: dict, steps: list | None = None) -> dict:
    walk = _read(WALK / "steps.json")
    walk["operations_digest"] = operations_digest(document["operations"])
    if steps is not None:
        walk["steps"] = steps
    return walk


def _labels(tmp_path: Path, model: Path, population: Path) -> Path:
    rows = [{"id": name, "path": population.name, "class": name,
             "sha256": hashlib.sha256(population.read_bytes()).hexdigest()}
            for name in ("positive", "negative")]
    return _write(tmp_path / "labels.json", {
        "schema_version": "gnd-labels/1", "mode": "class", "populations": rows,
        "model_sha256": hashlib.sha256(model.read_bytes()).hexdigest(),
        "rules": {"id:recorded_is_permitted": {"fires_on": "negative"}}})


def _arguments(row: dict, variant: str, tmp_path: Path) -> tuple[list[str], Path]:
    control, population = _base(row["base"])
    model = _write(tmp_path / "model.orm.json", _probe(control, variant))
    if isinstance(population, dict):
        population = _write(tmp_path / "population.json", population)
    values = {"model": model, "pre": population, "post": WALK / "post.pop.yaml", "out": tmp_path / "out",
              "composition": COMPOSITION / "composition"}
    wanted = " ".join(row["argv"])
    if "{steps}" in wanted:
        values["steps"] = _write(tmp_path / "steps.json", _steps(_probe(control, variant)))
    if "{labels}" in wanted:
        values["labels"] = _labels(tmp_path, model, population)
    if "{edited}" in wanted:
        edited = copy.deepcopy(control)
        edited["operations"][0]["preconditions"][0]["modality"] = "deontic"
        values["edited"] = _write(tmp_path / "edited.orm.json", edited)
    if "{project}" in wanted:
        (tmp_path / "clean").mkdir()
        clean = _write(tmp_path / "clean" / "model.orm.json", control)
        values["project"] = tmp_path / "project"
        assert run_main(["codegen", str(clean), "--out", str(values["project"])]).returncode == 0
    return [part.format(**values) for part in row["argv"]], values["out"]


def _produced(out: Path) -> str:
    paths = sorted(out.rglob("*")) if out.is_dir() else sorted(out.parent.glob(out.name + "*"))
    return "\n".join(p.read_text(encoding="utf-8") for p in paths if p.is_file())


def _run_row(name: str, variant: str, tmp_path: Path) -> tuple[Any, Path]:
    argv, out = _arguments(next(row for row in CONSUMERS if row["id"] == name), variant, tmp_path)
    return run_main(argv), out


CASES = [(row, variant) for row in CONSUMERS for variant in ("control", "A", "B") if row[variant] is not None]


def assert_expected(expected: list, code: int, stdout: bytes, stderr: bytes) -> None:
    printed = (stdout + stderr).decode()
    assert code == expected[0], printed
    if isinstance(expected[1], dict):
        payload = json.loads(stdout)
        assert {key: payload.get(key) for key in expected[1]} == expected[1]
    else:
        assert expected[1] in printed


@pytest.mark.parametrize(("row", "variant"), CASES, ids=[f"{row['id']}-{variant}" for row, variant in CASES])
def test_consumer_on_control_and_unknown_rule(row: dict, variant: str, tmp_path: Path) -> None:
    argv, out = _arguments(row, variant, tmp_path)
    result = run_main(argv)
    assert_expected(row[variant], result.returncode, result.stdout, result.stderr)
    if variant != "control":
        return
    document, _ = _base(row["base"])
    output = own_output(result, tmp_path / "model.orm.json").replace(str(tmp_path), "") + _produced(out)
    operations = document.get("operations", [])
    if row.get("silent"):
        # Neither an operation nor the subject itself is mentioned, in the output or in any file.
        # synth invents its words, and one of them can be "operation", so its row pins the seed.
        assert re.search(r"\boperations?\b", output, re.IGNORECASE) is None
        # An ID such as "record" is also an ordinary word, so only its quoted form counts.
        assert [op["id"] for op in operations
                if re.search(re.escape(op["id"]) if "_" in op["id"] else rf'"op"\s*:\s*"{op["id"]}"', output)] == []
    if "lists" in row:
        assert [op["id"] for op in operations if row["lists"].format(id=op["id"]) not in output] == []
    if row.get("quotes"):
        quotes = [rule["provenance"]["user_quote"] for op in operations for rule in [op, *op.get("preconditions", [])]
                  if "user_quote" in rule["provenance"]]
        assert len(quotes) == 6
        assert [quote for quote in quotes if quote not in output] == []
        assert _verbalized_operations(output) == {
            op["id"]: (reading_text(op["reading"]), op["parameters"],
                       {"precondition": op.get("preconditions", []), "dynamic-rule": op.get("dynamic_rules", []),
                        "effect": op["effects"], "frame": [op["frame"]]}) for op in operations}
    if row.get("drops_rules"):
        verbalization = next(out.rglob("*.verbalization.txt")).read_text(encoding="utf-8")
        lines = verbalization.splitlines()
        start = lines.index("=== Operations ===") + 1
        end = next((n for n in range(start, len(lines)) if re.fullmatch(r"=== .* ===", lines[n])), len(lines))
        assert "\n".join(lines[start:end]).strip() == _operation_list(document)
        # That heading is the only mention. No notice says that the rules inside the operations are missing.
        assert len(re.findall(r"\boperations?\b", output, re.IGNORECASE)) == 1
        assert [op["id"] for op in operations if op["id"] in output] == []


def _canonical(line: str) -> tuple[str, Any]:
    """The sentence of a review line and the JSON behind it. A reading may itself contain the marker."""
    for found in re.finditer(r" canonical=", line):
        try:
            return line[:found.start()], json.loads(line[found.end():])
        except json.JSONDecodeError:
            continue
    raise AssertionError(f"no canonical JSON in {line!r}")


def _verbalized_operations(text: str) -> dict[str, tuple]:
    """Each operation as the review text states it: sentence and parameters in words, rules from their own lines."""
    found: dict[str, tuple] = {}
    for line in text.splitlines():
        head = re.match(r"\[operation(?:-(precondition|dynamic-rule|effect|frame))?:([^:\]]+)[^\]]*\] ", line)
        if head is None:
            continue
        sentence, document = _canonical(line[head.end():])
        assert sentence.strip()
        if head[1] is None:
            reading, named = sentence.split(". Parameters: ")
            words = [part.split(": ") for part in named.split(". source=")[0].split(", ")]
            found[head[2]] = (reading, [{"name": name, "object_type": kind} for name, kind in words],
                              {"precondition": [], "dynamic-rule": [], "effect": [], "frame": []})
        else:
            found[head[2]][2][head[1]].append(document)
    return found


def own_output(result: Any, model: Path) -> str:
    """The consumer's output without the loader's warnings about this model's dynamic rules."""
    known = {f"WARNING at {issue.path}: {issue.message} [{issue.rule_id}]" for issue in load_model(model).warnings}
    lines = (result.stdout + result.stderr).decode().splitlines()
    return "\n".join(line for line in lines if line not in known)


def _operation_list(document: dict) -> str:
    """Every operation as its reading and typed parameters, and nothing else."""
    types = {kind["id"]: kind for kind in document["object_types"]}

    def primitive(kind: dict) -> str:
        return kind.get("primitive") or primitive(types[kind["reference"]["value_type"]])

    blocks = []
    for operation in document["operations"]:
        reading = reading_text(operation["reading"])
        parameters = [(entry["name"], types[entry["object_type"]]) for entry in operation["parameters"]]
        blocks.append("\n".join([reading, *(f"  - {name}: {kind['name']} ({primitive(kind)})"
                                            for name, kind in parameters)]))
    return "\n\n".join(blocks)


def test_every_reviewed_consumer_has_a_row() -> None:
    assert [row["id"] for row in CONSUMERS] == [
        "coverage", "verbalize-model", "extract", "compose", "validate", "validate-trace", "check-snapshot",
        "check-audit", "check-plan", "verify", "verbalize-population", "why-not", "diff", "export-pyrel",
        "export-pyrel-rules-duckdb", "export-pyrel-rules-lqp", "export-souffle", "export-lean",
        "export-lean-operation-free", "export-ossie", "export-ilp", "codegen", "conformance", "synth"]
    assert all(row["control"] and row["A"] for row in CONSUMERS)
    # B needs an operation to hold the key.
    assert [row["id"] for row in CONSUMERS if row["B"] is None] == ["compose", "export-lean-operation-free"]


def test_validate_trace_prints_both_digests_of_this_model(tmp_path: Path) -> None:
    result, _ = _run_row("validate-trace", "control", tmp_path)
    model = load_model(tmp_path / "model.orm.json")
    lines = [line.split() for line in result.stdout.decode().splitlines()]
    assert ["model_digest", transition_model_identity(model)] in lines
    assert ["operations_digest", operations_digest(model.operations)] in lines


def _constants(program: Path) -> dict[str, Any]:
    """Top-level constants of an exported program: literals and ``json.loads`` of a literal."""
    values = {}
    for node in ast.parse(program.read_text(encoding="utf-8")).body:
        if isinstance(node, ast.Assign) and isinstance(node.targets[0], ast.Name):
            value = node.value
            if isinstance(value, ast.Constant):
                values[node.targets[0].id] = value.value
            elif isinstance(value, ast.Call) and ast.unparse(value.func) == "json.loads":
                values[node.targets[0].id] = json.loads(ast.literal_eval(value.args[0]))
    return values


@pytest.mark.parametrize("variant", ["A", "B"])
def test_pyrel_export_writes_nothing_for_an_unknown_rule(variant: str, tmp_path: Path) -> None:
    result, out = _run_row("export-pyrel", variant, tmp_path)
    assert result.returncode == 3
    assert not out.exists()


@pytest.mark.parametrize("variant", ["control", "A", "B"])
def test_an_older_or_edited_pyrel_program_still_admits_an_unknown_rule(
        variant: str, tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The export checks the model. The program does not: one written before issue 489 was fixed says nothing."""
    result, out = _run_row("export-pyrel", "control", tmp_path)
    assert result.returncode == 0
    text = _constants(out)["MODEL_TEXT"]
    changed = json.dumps(_probe(json.loads(text), variant))
    source = out.read_text(encoding="utf-8")
    assert source.count(f"MODEL_TEXT = {text!r}") == 1
    path = tmp_path / "older_program.py"
    path.write_text(source.replace(f"MODEL_TEXT = {text!r}", f"MODEL_TEXT = {changed!r}"), encoding="utf-8")
    spec = importlib.util.spec_from_file_location("older_program", path)
    program = importlib.util.module_from_spec(spec)
    monkeypatch.setitem(sys.modules, "older_program", program)
    spec.loader.exec_module(program)
    embedded = program._parse_document(program.MODEL_TEXT)
    assert ("session_rules" in json.dumps(embedded)) is (variant != "control")
    assert program.admit_model(embedded) is not None


@pytest.mark.parametrize(("target", "takes_a_walk"), [("duckdb", True), ("lqp", False)])
def test_rules_programs_hold_every_step_rule(target: str, takes_a_walk: bool, tmp_path: Path) -> None:
    result, out = _run_row(f"export-pyrel-rules-{target}", "control", tmp_path)
    assert result.returncode == 0
    document, _ = _base("expense")
    constants = _constants(out)
    assert sorted(constants["OPERATIONS"]) == sorted(op["id"] for op in document["operations"])
    held = {(row["op"], row["locator"]) for row in constants["STEP_CHECKS"] if row["kind"] == "precondition"}
    assert held == {(op["id"], f"preconditions[id={rule['id']}]")
                    for op in document["operations"] for rule in op.get("preconditions", [])}
    # Both programs parse their arguments before they need PyRel.
    refused = run_process([sys.executable, "-I", str(out), "--steps", "walk.json"])
    answer = (refused.stdout + refused.stderr).decode()
    assert refused.returncode != 0
    assert ("--pre PRE.json --steps STEPS.json" in answer) is takes_a_walk
    assert ("unrecognized arguments: --steps" in answer) is not takes_a_walk
    if takes_a_walk:
        # The program reads the walk itself: it refuses a wrong binding, and a good walk gets as far as PyRel.
        pre = _write(tmp_path / "pre.json", json.loads(json.dumps(YAML(typ="safe").load(WALK / "pre.pop.yaml"), default=str)))
        wrong = [{"op": "approve_expense", "bindings": {"expense": "forty-one", "approver": "alice"}}]
        answers = []
        for steps in (wrong, None):
            walk = _write(tmp_path / "walk.json", _steps(document, steps))
            ran = run_process([sys.executable, "-I", str(out), "--pre", str(pre), "--steps", str(walk)])
            answers.append((ran.stdout + ran.stderr).decode())
        assert "refused: [transition:binding-type] step 1.expense" in answers[0]
        assert "refused" not in answers[1]
        # Without PyRel the first thing that can fail after the walk was read is its import.
        assert "relationalai" in answers[1] or ran.returncode == 0, answers[1]


def test_exported_pyrel_program_never_reads_the_operations_it_carries(tmp_path: Path) -> None:
    result, out = _run_row("export-pyrel", "control", tmp_path)
    assert "operation" not in own_output(result, tmp_path / "model.orm.json").replace(str(tmp_path), "")
    program = ast.parse(out.read_text(encoding="utf-8"))
    assert len(json.loads(_constants(out)["MODEL_TEXT"])["operations"]) == 13
    assert not [node for node in ast.walk(program) if isinstance(node, ast.Constant) and node.value == "operations"]


def test_souffle_manifest_excludes_operations_and_the_console_does_not_say_so(tmp_path: Path) -> None:
    result, out = _run_row("export-souffle", "control", tmp_path)
    assert _read(out / "manifest.json")["excluded"]["operations"] == "all"
    assert b"operations" not in result.stdout


@pytest.mark.parametrize("variant", ["control", "A", "B"])
def test_packaged_plan_apps_load_through_the_shared_loader(variant: str, tmp_path: Path) -> None:
    import shutil

    from gnd.examples.plan_apps.core import Example
    from gnd.model import ModelValidationError

    folder = tmp_path / "course"
    shutil.copytree(REPO_ROOT / "src/gnd/examples/plan_apps/course", folder)
    _write(folder / "model.orm.json", _probe(_read(folder / "model.orm.json"), variant))
    example = Example(folder)
    if variant == "control":
        assert set(example.digests()) == {"model_digest", "operations_digest"}
        return
    with pytest.raises(ModelValidationError, match="session_rules"):
        example.digests()


@pytest.mark.parametrize(("attempt", "accepted"), [(1, False), (3, True)])
def test_packaged_plan_app_judges_a_proposed_walk(attempt: int, accepted: bool, tmp_path: Path) -> None:
    """Run with its GND backend. The app uses one backend per run, and PyRel was not available."""
    from gnd.examples.plan_apps.core import Example, check, steps_document

    example = Example(REPO_ROOT / "src/gnd/examples/plan_apps/course")
    proposed = _read(example.folder / f"plans/attempt-{attempt}.steps.json")["steps"]
    walk = _write(tmp_path / "steps.json", steps_document(example, proposed))
    judged = check(example, example.state, walk, "gnd", None)
    assert (judged["exit"] == 0, judged["failures"] == []) == (accepted, accepted)


def test_conformance_sees_a_changed_operation_only_as_changed_bytes(tmp_path: Path) -> None:
    row = next(row for row in CONSUMERS if row["id"] == "conformance")
    argv, _ = _arguments(row, "control", tmp_path)
    document = _read(Path(argv[1]))
    # The same model with other spacing, and a model whose operation changed, get the same finding.
    for changed, indent in ((document, 1), (json.loads(json.dumps(document).replace("pre_draft", "pre_open")), None)):
        Path(argv[1]).write_text(json.dumps(changed, indent=indent), encoding="utf-8")
        result = run_main([*argv, "--format", "json"])
        assert result.returncode == 13
        assert b"model-digest-mismatch" in result.stdout
        assert b"pre_open" not in result.stdout
        assert b"approve_expense" not in result.stdout


def test_ossie_loss_report_names_the_omitted_operations(tmp_path: Path) -> None:
    result, out = _run_row("export-ossie", "control", tmp_path)
    assert result.returncode == 0
    rows = _read(Path(f"{out}.loss"))["dispositions"]
    listed = {row["pointer"] for row in rows if row["disposition"] == "extension"}
    document, _ = _base("expense")
    assert {f"/operations/{index}/id" for index in range(len(document["operations"]))} <= listed
    assert "approve_expense" not in out.read_text(encoding="utf-8")


def _cli_walk(model: Path, steps: Path, *post: str) -> tuple[int, dict]:
    result = run_main(["check", str(model), "--pre", str(WALK / "pre.pop.yaml"), "--steps", str(steps), *post,
                       "--format", "json"])
    return result.returncode, json.loads(result.stdout)


@pytest.mark.parametrize(("post", "version"), [(WALK / "post.pop.yaml", 7), (None, 8)], ids=["audit", "plan"])
def test_cli_and_python_give_one_report(post: Path | None, version: int) -> None:
    model, steps = EXPENSE / "v2_expense.orm.yaml", WALK / "steps.json"
    code, printed = _cli_walk(model, steps, *(() if post is None else ("--post", str(post))))
    returned = api.transition(str(model), str(WALK / "pre.pop.yaml"), str(steps), None if post is None else str(post))
    assert printed == returned
    assert (code, printed["schema_version"]) == (0, version)
    assert [step["operation"] for step in printed["transition"]["steps"]] == [
        "approve_expense", "submit_expense_to_workday"]


APPROVE = {"op": "approve_expense", "bindings": {"expense": 41, "approver": "alice"}}
MALFORMED = {
    "wrong-type": ([{**APPROVE, "bindings": {"expense": "forty-one", "approver": "alice"}}],
                   "$.steps[1].bindings.expense", "transition:binding-type"),
    "missing": ([{**APPROVE, "bindings": {"expense": 41}}], "$.steps[1].bindings", "transition:bindings-mismatch"),
    "extra": ([{**APPROVE, "bindings": {**APPROVE["bindings"], "note": "x"}}],
              "$.steps[1].bindings", "transition:bindings-mismatch"),
    "undeclared-operation": ([APPROVE, {"op": "cancel_expense", "bindings": {}}],
                             "$.steps[2].op", "transition:unknown-operation"),
    # The shape layer counts steps from 0. The binding layer counts from 1.
    "event-id-on-a-step": ([{**APPROVE, "event_id": "e1"}], "$.steps[0]", "transition:steps-shape"),
    # Absent from the source fixtures: only the second step is wrong, and a boolean is not a name.
    "second-step-boolean": ([APPROVE, {"op": "approve_expense", "bindings": {"expense": 44, "approver": True}}],
                            "$.steps[2].bindings.approver", "transition:binding-type"),
}


@pytest.mark.parametrize("name", MALFORMED)
def test_malformed_walk_is_refused_alike(name: str, tmp_path: Path) -> None:
    steps, path, rule = MALFORMED[name]
    model = EXPENSE / "v2_expense.orm.yaml"
    document = _write(tmp_path / "steps.json", _steps(_read(model), steps))
    code, printed = _cli_walk(model, document, "--post", str(WALK / "post.pop.yaml"))
    returned = api.transition(str(model), str(WALK / "pre.pop.yaml"), str(document), str(WALK / "post.pop.yaml"))
    assert code == 3
    assert printed == returned
    assert [(issue["path"], issue["rule_id"]) for issue in printed["issues"]] == [(path, rule)]


def test_reversed_walk_fails_on_state_and_never_names_order(tmp_path: Path) -> None:
    model = EXPENSE / "v2_expense.orm.yaml"
    steps = _write(tmp_path / "steps.json", _steps(_read(model), _read(WALK / "steps.json")["steps"][::-1]))
    code, printed = _cli_walk(model, steps)
    kinds = {row["kind"] for step in printed["transition"]["steps"] for row in step["verdicts"]}
    assert (code, kinds) == (1, {"precondition"})


def test_changed_signature_refuses_the_old_walk(tmp_path: Path) -> None:
    document = _read(EXPENSE / "v2_expense.orm.yaml")
    document["operations"][0]["parameters"].append({"name": "note", "object_type": "tag"})
    code, printed = _cli_walk(_write(tmp_path / "model.orm.json", document), WALK / "steps.json")
    assert code == 3
    assert [issue["rule_id"] for issue in printed["issues"]] == ["transition:operations-digest-mismatch"]


def preview_changed_operation(tmp_path: Path) -> None:
    """Ask ``gnd evolve`` to edit the reading of an existing operation."""
    import test_model_v2 as v2

    from gnd.evolve import ElementLocator, EvolutionOperation, EvolutionOperationKind

    before_text = v2.OPERATIONS_MODEL.read_text(encoding="utf-8")
    candidate = v2._operations_doc()
    before = copy.deepcopy(candidate["operations"][0])
    candidate["operations"][0]["reading"] = before["reading"] + " again"
    proposal, _ = v2._proposal(before_text, candidate, (EvolutionOperation(
        operation_id="edit", kind=EvolutionOperationKind.MODIFY, before=before, after=candidate["operations"][0],
        locator=ElementLocator(collection="operations", element_id=before["id"])),))
    v2._service(tmp_path / "ws", before_text).preview(proposal)


def test_diff_and_evolve_treat_a_changed_operation_differently(tmp_path: Path) -> None:
    """``gnd diff`` is silent; ``gnd evolve`` refuses to publish the change."""
    from gnd.evolve import EvolutionOperationsGatedError

    row = next(row for row in CONSUMERS if row["id"] == "diff")
    argv, _ = _arguments(row, "control", tmp_path)
    result = run_main([*argv, "--format", "json"])
    assert result.returncode == 0
    report = json.loads(result.stdout)
    # The report is complete for constraints and has no place for an operation.
    assert {entry["result"] for entry in report["entailment"]} == {"implies"}
    assert "operation" not in json.dumps(report)

    with pytest.raises(EvolutionOperationsGatedError, match="modifies, renames or deletes"):
        preview_changed_operation(tmp_path)


@pytest.mark.parametrize("post", [WALK / "post.pop.yaml", None], ids=["audit", "plan"])
def test_coverage_reads_the_walk_reports_check_writes(post: Path | None, tmp_path: Path) -> None:
    model = EXPENSE / "v2_expense.orm.yaml"
    _, printed = _cli_walk(model, WALK / "steps.json", *(() if post is None else ("--post", str(post))))
    report = _write(tmp_path / "report.json", printed)
    result = run_main(["coverage", str(model), "--transition", str(report)])
    assert result.returncode == 0
    assert b"approve_expense" in result.stdout


def _expense() -> tuple[Any, Any]:
    model = load_model(EXPENSE / "v2_expense.orm.yaml")
    return model, load_population(WALK / "pre.pop.yaml", model=model)


def test_receipt_is_reusable_evidence_and_not_a_permission() -> None:
    model, pre = _expense()
    steps = _read(WALK / "steps.json")
    _, receipt = api.check_with_receipt(model, pre)
    plain = api.transition(model, pre, steps)
    # Accepted twice: nothing is consumed, so a receipt cannot authorize one dispatch.
    assert api.transition(model, pre, steps, pre_receipt=receipt) == plain
    assert api.transition(model, pre, steps, pre_receipt=receipt) == plain

    other, _ = _expense()
    with pytest.raises(api.ReceiptRefused) as refused:
        api.transition(other, pre, steps, pre_receipt=receipt)
    assert refused.value.reason == "model-object"
    document = YAML(typ="safe").load(WALK / "pre.pop.yaml")
    document["facts"]["expense_has_tag"].append({"expense": 44, "tag": "late"})
    stale = load_population_bytes(json.dumps(document).encode(), source="stale.pop.json", model=model)
    assert len(stale.facts["expense_has_tag"]) == len(pre.facts["expense_has_tag"]) + 1
    with pytest.raises(api.ReceiptRefused) as refused:
        api.transition(model, stale, steps, pre_receipt=receipt)
    assert refused.value.reason == "population-changed"
    with pytest.raises(TypeError):
        pickle.dumps(receipt)


def test_evaluation_session_reuses_evidence_and_gives_the_same_reports() -> None:
    model, pre = _expense()
    steps = _read(WALK / "steps.json")
    session = api.EvaluationSession(model)
    plain = api.transition(model, pre, steps)
    assert session.transition(pre, steps) == plain
    assert session.transition(pre, steps) == plain
    assert session.stats()["session_calls"] == 2
    with pytest.raises(TypeError):
        pickle.dumps(session)
    session.close()
    with pytest.raises(ReuseRefused, match="closed"):
        session.transition(pre, steps)


@pytest.mark.parametrize("variant", ["A", "B"])
def test_python_entry_points_refuse_an_unknown_rule_in_the_loader(variant: str, tmp_path: Path) -> None:
    from gnd.model import ModelValidationError

    document, _ = _base("small")
    model = _write(tmp_path / "model.orm.json", _probe(document, variant))
    population = _write(tmp_path / "population.json", TABLE["small_population"])
    rule = "jsonschema:additionalProperties" if variant == "A" else "jsonschema:unevaluatedProperties"
    walked = api.transition(str(model), str(population), {"steps_schema": 1})
    assert (walked["exit_code"], [issue["rule_id"] for issue in walked["issues"]]) == (3, [rule])
    # Receipts, sessions and prepared checks need a loaded model, so the loader is their only protection.
    with pytest.raises(ModelValidationError, match="session_rules"):
        load_model(model)
    with pytest.raises(ModelValidationError, match="session_rules"):
        api.prepare_derivations(model, population)


PREPARED_LOCATOR = "$.steps[1].preconditions[id=pre_permitted]"


def prepared_results(tmp_path: Path) -> dict[str, dict]:
    model_path = _write(tmp_path / "model.orm.json", TABLE["small_model"])
    population = _write(tmp_path / "population.json", TABLE["small_population"])
    model = load_model(model_path)
    steps = {"steps_schema": 1, "model": "small", "model_digest": transition_model_identity(model),
             "operations_digest": operations_digest(model.operations),
             "steps": [{"op": "record", "bindings": {"x": "a"}}]}
    results = {}
    # Any executable gets Souffle past its runtime check. The operation request refuses before running it.
    for backend, options in (("python", {}), ("duckdb", {}), ("souffle", {"backend_runtime": sys.executable})):
        with api.prepare_derivations(model_path, population, backend=backend, **options) as snapshot:
            results[backend] = snapshot.check_operations_result(steps, locators=[PREPARED_LOCATOR])
    return results


def test_prepared_operation_checks_by_backend(tmp_path: Path) -> None:
    results = prepared_results(tmp_path)
    assert [(row["locator"], row["verdict"]) for row in results["python"]["verdicts"]] == [
        (PREPARED_LOCATOR, "pass")]
    for backend in ("duckdb", "souffle"):
        assert (results[backend]["status"], results[backend]["reason"], results[backend]["verdicts"]) == (
            "refused", "unsupported-operation-backend", [])


AGENT = """
import pathlib, sys
if "--version" in sys.argv:
    print("walk-agent 1.0"); raise SystemExit(0)
sys.stdin.buffer.read()
here = pathlib.Path(__file__).parent
counter = here / "attempts"
attempt = int(counter.read_text()) + 1 if counter.exists() else 1
counter.write_text(str(attempt))
pathlib.Path("steps.json").write_bytes((here / f"attempt-{attempt}.json").read_bytes())
"""


def _bound(root: Path, relative: str) -> dict[str, Any]:
    data = (root / relative).read_bytes()
    return {"path": relative, "media_type": "application/yaml", "encoding": "utf-8",
            "sha256": hashlib.sha256(data).hexdigest(), "size_bytes": len(data)}


def _walk_session(tmp_path: Path, variant: str = "control") -> tuple[Path, Path, dict, Path]:
    """An experiment whose fake agent first leaves out the approval and then supplies it."""
    experiment = "EXP-920-trace-walk"
    assert run_main(["exp", "init", experiment, "--out", str(tmp_path), "--kind", "data-driven",
                     "--question", "Q1=Is a denied walk retained?"]).returncode == 0
    root, agent = tmp_path / experiment, tmp_path / "agent"
    for directory in (root / "input", root / "candidate", agent):
        directory.mkdir()
    if variant == "control":
        (root / "model.orm.yaml").write_bytes((SESSION / "model.orm.yaml").read_bytes())
    else:
        _write(root / "model.orm.yaml", _probe(YAML(typ="safe").load(SESSION / "model.orm.yaml"), variant))
    (root / "input/pre.pop.yaml").write_bytes((SESSION / "input/pre.pop.yaml").read_bytes())
    accepted = _read(SESSION / "candidate/steps.json")
    # The first proposal submits without the approval that the walk floor requires.
    _write(agent / "attempt-1.json", {
        **accepted, "steps": [step for step in accepted["steps"] if step["op"] != "approve_expense"]})
    _write(agent / "attempt-2.json", accepted)
    (agent / "agent.py").write_text(AGENT, encoding="utf-8")
    floor = _read(SESSION / "contract-v5.json")["cases"][0]["acceptance"]
    _write(root / "session.contract.json", {
        "schema_version": 7, "experiment_id": experiment, "max_attempts": 2, "wall_seconds": 60.0,
        "adapter": {"policy_id": "walk-agent", "parameters": {"model": None}},
        "cases": [{"case_id": "walk", "role": "required", "inputs": [_bound(root, "input/pre.pop.yaml")],
                   "acceptance": floor,
                   "verify": {"command": "transition", "model": _bound(root, "model.orm.yaml"),
                              "pre": "input/pre.pop.yaml", "steps": "steps.json", "post": None}}]})
    policy = _write(tmp_path / "walk.policy.json", {
        "schema_version": 1, "policy_id": "walk-agent", "kind": "command", "executable": sys.executable,
        "argv": [str(agent / "agent.py")], "version_argv": [str(agent / "agent.py"), "--version"],
        "prompt_transport": "stdin", "environment_allowlist": sorted({"PATH", "HOME"} & set(os.environ))})
    return root, policy, accepted, agent


def test_session_keeps_a_denied_walk_and_replays_the_accepted_retry(tmp_path: Path) -> None:
    from gnd.exp.session_contract import DataDrivenContract, SessionContractError
    from gnd.exp.session_replay import reconstruct
    from gnd.exp.session_store import SessionStore

    root, policy, _, agent = _walk_session(tmp_path)
    ran = run_main(["exp", "run", str(root), "--adapter-policy", str(policy)])
    assert ran.returncode == 0, (ran.stdout + ran.stderr).decode()

    run = root / "runs/run-0001"
    assert _read(run / "result.json")["disposition"] == "accepted"
    feedback = _read(run / "attempts/0001/feedback.json")
    assert feedback["disposition"] == "retry"
    # The missing operation is named and its required binding is not.
    assert "approve_expense" in json.dumps(feedback)
    assert "P5_SECRET_APPROVER_271828" not in json.dumps(feedback)

    contract = DataDrivenContract.model_validate_json((root / "session.contract.json").read_bytes())
    state = reconstruct(SessionStore(run, run_id=run.name), contract, allow_terminal=True)
    assert state.next_attempt_index == 3

    # Replay binds the model by digest, so a changed model is refused before its rules are read.
    model = root / "model.orm.yaml"
    original = model.read_bytes()
    _write(model, _probe(YAML(typ="safe").load(original), "A"))
    with pytest.raises(SessionContractError, match="integrity") as refused:
        reconstruct(SessionStore(run, run_id=run.name), contract, allow_terminal=True)
    assert "session_rules" not in str(refused.value)
    model.write_bytes(original)

    denied = run / "attempts/0001/candidate/steps.json"
    denied.write_bytes((agent / "attempt-2.json").read_bytes())
    with pytest.raises(ValueError):
        reconstruct(SessionStore(run, run_id=run.name), contract, allow_terminal=True)


def test_step_finding_names_its_rule_but_not_its_source(tmp_path: Path) -> None:
    """The way back to the policy text is a join on operation and obligation ID."""
    document = _read(EXPENSE / "v2_expense.orm.yaml")
    document["fact_types"][0]["redact"] = True
    model = _write(tmp_path / "model.orm.json", document)
    walk = _steps(document, _read(WALK / "steps.json")["steps"][::-1])
    walk["model_digest"] = transition_model_identity(load_model(model))
    report = api.transition(str(model), str(WALK / "pre.pop.yaml"), walk)
    assert (report["schema_version"], report["exit_code"]) == (9, 1)
    step = report["transition"]["steps"][0]
    finding = step["verdicts"][0]
    assert (step["operation"], finding["obligation"]) == ("submit_expense_to_workday", "pre_approved")
    assert not {"source", "status", "provenance"} & set(finding)
    assert {"source", "status"} <= set(step["intermediate"]["verdicts"][0])
    # Both the message and the bindings of the protected fact type are withheld.
    assert finding["message"] == "[REDACTED INSTANCE DETAIL]"
    assert step["bindings"]["expense"]["redacted"] is True
    declared = next(op for op in document["operations"] if op["id"] == step["operation"])
    rule = next(rule for rule in declared["preconditions"] if rule["id"] == finding["obligation"])
    assert rule["provenance"]["user_quote"] == "Nothing reaches Workday before approval."


def test_a_finding_about_an_effect_has_no_rule_id() -> None:
    """The join back to a rule covers preconditions and dynamic rules only."""
    document = _read(EXPENSE / "v2_expense.orm.yaml")
    walk = _steps(document, [{"op": "clear_tags", "bindings": {"expense": 44}}])
    report = api.transition(str(EXPENSE / "v2_expense.orm.yaml"), str(WALK / "pre.pop.yaml"), walk)
    findings = report["transition"]["steps"][0]["verdicts"]
    assert [(row["kind"], row["locator"], row["obligation"]) for row in findings] == [
        ("retract-target", "$.steps[1].effects[0].retract", None)]


PUBLIC_NAMES = {
    "coverage": "gnd coverage", "verbalize-model": "gnd verbalize model", "extract": "gnd extract",
    "compose": "gnd compose", "validate": "gnd validate", "validate-trace": "gnd validate --trace",
    "check-snapshot": "gnd check on one population", "check-audit": "gnd check --pre --steps", "check-plan": "gnd check --pre --steps",
    "verify": "gnd verify", "verbalize-population": "gnd verbalize population", "why-not": "gnd why-not",
    "diff": "gnd diff", "export-pyrel": "gnd export pyrel", "export-pyrel-rules-duckdb": "gnd export pyrel --rules duckdb",
    "export-pyrel-rules-lqp": "gnd export pyrel --rules lqp", "export-souffle": "gnd export souffle",
    "export-lean": "gnd export lean", "export-lean-operation-free": "gnd export lean", "export-ossie": "gnd export ossie",
    "export-ilp": "gnd export ilp", "codegen": "gnd codegen", "conformance": "gnd conformance", "synth": "gnd synth"}


def _published_table() -> list[list[str]]:
    page = (REPO_ROOT / "docs/reference/trace-compatibility.md").read_text(encoding="utf-8").splitlines()
    start = page.index("## What each tool does")
    end = next(n for n in range(start + 1, len(page)) if page[n].startswith("#"))
    rows = [[cell.strip() for cell in line.strip().strip("|").split("|")] for line in page[start:end]
            if line.lstrip().startswith("|")]
    assert rows[0] == ["Tool", "Walks and operations", "Trace rules"]
    return rows[2:]


def test_public_table_agrees_with_the_observed_rows() -> None:
    """The page repeats the fixture's table word for word, and that table fits what each row does."""
    table = TABLE["public_table"]
    assert _published_table() == table
    names = [name for tool, _, _ in table for name in ([part.strip().strip("`") for part in tool.split(",")]
                                                      if " on one" not in tool else ["gnd check on one population"])]
    assert len(names) == len(set(names))
    published = {}
    for (tool, today, unknown) in table:
        for name in ([tool.replace("`", "")] if " on one" in tool else [part.strip().strip("`") for part in tool.split(",")]):
            published[name] = (today, unknown)
    assert sorted(PUBLIC_NAMES) == sorted(row["id"] for row in CONSUMERS)
    for row in CONSUMERS:
        today, unknown = published[PUBLIC_NAMES[row["id"]]]
        exits = {row[variant][0] for variant in ("A", "B") if row[variant] is not None}
        supported = row["id"] in ("validate", "validate-trace", "check-snapshot", "check-audit", "check-plan")
        assert (unknown == "Refused") is not supported
        assert exits == {3}
        if row.get("silent") and row["id"] not in ("diff", "conformance"):
            assert "without saying so" in today
        if row.get("drops_rules"):
            assert "leave out their preconditions" in today


def test_every_excluded_consumer_and_gap_has_a_pending_expectation() -> None:
    pending = _read(FIXTURES / "trace-compatibility/v1/pending.json")
    must_support = {"validate", "validate-trace", "check-snapshot", "check-audit", "check-plan"}
    in_process = ["coverage-transition", "evolve-preview", "exp-run", "session-replay", "check-operations-result", "plan-apps"]
    assert [row["consumer"] for row in pending["refusals"]] == [
        row["id"] for row in CONSUMERS if row["id"] not in must_support] + in_process
    contract = (REPO_ROOT / "docs/reference/trace-compatibility.md").read_text(encoding="utf-8")
    assert all(name in contract for name in ("gnd coverage --transition", "gnd evolve", "gnd exp run", "check_operations_result"))
    assert [row["gap"] for row in pending["gaps"]] == ["G2", "G3", "G4", "G5", "G6"]
    for row in pending["refusals"] + pending["gaps"]:
        assert row["status"] in ("pending", "done")
        if row["status"] == "done":
            path, name = row["target_test"].split("[")[0].split("::")
            assert f"def {name}(" in (REPO_ROOT / path).read_text(encoding="utf-8")
        assert row["owner"] in ("trace-audit", "runtime-monitor", "trace-repair-feedback")
        assert re.fullmatch(r"tests/test_\w+\.py::test_\w+(\[[\w-]+\])?", row["target_test"])
    # Four refusals are a single reason code, so they name the cause and not the rule.
    assert {row["consumer"] for row in pending["refusals"] if not row["names_the_rule"]} == {
        "why-not", "export-souffle", "export-lean", "export-lean-operation-free"}


def test_pyrel_export_of_an_include_root_does_refuse(request: pytest.FixtureRequest, tmp_path: Path) -> None:
    """An include root is checked while it is flattened, on a path of its own."""
    root = request.getfixturevalue("case") / "extraction.orm.json"
    assert run_main(["export", "pyrel", str(root), "--out", str(tmp_path / "clean.py")]).returncode == 0
    _write(root, _probe(_read(root), "A"))
    refused = run_main(["export", "pyrel", str(root), "--out", str(tmp_path / "unknown.py")])
    assert refused.returncode == 3
    assert b"session_rules" in refused.stdout + refused.stderr


def test_pyrel_export_of_an_unattended_model_does_refuse(tmp_path: Path) -> None:
    """A model that an unattended run wrote is checked like any other."""
    document, _ = _base("small")
    document["source"]["mode"] = "unattended"
    refused = run_main(["export", "pyrel", str(_write(tmp_path / "model.orm.json", _probe(document, "A"))),
                        "--out", str(tmp_path / "out.py")])
    assert refused.returncode == 3
    assert b"session_rules" in refused.stdout + refused.stderr


@pytest.mark.parametrize("variant", ["A", "B"])
def test_exp_run_refuses_an_unknown_rule_before_any_agent_starts(variant: str, tmp_path: Path) -> None:
    root, policy, _, agent = _walk_session(tmp_path, variant)
    ran = run_main(["exp", "run", str(root), "--adapter-policy", str(policy)])
    assert ran.returncode == 3
    assert b"session_rules" in ran.stdout + ran.stderr
    assert not (agent / "attempts").exists()


@pytest.mark.parametrize("variant", ["control", "A", "B"])
def test_evolve_preview_on_an_unknown_rule(variant: str, tmp_path: Path) -> None:
    """Adding an operation is allowed. On a model with an unknown rule the preview is refused."""
    import test_model_v2 as v2

    from gnd.evolve import ElementLocator, EvolutionOperation, EvolutionOperationKind

    document = json.loads(json.dumps(v2._operations_doc(), default=str))
    before = json.dumps(_probe(document, variant))
    candidate = _probe(document, variant)
    candidate["operations"].append(copy.deepcopy(v2.NEW_OPERATION))
    proposal, _ = v2._proposal(before, candidate, (EvolutionOperation(
        operation_id="add", kind=EvolutionOperationKind.ADD, before=None, after=copy.deepcopy(v2.NEW_OPERATION),
        locator=ElementLocator(collection="operations", element_id="close_work_item")),))
    (tmp_path / "records").mkdir()
    (tmp_path / "model.orm.yaml").write_text(before, encoding="utf-8")
    _write(tmp_path / "proposal.json", proposal.model_dump(mode="json"))
    result = run_main(["evolve", "preview", str(tmp_path / "model.orm.yaml"), str(tmp_path / "proposal.json"),
                       "--workspace", str(tmp_path), "--records", str(tmp_path / "records"),
                       "--out", str(tmp_path / "preview.json")])
    printed = (result.stdout + result.stderr).decode()
    assert (result.returncode == 0) is (variant == "control"), printed
    assert (tmp_path / "preview.json").exists() is (variant == "control")
    assert ("session_rules" in printed) is (variant != "control"), printed


@pytest.mark.parametrize("variant", ["control", "A", "B"])
def test_coverage_with_an_accepted_walk_report_on_an_unknown_rule(variant: str, tmp_path: Path) -> None:
    """Run with a version 3 report, which coverage accepts, so the refusal is about the rule."""
    folder = FIXTURES / "coverage/refused"
    document = json.loads(json.dumps(YAML(typ="safe").load(folder / "v2_worked_example.orm.yaml"), default=str))
    model = _write(tmp_path / "model.orm.json", _probe(document, variant))
    result = run_main(["coverage", str(model), "--transition", str(folder / "evidence/transition-refused.json")])
    assert result.returncode == (0 if variant == "control" else 3), result.stdout
    assert (b"session_rules" in result.stdout) is (variant != "control")


def test_receipts_and_sessions_take_only_a_loaded_model() -> None:
    """They cannot be handed a document, so an unknown rule never reaches them."""
    document, _ = _base("expense")
    _, pre = _expense()
    with pytest.raises(TypeError):
        api.check_with_receipt(_probe(document, "A"), pre)
    with pytest.raises((TypeError, AttributeError)):
        api.EvaluationSession(_probe(document, "A")).transition(pre, _read(WALK / "steps.json"))


def test_an_exported_program_does_not_notice_a_newer_model(tmp_path: Path) -> None:
    """The guide tells readers to replace old exports: the program holds its own model and asks for no other."""
    result, out = _run_row("export-pyrel", "control", tmp_path)
    assert result.returncode == 0
    usage = run_process([sys.executable, "-I", str(out), "--help"]).stdout.decode()
    assert "population" in usage
    assert "--model" not in usage
    assert "digest" not in usage
