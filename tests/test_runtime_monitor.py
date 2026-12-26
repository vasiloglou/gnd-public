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

from gnd import cli, gate, gate_checker, trace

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
    "a01_late-transfer-130", "a02_insured_uncovered-cancel-110", "a10_one_cent_over-book-70",
    "a10_methods_incomplete-book-70", "a09_payments_incomplete-book-70", "a12_four-book-70",
    "a22_transfer_first-transfer-25", "a24_unknown_flight-flight_status-60", "policy_upgraded-cancel-110"}
# Allowed as labelled, but only because no rule that can be expressed applies. This is not agreement.
NO_EXPRESSED_RULE = {"all_hold-certificate-120", "all_hold-transfer-130", "all_hold-flight_status-60"}


def test_every_airline_rule_is_expressed_or_has_a_reason():
    expressed = {gate_airline.SAME_RULE.get(rule["id"], rule["id"]) for rule in gate_airline.RULES + gate_airline.MORE_RULES}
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
    expressed = {rule["id"] for rule in gate_airline.RULES + gate_airline.MORE_RULES}
    assert (name in MISSED) == (row["decision"] != "allow" and not expressed & set(row["rules"]))
    if name in MISSED:
        assert decision.decision == "allow"
        return
    assert decision.decision == row["decision"], decision
    assert (name in NO_EXPRESSED_RULE) == (decision.reason == "no-rule-applies")
    if row["decision"] != "allow":
        blocking = {gate_airline.SAME_RULE.get(rule, rule) for rule in decision.rules}
        wanted = expressed & set(row["rules"])
        assert blocking >= wanted if row.get("rules_are") == "at least" else blocking == wanted


@pytest.mark.parametrize("case", [row["id"] for row in AIRLINE["cases"]])
def test_the_newer_rules_fail_where_the_policy_does(tmp_path, case):
    """Every case of the airline policy, also those without a labelled call for the gate."""
    calls, itineraries = gate_airline.history(AIRLINE_CASES[case])
    policy, population = gate_model.load(tmp_path, *gate_airline.documents(itineraries))
    session = trace.TraceSession(policy, population, session_id="s")
    found = []
    for number, (_, _, op, arguments, answer) in enumerate(calls):
        found += session.record({"event": "call", "call_id": f"c{number}", "op": op, "bindings": arguments})["findings"]
        session.record({"event": "outcome", "call_id": f"c{number}", "status": "succeeded", **({"result": answer} if answer else {})})
    newer = {rule["id"] for rule in gate_airline.MORE_RULES}
    row = next(row for row in AIRLINE["cases"] if row["id"] == case)
    assert {(entry["rule"], entry["verdict"]) for entry in found if entry["rule"] in newer and entry["verdict"] != "pass"} == {
        (rule, "fail") for rule in newer & set(row["fails"])}


@pytest.mark.parametrize(("change", "decision", "rule"), [
    ({"seen_unflown": [[30, "R", "F", "yes"]]}, "undecided", "never_seen_flown_lookup"),
    ({"lookup": []}, "block", "a19"),
    ({"hours_since": [[40, "T", 25], [41, "T2", 1]], "lookup": [
        AIRLINE["base"]["lookup"][0], [115, "R", "F", "economy", "no", "T2", "LAX", "JFK", 1, 0, 2]]}, "block", "a02"),
    ({"hours_since": [[40, "T", 25]], "cancelled_check": [[45, "F", "unknown"]]}, "undecided", "a02"),
    ({"hours_since": [[110, "T", 12]]}, "block", "a02")],
    ids=["the lookup did not say", "a change of flights is not a lookup", "a later lookup proves nothing yet",
         "an unknown status is not a cancelled flight", "an answer of the same step is not earlier"])
def test_the_translation_adds_no_evidence(tmp_path, change, decision, rule):
    calls, itineraries = gate_airline.history({**AIRLINE["base"], **change})
    policy, facts = gate_model.load(tmp_path / "files", *gate_airline.documents(itineraries))
    opened = gate.Gate.open(tmp_path / "S1", policy, facts, session="S1")
    for number, (_, _, op, arguments, answer) in enumerate(calls):
        call = {"call_id": f"c{number}", "op": op, "bindings": arguments}
        found = opened.preview(call)
        if op == "cancel_reservation":
            assert found.decision == decision and rule in found.rules, found
            return
        if found.permit is not None:
            opened.dispatch(found.permit, call, lambda _call, answer=answer: answer)
    raise AssertionError("no cancellation")


