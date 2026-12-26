"""Trace rules (milestone 21, phase 2): rules over several calls of one session.

``rule-labels.json`` is the answer key. It was committed before the evaluator existed."""
from __future__ import annotations

import copy
import json
import random
import time
from collections import Counter
from itertools import product
from types import SimpleNamespace

import gate_airline
import pytest
import test_trace_audit as audit
from support import trace_worlds
from test_trace_audit import desk, valid, write  # noqa: F401 -- desk is a fixture

from gnd import api
from gnd.cli import main
from gnd.errors import TraceLogError
from gnd.gate import Gate
from gnd.model import ModelValidationError
from gnd.model._trace import trace_rules_digest
from gnd.trace import TraceSession, check_trace, load_trace_model, load_trace_population
from gnd.trace_rules import DEFAULT_MAX_WORK
from gnd.transition import evaluate_plan, operations_digest, transition_model_identity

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


# --- a second evaluator --------------------------------------------------------------- #


def more_rules():
    """The rules of the key, and shapes the key lacks: facts matched by one role, two atoms, two ways to end."""
    said = {key: KEY["rules"]["clean_check"][key] for key in ("modality", "source", "status", "provenance")}
    flight = {"fact_type": "reservation_has_flight", "bind": {"reservation": "$reservation"}}
    same = {"reservation": "$reservation"}
    return [*KEY["rules"].values(),
            {"id": "has_any", "type": "requires-earlier", "when": {"op": "cancel"},
             "earlier": {"op": "look_up", "match": same, "current": [flight]},
             "invalidated_by": [{"op": "drop", "match": same}], **said},
            {"id": "has_f02", "type": "result-matches-state", "when": {"op": "look_up"},
             "current": [{**flight, "bind": {**same, "flight": "F02"}}, flight], **said},
            {"id": "reads_open", "type": "requires-earlier", "when": {"op": "look_up"},
             "earlier": {"op": "move", "match": same,
                         "current": [{**flight, "bind": {**same, "flight": "F02"}}]},
             "invalidated_by": [{"op": "drop", "match": same}, {"op": "cancel", "match": same}], **said},
            # A result of a write, wanted twice: a missing answer can only be F02.
            {"id": "moved_to_f02", "type": "requires-earlier", "when": {"op": "cancel"},
             "earlier": {"op": "move", "match": same, "result": {"flight": "F02"},
                         "current": [{**flight, "bind": {**same, "flight": "$result.flight"}}]},
             "invalidated_by": [{"op": "drop", "match": same}], **said},
            # One missing answer in two facts, and a fact found by nothing else.
            {"id": "shared_flight", "type": "result-matches-state", "when": {"op": "look_up"},
             "current": [{**flight, "bind": {**same, "flight": "$result.flight"}},
                         {**flight, "bind": {"reservation": "R02", "flight": "$result.flight"}}], **said},
            {"id": "a_known_flight", "type": "requires-earlier", "when": {"op": "cancel"},
             "earlier": {"op": "look_up", "match": same,
                         "current": [{**flight, "bind": {"flight": "$result.flight"}}]},
             "invalidated_by": [], **said},
            {"id": "dropped_or_cancelled", "type": "requires-later", "when": {"op": "look_up"},
             "later": {"op": "drop", "match": same},
             "released_by": [{"op": "cancel", "match": same}, {"op": "look_up", "match": same}], **said},
            {"id": "never_seen_flown", "type": "forbids-earlier", "when": {"op": "cancel"},
             "earlier": {"op": "look_up", "match": same, "result": {"flown": True}}, **said},
            {"id": "cancelled_for_good", "type": "forbids-earlier", "when": {"op": "move"},
             "earlier": {"op": "cancel", "match": same}, **said},
            # An argument of the forbidden call inside the earlier answer, and a list.
            {"id": "not_to_a_flown_one", "type": "forbids-earlier", "when": {"op": "move"},
             "earlier": {"op": "look_up", "match": same,
                         "result": {"flight": "$flight", "flown_flights": {"empty": False}}}, **said},
            {"id": "two_seats_seen", "type": "requires-earlier", "when": {"op": "cancel"},
             "earlier": {"op": "look_up", "match": same, "result": {"seats": {"operator": ">=", "right": 2}}},
             "invalidated_by": [{"op": "move", "match": same}], **said},
            {"id": "never_seen_full", "type": "forbids-earlier", "when": {"op": "move"},
             "earlier": {"op": "look_up", "match": same, "result": {
                 "seats": {"operator": "<", "right": 2}, "flown": {"operator": "!=", "right": True}}}, **said},
            {"id": "seats_read_back", "type": "requires-later", "when": {"op": "move"},
             "later": {"op": "look_up", "match": same, "result": {"seats": {"operator": "<=", "right": 2}}},
             "released_by": [], **said},
            {"id": "one_reason", "type": "requires-earlier", "when": {"op": "cancel"}, "any_of": [
                {"earlier": {"op": "look_up", "match": same, "result": {"flown": False}, "current": [
                    {**flight, "bind": {**same, "flight": "$result.flight"}}]}, "invalidated_by": []},
                {"earlier": {"op": "look_up", "match": same, "result": {"seats": {"operator": ">", "right": 2}}},
                 "invalidated_by": [{"op": "move", "match": same}]},
                {"earlier": {"op": "drop", "match": same}, "invalidated_by": [{"op": "add", "match": same}]}], **said}]


def more_operations():
    """The operations of the key, one that only removes, one that only adds, and a flight that can be null."""
    operations = copy.deepcopy(audit.CASES["model"]["operations"])
    move, look = (next(op for op in operations if op["id"] == name) for name in ("move", "look_up"))
    look["results"][0]["nullable"] = True
    move["results"] = look["results"][:1]
    add = {**move, "id": "add", "reading": "{Reservation} also gets {Flight}", "effects": move["effects"][1:]}
    return [*operations, add, {**move, "id": "drop", "reading": "{Reservation} loses its flight",
            "parameters": move["parameters"][:1], "effects": move["effects"][:1]}]


#: Rules that look at more than one reservation.
ACROSS = {"shared_flight", "a_known_flight"}


