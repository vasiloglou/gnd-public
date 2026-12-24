"""Trace rules (milestone 21, phase 2): rules over several calls of one session.

``rule-labels.json`` is the answer key. It was committed before the evaluator existed."""
from __future__ import annotations

import json

import pytest
import test_trace_audit as audit
from test_trace_audit import desk, valid, write  # noqa: F401 -- desk is a fixture

from gnd import api
from gnd.cli import main
from gnd.model._trace import trace_rules_digest
from gnd.trace import TraceSession, check_trace, load_trace_model, load_trace_population

KEY = json.loads((audit.FIXTURES / "rule-cases.json").read_text())
LABELS = json.loads((audit.FIXTURES / "rule-labels.json").read_text())["labels"]
CASES = {row["id"]: row for row in KEY["cases"]}
FIELDS = ("rule", "about", "verdict", "judged_at", "reason_code", "cause", "resolved_by", "evidence", "missing")
KINDS = {name: rule["type"] for name, rule in KEY["rules"].items()}


@pytest.fixture(scope="module")
def ruled(desk, tmp_path_factory):  # noqa: F811
    """For a case: the model file with its rules, the loaded policy, the population file and the log."""
    root = tmp_path_factory.mktemp("ruled")
    made = {}

    def of(case):
        names = tuple(case["rules"])
        if names not in made:
            rules = [KEY["rules"][name] for name in names]
            path = write(root / f"{'-'.join(names)}.orm.json", {**audit.CASES["model"], "trace_rules": rules})
            made[names] = path, load_trace_model(path), trace_rules_digest(rules)
        path, policy, digest = made[names]
        log = {**desk["header"], "trace_rules_digest": digest, "history": case.get("history", "complete"),
               "events": case["events"]}
        return path, policy, desk["populations"][case.get("population", "booked")], log
    return of


def found(rows):
    """Findings without their text, and pending entries without the type, as the key has them."""
    for row in rows["pending"]:
        assert row["type"] == KINDS[row["rule"]]
    return ([{key: row[key] for key in FIELDS} for row in rows["findings"]],
            [{key: row[key] for key in ("rule", "about", "reason")} for row in rows["pending"]])


def wanted(label):
    return label["findings"], label["pending"]


def accounted(rows, case):
    """Every rule appears once for every call."""
    calls = [event["call_id"] for event in case["events"] if event["event"] == "call"]
    calls += [case["proposed"]["call_id"]] if "proposed" in case else []
    seen = [(row["about"], row["rule"]) for key in ("findings", "pending") for row in rows[key]]
    seen += [(row["about"], rule) for row in rows["not_applicable"] for rule in row["rules"]]
    assert sorted(seen) == sorted((call, rule) for call in calls for rule in case["rules"])


@pytest.mark.parametrize("name", sorted(CASES))
def test_report_matches_the_key(ruled, name):
    case, label = CASES[name], LABELS[name]
    model, policy, pre, log = ruled(case)
    report = valid(api.transition(model, pre, log, proposed=case.get("proposed")))
    assert found(report["trace"]) == wanted(label)
    assert report["exit_code"] == label["exit"]
    accounted(report["trace"], case)
    alone = check_trace(policy, load_trace_population(policy, pre), log, proposed=case.get("proposed"))
    rows = ("findings", "pending", "not_applicable")
    assert {key: alone["trace"][key] for key in rows} == {key: report["trace"][key] for key in rows}


@pytest.mark.parametrize("name", sorted(CASES))
def test_command_matches_the_key(ruled, tmp_path, capsys, name):
    case, label = CASES[name], LABELS[name]
    if "proposed" in case:
        pytest.skip("the command has no proposed call")
    model, _, pre, log = ruled(case)
    steps = write(tmp_path / "log.json", log)
    argv = ["check", str(model), "--pre", str(pre), "--steps", str(steps)]
    assert main([*argv, "--format", "json"]) == label["exit"]
    assert found(valid(json.loads(capsys.readouterr().out))["trace"]) == wanted(label)
    assert main(argv) == label["exit"]
    text = capsys.readouterr().out
    assert all(f"{row['verdict'].upper()} {row['rule']} at {row['about']}" in text for row in label["findings"])
    assert text.count("  PENDING ") == len(label["pending"])


@pytest.mark.parametrize("name", sorted(CASES))
def test_session_matches_the_key(ruled, name):
    """Event by event, with a preview before every call."""
    case, label = CASES[name], LABELS[name]
    _, policy, pre, log = ruled(case)
    session = TraceSession(policy, load_trace_population(policy, pre), session_id="s-1",
                           history=log["history"])
    rows = {"findings": [], "pending": [], "not_applicable": []}
    for event in case["events"]:
        if event["event"] == "call":
            before = session.preview({key: event[key] for key in ("call_id", "op", "bindings")})
        fresh = session.record(event)
        if event["event"] == "call":
            assert fresh == before  # looking first changes nothing, and gives the same answer
        rows["findings"] += fresh["findings"]
        rows["not_applicable"] += fresh["not_applicable"]
    rows["pending"] = session.pending
    if "proposed" in case:
        extra = session.preview(case["proposed"])
        rows = {key: rows[key] + extra[key] for key in rows}
    assert sorted(found(rows)[0], key=str) == sorted(label["findings"], key=str)
    assert found(rows)[1] == label["pending"]
    accounted(rows, case)
