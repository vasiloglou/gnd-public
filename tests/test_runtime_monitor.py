"""The runtime gate with the REAL checker of trace rules (part 1b).

The expected decisions were committed before any checker ran on them.
"""
from __future__ import annotations

import copy
import hashlib
import json
from pathlib import Path

import gate_airline
import gate_double
import gate_model
import pytest
from gate_scenarios import SCENARIOS, Run
from gate_scenarios import checker as checker_of

from gnd import cli, gate, gate_checker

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


def recorded(monkeypatch, checker):
    """Every report that ``checker`` gives from now on in this process: (log, proposed call, report)."""
    rows, real = [], checker.judge

    def judge(self, log, proposed, max_work):
        report = real(self, log, proposed, max_work)
        rows.append(copy.deepcopy((log, proposed, report)))
        return report
    monkeypatch.setattr(checker, "judge", judge)
    return rows


def about(report, call_id):
    """What a report says about one call that is fixed when the call is sent."""
    row = next(row for row in report["trace"]["calls"] if row["call_id"] == call_id)
    found = [finding for finding in report["trace"]["findings"]
             if finding["about"] == call_id and finding["type"] == "requires-earlier"]
    step = row["step"] and report["report"]["transition"]["steps"][row["step"] - 1]["verdicts"]
    return found, step


# In each of these another process judged one call. Its report is not seen here.
JUDGED_ELSEWHERE = {
    "race_for_one_permit-processes", "race_between_two_calls-processes", "crash_before_tool-threads",
    "crash_after_tool-threads", "crash_after_naming_the_call-threads", "crash_while_writing_the_outcome-threads",
    "crash_after_naming_the_outcome-threads"}


@pytest.mark.parametrize(("name", "mode"), CASES)
def test_gnd_check_on_the_exported_log_finds_the_same(tmp_path, monkeypatch, capsys, name, mode):
    """``gnd check`` on every prefix of the log agrees with what the gate acted on."""
    rows = recorded(monkeypatch, gate_checker.Checker)
    run = Run(SCENARIOS[name], tmp_path, "real", mode=mode)
    run.play()
    if run.gate is None:
        return
    model, facts = gate_model.documents(run.scenario.get("extra_rules", []), covered=run.desk.covered)
    paths = [tmp_path / part for part in ("model.orm.json", "pre.pop.json", "log.json")]
    paths[0].write_text(json.dumps(model), encoding="utf-8")
    paths[1].write_text(json.dumps(facts), encoding="utf-8")
    log, offline = {**run.gate._header, "events": run.history()}, []
    for length in range(len(log["events"]) + 1):
        paths[2].write_text(json.dumps({**log, "events": log["events"][:length]}), encoding="utf-8")
        code = cli.main(["check", str(paths[0]), "--pre", str(paths[1]), "--steps", str(paths[2]), "--format", "json"])
        report = json.loads(capsys.readouterr().out)
        assert code == report["exit_code"] != 3, report["issues"]
        offline.append(report)
    judged = {}
    for given, proposed, report in rows:
        length = len(given["events"])
        if given != {**log, "events": log["events"][:length]}:
            continue  # another session, or a session with other facts
        if proposed is None:
            assert json.loads(json.dumps(report["trace"])) == offline[length]["trace"]
        elif report["trace"] is not None:
            judged[proposed["call_id"], json.dumps(proposed, sort_keys=True), length] = json.loads(json.dumps(report))
    compared = set()
    for position, event in enumerate(log["events"]):
        key = event["event"] == "call" and (event["call_id"], json.dumps(
            {part: event[part] for part in ("call_id", "op", "bindings")}, sort_keys=True), position)
        if not key or key not in judged:
            continue
        found, step = about(judged[key], event["call_id"])
        for report in offline[position + 1:]:
            later, replayed = about(report, event["call_id"])
            assert later == found
            assert replayed in (None, step)
            compared.add(event["call_id"])
    sent = {event["call_id"] for event in log["events"] if event["event"] == "call"}
    assert len(sent - compared) == (f"{name}-{mode}" in JUDGED_ELSEWHERE)