def random_events(rng, most):
    """A legal session: calls overlap, stay open, fail, are settled late or lack results."""
    events, unsettled = [], {}
    for number in range(1, rng.randint(2, most) + 1):
        op = rng.choice(("look_up", "look_up", "move", "move", "add", "cancel", "drop"))
        call = {"event": "call", "call_id": f"c{number}", "op": op,
                "bindings": {"reservation": "R01" if rng.random() < .9 else "R02"}}
        if op in ("move", "add"):
            call["bindings"]["flight"] = rng.choice(("F01", "F02", "F09"))
        events.append(call)
        unsettled[call["call_id"]] = call
        for call_id in sorted(unsettled):
            if rng.random() < .65:
                events += outcome(rng, unsettled, call_id)
    for call_id in sorted(unsettled):
        if rng.random() < .4:
            events += outcome(rng, unsettled, call_id)
    return [*events, {"event": "end", "session": "completed"}]


def outcome(rng, unsettled, call_id):
    status = rng.choice(("succeeded", "succeeded", "succeeded", "succeeded", "failed", "unknown"))
    call = unsettled[call_id]
    if status == "unknown" and call.get("doubt"):
        return []
    if status == "unknown":
        unsettled[call_id] = {**call, "doubt": True}
        return [{"event": "outcome", "call_id": call_id, "status": status}]
    del unsettled[call_id]
    event = {"event": "outcome", "call_id": call_id, "status": status}
    if status == "succeeded" and call["op"] == "move" and rng.random() < .7:
        event["result"] = {"flight": rng.choice((call["bindings"]["flight"], "F02"))}
    if status == "succeeded" and call["op"] == "look_up" and rng.random() < .9:
        result = {"flight": rng.choice(("F01", "F01", "F02", "F02", None)), "flown": rng.random() < .3,
                  "flown_flights": rng.choice(([], ["F01"])), "seats": rng.randint(1, 3)}
        event["result"] = {key: value for key, value in result.items() if rng.random() < .85}
    return [event]


@pytest.fixture(scope="module")
def wide(tmp_path_factory):
    """The model with one more operation and all rules, and two populations with their facts and coverage."""
    root = tmp_path_factory.mktemp("wide")
    operations = more_operations()
    document = {**audit.CASES["model"], "operations": operations, "trace_rules": more_rules()}
    policy = load_trace_model(write(root / "wide.orm.json", document))
    populations = {}
    for name in ("booked", "no-flight"):
        source = audit.CASES["populations"][name]
        facts = {(kind, tuple(sorted(row.items()))) for kind, rows in source["facts"].items() for row in rows}
        populations[name] = (load_trace_population(policy, write(root / f"{name}.json", source)), facts,
                             set(source["population"]["covers"]))
    return SimpleNamespace(policy=policy, populations=populations, rules={rule["id"]: rule for rule in document["trace_rules"]},
                           operations={op["id"]: op for op in operations})


def digests(policy, events, history="complete"):
    return {"steps_schema": 2, "model": "wide", "session_id": "s-1", "history": history,
            "model_digest": transition_model_identity(policy._model),
            "operations_digest": operations_digest(policy._model.operations),
            "trace_rules_digest": trace_rules_digest(policy.trace_rules), "events": events}


def one_after_another(events, finding):
    """Whether no other call was open or overlapped another one when the finding was fixed."""
    if finding["judged_at"] == "end":
        last = len(events)
    else:
        last = max(number for number, event in enumerate(events, start=1)
                   if event.get("call_id") == finding["about"] and event["event"] == finding["judged_at"])
    calls = [call for call in trace_worlds.calls_until(events, last)
             if call["status"] != "failed" and call["call_id"] != finding["about"]]
    return all(call["settled"] for call in calls) and not any(
        one is not two and one["sent"] < two["settled"] and two["sent"] < one["settled"] for one in calls for two in calls)


@pytest.mark.parametrize("block", range(4))
def test_against_every_possible_history(wide, block):
    """A pass holds in every history the log allows, and a failure in none.

    ``unchecked`` is exact when calls come one after another. With open or overlapping calls it is cautious:
    each condition is judged alone, although one unknown call can decide two of them."""
    seen = Counter()
    for seed in range(block * 1000, block * 1000 + 800):
        rng = random.Random(seed)
        partial = rng.random() < .15
        population, facts, covered = wide.populations["no-flight" if rng.random() < .2 else "booked"]
        events = random_events(rng, 3 if partial else 4)
        session = TraceSession(wide.policy, population, session_id="s", history="partial" if partial else "complete")
        for finding in [row for event in events for row in session.record(event)["findings"]]:
            if finding["reason_code"] == "trace:unsettled-call" and not finding["evidence"]:
                continue  # the judged call itself may not have happened
            if finding["rule"] in ACROSS and (partial or "reservation_has_flight" not in covered):
                continue  # too many worlds
            truths, always = trace_worlds.answers(wide.rules[finding["rule"]], finding, events, facts, covered,
                                                  wide.operations, partial=partial)
            verdict, where = finding["verdict"], (seed, finding)
            seen[finding["type"], verdict] += 1
            if verdict == "pass":
                assert truths == {True}, where
                if finding["type"] not in ("result-matches-state", "forbids-earlier"):
                    assert set(finding["evidence"]) <= always, where
            elif verdict in ("fail", "warning"):
                assert truths == {False}, where
            elif not partial and one_after_another(events, finding):
                assert truths == {True, False}, where
    kinds = {rule["type"] for rule in wide.rules.values()}
    assert {(kind, verdict) for kind in kinds for verdict in ("pass", "fail", "unchecked")} <= set(seen)


def test_one_call_at_a_time_equals_the_whole_log(wide):
    """A preview equals the answer in every longer log, and nothing that comes later revises a finding."""
    for seed in range(5000, 5200):
        events = random_events(random.Random(seed), 6)
        population = wide.populations["booked"][0]
        session = TraceSession(wide.policy, population, session_id="s-1")
        kept = []
        for number, event in enumerate(events):
            if event["event"] == "call":
                looked = session.preview({key: event[key] for key in ("call_id", "op", "bindings")})
                assert session.record(event) == looked
                kept += looked["findings"]
            else:
                kept += session.record(event)["findings"]
            if number % 5 == 0:
                part = check_trace(wide.policy, population, digests(wide.policy, events[:number + 1]))["trace"]
                assert sorted(part["findings"], key=str) == sorted(kept, key=str)
                assert part["pending"] == session.pending
        whole = check_trace(wide.policy, population, digests(wide.policy, events))
        assert sorted(whole["trace"]["findings"], key=str) == sorted(kept, key=str)
        accounted(whole["trace"], {"events": events, "rules": list(wide.rules)})
        assert whole["trace"]["pending"] == []


