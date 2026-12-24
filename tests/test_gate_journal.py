"""The mechanics of the runtime gate, with a TEST DOUBLE of the checker.

Nothing here shows that the gate enforces a policy. ``test_runtime_monitor.py``
does that with the real checker.
"""
from __future__ import annotations

import copy
import json
import multiprocessing
import pickle
import random
import threading
import time
from pathlib import Path
from unittest import mock

import pytest
from gate_scenarios import SCENARIOS, Run

from gnd import gate


def test_without_a_loaded_policy_no_session_opens(tmp_path):
    with pytest.raises(TypeError, match="load_trace_model"):
        gate.Gate.open(tmp_path / "S1", object(), object(), session="S1")
    assert list(tmp_path.iterdir()) == []


@pytest.fixture
def double():
    import gate_double
    with gate_double.installed():
        yield gate_double


CASES = [(name, mode) for name, row in SCENARIOS.items() for mode in row.get("modes", ["threads"])]


@pytest.mark.parametrize(("name", "mode"), CASES)
def test_scenario(double, tmp_path, name, mode):
    Run(SCENARIOS[name], tmp_path, mode=mode).play()


# --- beyond the scenarios -------------------------------------------------------- #

CALL = {"call_id": "c1", "op": "write", "bindings": {"who": "R01"}}


def desk(double, **policy):
    """One writing and one reading operation, one mandatory rule that holds for every write."""
    text = {"who": "text"}
    operations = {"write": {"arguments": text, "result": {"note": "text"}, "effects": True, "preconditions": True},
                  "read": {"arguments": text, "result": {"note": "text"}, "effects": False, "preconditions": False}}
    options = {"rules": {"checked": ("requires-earlier", "alethic")}, "state_rules": {"tidy": "alethic"},
               "says": {"write": {"checked": "pass"}}, **policy}
    return double.Policy(operations, **options)


def opened(folder, policy, **settings):
    from gate_double import Facts
    return gate.Gate.open(folder / "S1", policy, Facts(), session="S1",
                          settings=gate.GateSettings(**{"read_only": {"read"}, **settings}))