def summary(report, call_id):
    """What the gate reads from a report about one call: refusals, and every rule or step entry that is not quiet."""
    if report["trace"] is None:
        return "refused"
    trace = report["trace"]
    rows = {(row["rule"], row["verdict"]) for row in trace["findings"] if row["about"] == call_id}
    rows |= {(row["rule"], "pending") for row in trace["pending"] if row["about"] == call_id}
    row = next(row for row in trace["calls"] if row["call_id"] == call_id)
    entries = report["report"]["transition"]["steps"][row["step"] - 1]["verdicts"] if row["step"] else []
    rows |= {(entry["kind"], entry["verdict"]) for entry in entries
             if entry["verdict"] not in ("pass", "vacuous") and entry["kind"] != "assert-redundant"}
    return rows, row["start_state"]


@pytest.mark.parametrize("name", SCENARIOS)
def test_the_double_reports_what_the_real_checker_reports(tmp_path, monkeypatch, name):
    """The prepared answers of part 1a, against the real reports for the same proposed calls."""
    found = {}
    for backend, checker in (("double", gate_double.CheckerDouble), ("real", gate_checker.Checker)):
        with monkeypatch.context() as patch, checker_of(backend):
            rows = recorded(patch, checker)
            Run(SCENARIOS[name], tmp_path / backend, backend).play()
        found[backend] = [(proposed, summary(report, proposed["call_id"])) for _, proposed, report in rows if proposed]
    if any("race" in step for step in SCENARIOS[name]["steps"]):
        found = {backend: sorted(rows, key=str) for backend, rows in found.items()}
    if name == "precondition_fails":
        # The double assumed that cancelling removes the status "booked". The policy removes any status,
        # so only the precondition fails. The decision is the same.
        prepared, _ = found["double"][-1][1]
        prepared.remove(("retract-target", "fail"))
    assert found["double"] == found["real"]


def test_a_check_at_the_default_limits_is_in_time(tmp_path, monkeypatch):
    """The slowest session that the defaults accept is decided. One call more is not even checked."""
    limits = gate.GateSettings()
    model, population = gate_model.documents(["must_be_booked", "not_cancelled_twice", "notice_should_come_first",
                                              "notice_after_cancel"])
    rows, given = population["facts"], sum(map(len, population["facts"].values()))
    rows["reservation_has_bags"] += [{"reservation": f"X{n}", "bags": n} for n in range(limits.max_facts - given)]
    opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")
    assert opened._checker.fact_count() == limits.max_facts
    for number in range(limits.max_calls - 1):  # written without the gate, which would check every one of them
        flight = {"flight": "F01"}
        read = number == limits.max_calls - 2
        opened._journal.append("call", event={
            "event": "call", "call_id": f"c{number}", "op": "check_no_flown" if read else "replace_flight",
            "bindings": {"reservation": "R01", **({} if read else flight)}})
        opened._journal.append("outcome", event={"event": "outcome", "call_id": f"c{number}", "status": "succeeded",
                                                 "result": {**flight, **({"flown": False} if read else {})}})
    call = {"call_id": "last", "op": "cancel_reservation", "bindings": {"reservation": "R01"}}
    rows, answer = recorded(monkeypatch, gate_checker.Checker), opened.preview(call)
    assert (answer.decision, answer.cause) == ("allow", None), answer
    report = rows[-1][2]
    step = next(row["step"] for row in report["trace"]["calls"] if row["call_id"] == "last")
    assert report["report"]["transition"]["steps"][step - 1]["operation"] == "cancel_reservation"
    assert opened.dispatch(answer.permit, call, lambda _call: {"status": "cancelled"}).recorded
    rows.clear()
    answer = opened.preview({**call, "call_id": "one more"})
    assert (answer.decision, answer.cause, rows) == ("undecided", "max_calls", [])

    rows = population["facts"]["reservation_has_bags"]
    rows.append({"reservation": "one more", "bags": 1})
    with pytest.raises(gate.GateError, match="max_facts"):
        gate.Gate.open(tmp_path / "S2", *gate_model.load(tmp_path / "files", model, population), session="S2")