def test_the_facts_agree_with_the_replay_of_the_state_checks(wide):
    """The evaluator and the walk compute the same state."""
    population = wide.populations["booked"][0]
    model = wide.policy._model
    for seed in range(100):
        rng = random.Random(seed)
        calls = [("move", {"reservation": rng.choice(("R01", "R02")), "flight": rng.choice(("F01", "F02"))})
                 if rng.random() < .5 else ("add", {"reservation": rng.choice(("R01", "R02")), "flight": rng.choice(("F01", "F02"))})
                 if rng.random() < .5 else ("drop", {"reservation": rng.choice(("R01", "R02"))}) for _ in range(5)]
        events = []
        for number, (op, bindings) in enumerate(calls):
            events += [{"event": "call", "call_id": f"c{number}", "op": op, "bindings": bindings},
                       {"event": "outcome", "call_id": f"c{number}", "status": "succeeded"}]
        end = evaluate_plan(model, population, [{"op": op, "bindings": bindings} for op, bindings in calls])
        state = {(row["reservation"], row["flight"]) for row in end.computed_post["facts"].get("reservation_has_flight", [])}
        session = TraceSession(wide.policy, population, session_id="s")
        for event in events:
            session.record(event)
        for reservation, flight in product(("R01", "R02"), ("F01", "F02")):
            session.record({"event": "call", "call_id": f"{reservation}{flight}", "op": "look_up",
                            "bindings": {"reservation": reservation}})
            rows = session.record({"event": "outcome", "call_id": f"{reservation}{flight}", "status": "succeeded",
                                   "result": {"flight": flight}})["findings"]
            verdict = next(row["verdict"] for row in rows if row["rule"] == "true_read")
            assert verdict == ("pass" if (reservation, flight) in state else "fail")


# --- bounds ------------------------------------------------------------------------------ #


def busy(calls, objects):
    """A long session: each object is moved, looked up and cancelled again and again."""
    events = []
    for number in range(calls):
        op = ("move", "look_up", "cancel")[number % 3]
        bindings = {"reservation": f"R{number // 3 % objects:05}"}
        if op == "move":
            bindings["flight"] = "F02"
        result = {"result": {"flight": "F02", "flown": False, "flown_flights": []}} if op == "look_up" else {}
        events += [{"event": "call", "call_id": f"c{number}", "op": op, "bindings": bindings},
                   {"event": "outcome", "call_id": f"c{number}", "status": "succeeded", **result}]
    return events


def work(narrow, events):
    session = TraceSession(*narrow, session_id="s")
    for event in events:
        session.record(event)
    assert "trace:work-limit" not in {row["reason_code"] for row in session._findings}
    return DEFAULT_MAX_WORK - session._left


def test_a_long_log_stays_in_bounds(wide, tmp_path):
    """With many objects the work grows with the log. Repeating one object is allowed to cost more, and so is
    a rule that finds its fact across all objects."""
    document = {**audit.CASES["model"], "operations": more_operations(),
                "trace_rules": [rule for rule in more_rules() if rule["id"] not in ACROSS]}
    policy = load_trace_model(write(tmp_path / "narrow.orm.json", document))
    narrow = policy, load_trace_population(policy, write(tmp_path / "p.json", audit.CASES["populations"]["booked"]))
    began = time.monotonic()
    short, long = work(narrow, busy(600, 200)), work(narrow, busy(2400, 800))
    assert long < 4.2 * short
    assert work(narrow, busy(2000, 5)) < DEFAULT_MAX_WORK
    assert time.monotonic() - began < 20


def test_too_little_work_never_gives_a_new_answer(wide):
    events = [*busy(24, 2), {"event": "call", "call_id": "x", "op": "drop", "bindings": {"reservation": "R00001"}},
              {"event": "end", "session": "completed"}]
    population = wide.populations["booked"][0]
    log = digests(wide.policy, events)
    full = {(row["rule"], row["about"]): row for row in check_trace(wide.policy, population, log)["trace"]["findings"]}
    limited = 0
    for limit in (0, 1, 2, 3, 5, 8, 13, 40, 80, 150, 300):
        report = check_trace(wide.policy, population, log, max_work=limit)
        accounted(report["trace"], {"events": events, "rules": list(wide.rules)})
        for row in report["trace"]["findings"]:
            if row["reason_code"] == "trace:work-limit":
                limited += 1
                assert (row["verdict"], row["evidence"], row["missing"]) == ("unchecked", [], [])
            else:
                assert row == full[row["rule"], row["about"]]
        assert limit > 5 or report["exit_code"] == 4
    assert limited


# --- a session ------------------------------------------------------------------------------ #


LOOK = {"event": "call", "call_id": "c1", "op": "look_up", "bindings": {"reservation": "R01"}}


@pytest.mark.parametrize("event", [
    {}, {"event": "call"}, LOOK, {**LOOK, "call_id": "c2", "op": "nope"}, {**LOOK, "call_id": "c2", "bindings": {}},
    {"event": "outcome", "call_id": "c9", "status": "failed"},
    {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"nope": 1}},
    {"event": "outcome", "call_id": "c1", "status": "failed", "result": {}}, {"event": "end", "session": "open"},
    {"event": "outcome", "call_id": "\ud800", "status": "failed"},
], ids=range(10))
def test_a_refused_event_changes_nothing(wide, event):
    def later(session):
        rows = [session.record(row) for row in (
            {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"flight": "F01", "flown": False}},
            {"event": "call", "call_id": "c2", "op": "cancel", "bindings": {"reservation": "R01"}},
            {"event": "end", "session": "completed"})]
        return rows, session.pending

    clean, other = (TraceSession(wide.policy, wide.populations["booked"][0], session_id="s") for _ in range(2))
    clean.record(LOOK)
    other.record(LOOK)
    with pytest.raises(TraceLogError) as refused:
        other.record(event)
    assert refused.value.issues
    assert later(other) == later(clean)


