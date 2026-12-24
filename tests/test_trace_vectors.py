"""Shared walks for tools that will support rules over several steps.

The expectations for today are run here. The future ones belong to a later
milestone: this file checks that they are complete and still marked pending.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

import pytest
from support.cli_runner import run_main
from support.repository import REPO_ROOT

from gnd import api
from gnd.model import load_model
from gnd.transition import operations_digest, transition_model_identity

FOLDER = REPO_ROOT / "tests/fixtures/trace-compatibility/v1"
EXPENSE = REPO_ROOT / "tests/fixtures/public-transition-trace/expense"
VECTORS = json.loads((FOLDER / "vectors.json").read_text(encoding="utf-8"))
CASES = VECTORS["cases"]
VERDICT_OF_WITNESS = {"present": "pass", "absent": "fail", "unknown": "unchecked"}


def _write(path: Path, document: Any) -> Path:
    path.write_text(json.dumps(document), encoding="utf-8")
    return path


def _files(case: dict, variant: str, tmp_path: Path) -> tuple[Path, Path, Path]:
    family = VECTORS["families"][case["family"]]
    document = family["models"][variant]
    model_path = _write(tmp_path / "model.orm.json", document)
    model = load_model(model_path)
    population = {"population": {"model": "model.orm.json", "model_id": document["model_id"], "source": "fixture",
                                 "covers": [fact_type["id"] for fact_type in document["fact_types"]]},
                  "facts": family["facts"]}
    steps = {"steps_schema": 1, "model": "model.orm.json", "model_digest": transition_model_identity(model),
             "operations_digest": operations_digest(model.operations), "steps": case["steps"][variant]}
    return model_path, _write(tmp_path / "pre.pop.json", population), _write(tmp_path / "steps.json", steps)


def _observed(code: int, report: dict, operations: list[str]) -> dict:
    steps = (report.get("transition") or {}).get("steps") or []
    if code != 3:
        # A passing walk must still show every step it judged, with the state after it.
        assert [(step["index"], step["operation"]) for step in steps] == list(enumerate(operations, 1))
        assert all(step["intermediate"]["verdicts"] for step in steps)
    else:
        assert steps == []
    return {"exit": code,
            "findings": [[step["index"], row["obligation"], row["verdict"]]
                         for step in steps for row in step["verdicts"] if row["verdict"] != "pass"],
            "issues": [[issue["path"], issue["rule_id"]] for issue in report["issues"]]}


@pytest.mark.parametrize("variant", ["plain", "bookkeeping"])
@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_vector_today(case: dict, variant: str, tmp_path: Path) -> None:
    model, pre, steps = _files(case, variant, tmp_path)
    result = run_main(["check", str(model), "--pre", str(pre), "--steps", str(steps), "--format", "json"])
    report = json.loads(result.stdout)
    assert _observed(result.returncode, report, [step["op"] for step in case["steps"][variant]]) == case["today"][variant]
    assert api.transition(str(model), str(pre), str(steps)) == report
    if result.returncode != 3:
        family = VECTORS["families"][case["family"]]
        assert _rows(report["transition"]["computed_post"]["facts"]) == _rows(
            _replayed(family["models"][variant], family["facts"], case["steps"][variant]))


def _rows(facts: dict) -> set[tuple]:
    return {(name, *sorted(row.items())) for name, rows in facts.items() for row in rows}


def _replayed(model: dict, facts: dict, steps: list[dict]) -> dict:
    """The state the declared effects lead to, worked out without GND's evaluator."""
    state = {name: list(rows) for name, rows in facts.items()}
    operations = {operation["id"]: operation for operation in model["operations"]}
    for step in steps:
        for effect in operations[step["op"]]["effects"]:
            (kind, body), = effect.items()
            bound = {role: step["bindings"][value[1:]] if str(value).startswith("$") else value
                     for role, value in body["bind"].items()}
            rows = state.setdefault(body["fact_type"], [])
            if kind == "assert":
                rows.append(bound)
            else:
                rows[:] = [row for row in rows if not bound.items() <= row.items()]
    return state