RECORDED = json.loads((FIXTURES / "runtime_gate/recorded.json").read_text(encoding="utf-8"))
RECORDING = Path.home() / ".cache/gnd-public/tau2-results" / RECORDED["source"]["file"]


@pytest.fixture(scope="module")
def simulations():
    if not RECORDING.is_file():
        pytest.skip(f"the recorded τ²-bench sessions are not on this machine: {RECORDING.name}")
    data = RECORDING.read_bytes()
    assert hashlib.sha256(data).hexdigest() == RECORDED["source"]["sha256"]
    return json.loads(data)["simulations"]


def replay(simulation, folder):
    """Send every recorded call through the gate. A tool gives its recorded answer. Returns (operation, decision) pairs."""
    calls, itineraries = list(gate_airline.recorded_calls(simulation)), {}
    for op, arguments, result in calls:
        if op == "get_reservation_details" and result:
            itineraries.setdefault(arguments["reservation"], result["itinerary"])
    policy, facts = gate_model.load(folder / "files", *gate_airline.recorded_documents(itineraries))
    opened, found, ran = gate.Gate.open(folder / "S1", policy, facts, session="S1"), [], []
    for number, (op, arguments, result) in enumerate(calls):
        def tool(_call, op=op, result=result):
            ran.append(op)
            if result is None:
                raise gate.ToolRefused("the recording says so")
            return result or None
        call = {"call_id": f"c{number}", "op": op, "bindings": arguments}
        decision = opened.preview(call)
        found.append((op, decision))
        if decision.permit is not None:
            outcome = opened.dispatch(decision.permit, call, tool)
            assert outcome.recorded and not outcome.fails, outcome
    assert ran == [op for op, decision in found if decision.decision == "allow"]
    return found


@pytest.mark.parametrize("row", RECORDED["sessions"], ids=lambda row: f"{row['index']}-task-{row['task']}")
def test_recorded_session(simulations, tmp_path, row):
    simulation = simulations[row["index"]]
    assert (simulation["task_id"], simulation["trial"]) == (row["task"], row["trial"])
    found = replay(simulation, tmp_path)
    assert len(found) == row["calls"]
    writes = [{"decision": answer.decision, "rules": sorted(answer.rules) if answer.decision != "allow" else []}
              for op, answer in found if op in gate_airline.WRITES]
    assert writes == row["writes"]
    assert {answer.decision for op, answer in found if op not in gate_airline.WRITES} <= {"allow"}


def test_the_work_limit_reaches_the_real_checker(tmp_path):
    policy, facts = gate_model.load(tmp_path / "files", *gate_model.documents())
    opened = gate.Gate.open(tmp_path / "S1", policy, facts, session="S1", settings=gate.GateSettings(max_work=1))
    call = {"call_id": "c1", "op": "check_no_flown", "bindings": {"reservation": "R01"}}
    decision = opened.preview(call)
    assert opened.dispatch(decision.permit, call, lambda _call: {"flight": "F01", "flown": False}).recorded
    answer = opened.preview({"call_id": "c2", "op": "cancel_reservation", "bindings": {"reservation": "R01"}})
    assert (answer.decision, answer.reason, answer.cause) == ("undecided", "check-failed", "work-limit")