def test_wrong_arguments_are_refused_at_once(wide):
    population = wide.populations["booked"][0]
    for change in ({"history": "some"}, {"max_work": -1}, {"max_work": True}, {"session_id": ""}):
        with pytest.raises(ValueError):
            TraceSession(wide.policy, population, **{"session_id": "s", **change})
    with pytest.raises(TypeError):
        TraceSession(wide.policy._model, population, session_id="s")
    with pytest.raises(TypeError):
        TraceSession(wide.policy, {}, session_id="s")


def test_check_trace_reports_a_refused_log(wide):
    """Exit 3 with issues, and the caller's documents stay as they were."""
    population = wide.populations["booked"][0]
    log = digests(wide.policy, [LOOK, LOOK])
    before = copy.deepcopy(log)
    report = check_trace(wide.policy, population, log)
    assert (report["exit_code"], report["trace"], report["issues"][0]["rule_id"]) == (3, None, "trace:duplicate-call-id")
    assert log == before
    log = digests(wide.policy, [LOOK])
    refused = check_trace(wide.policy, population, log, proposed={"call_id": "c1", "op": "drop", "bindings": {}})
    assert refused["exit_code"] == 3
    assert check_trace(wide.policy, population, "not a log")["exit_code"] == 3
    # A state that is not known leaves this report alone: it judges trace rules only.
    moves = [{"event": "call", "call_id": "c1", "op": "drop", "bindings": {"reservation": "R01"}}]
    assert check_trace(wide.policy, population, digests(wide.policy, moves))["exit_code"] == 0


def test_validate_prints_every_rule_in_words(tmp_path, capsys):
    rules = more_rules()
    operations = more_operations()
    model = write(tmp_path / "m.orm.json", {**audit.CASES["model"], "operations": operations, "trace_rules": rules})
    assert main(["validate", str(model), "--trace"]) == 0
    lines = capsys.readouterr().out.splitlines()
    said = {rule["id"]: next(line for line in lines if f" {rule['id']}: " in line) for rule in rules}
    assert said["clean_check"] == (
        "  [alethic] clean_check: Each 'cancel' needs an earlier successful 'look_up' with reservation = the reservation of that "
        "'cancel' that returned flown = false, and this must hold when 'cancel' is sent: "
        "reservation_has_flight(reservation = the reservation of that 'cancel', flight = the flight that it returned). "
        "This ends the evidence: a later successful 'move' with reservation = the reservation of that 'cancel'.")
    assert said["checked_once"].endswith("No later call ends this evidence.")
    assert said["read_back_each"].endswith("Nothing else ends this duty.")
    assert "an empty flown_flights" in said["no_flown_list"]
    assert "Each 'move' with flight = \"F09\" needs" in said["f09_needs_check"]
    assert said["one_reason"].startswith("  [alethic] one_reason: Each 'cancel' needs one of these. (1) an earlier successful 'look_up'")
    assert "that returned seats > 2. This ends the evidence: a later successful 'move'" in said["one_reason"]
    assert said["never_seen_flown"] == (
        "  [alethic] never_seen_flown: No 'cancel' may come after a successful 'look_up' with reservation = the reservation "
        "of that 'cancel' that returned flown = true. No later call lifts this.")


# --- repairs of the first review ----------------------------------------------------------- #


def session_over(tmp_path, primitive, facts, rules, *, covers=("has",), results=(), literal=None, **field):
    """A model with one relation from a text key to ``primitive``, and a session over it."""
    said = {key: KEY["rules"]["clean_check"][key] for key in ("source", "status", "provenance")}
    base = {"frame": {"modality": "alethic"}, **said}
    key, value = {"name": "k", "object_type": "k"}, {"name": "v", "object_type": "v"}
    put = [{"retract": {"fact_type": "has", "bind": {"k": "$k"}}},
           {"assert": {"fact_type": "has", "bind": {"k": "$k", "v": "$v"}}}]
    operations = [
        {"id": "put", "reading": "put", "parameters": [key, value], "effects": put, **base},
        {"id": "get", "reading": "get", "parameters": [key], "results": [{**value, **field}], "effects": [], **base}]
    if literal is not None:
        fixed = [put[0], {"assert": {"fact_type": "has", "bind": {"k": "$k", "v": literal}}}]
        operations.append({"id": "fix", "reading": "fix", "parameters": [key], "effects": fixed, **base})
    document = {
        "version": 7, "model_id": "urn:gnd-fixture:exact@1", "source": audit.CASES["model"]["source"],
        "object_types": [{"id": "k", "name": "K", "kind": "value", "primitive": "String"},
                         {"id": "v", "name": "V", "kind": "value", **({"primitive": primitive} if primitive else {})}],
        "fact_types": [{"id": "has", "reading": "{K} has {V}", "roles": [
            {"role_name": "k", "object_type": "k"}, {"role_name": "v", "object_type": "v"}]}],
        "operations": operations, "trace_rules": [{"modality": "alethic", **said, **rule} for rule in rules]}
    policy = load_trace_model(write(tmp_path / "exact.orm.json", document))
    population = load_trace_population(policy, write(tmp_path / "exact.pop.json", {
        "population": {"model": "exact", "model_id": document["model_id"], "source": "fixture", "covers": list(covers)},
        "facts": {"has": facts} if facts else {}}))
    return TraceSession(policy, population, session_id="s"), policy, population


def played(session, *calls, end="completed"):
    """Record calls that settle at once; a result of None is not recorded, and "open" leaves the call
    without an outcome. Returns every finding."""
    rows = []
    for number, (op, bindings, result) in enumerate(calls, start=1):
        done = {"event": "outcome", "call_id": f"c{number}", "status": "succeeded"}
        rows += session.record({"event": "call", "call_id": f"c{number}", "op": op, "bindings": bindings})["findings"]
        if result == "open":
            continue
        rows += session.record(done if result is None else {**done, "result": result})["findings"]
    return rows + (session.record({"event": "end", "session": end})["findings"] if end else [])


READS = {"id": "reads", "type": "result-matches-state", "when": {"op": "get"},
         "current": [{"fact_type": "has", "bind": {"k": "$k", "v": "$result.v"}}]}