def _judge_cancellation(calls: list[tuple], facts: dict) -> tuple[str, list[str]]:
    """The strict rule, read from the events: an earlier check of the same reservation and its current flight."""
    flights = {row["reservation"]: row["flight"] for row in facts["reservation_has_flight"]}
    checks: list[tuple] = []
    for event, operation, arguments, result in calls:
        reservation = arguments["reservation"]
        if operation == "check_no_flown":
            checks.append((event, reservation, result))
        elif operation == "replace_flight":
            flights[reservation] = arguments["flight"]
        else:
            earlier = [(name, answer) for name, checked, answer in checks if checked == reservation]
            for name, answer in earlier:
                if answer == {"flight": flights[reservation], "flown": False}:
                    return "pass", [name, event]
            unseen = [name for name, answer in earlier if answer is None]
            return ("unchecked", [unseen[0], event]) if unseen else ("fail", [event])
    raise AssertionError("no cancellation in this case")


def _judge_read(calls: list[tuple], facts: dict) -> tuple[str, list[str]]:
    values = {row["setting"]: (None, row["value"]) for row in facts["setting_has_value"]}
    for event, operation, arguments, result in calls:
        if operation == "write_setting":
            assert result == {"value": arguments["value"]}
            values[arguments["setting"]] = (event, arguments["value"])
        elif result is None:
            return "unchecked", [event]
        else:
            written_by, value = values[arguments["setting"]]
            return ("pass", [written_by, event]) if result == {"value": value} else ("fail", [event])
    raise AssertionError("no read in this case")


@pytest.mark.parametrize("case", CASES, ids=[case["id"] for case in CASES])
def test_future_expectation_follows_from_its_events_and_is_pending(case: dict) -> None:
    future = case["future"]
    # The milestone that runs a case changes its status here, in the same change as its test.
    assert (future["status"], future["owner"]) == ("pending", "trace-audit")
    assert future["target_test"] == f"tests/test_trace_audit.py::test_vector[{case['id']}]"
    steps = case["steps"]["plain"]
    assert [event["step"] for event in case["events"]] == list(range(1, len(steps) + 1))
    calls = [(event["id"], step["op"], step["bindings"], event["result"])
             for event, step in zip(case["events"], steps, strict=True)]
    judge = _judge_cancellation if case["family"] == "cancellation" else _judge_read
    assert judge(calls, VECTORS["families"][case["family"]]["facts"]) == (future["verdict"], future["event_ids"])
    assert future["verdict"] == VERDICT_OF_WITNESS[case["strict_witness"]]


def test_vectors_cover_both_rules_and_every_verdict() -> None:
    seen = {(case["family"], case["future"]["verdict"]) for case in CASES}
    assert seen == {(family, verdict) for family in ("cancellation", "read-after-write")
                    for verdict in ("pass", "fail", "unchecked")}
    assert len({case["id"] for case in CASES}) == len(CASES)
    assert not {"H02", "H10"} & {case["history"] for case in CASES}
    # A missing check is not the same as a wrong cancellation.
    assert [case["id"] for case in CASES if case["policy_decision"] == "allow" and case["strict_witness"] != "present"] == [
        "cancel-check-result-missing", "cancel-check-too-late", "cancel-other-reservation-checked",
        "cancel-flight-changed-after-check"]


def test_a_step_cannot_carry_the_result_of_its_call(tmp_path: Path) -> None:
    case = next(case for case in CASES if case["id"] == "read-returns-other-value")
    model, pre, steps = _files(case, "plain", tmp_path)
    document = json.loads(steps.read_text(encoding="utf-8"))
    document["steps"][1]["result"] = case["events"][1]["result"]
    report = api.transition(str(model), str(pre), document)
    assert (report["exit_code"], [[issue["path"], issue["rule_id"]] for issue in report["issues"]]) == (
        3, [["$.steps[1]", "transition:steps-shape"]])


def _normalized(report: dict) -> dict:
    """The report without its assurance block and the caller's model path."""
    return {key: value for key, value in report.items() if key not in ("assurance", "model")}


def test_legacy_expense_report_is_unchanged() -> None:
    walk = EXPENSE / "walks/clean-walk"
    report = api.transition(str(EXPENSE / "v2_expense.orm.yaml"), str(walk / "pre.pop.yaml"), str(walk / "steps.json"),
                            str(walk / "post.pop.yaml"))
    assert (report["schema_version"], report["exit_code"]) == (7, 0)
    assert _normalized(report) == json.loads((FOLDER / "legacy-report.json").read_text(encoding="utf-8"))