@pytest.mark.parametrize(("case", "rule"), [("policy_flown_since", "never_seen_flown_lookup"),
                                            ("policy_flown_then_replaced", "never_seen_flown")])
def test_gnd_check_agrees_about_a_flown_flight(tmp_path, capsys, case, rule):
    """The log of a session that cancelled anyway: the gate would have stopped it, and ``gnd check`` finds it."""
    calls, itineraries = gate_airline.history(AIRLINE_CASES[case])
    model, facts = gate_airline.documents(itineraries)
    opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, facts), session="S1")
    events = []
    for number, (_, _, op, arguments, answer) in enumerate(calls):
        events += [{"event": "call", "call_id": f"c{number}", "op": op, "bindings": arguments},
                   {"event": "outcome", "call_id": f"c{number}", "status": "succeeded", **({"result": answer} if answer else {})}]
    paths = [tmp_path / part for part in ("model.orm.json", "pre.pop.json", "log.json")]
    for path, document in zip(paths, (model, facts, {**opened._header, "events": events}), strict=True):
        path.write_text(json.dumps(document), encoding="utf-8")
    code = cli.main(["check", str(paths[0]), "--pre", str(paths[1]), "--steps", str(paths[2]), "--format", "json"])
    failed = [row["rule"] for row in json.loads(capsys.readouterr().out)["trace"]["findings"] if row["verdict"] == "fail"]
    assert code == 1 and rule in failed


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
    # The key is older than this rule. It adds a reason to three blocks and changes no decision.
    writes = [{"decision": answer.decision, "rules": sorted(set(answer.rules) - {"never_seen_flown_lookup"}) if answer.decision != "allow" else []}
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


NEEDS_A_PLAYER = {  # rules that somebody must fulfil
    "mandatory": {"role": "case"},
    "mandatory-disjunctive": ALL_CASES["mandatory-disjunctive"],
    "exclusive-or": {"role_seqs": [[{"fact_type": "case_is_marked", "role": "case"}], [{"fact_type": "tagged", "role": "case"}]]},
    "cardinality": {"scope": "role", "role_ref": {"fact_type": "case_is_marked", "role": "case"}, "bound": {"min": 1}}}


def needs_a_player(kind, seen, modality="alethic"):
    model, population = cases(None, seen)
    rule = {"id": "somebody", "type": kind, "modality": modality, **NEEDS_A_PLAYER[kind], **gate_model.said("All.", 5)}
    marked = next(row for row in model["fact_types"] if row["id"] == "case_is_marked")
    (marked.setdefault("constraints", []) if kind == "mandatory" else model["constraints"]).append(rule)
    return model, population


@pytest.mark.parametrize("kind", NEEDS_A_PLAYER)
def test_a_rule_that_somebody_must_fulfil_breaks_when_its_relations_become_empty(tmp_path, kind):
    """K01 loses the only mark there is, and is still known where it was seen."""
    close = {"call_id": "c1", "op": "close_case", "bindings": {"case": "K01"}}

    def start(name, seen, modality="alethic", marks=True):
        model, population = needs_a_player(kind, seen, modality)
        population["facts"]["case_is_marked"] *= marks
        return gate.Gate.open(tmp_path / name, *gate_model.load(tmp_path / f"{name}-files", model, population), session="S1")

    answer = start("known", ["K01"]).preview(close)
    assert (answer.decision, answer.reason, answer.rules) == ("block", "rule-failed", ("somebody",))
    answer = start("advice", ["K01"], "deontic").preview(close)
    assert (answer.decision, answer.warnings) == ("allow", ("somebody",))
    assert start("gone", []).preview(close).decision == ("block" if kind == "cardinality" else "allow")
    broken = start("broken", ["K01"], marks=False)
    answer = broken.preview({"call_id": "c1", "op": "send_notice", "bindings": {"reservation": "R01"}})
    assert (answer.decision, answer.reason, answer.rules) == ("block", "earlier-violation", ("somebody",))
    assert broken.finish("completed")["fails"] == [{"call_id": None, "rule": "somebody"}]


def test_instances_listed_apart_from_the_facts_are_refused(tmp_path):
    model, population = gate_model.documents(())
    population["instances"] = {"case": ["K09"]}
    with pytest.raises(gate.GateError, match=r"facts-instances.*'case'"):
        gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")


@pytest.mark.parametrize("derivation", ["derived", "semiderived"])
@pytest.mark.parametrize("covered", [("seen", "marked_as"), ("seen",), ("marked_as",)])
def test_an_instance_in_a_computed_relation_needs_its_inputs(tmp_path, derivation, covered):
    model, population = cases(None, ["K07"] if "seen" in covered else None)
    model["object_types"].append({"id": "hot", "name": "Hot", "kind": "entity", "subtype_of": ["case"], "inherits_reference": True})
    computed = {"derivation": derivation, "derivation_rule": {"clauses": [
        {"head": {"case": "$c", "mark": "$m"}, "body": [gate_model.atom("seen", case="$c", mark="$m")]}]}}
    model["fact_types"] += [
        gate_model.relation("marked_as", "{Hot} is marked {Word}", ("case", "hot"), ("mark", "word"), **computed),
        gate_model.relation("checked", "{Hot} was checked by {Word}", ("case", "hot"), ("mark", "word"))]
    model["operations"] = [row for row in model["operations"] if row["id"] != "open_case"]
    model["operations"] += [gate_model.operation("make_hot", {"case": "hot"}, [
        {"create": {"object_type": "hot", "param": "case"}}, {"assert": gate_model.atom("checked", case="$case", mark="x")}])]
    population["population"]["covers"] += ["checked", *(name for name in covered if name == "marked_as")]
    if covered == ("seen", "marked_as"):
        population["facts"]["marked_as"] = [{"case": "K07", "mark": "x"}]
        opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")
        answers = [opened.preview({"call_id": "c1", "op": "make_hot", "bindings": {"case": case}}).decision
                   for case in ("K07", "K09")]
        assert answers == ["block", "allow"]
        return
    with pytest.raises(gate.GateError, match="facts-uncovered"):
        gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")


@pytest.mark.parametrize("bags", [(1, 5), (5, 1)])
def test_advice_does_not_prove_that_there_is_one_old_value(tmp_path, bags):
    model, population = gate_model.documents(("bags_never_drop",))
    next(row for row in model["fact_types"] if row["id"] == "reservation_has_bags")["constraints"][0]["modality"] = "deontic"
    population["facts"]["reservation_has_bags"] = [{"reservation": "R01", "bags": count} for count in bags]
    opened = gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")
    answer = opened.preview({"call_id": "c1", "op": "set_bags", "bindings": {"reservation": "R01", "bags": 2}})
    assert (answer.decision, answer.reason, answer.rules) == ("undecided", "missing-evidence", ("bags_never_drop",))


def test_a_value_rule_about_one_role_reads_only_that_role(tmp_path):
    model, population = gate_model.documents(())
    model["operations"] = [row for row in model["operations"] if row["id"] != "open_case"]  # it reads every case
    model["fact_types"].append(gate_model.relation("noted", "{Flight} has note {Word}", ("flight", "flight"), ("note", "word")))
    model["constraints"].append({
        "id": "marks", "type": "value", "modality": "alethic", "object_type": "word", "allowed": ["open"],
        "role_ref": {"fact_type": "case_is_marked", "role": "mark"}, **gate_model.said("Marks.", 5)})
    gate.Gate.open(tmp_path / "S1", *gate_model.load(tmp_path / "files", model, population), session="S1")


# --- the findings of the Codex review of December 24, 2026 ------------------------- #


def opened_with(folder, model, population, **settings):
    loaded = gate_model.load(folder / "files", model, population)
    return gate.Gate.open(folder / "S1", *loaded, session="S1", settings=gate.GateSettings(**settings))


def proposal(call_id, op="send_notice", **bindings):
    return {"call_id": call_id, "op": op, "bindings": bindings or {"reservation": "R01"}}


def ran(opened, call, answer=None):
    return opened.dispatch(opened.preview(call).permit, call, lambda _: answer)


def test_a_false_claim_in_the_starting_facts_blocks_every_change(tmp_path):
    model, population = gate_model.documents(("not_cancelled_twice",))
    population["facts"]["cancelled_as"] = [{"reservation": "R01", "status": "cancelled"}]
    opened = opened_with(tmp_path, model, population)
    answer = opened.preview(proposal("c1", "set_bags", reservation="R01", bags=3))
    assert (answer.decision, answer.reason, answer.rules) == ("block", "earlier-violation", ("cancelled_as",))
    assert opened.finish("completed")["fails"] == [{"call_id": None, "rule": "cancelled_as"}]


def test_a_computed_relation_that_nobody_claimed_is_no_open_question(tmp_path):
    model, population = gate_model.documents(())
    row = {"flight": "$f", "listing": "$w"}
    model["fact_types"].append(gate_model.relation(
        "copied", "{Flight} is copied as {Word}", ("flight", "flight"), ("listing", "word"), derivation="derived",
        derivation_rule={"clauses": [{"head": row, "body": [gate_model.atom("flight_is_listed_as", **row)]}]}))
    assert opened_with(tmp_path, model, population).finish("completed")["unchecked"] == []


def test_settings_cannot_be_changed_after_opening(tmp_path):
    settings = gate.GateSettings(read_only={"check_no_flown"})
    loaded = gate_model.load(tmp_path / "files", *gate_model.documents(("status_is_cancelled",)))
    opened = gate.Gate.open(tmp_path / "S1", *loaded, session="S1", settings=settings)
    ran(opened, proposal("c0", "check_no_flown"), {"flight": "F01", "flown": False})
    cancel = proposal("c1", "cancel_reservation")
    before = opened.preview(cancel)
    settings.audit_after["status_is_cancelled"] = frozenset({"cancel_reservation"})
    assert before.decision == "undecided" and opened.preview(cancel) == before


MIB = 1024 ** 2


def replayed(folder, opened):
    """The exit code of ``gnd check`` on the log, written as the guide writes it."""
    (folder / "log.json").write_text(json.dumps(opened.log()), encoding="utf-8")
    return cli.main(["check", str(folder / "files/booking.orm.json"), "--pre", str(folder / "files/start.pop.json"),
                     "--steps", str(folder / "log.json"), "--format", "json"])


@pytest.mark.parametrize("letter", ["a", "\u00e9"])
def test_a_call_that_would_make_the_log_too_long_does_not_run(tmp_path, capsys, letter):
    opened = opened_with(tmp_path, *gate_model.documents())
    size = 6 * MIB // (len(json.dumps(letter)) - 2)
    assert ran(opened, proposal("c1", reservation=letter * size)).recorded
    answer = opened.preview(proposal("c2", reservation="b" * (6 * MIB)))
    assert (answer.decision, answer.reason, answer.cause) == ("undecided", "check-failed", "max_log")
    assert opened.finish("completed")["judged"] and replayed(tmp_path, opened) == 0


@pytest.mark.parametrize("letter", ["\U0001f600", "\u0001", "c"])
def test_an_unknown_call_at_the_limit_can_still_be_settled(tmp_path, capsys, letter):
    opened, name = opened_with(tmp_path, *gate_model.documents()), letter * 200
    empty = len(json.dumps({**opened.log(), "events": [{"event": "call", **proposal(name, reservation="")}]}))
    longest = 10 * MIB - empty - 2 * len(json.dumps(name)) - 300
    assert opened.preview(proposal(name, reservation="b" * (longest + 1))).cause == "max_log"
    call = proposal(name, reservation="b" * longest)
    outcome = opened.dispatch(opened.preview(call).permit, call, lambda _: 1 / 0)
    assert (outcome.status, outcome.recorded) == ("unknown", True)
    opened.reconcile(name, "succeeded", source="a person")
    assert opened.finish("completed")["judged"] and replayed(tmp_path, opened) == 0


def test_one_large_answer_is_kept_and_a_larger_one_is_unknown(tmp_path):
    opened = opened_with(tmp_path, *gate_model.documents())
    assert ran(opened, proposal("c1"), {"note": "a" * (9 * MIB)}).status == "succeeded"
    assert ran(opened, proposal("c2"), {"note": "a" * MIB}).status == "unknown"
    opened.reconcile("c2", "succeeded", source="a person")


def test_a_report_about_another_step_is_not_understood(tmp_path, monkeypatch):
    opened = opened_with(tmp_path, *gate_model.documents(("bags_never_drop",)))
    ran(opened, proposal("c1", "set_bags", reservation="R01", bags=3))
    lower = proposal("c2", "set_bags", reservation="R01", bags=1)
    assert opened.preview(lower).decision == "block"
    real = gate_checker.Checker.judge

    def misdirected(self, log, proposed, max_work):
        report = real(self, log, proposed, max_work)
        report["trace"]["calls"][-1]["step"] = 1
        return report
    monkeypatch.setattr(gate_checker.Checker, "judge", misdirected)
    assert opened.preview(lower).cause == "not-understood"


@pytest.mark.parametrize(("bags", "decision"), [(2, "allow"), (3, "undecided")])
def test_a_computed_value_is_in_question_only_if_it_changed(tmp_path, bags, decision):
    model, population = gate_model.documents(("bags_never_drop",))
    row = {"reservation": "$r", "bags": "$n"}
    model["fact_types"].append(gate_model.relation(
        "counted", "{Reservation} counts {BagCount}", ("reservation", "reservation"), ("bags", "bag_count"),
        derivation="derived",
        derivation_rule={"clauses": [{"head": row, "body": [gate_model.atom("reservation_has_bags", **row)]}]}))
    population["population"]["covers"].append("counted")
    population["facts"]["counted"] = population["facts"]["reservation_has_bags"]
    operation = next(row for row in model["operations"] if row["id"] == "set_bags")
    operation["dynamic_rules"][0]["subject"]["fact_type"] = "counted"
    opened = opened_with(tmp_path, model, population)
    assert opened.preview(proposal("c1", "set_bags", reservation="R01", bags=bags)).decision == decision


@pytest.mark.parametrize("role", ["fact_type", "fact_types", "object_type", "depends_on", "provenance", "bind"])
def test_a_role_may_have_the_name_of_a_key(tmp_path, role):
    model, population = gate_model.documents(())
    model["fact_types"].append(gate_model.relation(
        "labels", "{Reservation} is called {Word}", ("reservation", "reservation"), (role, "word")))
    population["population"]["covers"].append("labels")
    population["facts"]["labels"] = [{"reservation": "R01", role: "vip"}]
    operation = next(row for row in model["operations"] if row["id"] == "send_notice")
    operation["preconditions"] = [{
        "id": "vip_only", "require": [gate_model.atom("labels", **{"reservation": "$reservation", role: "vip"})]
        if role != "fact_type" else [{"fact_type": "labels", "bind": {"reservation": "$reservation", role: "vip"}}],
        "modality": "alethic", **gate_model.said("Only VIP.")}]
    opened = opened_with(tmp_path, model, population)
    assert [opened.preview(proposal("c1", reservation=name)).decision for name in ("R01", "R02")] == ["allow", "block"]


# --- the findings of the second Codex review, December 25, 2026 ---------------------- #


@pytest.mark.parametrize("proved", [False, True])
@pytest.mark.parametrize(("old", "new", "claim"), [(0, 2, []), (2, 0, [{"reservation": "R01", "bags": 1}])])
def test_a_computed_value_that_cannot_be_computed_is_in_question(tmp_path, old, new, claim, proved):
    model, population = gate_model.documents(("bags_never_drop",))
    model["fact_types"].append(gate_model.relation(
        "rest", "{Reservation} leaves {BagCount}", ("reservation", "reservation"), ("bags", "bag_count"),
        constraints=[gate_model.once("one_rest")] if proved else [], derivation="derived",
        derivation_rule={"clauses": [{"head": {"reservation": "$r", "bags": {"fn": "mod", "args": [5, "$n"]}},
                                      "body": [gate_model.atom("reservation_has_bags", reservation="$r", bags="$n")]}]}))
    population["population"]["covers"].append("rest")
    population["facts"]["rest"] = claim
    population["facts"]["reservation_has_bags"] = [{"reservation": "R01", "bags": old}]
    operation = next(row for row in model["operations"] if row["id"] == "set_bags")
    operation["dynamic_rules"][0]["subject"]["fact_type"] = "rest"
    answer = opened_with(tmp_path, model, population).preview(proposal("c1", "set_bags", reservation="R01", bags=new))
    assert (answer.decision, "bags_never_drop" in answer.rules) == ("undecided", True)


def test_a_settled_call_keeps_no_room_in_the_log(tmp_path, capsys):
    opened = opened_with(tmp_path, *gate_model.documents())
    ran(opened, proposal("\U0001f600" * 200), {"note": "ok"})
    log, name = opened.log(), "b"
    empty = len(json.dumps({**log, "events": [*log["events"], {"event": "call", **proposal(name, reservation="")}]}))
    longest = 10 * MIB - empty - 2 * len(json.dumps(name)) - 300
    assert opened.preview(proposal(name, reservation="b" * (longest + 1))).cause == "max_log"
    ran(opened, proposal(name, reservation="b" * longest))
    assert opened.finish("completed")["judged"] and replayed(tmp_path, opened) == 0


def test_a_report_without_the_step_of_the_call_is_not_understood(tmp_path, monkeypatch):
    opened = opened_with(tmp_path, *gate_model.documents(("bags_never_drop",)))
    ran(opened, proposal("c1", "set_bags", reservation="R01", bags=3))
    real = gate_checker.Checker.judge

    def shortened(self, log, proposed, max_work):
        report = real(self, log, proposed, max_work)
        report["trace"]["calls"][-1]["step"] = 1
        report["report"]["transition"]["steps"].pop()
        return report
    monkeypatch.setattr(gate_checker.Checker, "judge", shortened)
    assert opened.preview(proposal("c2", "set_bags", reservation="R01", bags=1)).cause == "not-understood"


@pytest.mark.parametrize("source", ["flight_is_listed_as", "reservation_has_bags"])
def test_a_role_name_does_not_ask_for_an_unrelated_relation(tmp_path, source):
    model, population = gate_model.documents(())
    model["fact_types"].append(gate_model.relation(
        "labels", "{Reservation} is called {Word}", ("reservation", "reservation"), ("fact_type", "word")))
    population["population"]["covers"].append("labels")
    population["facts"]["labels"] = [{"reservation": "R01", "fact_type": "copied"}]
    if source == "flight_is_listed_as":
        population["population"]["covers"].remove(source)
        population["facts"].pop(source, None)
    original = next(row for row in model["fact_types"] if row["id"] == source)
    row = {role["role_name"]: f"$v{number}" for number, role in enumerate(original["roles"])}
    model["fact_types"].append({
        **original, "id": "copied", "constraints": [], "derivation": "derived",
        "derivation_rule": {"clauses": [{"head": row, "body": [gate_model.atom(source, **row)]}]}})
    operation = next(row for row in model["operations"] if row["id"] == "send_notice")
    operation["preconditions"] = [{
        "id": "named", "require": [{"fact_type": "labels", "bind": {"reservation": "$reservation", "fact_type": "copied"}}],
        "modality": "alethic", **gate_model.said("Named.")}]
    assert opened_with(tmp_path, model, population).preview(proposal("c1")).decision == "allow"


@pytest.mark.parametrize("primitive", ["Decimal", "Rational"])
def test_the_gate_judges_the_thing_that_the_call_names(tmp_path, primitive):
    """The parameter is a number and the role a text, so ``+01.00`` is not the reservation ``1``."""
    model, population = gate_model.documents(("bags_never_drop",))
    model["object_types"].append({
        "id": "child", "name": "Child", "kind": "value", "primitive": primitive, "subtype_of": ["reservation"],
        "inherits_reference": False})
    operation = next(row for row in model["operations"] if row["id"] == "set_bags")
    operation["parameters"][0]["object_type"] = "child"
    name, other = ("+01.00", "1") if primitive == "Decimal" else ("2/4", "1/2")
    population["facts"]["reservation_has_bags"] = [{"reservation": name, "bags": 10}, {"reservation": other, "bags": 1}]
    opened = opened_with(tmp_path, model, population)
    assert opened.preview(proposal("c1", "set_bags", reservation=name, bags=2)).decision == "block"
    ran(opened, proposal("c2", "set_bags", reservation=name, bags=11))
    assert opened.preview(proposal("c3", "set_bags", reservation=other, bags=2)).decision == "allow"
    assert opened.preview(proposal("c4", "set_bags", reservation=name, bags=10)).decision == "block"


@pytest.mark.parametrize("first", ["Decimal", "String"])
def test_two_calls_about_one_thing_match_whatever_their_types(tmp_path, first):
    """An earlier call counts for the same text, also if one operation takes a number and the other a text."""
    model, population = gate_model.documents(("notice_should_come_first",))
    model["object_types"].append({
        "id": "child", "name": "Child", "kind": "value", "primitive": "Decimal", "subtype_of": ["reservation"],
        "inherits_reference": False})
    typed = "send_notice" if first == "Decimal" else "cancel_reservation"
    operation = next(row for row in model["operations"] if row["id"] == typed)
    operation["parameters"][0]["object_type"] = "child"
    opened = opened_with(tmp_path, model, population)
    cancel = proposal("c2", "cancel_reservation", reservation="+01.00")
    assert opened.preview(cancel).warnings == ("notice_should_come_first",)
    ran(opened, proposal("c1", reservation="+01.00"))
    assert opened.preview(cancel).warnings == ()