@pytest.mark.parametrize(("primitive", "one", "other", "different"), [
    ("Decimal", "+01.00", "1", "1.01"), ("Decimal", "-0", "0.0", "0.1"), ("Rational", "02/04", "1/2", "1/3")])
def test_two_spellings_of_one_exact_number_are_equal(tmp_path, primitive, one, other, different):
    """In the population, an argument, a result, a rule and an effect."""
    back = {"id": "back", "type": "requires-later", "when": {"op": "put"}, "released_by": [],
            "later": {"op": "get", "match": {"k": "$k"}, "result": {"v": "$v"}}}
    first = {"id": "first", "type": "requires-earlier", "when": {"op": "get", "match": {"k": "x"}}, "invalidated_by": [],
             "earlier": {"op": "put", "match": {"k": "$k", "v": one}, "current": [
                 {"fact_type": "has", "bind": {"k": "$k", "v": one}}]}}
    for given, seen, verdict in ((one, other, "pass"), (other, one, "pass"), (one, one, "pass"), (one, different, "fail")):
        session, _, _ = session_over(tmp_path, primitive, [{"k": "y", "v": one}], [READS, back, first], literal=one)
        rows = played(session, ("get", {"k": "y"}, {"v": seen}), ("put", {"k": "x", "v": given}, None),
                      ("get", {"k": "x"}, {"v": seen}), ("fix", {"k": "z"}, None), ("get", {"k": "z"}, {"v": seen}))
        assert [row["verdict"] for row in rows if row["rule"] in ("reads", "back")] == [verdict] * 4
        assert [row["verdict"] for row in rows if row["rule"] == "first"] == ["pass"]


def test_a_missing_value_that_fits_nowhere_is_a_failure(tmp_path):
    """No value of the field could satisfy the rule, so nobody needs to look it up."""
    free = {**READS, "id": "free", "current": [{"fact_type": "has", "bind": {"v": "$result.v"}}]}
    session, _, _ = session_over(tmp_path, "String", [], [READS, free])
    assert [row["verdict"] for row in played(session, ("get", {"k": "x"}, None))] == ["fail", "fail"]
    session, _, _ = session_over(tmp_path, "String", [{"k": "y", "v": "a"}], [READS, free])
    assert [row["verdict"] for row in played(session, ("get", {"k": "x"}, None))] == ["fail", "unchecked"]


def test_missing_names_the_field_and_the_fact_type(tmp_path):
    session, _, _ = session_over(tmp_path, "String", [], [READS], covers=())
    [row] = played(session, ("get", {"k": "x"}, None))
    assert (row["reason_code"], row["evidence"]) == ("trace:missing-result", [])
    assert row["missing"] == [{"call_id": "c1", "field": "v"}, {"fact_type": "has"}]


def test_a_failure_names_the_call_that_came_closest(tmp_path):
    """The older look-up passed the result test. Nobody knows whether the newer one did."""
    rule = {"id": "seen", "type": "requires-earlier", "when": {"op": "put"},
            "earlier": {"op": "get", "match": {"k": "$k"}, "result": {"v": "a"}},
            "invalidated_by": [{"op": "fix", "match": {"k": "$k"}}]}
    session, _, _ = session_over(tmp_path, "String", [], [rule], literal="b")
    rows = played(session, ("get", {"k": "x"}, {"v": "a"}), ("get", {"k": "x"}, None), ("fix", {"k": "x"}, None),
                  ("put", {"k": "x", "v": "a"}, None))
    assert [(row["cause"], row["evidence"]) for row in rows] == [("stale", ["c1", "c3"])]


def test_check_trace_refuses_an_unsupported_model_like_the_other_calls():
    root = audit.REPO_ROOT / "tests/fixtures/reference-corpus/dispatch"
    policy = load_trace_model(root / "model.orm.yaml")
    population = load_trace_population(policy, root / "candidate.pop.json")
    log = digests(policy, [])
    alone = check_trace(policy, population, log)
    whole = api.transition(policy, population, log)
    assert (alone["exit_code"], alone["issues"][0]["rule_id"]) == (3, "trace:unsupported-section")
    assert (whole["exit_code"], whole["issues"][0]["rule_id"], whole["error"]["type"]) == (
        3, "trace:unsupported-section", "TransitionLoadError")


# --- an earlier answer that forbids a call -------------------------------------------------- #


def never(**earlier):
    return {"id": "never", "type": "forbids-earlier", "when": {"op": "put"},
            "earlier": {"op": "get", "match": {"k": "$k"}, **earlier}}


@pytest.mark.parametrize(("one", "other", "verdict"), [("+01.00", "1", "fail"), ("1", "+01.00", "fail"), ("1", "1.01", "pass")])
def test_a_forbidden_answer_may_be_spelled_differently(tmp_path, one, other, verdict):
    session, _, _ = session_over(tmp_path, "Decimal", [], [never(result={"v": "$v"}), never(result={"v": one}) | {"id": "literal"}])
    rows = played(session, ("get", {"k": "x"}, {"v": other}), ("put", {"k": "x", "v": one}, None))
    assert [row["verdict"] for row in rows] == [verdict] * 2


def test_every_doubt_about_a_forbidden_answer_is_named(tmp_path):
    """All of them must be settled before the call is allowed. A certain answer needs none of them."""
    session, _, _ = session_over(tmp_path, "String", [], [never(result={"v": "bad"})])
    calls = [("get", {"k": "x"}, None), ("get", {"k": "x"}, {"v": "good"}), ("get", {"k": "y"}, {"v": "bad"}),
             ("get", {"k": "x"}, "open")]
    [row] = played(session, *calls, ("put", {"k": "x", "v": "a"}, None), end=None)
    assert (row["verdict"], row["reason_code"], row["evidence"]) == ("unchecked", "trace:unsettled-call", ["c1", "c4"])
    assert row["missing"] == [{"call_id": "c1", "field": "v"}, {"call_id": "c4"}]
    session, _, _ = session_over(tmp_path, "String", [], [never(result={"v": "bad"})])
    [row] = played(session, ("get", {"k": "x"}, {"v": "bad"}), *calls, ("put", {"k": "x", "v": "a"}, None), end=None)
    assert (row["verdict"], row["cause"], row["evidence"]) == ("fail", "forbidden", ["c1"])