@pytest.mark.parametrize("one_permit", [True, False])
def test_two_threads_never_both_run(double, tmp_path, one_permit):
    policy = desk(double)
    for number in range(100):
        session, runs, outcomes = opened(tmp_path / str(number), policy), [], []
        calls = [CALL, CALL if one_permit else {**CALL, "call_id": "c2"}]
        permits = [session.preview(call).permit for call in calls]
        ready = threading.Barrier(2)

        def go(permit, call, session=session, ready=ready, runs=runs, outcomes=outcomes):
            ready.wait(10)
            outcomes.append(session.dispatch(permit, call, lambda _: runs.append(1)))
        threads = [threading.Thread(target=go, args=(permits[0] if one_permit else permit, call))
                   for permit, call in zip(permits, calls, strict=True)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join(30)
        assert len(runs) == 1
        assert sorted(outcome.started for outcome in outcomes) == [False, True]


def _racer(folder, call_id, ready, results):
    import gate_double
    with gate_double.installed():
        for number in range(20):
            session = opened(Path(folder) / str(number), desk(gate_double))
            call = {**CALL, "call_id": call_id}
            answer = session.preview(call)
            ready.wait(60)
            outcome = session.dispatch(answer.permit, call, lambda _: None)
            results.put((number, outcome.started))
            ready.wait(60)


@pytest.mark.parametrize("second", ["c1", "c2"])
def test_two_processes_never_both_run(tmp_path, second):
    context = multiprocessing.get_context("spawn")
    ready, results = context.Barrier(2), context.Queue()
    children = [context.Process(target=_racer, args=(str(tmp_path), name, ready, results)) for name in ("c1", second)]
    for child in children:
        child.start()
    found = [results.get(timeout=60) for _ in range(40)]
    for child in children:
        child.join(60)
    assert sorted(found) == [(number, started) for number in range(20) for started in (False, True)]


def _hangs(folder, running):
    import gate_double
    with gate_double.installed():
        session = opened(Path(folder), desk(gate_double))
        session.dispatch(session.preview(CALL).permit, CALL, lambda _: (running.set(), time.sleep(120)))


def test_a_running_call_belongs_to_its_process_until_that_process_dies(double, tmp_path):
    context = multiprocessing.get_context("spawn")
    running = context.Event()
    child = context.Process(target=_hangs, args=(str(tmp_path), running))
    child.start()
    try:
        assert running.wait(60)
        session = opened(tmp_path, desk(double))
        for action in (lambda: session.recover("c1", source="operator"),
                       lambda: session.reconcile("c1", "failed", source="operator"),
                       lambda: session.finish("aborted")):
            with pytest.raises(gate.GateError) as error:
                action()
            assert error.value.cause == "busy"
    finally:
        child.kill()
        child.join(60)
    session.recover("c1", source="operator")
    assert session.log()["events"][-1]["status"] == "unknown"


def _edit(path, **changes):
    def change(report):
        target = report
        for key in path:
            target = target[key]
        target.update(changes)
    return change


STEP = ("report", "transition", "steps", -1)
ROW = ("trace", "calls", -1)
FINDING = ("trace", "findings", 0)
REPORT_FAULTS = {
    "another report version": _edit((), schema_version=17),
    "no trace half": _edit((), trace=None),
    "no state half": _edit((), report=None),
    "an unknown inner version": _edit(("report",), schema_version=99),
    "about another log": _edit(("trace",), log_digest="sha256:0"),
    "about another model": _edit(("trace",), model_digest="sha256:0"),
    "partial history": _edit(("trace",), history="partial"),
    "a rule twice": lambda r: r["trace"]["findings"].append(dict(r["trace"]["findings"][0])),
    "a rule in two places": lambda r: r["trace"]["not_applicable"].append({"about": "c1", "rules": ["checked"]}),
    "a rule missing": lambda r: r["trace"]["findings"].clear(),
    "an unknown rule": _edit(FINDING, rule="other"),
    "an unknown verdict": _edit(FINDING, verdict="fine"),
    "another modality": _edit(FINDING, modality="deontic"),
    "unchecked for an unknown reason": _edit(FINDING, verdict="unchecked", reason_code="trace:new"),
    "the call is missing": lambda r: r["trace"]["calls"].pop(),
    "the call is not proposed": _edit(ROW, status="succeeded"),
    "another operation in the call": _edit(ROW, operation="read"),
    "no step number": _edit(ROW, step=None),
    "step zero": _edit(ROW, step=0),
    "a step that does not exist": _edit(ROW, step=9),
    "an unknown start state": _edit(ROW, start_state="maybe"),
    "no steps": lambda r: r["report"]["transition"]["steps"].clear(),
    "another operation in the step": _edit(STEP, operation="read"),
    "a state rule is missing after the call": _edit((*STEP, "intermediate"), verdicts=[]),
    "an unknown step kind": lambda r: r["report"]["transition"]["steps"][-1]["verdicts"].append(
        {"kind": "new", "modality": "alethic", "verdict": "pass", "obligation": None}),
    "exit 3 without a reason": _edit((), exit_code=3, trace=None, report=None),
}


@pytest.mark.parametrize("name", REPORT_FAULTS)
def test_a_report_the_gate_cannot_trust_allows_nothing(double, tmp_path, name):
    policy = desk(double)
    session = opened(tmp_path, policy)
    assert session.preview(CALL).decision == "allow"
    policy.fault = double.changed(REPORT_FAULTS[name])
    answer = session.preview(CALL)
    assert (answer.decision, answer.reason, answer.permit) == ("undecided", "check-failed", None)


@pytest.mark.parametrize("kind", [  # written out: a kind that the gate forgets must fail here
    "assert-redundant", "compiled-subset", "create-freshness", "dynamic-rule", "frame-delta", "intermediate-unloadable",
    "precondition", "retract-target"])
def test_each_kind_of_step_entry_decides(double, tmp_path, kind):
    policy = desk(double)
    session = opened(tmp_path, policy)
    for modality, verdict, expected in [
            ("alethic", "pass", ("allow", "rules-hold")), ("alethic", "vacuous", ("allow", "rules-hold")),
            ("alethic", "fail", ("block", "rule-failed")), ("alethic", "unchecked", ("undecided", "missing-evidence")),
            ("deontic", "warning", ("allow", "rules-hold")), ("deontic", "unchecked", ("allow", "rules-hold")),
            ("alethic", "warning", ("undecided", "check-failed")), ("new", "pass", ("undecided", "check-failed"))]:
        policy.says = {"write": {"checked": "pass", "step": [(kind, modality, verdict)]}}
        answer = session.preview(CALL)
        assert (answer.decision, answer.reason) == expected, (modality, verdict)
        if answer.decision != "allow" and answer.reason != "check-failed":
            assert kind in answer.rules  # a failure without a rule ID is named by its kind


@pytest.mark.parametrize(("verdict", "expected"), [
    ("fail", ("block", "rule-failed")), ("unchecked", ("undecided", "missing-evidence"))])
def test_a_state_rule_after_the_call_decides(double, tmp_path, verdict, expected):
    session = opened(tmp_path, desk(double, says={"write": {"checked": "pass", "state": {"tidy": verdict}}}))
    answer = session.preview(CALL)
    assert (answer.decision, answer.reason, answer.rules) == (*expected, ("tidy",))


def test_a_finding_about_an_earlier_call_stops_only_writes(double, tmp_path):
    policy = desk(double, says={"c1": {"checked": "pass"}, "c2": {}, "c3": {"checked": "pass"}})
    session = opened(tmp_path, policy)
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    policy.says = {"c1": {"checked": "fail"}, "c3": {"checked": "pass"}}
    assert session.preview({**CALL, "call_id": "c2", "op": "read"}).decision == "allow"
    answer = session.preview({**CALL, "call_id": "c3"})
    assert (answer.decision, answer.reason, answer.rules) == ("block", "earlier-violation", ("checked",))


@pytest.mark.parametrize(("found", "name"), [
    ({"state": {"tidy": "fail"}}, "tidy"),
    ({"step": [("dynamic-rule", "alethic", "fail", "never_drops")]}, "never_drops")])
def test_an_earlier_failure_in_the_state_stops_only_writes(double, tmp_path, found, name):
    policy = desk(double)
    session = opened(tmp_path, policy)
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    policy.says = {"c1": {"checked": "pass", **found}, "write": {"checked": "pass"}}
    assert session.preview({**CALL, "call_id": "c2", "op": "read"}).decision == "allow"
    answer = session.preview({**CALL, "call_id": "c2"})
    assert (answer.decision, answer.reason, answer.rules) == ("block", "earlier-violation", (name,))


def _value(rng, depth=0):
    kinds = [lambda: None, lambda: rng.random() < 0.5, lambda: rng.randint(-(10 ** 40), 10 ** 40), lambda: rng.uniform(-9, 9),
             lambda: float(rng.choice(["nan", "inf", "-inf", "1e308"])),
             lambda: "".join(chr(rng.choice([0, 34, 65, 92, 0x3b1, 0xd800, 0x1f600])) for _ in range(rng.randrange(6)))]
    if depth < 4:
        kinds += [lambda: [_value(rng, depth + 1) for _ in range(rng.randrange(4))],
                  lambda: {str(_value(rng, 9)): _value(rng, depth + 1) for _ in range(rng.randrange(4))}]
    return rng.choice(kinds)()


def _call(rng):
    """A legal call with none, one or more parts replaced, or no call at all."""
    if rng.random() < 0.2:
        return _value(rng)
    call = {"call_id": "c1", "op": rng.choice(["write", "read"]), "bindings": {"who": "R01"}}
    for key in list(call):
        if rng.random() < 0.25:
            call[key] = _value(rng)
    if rng.random() < 0.3 and isinstance(call["bindings"], dict):
        call["bindings"]["who"] = _value(rng)
    return call


def _encodes(call):
    try:
        json.dumps(call, ensure_ascii=False).encode("utf-8")
    except UnicodeEncodeError:
        return False
    return True


def test_any_value_as_a_call_gets_an_answer(double, tmp_path):
    session, rng, answers = opened(tmp_path, desk(double)), random.Random(477), set()
    before = session.log()
    for _ in range(3000):
        call = _call(rng)
        answer = session.preview(call)
        legal = (isinstance(call, dict) and call.keys() == {"call_id", "op", "bindings"}
                 and isinstance(call["call_id"], str) and 0 < len(call["call_id"]) <= 200
                 and call["op"] in ("write", "read") and isinstance(call["bindings"], dict)
                 and call["bindings"].keys() == {"who"} and isinstance(call["bindings"]["who"], str)
                 and _encodes(call))
        assert (answer.decision, answer.reason == "invalid-request") == (("allow", False) if legal else ("block", True)), call
        answers.add(answer.decision)
    assert answers == {"allow", "block"}
    assert session.log() == before


def test_hostile_objects_as_calls_are_refused(double, tmp_path):
    class Text(str):
        __slots__ = ()

    class Dict(dict):
        pass

    deep = []
    for _ in range(100_000):
        deep = [deep]
    session = opened(tmp_path, desk(double))
    for call in (Dict(CALL), {**CALL, "op": Text("write")}, {**CALL, "bindings": {"who": Text("R01")}},
                 {**CALL, "bindings": {"who": deep}}, {**CALL, "bindings": {"who": float("nan")}},
                 {**CALL, "bindings": {"who": 10 ** 5000}}, {**CALL, "bindings": {1: "R01"}},
                 {**CALL, "bindings": {"who": "\ud800"}}, {**CALL, "extra": 1}, object()):
        answer = session.preview(call)
        assert (answer.decision, answer.reason) == ("block", "invalid-request")


@pytest.mark.parametrize("sent", [True, 1.0, "1"])
def test_a_value_that_looks_alike_is_another_call(double, tmp_path, sent):
    policy = desk(double)
    policy.operations["write"]["arguments"] = {"who": "whole number"}
    session = opened(tmp_path, policy)
    call = {**CALL, "bindings": {"who": 1}}
    outcome = session.dispatch(session.preview(call).permit, {**CALL, "bindings": {"who": sent}}, pytest.fail)
    assert (outcome.started, outcome.reason) == (False, "altered")


@pytest.mark.parametrize("result", [
    [1], "text", {"note": float("nan")}, {"note": object()}, {"note": 5}, {"other": "x"}, {1: "x"},
    {"note": "\ud800"}, {"note": ("x",)}])
def test_a_result_that_cannot_be_recorded_leaves_the_call_unknown(double, tmp_path, result):
    session = opened(tmp_path, desk(double))
    outcome = session.dispatch(session.preview(CALL).permit, CALL, lambda _: result)
    assert (outcome.started, outcome.status, outcome.recorded) == (True, "unknown", True)
    assert session.preview({**CALL, "call_id": "c2"}).reason == "unresolved-write"
    assert opened(tmp_path, desk(double)).log() == session.log()


def test_what_is_recorded_is_what_was_checked(double, tmp_path):
    policy, result = desk(double), {"note": "checked"}
    session = opened(tmp_path, policy)
    answer = session.preview(CALL)

    def change_the_live_result(report, _proposed):
        result["note"] = "changed later"
        return report
    policy.fault = change_the_live_result
    session.dispatch(answer.permit, CALL, lambda _: result)
    assert session.log()["events"][-1]["result"] == {"note": "checked"}


def test_an_interrupted_tool_is_recorded_and_the_interrupt_goes_on(double, tmp_path):
    def tool(_):
        raise KeyboardInterrupt
    session = opened(tmp_path, desk(double))
    with pytest.raises(KeyboardInterrupt):
        session.dispatch(session.preview(CALL).permit, CALL, tool)
    assert session.log()["events"][-1] == {"event": "outcome", "call_id": "c1", "status": "unknown"}


def test_limits_stop_a_check_before_it_starts(double, tmp_path):
    session = opened(tmp_path, desk(double), max_calls=1)
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    started = double.CheckerDouble.started
    answer = session.preview({**CALL, "call_id": "c2"})
    assert (answer.decision, answer.reason, answer.cause) == ("undecided", "check-failed", "max_calls")
    assert double.CheckerDouble.started == started
    with pytest.raises(gate.GateError, match="max_facts"):  # the facts never change, so this is refused at the start
        opened(tmp_path / "other", desk(double), max_facts=1)
    assert double.CheckerDouble.started == started
    assert not (tmp_path / "other").exists()


def test_permits_and_decisions_cannot_be_made_or_misread(double, tmp_path):
    session = opened(tmp_path, desk(double))
    answer = session.preview(CALL)
    with pytest.raises(TypeError):
        gate.Permit()
    for copier in (copy.copy, copy.deepcopy, pickle.dumps):
        with pytest.raises(TypeError):
            copier(answer.permit)
    with pytest.raises(TypeError):
        bool(answer)
    for fake in (None, True, object.__new__(gate.Permit)):
        assert session.dispatch(fake, CALL, pytest.fail).reason == "foreign"
    assert "R01" not in repr(answer)


def test_the_journal_is_private_and_refuses_what_it_did_not_write(double, tmp_path):
    session = opened(tmp_path, desk(double))
    session.preview({**CALL, "op": "unknown", "bindings": {"who": "SECRET"}})
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    folder = tmp_path / "S1"
    assert folder.stat().st_mode & 0o777 == 0o700
    files = [path for path in folder.rglob("*") if path.is_file()]
    assert files
    assert {path.stat().st_mode & 0o777 for path in files} == {0o600}
    assert not any(b"SECRET" in path.read_bytes() for path in files)

    (folder / ".gnd-staging-000003.json-0123456789abcdef").write_text("left by a crash")
    opened(tmp_path, desk(double))
    for name in ("notes.txt", ".gnd-staging-000003.json-xyz", "000009.json", "000003.json.bak"):
        (folder / name).write_text("{}")
        with pytest.raises(gate.GateError) as error:
            opened(tmp_path, desk(double))
        assert error.value.cause == "journal-refused"
        (folder / name).unlink()
    (folder / "000003.json").symlink_to(folder / "000000.json")
    with pytest.raises(gate.GateError):
        opened(tmp_path, desk(double))
    (folder / "000003.json").unlink()
    folder.chmod(0o755)
    with pytest.raises(gate.GateError):
        opened(tmp_path, desk(double))


def test_a_host_must_say_who_settled_a_call(double, tmp_path):
    def tool(_):
        raise TimeoutError
    session = opened(tmp_path, desk(double))
    session.dispatch(session.preview(CALL).permit, CALL, tool)
    for source in ("", "  ", None):
        with pytest.raises(gate.GateError, match="source"):
            session.reconcile("c1", "succeeded", {"note": "x"}, source=source)
    with pytest.raises(gate.GateError, match="unknown-result-field"):
        session.reconcile("c1", "succeeded", {"other": "x"}, source="operator")
    session.reconcile("c1", "succeeded", {"note": "x"}, source="operator")
    assert session.log()["events"][-1]["result"] == {"note": "x"}


@pytest.mark.parametrize("settings", [
    {"read_only": "read"}, {"read_only": {1}}, {"max_calls": 0}, {"max_work": True}, {"check_deadline": float("nan")},
    {"audit_after": ["checked"]}, {"audit_after": {"checked": "read"}}])
def test_settings_that_make_no_sense_are_refused(settings):
    with pytest.raises((TypeError, ValueError)):
        gate.GateSettings(**settings)


@pytest.mark.parametrize("settings", [
    {"read_only": {"write"}}, {"read_only": {"other"}}, {"audit_after": {"other": {"read"}}},
    {"audit_after": {"checked": {"write"}}}])
def test_settings_that_contradict_the_model_are_refused(double, tmp_path, settings):
    with pytest.raises(gate.GateError, match="settings"):
        opened(tmp_path, desk(double), **settings)
    assert list(tmp_path.iterdir()) == []


def damage(folder, how):
    if how == "changed":
        (folder / "000002.json").write_bytes((folder / "000002.json").read_bytes().replace(b"succeeded", b"failed"))
    elif how == "stray file":
        (folder / "notes.txt").write_text("{}")
    else:
        (folder / how).unlink()


@pytest.mark.parametrize("how", ["changed", "stray file", "000001.json", "000002.json"])
def test_an_open_gate_notices_a_damaged_journal(double, tmp_path, how):
    session, runs = opened(tmp_path, desk(double)), []
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    after = {**CALL, "call_id": "c2"}
    permit = session.preview(after).permit
    damage(tmp_path / "S1", how)
    answer = session.preview(after)
    assert (answer.decision, answer.reason) == ("block", "journal-refused")
    assert session.dispatch(permit, after, runs.append).reason == "journal-refused"
    assert runs == []


def test_a_file_added_during_the_listing_is_no_gap(double, tmp_path, monkeypatch):
    session = opened(tmp_path, desk(double))
    session.dispatch(session.preview(CALL).permit, CALL, lambda _: None)
    entries = [entry for entry in gate.os.scandir(tmp_path / "S1") if entry.name != "000001.json"]
    monkeypatch.setattr(gate.os, "scandir", lambda _: entries)
    assert opened(tmp_path, desk(double)).log() == session.log()


def test_a_tool_that_closes_files_is_still_reported_as_run(double, tmp_path, monkeypatch):
    session, handles, open_file = opened(tmp_path, desk(double)), [], gate.os.open
    permit = session.preview(CALL).permit

    def noted(path, *arguments, **options):
        handle = open_file(path, *arguments, **options)
        if Path(path).name == "lock":
            handles.append(handle)
        return handle

    monkeypatch.setattr(gate.os, "open", noted)
    outcome = session.dispatch(permit, CALL, lambda _: gate.os.close(handles.pop()))
    assert (outcome.started, outcome.status, outcome.recorded) == (True, "succeeded", True)


def test_a_new_session_folder_is_flushed_to_the_disk(double, tmp_path, monkeypatch):
    flushed, fsync = [], gate.os.fsync
    monkeypatch.setattr(gate.os, "fsync", lambda handle: (flushed.append(gate.os.fstat(handle).st_ino), fsync(handle)))
    opened(tmp_path / "new" / "tree", desk(double))
    assert {folder.stat().st_ino for folder in (tmp_path, tmp_path / "new", tmp_path / "new" / "tree")} <= set(flushed)


def test_a_first_open_that_was_killed_is_flushed_by_the_next(double, tmp_path, monkeypatch):
    flushed, fsync = [], gate.os.fsync
    monkeypatch.setattr(gate.os, "fsync", mock.Mock(side_effect=KeyboardInterrupt))
    with pytest.raises(KeyboardInterrupt):
        opened(tmp_path / "new" / "tree", desk(double))
    monkeypatch.setattr(gate.os, "fsync", lambda handle: (flushed.append(gate.os.fstat(handle).st_ino), fsync(handle)))
    opened(tmp_path / "new" / "tree", desk(double))
    assert {folder.stat().st_ino for folder in (tmp_path, tmp_path / "new", tmp_path / "new" / "tree")} <= set(flushed)


def test_a_session_continues_below_a_folder_that_cannot_be_listed(double, tmp_path):
    (tmp_path / "shut").mkdir()
    opened(tmp_path / "shut", desk(double))
    (tmp_path / "shut").chmod(0o311)
    try:
        assert opened(tmp_path / "shut", desk(double)).preview(CALL).decision == "allow"
    finally:
        (tmp_path / "shut").chmod(0o755)


@pytest.mark.parametrize("result", [[1], {"note": float("nan")}, {"note": object()}])
@pytest.mark.parametrize("settled", [False, True])
def test_a_host_mistake_is_a_gate_error(double, tmp_path, result, settled):
    def tool(_):
        raise TimeoutError
    session = opened(tmp_path, desk(double))
    session.dispatch(session.preview(CALL).permit, CALL, tool)
    if settled:
        session.reconcile("c1", "failed", source="operator")
    with pytest.raises(gate.GateError, match="result"):
        session.reconcile("c1", "succeeded", result, source="operator")
    with pytest.raises(gate.GateError, match="not-unknown"):
        session.reconcile(["c1"], "failed", source="operator")
    with pytest.raises(gate.GateError, match="not-open"):
        session.recover(["c1"], source="operator")


def test_a_folder_of_another_user_is_refused(double, tmp_path, monkeypatch):
    opened(tmp_path, desk(double))
    monkeypatch.setattr(gate.os, "getuid", lambda: (tmp_path / "S1").stat().st_uid + 1)
    with pytest.raises(gate.GateError, match="only its owner"):
        opened(tmp_path, desk(double))


def test_a_start_that_already_breaks_a_changed_rule_stops_writes(double, tmp_path):
    policy = desk(double)
    session = opened(tmp_path, policy)
    policy.fault = double.changed(lambda report: report["report"]["transition"]["pre_snapshot_verdicts"].append(
        double.entry("dynamic-rule", "alethic", "fail", "never_drops")))
    answer = session.preview(CALL)
    assert (answer.decision, answer.reason, answer.rules) == ("block", "earlier-violation", ("never_drops",))


def test_a_late_check_of_a_result_allows_nothing(double, tmp_path, monkeypatch):
    """The answer of a tool is a fact, so it is recorded. A later call needs a check of its own that is in time."""
    session, now = opened(tmp_path, desk(double)), [0.0]
    permit = session.preview(CALL).permit

    def clock():
        now[0] += 100.0
        return now[0]

    monkeypatch.setattr(gate.time, "monotonic", clock)
    assert session.dispatch(permit, CALL, lambda _: None).status == "succeeded"
    answer = session.preview({**CALL, "call_id": "c2"})
    assert (answer.decision, answer.cause, answer.permit) == ("undecided", "deadline", None)
