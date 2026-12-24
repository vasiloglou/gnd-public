"""The runtime gate with the REAL checker of trace rules (part 1b).

The expected decisions were committed before any checker ran on them.
"""
from __future__ import annotations

import json
from pathlib import Path

import gate_airline
import gate_model
import pytest
from gate_scenarios import SCENARIOS, Run

from gnd import gate

FIXTURES = Path(__file__).parent / "fixtures"
POLICY_CALLS = json.loads((FIXTURES / "runtime_gate/scenarios.json").read_text(encoding="utf-8"))["policy_calls"]["rows"]

CASES = [(name, mode) for name, row in SCENARIOS.items() for mode in row.get("modes", ["threads"])]


@pytest.mark.parametrize(("name", "mode"), CASES)
def test_scenario(tmp_path, name, mode):
    Run(SCENARIOS[name], tmp_path, "real", mode=mode).play()


def test_a_compliant_session_may_have_an_exit_code_that_is_not_zero(tmp_path):
    """A state rule over a computed relation has nothing to judge before the first cancellation."""
    run = Run(SCENARIOS["compliant_session_exits_four"], tmp_path, "real")
    run.play()
    log = run.gate.log()
    assert run.gate._checker.judge(log, None, 1_000_000)["exit_code"] != 0


AIRLINE = json.loads((FIXTURES / "trace_policy/cases.json").read_text(encoding="utf-8"))
AIRLINE_CASES = {row["id"]: {**AIRLINE["base"], **row["facts"]} for row in AIRLINE["cases"]}
AIRLINE_ROWS = {f"{row['case']}-{row['call']}-{row['step']}": row for row in POLICY_CALLS}
# Rows that the gate lets through, because every rule that decides them is in ``gate_airline.UNSUPPORTED``.
MISSED = {
    "a01_late-transfer-130", "a02_25_hours-cancel-110", "a02_insured_uncovered-cancel-110", "a10_one_cent_over-book-70",
    "a10_methods_incomplete-book-70", "a09_payments_incomplete-book-70", "a12_four-book-70",
    "a22_transfer_first-transfer-25", "a24_unknown_flight-flight_status-60", "policy_upgraded-cancel-110",
    "policy_flown_since-cancel-110", "policy_flown_then_replaced-cancel-110"}
# Allowed as labelled, but only because no rule that can be expressed applies. This is not agreement.
NO_EXPRESSED_RULE = {"all_hold-certificate-120", "all_hold-transfer-130", "all_hold-flight_status-60"}


def test_every_airline_rule_is_expressed_or_has_a_reason():
    expressed = {rule["id"] for rule in gate_airline.RULES}
    missing = [name for names in gate_airline.UNSUPPORTED.values() for name in names]
    model = json.loads((FIXTURES / "trace_policy/model.orm.json").read_text(encoding="utf-8"))
    assert sorted([*expressed, *missing]) == sorted(rule["id"] for rule in model["constraints"])


@pytest.mark.parametrize("name", AIRLINE_ROWS)
def test_airline_call(tmp_path, name):
    row = AIRLINE_ROWS[name]
    calls, itineraries = gate_airline.history(AIRLINE_CASES[row["case"]])
    policy, facts = gate_model.load(tmp_path / "files", *gate_airline.documents(itineraries))
    opened = gate.Gate.open(tmp_path / "S1", policy, facts, session="S1", settings=gate.GateSettings())
    ran = []
    for number, (step, relation, op, arguments, answer) in enumerate(calls):
        if step == row["step"]:
            break
        call = {"call_id": f"c{number}", "op": op, "bindings": arguments}
        decision = opened.preview(call)
        labelled = AIRLINE_ROWS.get(f"{row['case']}-{relation}-{step}", {"decision": "allow"})
        assert decision.decision == labelled["decision"], (step, decision)
        if decision.permit is None:
            continue
        opened.dispatch(decision.permit, call, lambda _call, answer=answer: ran.append(1) or answer)
    assert relation == row["call"]
    decision = opened.preview({"call_id": "last", "op": op, "bindings": arguments})
    expressed = {rule["id"] for rule in gate_airline.RULES}
    assert (name in MISSED) == (row["decision"] != "allow" and not expressed & set(row["rules"]))
    if name in MISSED:
        assert decision.decision == "allow"
        return
    assert decision.decision == row["decision"], decision
    assert (name in NO_EXPRESSED_RULE) == (decision.reason == "no-rule-applies")
    if row["decision"] != "allow":
        assert set(decision.rules) == expressed & set(row["rules"])