def test_a_call_does_not_forbid_itself(tmp_path):
    """"At most once for each key": only the second call breaks the rule."""
    once = {"id": "once", "type": "forbids-earlier", "when": {"op": "put"}, "earlier": {"op": "put", "match": {"k": "$k"}}}
    session, _, _ = session_over(tmp_path, "String", [], [once])
    rows = played(session, ("put", {"k": "x", "v": "a"}, None), ("put", {"k": "y", "v": "a"}, None), ("put", {"k": "x", "v": "b"}, None))
    assert [(row["about"], row["verdict"], row["evidence"]) for row in rows] == [
        ("c1", "pass", []), ("c2", "pass", []), ("c3", "fail", ["c1"])]


@pytest.mark.parametrize("change", [
    {"invalidated_by": []}, {"released_by": []}, {"earlier": None},
    {"earlier": {"op": "get", "match": {"k": "$k"}, "current": [{"fact_type": "has", "bind": {"k": "$k"}}]}}])
def test_a_forbidding_rule_has_no_other_keys(tmp_path, change):
    """Nothing lifts such a rule, so a key that seems to do it is refused and not ignored."""
    rule = {key: value for key, value in {**never(), **change}.items() if value is not None}
    with pytest.raises(ModelValidationError):
        session_over(tmp_path, "String", [], [rule])


# --- comparisons and alternatives ----------------------------------------------------------- #


READ_SAID = {key: KEY["rules"]["clean_check"][key] for key in ("modality", "source", "status", "provenance")}


def seen(operator, right="$v", **rule):
    """A put needs an earlier answer for the same key that stands in this relation to ``right``."""
    return {"id": "seen", "type": "requires-earlier", "when": {"op": "put"}, "invalidated_by": [],
            "earlier": {"op": "get", "match": {"k": "$k"}, "result": {"v": {"operator": operator, "right": right}}}, **rule}


@pytest.mark.parametrize(("primitive", "low", "same", "high"), [
    ("Integer", 9, 10, 11), ("Float", 9.5, 10, 10.5), ("Decimal", "9.99", "+010.00", "10.01"), ("Rational", "1/3", "2/4", "2/3"),
    ("Date", "2026-02-28", "2026-03-01", "2026-10-01"),
    ("DateTime", "2026-03-01T11:59:00+02:00", "2026-03-01T10:00:00Z", "2026-03-01T09:00:00-02:00")])
def test_an_answer_is_compared_by_value(tmp_path, primitive, low, same, high):
    """Not as text: 9 is less than 10, and two offsets name moments."""
    middle = {"Decimal": "10", "Rational": "1/2", "DateTime": "2026-03-01T12:00:00+02:00"}.get(primitive, same)
    holds = {"<": [True, False, False], "<=": [True, True, False], ">": [False, False, True], ">=": [False, True, True],
             "!=": [True, False, True]}
    for operator, wanted in holds.items():
        for right in ("$v", middle):
            session, _, _ = session_over(tmp_path, primitive, [], [seen(operator, right)])
            rows = played(session, *(call for key, given in zip("abc", (low, same, high), strict=True) for call in (
                ("get", {"k": key}, {"v": given}), ("put", {"k": key, "v": middle}, None))))
            assert [row["verdict"] == "pass" for row in rows] == wanted, (operator, right)
            assert {row["cause"] for row in rows} <= {None, "result-differs"}


@pytest.mark.parametrize("operator", ["<", "!="])
@pytest.mark.parametrize("kind", ["requires-earlier", "forbids-earlier"])
def test_an_answer_that_cannot_be_compared_is_undecided(tmp_path, kind, operator):
    rule = seen(operator)
    if kind == "forbids-earlier":
        rule = {key: value for key, value in rule.items() if key != "invalidated_by"} | {"type": kind}
    session, policy, population = session_over(tmp_path, "DateTime", [{"k": "x", "v": "2026-01-01T10:00:00Z"}], [rule])
    answer, put = {"v": "2026-03-01T10:00:00"}, {"k": "x", "v": "2026-03-02T10:00:00Z"}
    [row] = played(session, ("get", {"k": "x"}, answer), ("put", put, None))
    assert (row["verdict"], row["reason_code"], row["evidence"]) == ("unchecked", "trace:not-comparable", ["c1"])
    opened = Gate.open(tmp_path / "S1", policy, population, session="S1")
    first = {"call_id": "c1", "op": "get", "bindings": {"k": "x"}}
    opened.dispatch(opened.preview(first).permit, first, lambda _call: answer)
    decision = opened.preview({"call_id": "c2", "op": "put", "bindings": put})
    assert (decision.decision, decision.reason, decision.rules) == ("undecided", "missing-evidence", ("seen",)), decision


@pytest.mark.parametrize("operator", ["!=", "<"])
def test_a_null_answer_cannot_be_compared(tmp_path, operator):
    session, _, _ = session_over(tmp_path, "Integer", [], [seen(operator)], nullable=True)
    [row] = played(session, ("get", {"k": "x"}, {"v": None}), ("put", {"k": "x", "v": 5}, None))
    assert (row["verdict"], row["reason_code"]) == ("unchecked", "trace:not-comparable")


@pytest.mark.parametrize(("primitive", "rule", "issue"), [
    ("String", seen("<"), "trace:incomparable-types"), ("Boolean", seen(">=", True), "trace:incomparable-types"),
    ("Decimal", seen("!=", "$k"), "trace:value-type"), ("Date", seen("<", 1.5), "trace:value-type"),
    ("Integer", seen("<", "$k"), "trace:value-type"), ("Integer", seen("<", "ten"), "trace:value-type"),
    ("Integer", seen("<", "$nobody"), "trace:unknown-parameter"), ("Integer", seen("<", "$result.v"), "trace:value-place"),
    ("Integer", seen("="), None), ("Integer", {**seen("<"), "any_of": [{}, {}]}, None),
    ("Integer", {key: value for key, value in seen("<").items() if key != "earlier"} | {"any_of": []}, None)])
def test_a_comparison_without_meaning_is_refused(tmp_path, primitive, rule, issue):
    with pytest.raises(ModelValidationError) as caught:
        session_over(tmp_path, primitive, [], [rule])
    assert issue is None or issue in {row.rule_id for row in caught.value.issues}