def grounded(rows):
    """The booking policy with one more rule about facts. ``rows`` is None when the starting facts say nothing."""
    model, population = gate_model.documents(())
    model["fact_types"].append(gate_model.relation("grounded", "{Flight} is grounded as {Word}",
                                                   ("flight", "flight"), ("mark", "word")))
    model["constraints"].append({
        "id": "never_grounded", "type": "exclusion", "modality": "alethic", **gate_model.said("Never."),
        "role_seq_a": [{"fact_type": "reservation_has_flight", "role": "flight"}],
        "role_seq_b": [{"fact_type": "grounded", "role": "flight"}]})
    if rows is not None:
        population["population"]["covers"].append("grounded")
        population["facts"]["grounded"] = rows
    return model, population


@pytest.mark.parametrize(("rows", "expected"), [
    ([], ("allow", "rules-hold", ("never_grounded",))),
    ([{"flight": "F02", "mark": "yes"}], ("block", "rule-failed", ("never_grounded",)))])
def test_a_rule_about_facts_decides_and_is_named_by_its_id(tmp_path, rows, expected):
    opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path, *grounded(rows)), session="S1")
    answer = opened.preview({"call_id": "c1", "op": "replace_flight", "bindings": {"reservation": "R01", "flight": "F02"}})
    assert (answer.decision, answer.reason, answer.rules) == expected


def test_facts_that_a_rule_reads_and_nobody_supplied_are_refused(tmp_path):
    with pytest.raises(gate.GateError, match=r"facts-uncovered.*'grounded'"):
        gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path, *grounded(None)), session="S1")
    assert not (tmp_path / "S1").exists()


ALL_CASES = {  # rules that need every known case, wherever it appears
    "mandatory": {"role": "case"},
    "cardinality": {"scope": "object", "object_type": "case", "bound": {"max": 2}},
    "value": {"object_type": "case_name", "allowed": ["K01", "K09"]},
    "mandatory-disjunctive": {"role_refs": [{"fact_type": "case_is_marked", "role": "case"}, {"fact_type": "tagged", "role": "case"}]},
    None: {}}  # no rule: creating a case must not meet one that exists


def cases(kind, seen):
    """The booking policy where a case may also appear in ``seen``. ``seen`` is None when nobody says."""
    model, population = gate_model.documents(())
    model["fact_types"] += [gate_model.relation(name, reading, ("case", "case"), ("mark", "word")) for name, reading in
                            (("seen", "{Case} was seen as {Word}"), ("tagged", "{Case} is tagged {Word}"))]
    if kind is not None:
        opens = next(row for row in model["operations"] if row["id"] == "open_case")
        opens["effects"] = [effect for effect in opens["effects"] if "create" not in effect]  # only the rule needs them
        rule = {"id": "all_cases", "type": kind, "modality": "alethic", **ALL_CASES[kind], **gate_model.said("All.", 5)}
        marked = next(row for row in model["fact_types"] if row["id"] == "case_is_marked")
        (marked.setdefault("constraints", []) if kind == "mandatory" else model["constraints"]).append(rule)
    for name, rows in (("tagged", []), ("seen", seen)):
        if rows is not None:
            population["population"]["covers"].append(name)
            population["facts"][name] = [{"case": case, "mark": "x"} for case in rows]
    return model, population


@pytest.mark.parametrize("kind", ALL_CASES, ids=str)
def test_a_check_of_every_instance_needs_all_places_where_one_may_appear(tmp_path, kind):
    call = {"call_id": "c1", "op": "open_case", "bindings": {"case": "K09"}}
    for name, seen, expected in (("fine", [], "allow"), ("broken", ["K09"] if kind is None else ["K07"], "block")):
        opened = gate.Gate.open(tmp_path / name, *gate_model.load(tmp_path / f"{name}-files", *cases(kind, seen)), session="S1")
        assert opened.preview(call).decision == expected
    with pytest.raises(gate.GateError, match=r"facts-uncovered.*'seen'"):
        gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", *cases(kind, None)), session="S1")


def test_the_last_report_names_a_broken_rule_about_facts(tmp_path):
    opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", *cases("value", ["K07"])), session="S1")
    assert opened.finish("completed")["fails"] == [{"call_id": None, "rule": "all_cases"}]
