"""What each existing GND consumer does with a walk and with a rule it does not know.

Expectations are observations of current behaviour, including its gaps. A repair
updates the row here and in the compatibility contract of milestone 20.
"""

from __future__ import annotations

import copy
import hashlib
import json
import os
import pickle
import sys
from pathlib import Path
from typing import Any

import pytest
from support.cli_runner import run_main
from support.repository import REPO_ROOT

from gnd import api
from gnd.model import load_model
from gnd.population import load_population, load_population_bytes
from gnd.transition import operations_digest, transition_model_identity

FIXTURES = REPO_ROOT / "tests/fixtures"
EXPENSE = FIXTURES / "public-transition-trace/expense"
WALK = EXPENSE / "walks/clean-walk"
DERIVED = FIXTURES / "compiled-snapshot"
SESSION = FIXTURES / "public-walk-floor/session"
TABLE = json.loads((FIXTURES / "trace-compatibility/consumers.json").read_text(encoding="utf-8"))
CONSUMERS = TABLE["consumers"]
UNKNOWN = {"trace_rules": [{"id": "read_before_cancel"}]}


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
    values = {"model": model, "pre": population, "post": WALK / "post.pop.yaml", "out": tmp_path / "out"}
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
    paths = sorted(out.rglob("*")) if out.is_dir() else [out]
    return "\n".join(p.read_text(encoding="utf-8") for p in paths if p.is_file())


CASES = [(row, variant) for row in CONSUMERS for variant in ("control", "A", "B") if row[variant] is not None]


@pytest.mark.parametrize(("row", "variant"), CASES, ids=[f"{row['id']}-{variant}" for row, variant in CASES])
def test_consumer_on_control_and_unknown_rule(row: dict, variant: str, tmp_path: Path) -> None:
    argv, out = _arguments(row, variant, tmp_path)
    result = run_main(argv)
    printed = (result.stdout + result.stderr).decode()
    code, text = row[variant]
    assert result.returncode == code, printed
    assert text in printed
    if code == 0:
        produced = _produced(out) if out.exists() else ""
        assert row.get("contains", "") in produced
        if "omits" in row:
            # Silent about operations, or silent on the console and honest in a side file.
            assert row["omits"] not in printed.replace(str(tmp_path), "") + produced


def test_the_table_is_complete() -> None:
    names = [row["id"] for row in CONSUMERS]
    assert len(names) == len(set(names))
    assert {row["boundary"] for row in CONSUMERS} <= {f"B{n}" for n in range(1, 11)}
    # B is unreachable only on a control without operations.
    assert [row["id"] for row in CONSUMERS if row["B"] is None] == ["export-lean-operation-free"]


def test_exported_pyrel_program_carries_and_admits_the_unknown_rule() -> None:
    """The gap reaches the program itself: its own admission reads the key and says nothing."""
    from gnd.export.pyrel_runtime import admit_model

    control, _ = _base("expense")
    for variant in ("A", "B"):
        assert admit_model(_probe(control, variant)) is not None


def test_ossie_loss_report_names_the_omitted_operations(tmp_path: Path) -> None:
    row = next(row for row in CONSUMERS if row["id"] == "export-ossie")
    argv, out = _arguments(row, "control", tmp_path)
    assert run_main(argv).returncode == 0
    rows = _read(Path(f"{out}.loss"))["dispositions"]
    assert {"pointer": "/operations/0/id", "disposition": "extension", "reason": "gnd-source"} in rows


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