def test_a_list_is_not_compared(tmp_path):
    with pytest.raises(ModelValidationError) as caught:
        session_over(tmp_path, "Integer", [], [seen("<")], many=True)
    assert "trace:value-type" in {row.rule_id for row in caught.value.issues}


def test_a_field_may_have_any_name(tmp_path):
    """The place of a term is not read off its path: a field called ``bind`` is not ``current``."""
    for right in ("$result.bind", "$v"):
        rule = seen("!=", right)
        rule["earlier"]["result"] = {"bind": rule["earlier"]["result"]["v"]}
        if right == "$v":
            session, _, _ = session_over(tmp_path, "Integer", [], [rule], name="bind")
            [row] = played(session, ("get", {"k": "x"}, {"bind": 5}), ("put", {"k": "x", "v": 5}, None))
            assert row["verdict"] == "fail"
        else:
            with pytest.raises(ModelValidationError, match="under current only"):
                session_over(tmp_path, "Integer", [], [rule], name="bind")


def test_a_whole_number_is_compared_with_a_fraction(tmp_path):
    session, _, _ = session_over(tmp_path, "Integer", [], [seen("<", 1.5)])
    rows = played(session, ("get", {"k": "x"}, {"v": 1}), ("put", {"k": "x", "v": 0}, None),
                  ("get", {"k": "y"}, {"v": 2}), ("put", {"k": "y", "v": 0}, None))
    assert [row["verdict"] for row in rows] == ["pass", "fail"]


@pytest.mark.parametrize(("limit", "verdict"), [(4, "fail"), (10, "unchecked")])
def test_a_missing_answer_must_fit_the_comparison_and_the_facts(tmp_path, limit, verdict):
    """The only fact says 9. An unrecorded answer below 4 cannot agree with it."""
    rule = seen("<", limit)
    rule["earlier"]["current"] = [{"fact_type": "has", "bind": {"k": "$k", "v": "$result.v"}}]
    session, _, _ = session_over(tmp_path, "Integer", [{"k": "x", "v": 9}], [rule])
    [row] = played(session, ("get", {"k": "x"}, None), ("put", {"k": "x", "v": 0}, None))
    assert row["verdict"] == verdict


def test_a_missing_answer_may_be_spelled_differently_from_the_fact(tmp_path):
    """The fact is the decimal 1. The answer is a text, so "+01.00" agrees with the fact and is not the text "1"."""
    session, _, _ = session_over(tmp_path, "Decimal", [{"k": "x", "v": "1"}], [seen("!=")])
    model = json.loads((tmp_path / "exact.orm.json").read_text(encoding="utf-8"))
    model["object_types"].append({"id": "code", "name": "Code", "kind": "value", "primitive": "String",
                                  "inherits_reference": False, "subtype_of": ["v"]})
    model["operations"][1]["results"][0]["object_type"] = "code"
    rule = seen("!=", "1")
    rule["earlier"]["current"] = [{"fact_type": "has", "bind": {"k": "$k", "v": "$result.v"}}]
    model["trace_rules"] = [{**READ_SAID, **rule}]
    policy = load_trace_model(write(tmp_path / "code.orm.json", model))
    population = load_trace_population(policy, tmp_path / "exact.pop.json")
    for answer, verdict in ((None, "unchecked"), ({"v": "1"}, "fail"), ({"v": "+01.00"}, "pass")):
        session = TraceSession(policy, population, session_id="s")
        [row] = played(session, ("get", {"k": "x"}, answer), ("put", {"k": "x", "v": "2"}, None))
        assert row["verdict"] == verdict, answer


def test_two_types_of_one_family_with_other_primitives_are_not_compared(tmp_path):
    """"+01.00" and "1" are one decimal and two texts. Which of the two is meant cannot be known."""
    model, _ = gate_airline.documents({})
    model["object_types"] += [
        {"id": "code", "name": "Code", "kind": "value", "primitive": "String", "inherits_reference": False, "subtype_of": ["word"]},
        {"id": "price", "name": "Price", "kind": "value", "primitive": "Decimal", "inherits_reference": False, "subtype_of": ["word"]}]
    operations = {row["id"]: row for row in model["operations"]}
    operations["search_flights"]["results"][0]["object_type"] = "code"
    operations["book_reservation"]["parameters"].append({"name": "price", "object_type": "price"})
    model["trace_rules"] = [gate_airline.looked_up(
        "other", "book_reservation", "search_flights", {"origin": "$origin"}, result={"note": {"operator": "!=", "right": "$price"}})]
    with pytest.raises(ModelValidationError, match="cannot compare 'code' .String. and 'price' .Decimal."):
        load_trace_model(write(tmp_path / "m.orm.json", model))


def reasons(*answers):
    return {"id": "reasons", "type": "requires-earlier", "when": {"op": "put"}, "any_of": [
        {"earlier": {"op": "get", "match": {"k": "$k"}, "result": {"v": answer}}, "invalidated_by": ends}
        for answer, ends in answers]}


def test_one_reason_is_enough(tmp_path):
    """Each reason has its own way to end. A failure names what was seen, a doubt names what to look up."""
    fix = [{"op": "fix", "match": {"k": "$k"}}]
    rule = reasons(("gold", []), ("silver", fix))

    def verdict(*calls):
        session, _, _ = session_over(tmp_path, "String", [], [rule], literal="x")
        [row] = played(session, *calls, ("put", {"k": "a", "v": "x"}, None))
        return row["verdict"], row["cause"] or row["reason_code"], row["evidence"]
    gold, silver, none = (("get", {"k": "a"}, answer) for answer in ({"v": "gold"}, {"v": "silver"}, None))
    done = ("fix", {"k": "a"}, None)
    assert verdict(gold, done) == ("pass", None, ["c1"])
    assert verdict(silver) == ("pass", None, ["c1"])
    assert verdict(silver, done) == ("fail", "no-alternative", ["c1", "c2"])
    assert verdict(silver, done, none) == ("unchecked", "trace:missing-result", ["c3"])
    assert verdict(none, silver) == ("pass", None, ["c2"])
    assert verdict() == ("fail", "no-alternative", [])


# --- repairs of the second review ---------------------------------------------------------- #


def two_relations(tmp_path, atoms, *, first, second, covers, calls, **options):
    """One read of ``x`` without its value, judged against ``has`` and ``allowed``."""
    said = {key: KEY["rules"]["clean_check"][key] for key in ("source", "status", "provenance")}
    base = {"frame": {"modality": "alethic"}, **said}
    key, value = {"name": "k", "object_type": "k"}, {"name": "v", "object_type": "v"}
    roles = [{"role_name": "k", "object_type": "k"}, {"role_name": "v", "object_type": "v"}]
    atom = {"fact_type": "has", "bind": {"k": "$k", "v": "$v"}}
    document = {
        "version": 7, "model_id": "urn:gnd-fixture:two@1", "source": audit.CASES["model"]["source"],
        "object_types": [{"id": n, "name": n.upper(), "kind": "value", "primitive": "String"} for n in ("k", "v")],
        "fact_types": [{"id": n, "reading": f"{{K}} {n} {{V}}", "roles": roles} for n in ("has", "allowed")],
        "operations": [
            {"id": "give", "reading": "give", "parameters": [key, value], "effects": [{"assert": atom}], **base},
            {"id": "take", "reading": "take", "parameters": [key, value], "effects": [{"retract": atom}], **base},
            {"id": "get", "reading": "get", "parameters": [key], "results": [value], "effects": [], **base}],
        "trace_rules": [{"id": "agrees", "type": "result-matches-state", "when": {"op": "get"}, "modality": "alethic",
                         "current": [{"fact_type": n, "bind": {"k": "$k", "v": "$result.v"}} for n in atoms], **said},
                        {"id": "still", "type": "requires-earlier", "when": {"op": "give"}, "modality": "alethic",
                         "earlier": {"op": "get", "match": {"k": "$k"},
                                     "current": [{"fact_type": n, "bind": {"k": "$k", "v": "$result.v"}} for n in atoms]},
                         "invalidated_by": [], **said}]}
    policy = load_trace_model(write(tmp_path / "two.orm.json", document))
    facts = {n: [{"k": "x", "v": v} for v in row] for n, row in (("has", first), ("allowed", second)) if row}
    population = load_trace_population(policy, write(tmp_path / "two.pop.json", {
        "population": {"model": "two", "model_id": document["model_id"], "source": "fixture", "covers": covers},
        "facts": facts}))
    return played(TraceSession(policy, population, session_id="s", **options), *calls)


@pytest.mark.parametrize("atoms", [["has", "allowed"], ["allowed", "has"]])
@pytest.mark.parametrize("covers", [["allowed"], []])
def test_the_order_of_the_facts_does_not_matter(tmp_path, atoms, covers):
    """The only value that ``allowed`` could take was removed from ``has``."""
    calls = [("take", {"k": "x", "v": "a"}, None), ("get", {"k": "x"}, None)]
    [row] = two_relations(tmp_path, atoms, first=[], second=["a"], covers=covers, calls=calls)
    assert row["verdict"] == ("fail" if covers else "unchecked")  # uncovered: allowed(x, b) may hold as well


def test_a_long_rule_ends_in_a_verdict(tmp_path):
    for limit, reason in ((1, "trace:work-limit"), (DEFAULT_MAX_WORK, "trace:missing-result")):
        [row] = two_relations(tmp_path, ["has"] * 1200, first=[], second=[], covers=[],
                              calls=[("get", {"k": "x"}, None)], max_work=limit)
        assert (row["verdict"], row["reason_code"]) == ("unchecked", reason)


def test_an_unsettled_write_that_could_supply_the_fact_is_named(tmp_path):
    calls = [("get", {"k": "x"}, None), ("give", {"k": "x", "v": "a"}, "open"), ("give", {"k": "x", "v": "b"}, None)]
    rows = two_relations(tmp_path, ["has"], first=[], second=[], covers=["has"], calls=calls)
    [row] = [row for row in rows if row["about"] == "c3"]
    assert (row["reason_code"], row["evidence"]) == ("trace:missing-result", ["c1", "c2"])
    assert row["missing"] == [{"call_id": "c1", "field": "v"}, {"call_id": "c2"}]


def test_work_that_ran_out_elsewhere_ends_every_duty(tmp_path):
    back = {"id": "back", "type": "requires-later", "when": {"op": "put"}, "released_by": [],
            "later": {"op": "get", "match": {"k": "$k"}}}
    seen = {"id": "seen", "type": "requires-earlier", "when": {"op": "fix"}, "invalidated_by": [],
            "earlier": {"op": "get", "match": {"k": "$k"}}}
    _, policy, population = session_over(tmp_path, "String", [], [back, seen], literal="b")
    session = TraceSession(policy, population, session_id="s", max_work=0)
    rows = played(session, ("put", {"k": "x", "v": "a"}, None), ("fix", {"k": "z"}, None), end=None)
    assert [(row["rule"], row["reason_code"]) for row in rows] == [
        ("back", "trace:work-limit"), ("seen", "trace:work-limit")]
    assert session.pending == []


def test_a_broken_text_is_refused_at_the_same_place(wide):
    policy, population = wide.policy, wide.populations["booked"][0]
    sent = {"event": "call", "call_id": "c1", "op": "look_up", "bindings": {"reservation": "R01"}}
    broken = {"event": "outcome", "call_id": "c1", "status": "succeeded", "result": {"flight": "\ud800"}}
    session = TraceSession(policy, population, session_id="s")
    session.record(sent)
    with pytest.raises(TraceLogError) as caught:
        session.record(broken)
    issue = caught.value.issues[0]
    assert (issue.rule_id, issue.path) == ("transition:steps-shape", "$.events[2].result.flight")


def test_transition_takes_a_work_limit(wide):
    policy, population = wide.policy, wide.populations["booked"][0]
    log = digests(policy, busy(4, 1))
    alone = check_trace(policy, population, log, max_work=3)["trace"]
    assert api.transition(policy, population, log, max_work=3)["trace"]["findings"] == alone["findings"]
    assert any(row["reason_code"] == "trace:work-limit" for row in alone["findings"])
    with pytest.raises(ValueError, match="max_work"):
        api.transition(policy, population, log, max_work=-1)
    with pytest.raises(ValueError, match="call log"):
        api.transition(policy._model, population, {"steps_schema": 1}, max_work=1)