def test_diff_and_evolve_treat_a_changed_operation_differently(tmp_path: Path) -> None:
    """``gnd diff`` is silent; ``gnd evolve`` refuses to publish the change."""
    import test_model_v2 as v2

    from gnd.evolve import (
        ElementLocator,
        EvolutionOperation,
        EvolutionOperationKind,
        EvolutionOperationsGatedError,
    )

    row = next(row for row in CONSUMERS if row["id"] == "diff")
    argv, _ = _arguments(row, "control", tmp_path)
    printed = run_main([*argv, "--format", "json"]).stdout.decode()
    assert "operation" not in printed
    assert "pre_permitted" not in printed

    before_text = v2.OPERATIONS_MODEL.read_text(encoding="utf-8")
    candidate = v2._operations_doc()
    before = copy.deepcopy(candidate["operations"][0])
    candidate["operations"][0]["reading"] = before["reading"] + " again"
    proposal, _ = v2._proposal(before_text, candidate, (EvolutionOperation(
        operation_id="edit", kind=EvolutionOperationKind.MODIFY, before=before, after=candidate["operations"][0],
        locator=ElementLocator(collection="operations", element_id=before["id"])),))
    with pytest.raises(EvolutionOperationsGatedError, match="modifies, renames or deletes"):
        v2._service(tmp_path / "ws", before_text).preview(proposal)


@pytest.mark.parametrize("post", [WALK / "post.pop.yaml", None], ids=["audit", "plan"])
def test_coverage_refuses_the_walk_reports_check_writes(post: Path | None, tmp_path: Path) -> None:
    model = EXPENSE / "v2_expense.orm.yaml"
    _, printed = _cli_walk(model, WALK / "steps.json", *(() if post is None else ("--post", str(post))))
    report = _write(tmp_path / "report.json", printed)
    result = run_main(["coverage", str(model), "--transition", str(report)])
    assert result.returncode == 3
    assert b"transition evidence requires 3" in result.stdout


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
    text = (WALK / "pre.pop.yaml").read_text(encoding="utf-8").replace('"travel"', '"hotel"')
    stale = load_population_bytes(text.encode(), source="stale.pop.yaml", model=model)
    with pytest.raises(api.ReceiptRefused) as refused:
        api.transition(model, stale, steps, pre_receipt=receipt)
    assert refused.value.reason == "population-changed"
    with pytest.raises(TypeError):
        pickle.dumps(receipt)
    with pytest.raises(TypeError):
        pickle.dumps(api.EvaluationSession(model))


def test_prepared_operation_checks_by_backend(tmp_path: Path) -> None:
    model_path = _write(tmp_path / "model.orm.json", TABLE["small_model"])
    population = _write(tmp_path / "population.json", TABLE["small_population"])
    model = load_model(model_path)
    steps = {"steps_schema": 1, "model": "small", "model_digest": transition_model_identity(model),
             "operations_digest": operations_digest(model.operations),
             "steps": [{"op": "record", "bindings": {"x": "a"}}]}
    locator = "$.steps[1].preconditions[id=pre_permitted]"
    results = {}
    # Any executable gets Souffle past its runtime check. The operation request refuses before running it.
    for backend, options in (("python", {}), ("duckdb", {}), ("souffle", {"backend_runtime": sys.executable})):
        with api.prepare_derivations(model_path, population, backend=backend, **options) as snapshot:
            results[backend] = snapshot.check_operations_result(steps, locators=[locator])
    assert [(row["locator"], row["verdict"]) for row in results["python"]["verdicts"]] == [(locator, "pass")]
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


def test_session_keeps_a_denied_walk_and_replays_the_accepted_retry(tmp_path: Path) -> None:
    from gnd.exp.session_contract import DataDrivenContract
    from gnd.exp.session_replay import reconstruct
    from gnd.exp.session_store import SessionStore

    experiment = "EXP-920-trace-walk"
    assert run_main(["exp", "init", experiment, "--out", str(tmp_path), "--kind", "data-driven",
                     "--question", "Q1=Is a denied walk retained?"]).returncode == 0
    root, agent = tmp_path / experiment, tmp_path / "agent"
    for directory in (root / "input", root / "candidate", agent):
        directory.mkdir()
    (root / "model.orm.yaml").write_bytes((SESSION / "model.orm.yaml").read_bytes())
    (root / "input/pre.pop.yaml").write_bytes((SESSION / "input/pre.pop.yaml").read_bytes())
    accepted = _read(SESSION / "candidate/steps.json")
    # The first proposal submits without the approval that the walk floor requires.
    _write(agent / "attempt-1.json", {**accepted, "steps": accepted["steps"][1:]})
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
