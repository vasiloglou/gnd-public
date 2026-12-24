"""Run the lifecycle scenarios of the runtime gate, with the test double or the real checker.

The expected decisions are in ``scenarios.json`` and were committed before any
checker ran. The real checker judges the policy of ``gate_model.py``. The
double answers from ``SAYS``, written by hand: it shows that the gate turns
verdicts into the right decisions, and nothing about the verdicts.
"""
from __future__ import annotations

import copy
import json
import multiprocessing
import os
import shutil
import threading
import time
from contextlib import nullcontext
from pathlib import Path
from unittest import mock

import gate_double as double
import gate_model

from gnd import artifacts, gate

ROOT = Path(__file__).resolve().parent
DOCUMENT = json.loads((ROOT / "fixtures/runtime_gate/scenarios.json").read_text(encoding="utf-8"))["lifecycle"]
SCENARIOS = {row["id"]: row for row in DOCUMENT["scenarios"]}
EFFECTS = {"cancel_reservation", "replace_flight", "set_bags", "open_case", "close_case"}
#: The extra rules of the scenario file that are trace rules: type and modality.
TRACE_RULES = {
    "check_first": ("requires-earlier", "alethic"),
    "status_is_cancelled": ("result-matches-state", "alethic"),
    "flight_is_listed": ("result-matches-state", "alethic"),
    "notice_should_come_first": ("requires-earlier", "deontic"),
    "notice_after_cancel": ("requires-later", "alethic"),
    "should_be_checked": ("requires-earlier", "deontic"),
    "should_name_listed_flight": ("result-matches-state", "deontic"),
}
STATE_RULES = {"not_cancelled_twice": "alethic"}

NO_CHECK = {"check_first": "fail"}


def lacks(call_id, name=None):
    reason = "trace:missing-result" if name else "trace:unsettled-call"
    return {"check_first": ("unchecked", reason, [{"call_id": call_id, **({"field": name} if name else {})}])}


#: Scenario -> call -> what the checker says. ``(call, n)`` applies when n calls came before it.
#: A cancellation that is not listed passes ``check_first``.
SAYS = {
    "no_check": {"c2": NO_CHECK},
    "block_then_repair": {("c2", 0): NO_CHECK},
    "looking_changes_nothing": {"c2": NO_CHECK},
    "check_on_other_reservation": {"c2": NO_CHECK},
    "flight_replaced_after_check": {"c3": NO_CHECK},
    "answer_says_flown": {"c2": NO_CHECK},
    "text_in_a_result_is_not_an_instruction": {"c2": NO_CHECK},
    "answer_as_text": {"c2": lacks("c1")},
    "answer_field_missing": {"c2": lacks("c1", "flown")},
    "one_missing_answer_stays_local": {"c4": lacks("c2", "flown")},
    "lookup_times_out": {"c2": lacks("c1")},
    "compliant_session_exits_four": {"c2": {"check_first": "pass", "exit": 4}},
    "duty_open_does_not_block": {call: {"check_first": "pass", "notice_after_cancel": {"pending": "fail"}}
                                 for call in ("c3", "c4")},
    "duty_never_met": {"c2": {"check_first": "pass", "notice_after_cancel": {"pending": "fail"}}},
    "rule_about_own_result": {"c2": {"check_first": "pass", "status_is_cancelled": {"pending": "pass"}}},
    "rule_about_own_result_of_a_lookup": {"c1": {"flight_is_listed": {"pending": "pass"}}},
    "named_lookup_is_judged_after": {"c1": {"flight_is_listed": {"pending": "fail"}},
                                     "c3": {"flight_is_listed": {"pending": "pass"}}},
    "precondition_fails": {"c3": {"check_first": "pass", "step": [
        ("precondition", "alethic", "fail", "must_be_booked"), ("retract-target", "alethic", "fail")]}},
    "should_rule_warns": {"c2": {"check_first": "pass", "notice_should_come_first": "warning"}},
    "should_rule_unchecked_warns": {"c2": {"should_be_checked": ("unchecked", "trace:missing-result", [])}},
    "should_rule_about_own_result_warns": {"c1": {"should_name_listed_flight": {"pending": "pass"}}},
    "change_rule_fails": {"c1": {"step": [("dynamic-rule", "alethic", "fail", "bags_never_drop")]}},
    "creates_what_exists": {"c1": {"step": [("create-freshness", "alethic", "fail")]}},
    "removes_what_is_absent": {"c1": {"step": [("retract-target", "alethic", "fail")]}},
}


def _raise(_report):
    raise RuntimeError("the checker broke")


def _late(_report):
    time.sleep(0.05)


def _set_first_finding(**changes):
    return lambda report: report["trace"]["findings"][0].update(changes)


FAULTS = {
    "checker_raises": _raise,
    "checker_hits_its_limit": _set_first_finding(verdict="unchecked", reason_code="trace:work-limit"),
    "checker_is_late": _late,
    "checker_skips_a_rule": lambda report: report["trace"]["findings"].pop(),
    "checker_says_an_unknown_word": _set_first_finding(verdict="probably"),
    "checker_exit_zero_with_unchecked_rule": lambda report: (
        report.update(exit_code=0), _set_first_finding(verdict="unchecked", reason_code="trace:missing-result")(report), None)[-1],
    "state_half_unchecked": lambda report: report["trace"]["calls"][-1].update(start_state="unknown", step=None),
    "state_half_absent": lambda report: report.update(report=None),
    "must-not-start": _raise,
}


def checker(backend):
    """The context in which ``backend`` is the checker: ``double`` or ``real``."""
    return double.installed() if backend == "double" else nullcontext()


class Desk:
    """The model, the tools and one folder for a scenario. Tool runs are counted in a file, so that
    a run in another process counts too."""

    def __init__(self, scenario, folder: Path, backend, *, rule_types: bool = True, crash: str | None = None) -> None:
        self.scenario, self.folder, self.backend, self.crash = scenario, folder, backend, crash
        self.counter = folder / "tool-runs.txt"
        extra, settings = scenario.get("extra_rules", []), scenario.get("settings", {})
        self.settings = self.read_settings(settings)
        self.covered = settings.get("population") != "status-not-covered"
        booked = "must_be_booked" in extra
        operations = {
            name: {"arguments": tool["arguments"],
                   "result": {key: kind.removeprefix("optional ") for key, kind in tool["result"].items()},
                   "effects": name in EFFECTS, "preconditions": booked and name == "cancel_reservation"}
            for name, tool in DOCUMENT["tools"].items()}
        rules = {name: TRACE_RULES[name] for name in ("check_first", *extra) if name in TRACE_RULES}
        if not rule_types:
            rules = {name: row if name == "check_first" else (None, None) for name, row in rules.items()}
        says = {"cancel_reservation": {"check_first": "pass"}, **SAYS.get(scenario["id"], {})}
        self.policy = double.Policy(operations, rules, {name: STATE_RULES[name] for name in extra if name in STATE_RULES},
                                    says)

    def read_settings(self, given):
        names = {**DOCUMENT["settings"], **{key: value for key, value in given.items() if key != "population"}}
        return gate.GateSettings(**names)

    def open(self, session="S1", *, version="1", facts_version="1", covered=None, settings=None):
        covered = self.covered if covered is None else covered
        if self.backend == "double":
            policy = copy.copy(self.policy)
            policy.version = version
            facts = double.Facts(version=facts_version, refuse_preconditions=not covered, refuse_start=(
                "trace:helper-inputs-uncovered" if not covered and self.policy.state_rules else None))
        else:
            policy, facts = gate_model.load(
                self.folder / f"files-{os.getpid()}", *gate_model.documents(
                    self.scenario.get("extra_rules", []), version=version, covered=covered, facts_version=facts_version))
        return gate.Gate.open(self.folder / session, policy, facts, session=session, settings=settings or self.settings)

    def count(self):
        lines = self.counter.read_text().splitlines() if self.counter.exists() else []
        return lines.count("run"), lines.count("effect")

    def _write(self, word):
        with self.counter.open("a") as stream:
            stream.write(word + "\n")

    def tool(self, op, script, during=lambda: None):
        script = script or {"returns": {}}

        def run(_arguments):
            if self.crash == "after-entry-before-tool":
                os._exit(9)
            self._write("run")
            if op not in DOCUMENT["settings"]["read_only"] and script.get("effect", script.get("raises") != "refused"):
                self._write("effect")
            during()
            if self.crash == "after-tool-before-outcome":
                os._exit(9)
            if self.crash in ("outcome-staged-not-linked", "outcome-linked-not-cleaned"):
                die_while_writing(self.crash)
            if "raises" in script:
                raise {"timeout": TimeoutError, "refused": gate.ToolRefused, "unexpected": RuntimeError}[
                    script["raises"]]("the tool stopped")
            return copy.deepcopy(script["returns"])
        return run


def die_while_writing(point):
    """From now on the process dies when it names an entry, or just after."""
    if point.endswith("staged-not-linked"):
        artifacts.os = _DyingOS("link")
    else:
        artifacts.os = _DyingOS("unlink")


class _DyingOS:
    def __init__(self, name):
        self._name = name

    def __getattr__(self, name):
        return (lambda *_a, **_k: os._exit(9)) if name == self._name else getattr(os, name)


def as_call(row):
    return {"call_id": row["id"], "op": row["op"], "bindings": dict(row["arguments"])}


def crash_child(backend, scenario_id, folder, row, script, point):
    """In a process of its own: preview, dispatch and die at ``point``."""
    with checker(backend):
        desk = Desk(SCENARIOS[scenario_id], Path(folder), backend, crash=point)
        opened = desk.open()
        call = as_call(row)
        answer = opened.preview(call)
        if point.startswith("entry-"):
            die_while_writing(point)
        opened.dispatch(answer.permit, call, desk.tool(row["op"], script))
    os._exit(3)  # it should have died earlier


def race_child(backend, scenario_id, folder, row, script, ready, answers):
    with checker(backend):
        desk = Desk(SCENARIOS[scenario_id], Path(folder), backend)
        opened, call = desk.open(), as_call(row)
        answer = opened.preview(call)
        ready.wait(30)
        outcome = opened.dispatch(answer.permit, call, desk.tool(row["op"], script))
        answers.put((answer.decision, outcome.started, outcome.reason))


def host_child(backend, scenario_id, folder, actions, answers):
    with checker(backend):
        opened = Desk(SCENARIOS[scenario_id], Path(folder), backend).open()
        answers.put([host_action(opened, row) for row in actions])


def host_action(opened, row):
    """Whether the gate accepted a recover, reconcile or finish, and its report or cause."""
    try:
        if row["host"] == "recover":
            return True, opened.recover(row["call"], source="operator")
        if row["host"] == "reconcile":
            return True, opened.reconcile(row["call"], row["outcome"], row.get("result"), source="operator")
        return True, opened.finish(row["status"])
    except gate.GateError as error:
        return False, error.cause


def process(target, *arguments):
    """Run ``target`` in a new process and return its exit code."""
    child = multiprocessing.get_context("spawn").Process(target=target, args=arguments)
    child.start()
    child.join(60)
    assert child.exitcode is not None, "the child process hangs"
    return child.exitcode


class Run:
    """Play one scenario and compare every step."""

    def __init__(self, scenario, folder, backend="double", *, rule_types=True, mode="threads"):
        self.scenario, self.mode, self.rule_types = scenario, mode, rule_types
        self.desk = Desk(scenario, folder, backend, rule_types=rule_types)
        self.replaced = {} if rule_types else scenario["without_rule_types"]
        self.gate, self.permits = None, {}

    def play(self):
        steps = self.scenario["steps"]
        if steps[0].get("host") != "open":
            self.gate = self.desk.open()
        for number, step in enumerate(steps, start=1):
            if number in self.replaced.get("steps", ()):
                step = {**step, "expect": {"decision": self.replaced["decision"], "reason": self.replaced["reason"],
                                           "rules": self.replaced["rules"], "runs": 0}, "warnings": [], "after": {}}
            elif self.replaced and step.get("host") == "finish":
                step = {**step, "report": self.replaced["finish_report"]}
            self.step(step)
        end = self.replaced.get("end", self.scenario["end"])
        assert self.desk.count() == (end["attempts"], end["effects"])
        history = [] if self.gate is None else [e for e in self.gate.log()["events"] if e["event"] == "call"]
        assert len(history) == end["calls_in_history"]

    def step(self, step):
        before = self.desk.count()[0]
        if "outside" in step:
            return
        if "host" in step:
            self.host(step)
        elif "crash" in step:
            assert process(crash_child, self.desk.backend, self.scenario["id"], str(self.desk.folder), step["call"], step.get("tool"),
                           step["crash"]) == 9
        elif "race" in step:
            self.race(step)
        elif "reuse_permit_of" in step:
            permit, call, op = self.permits[step["reuse_permit_of"]]
            outcome = self.gate.dispatch(permit, call, self.desk.tool(op, None))
            assert (outcome.started, outcome.reason) == (False, step["expect"]["reason"])
        else:
            for _ in range(step.get("repeat", 1)):
                self.call(step)
        assert self.desk.count()[0] - before - self.nested(step) == step.get("expect", {}).get("runs", 0)

    @staticmethod
    def nested(step):
        return sum(row["expect"].get("runs", 0) for key in ("between", "during") for row in step.get(key, []))

    def call(self, step):
        row, expected = step["call"], step["expect"]
        call, log = as_call(row), self.gate.log()
        answer = self.preview(call, step.get("checker"))
        assert self.gate.log() == log, "a preview changed the history"
        assert answer.decision == step.get("preview", expected["decision"]), answer
        assert (answer.permit is not None) == (answer.decision == "allow")
        # The state walk also warns when a write asserts what already holds. That is not a rule of the scenario.
        assert [name for name in answer.warnings if name != "assert-redundant"] == step.get("warnings", [])
        if answer.decision != "allow":
            self.compare(answer, step)
            return
        self.permits[row["id"]] = (answer.permit, call, row["op"])
        for other in step.get("between", []):
            self.step(other)
        call.get("bindings").update(step.get("mutate_after_preview", {}))
        sent = as_call(step["dispatch_as"]) if "dispatch_as" in step else call
        target = self.desk.open(step["dispatch_in"]) if "dispatch_in" in step else self.gate
        during = lambda: self.during(step)
        with self.storage(step.get("storage")) as arm:
            tool = self.desk.tool(row["op"], step.get("tool"), during)
            outcome = target.dispatch(answer.permit, sent, lambda given: (arm(), tool(given))[1])
        assert outcome.started == (expected["runs"] == 1), outcome
        if outcome.started:
            assert answer.reason == expected["reason"]
            assert outcome.recorded == (step.get("storage") != "outcome-fails")
        else:
            assert outcome.reason == expected["reason"]
        after = step.get("after", {})
        if "fails" in after:
            assert list(outcome.fails) == after["fails"]

    def preview(self, call, fault):
        """Preview with a checker that fails in a named way, or as it is."""
        if fault is None:
            return self.gate.preview(call)
        kind, started = type(self.gate._checker), []
        real, change = kind.judge, double.changed(FAULTS[fault])

        def judge(checker, log, proposed, max_work):
            started.append(1)
            return change(real(checker, log, proposed, max_work), proposed)
        settings = copy.copy(self.gate._settings)
        if fault == "checker_is_late":
            object.__setattr__(settings, "check_deadline", 0.01)
        with mock.patch.object(kind, "judge", judge), mock.patch.object(self.gate, "_settings", settings):
            answer = self.gate.preview(call)
        assert bool(started) == (fault != "must-not-start")
        return answer

    def compare(self, answer, step):
        expected = step["expect"]
        assert answer.reason == expected["reason"], answer
        if "rules" in expected:
            if step.get("rules_are") == "at least":
                assert set(expected["rules"]) <= set(answer.rules)
            else:
                assert set(answer.rules) == set(expected["rules"])
        if "call" in expected.get("missing", {}):
            wanted = {"call_id": expected["missing"]["call"], "field": expected["missing"]["field"]}
            assert {key: value for key, value in wanted.items() if value} in [dict(row) for row in answer.missing]
        elif "fact" in expected.get("missing", {}):
            assert answer.cause == "trace:precondition-inputs-uncovered" and answer.detail

    def during(self, step):
        rows = step.get("during", [])
        if step.get("during_from") == "another process":
            context = multiprocessing.get_context("spawn")
            answers = context.Queue()
            child = context.Process(target=host_child, args=(self.desk.backend, self.scenario["id"], str(self.desk.folder), rows, answers))
            child.start()
            found = answers.get(timeout=60)
            child.join(60)
            assert found == [(row["expect"]["accepted"], "busy") for row in rows]
        else:
            for row in rows:
                self.call(row)

    def storage(self, failure):
        real = gate.artifacts.publish_leaf_atomic
        armed = [failure == "entry-fails"]

        def publish(*arguments, **options):
            if armed[0]:
                raise OSError(28, "No space left on device")
            return real(*arguments, **options)

        class Storage:
            def __enter__(self):
                self.patch = mock.patch.object(gate.artifacts, "publish_leaf_atomic", publish)
                self.patch.start()
                return lambda: armed.__setitem__(0, failure == "outcome-fails")

            def __exit__(self, *_):
                self.patch.stop()
        return Storage()

    def host(self, step):
        accepted = step["expect"]["accepted"]
        if step["host"] not in ("open", "reopen"):
            found, report = host_action(self.gate, step)
            assert found == accepted, report
            for key, value in step.get("report", {}).items():
                assert [row["rule"] if isinstance(row, dict) else row for row in report[key]] == value
            return
        self.damage(step.get("journal"))
        try:
            opened = self.desk.open(
                version="2" if step.get("model") == "changed" else "1",
                facts_version="2" if step.get("population") == "changed" else "1",
                covered=False if step.get("population") == "status-not-covered" else None,
                settings=self.desk.read_settings(step["settings"]) if "settings" in step else None)
        except gate.GateError as error:
            assert not accepted, error
            assert step.get("reason", error.cause) == error.cause
        else:
            assert accepted
            self.gate = opened

    def damage(self, kind):
        entries = sorted((self.desk.folder / "S1").glob("0*.json"))
        if kind == "entry-changed":
            shutil.copy(entries[1], entries[1].with_suffix(".old"))
            os.replace(entries[1].with_suffix(".old"), entries[1])
            entries[1].write_bytes(entries[1].read_bytes().replace(b"R01", b"R02"))
        elif kind == "middle-entry-deleted":
            entries[2].unlink()

    def race(self, step):
        calls = step.get("calls") or [step["call"]] * step["callers"]
        if self.mode == "processes":
            context = multiprocessing.get_context("spawn")
            ready, answers = context.Barrier(len(calls)), context.Queue()
            children = [context.Process(target=race_child, args=(
                self.desk.backend, self.scenario["id"], str(self.desk.folder), row, step["tool"], ready, answers)) for row in calls]
            for child in children:
                child.start()
            found = [answers.get(timeout=60) for _ in children]
            for child in children:
                child.join(60)
            assert [row[0] for row in found] == ["allow"] * len(calls)
            results = [row[1:] for row in found]
        else:
            permits = [self.gate.preview(as_call(row)).permit for row in calls]
            if step["race"] == "one-permit":
                permits = permits[:1] * len(calls)
            ready, results = threading.Barrier(len(calls)), []

            def go(permit, row):
                ready.wait(10)
                outcome = self.gate.dispatch(permit, as_call(row), self.desk.tool(row["op"], step["tool"]))
                results.append((outcome.started, outcome.reason))
            threads = [threading.Thread(target=go, args=pair) for pair in zip(permits, calls, strict=True)]
            for thread in threads:
                thread.start()
            for thread in threads:
                thread.join(30)
        assert sorted(row[0] for row in results) == [False] * (len(calls) - 1) + [True]
        assert all(reason in step["expect"]["loser_reason"] for started, reason in results if not started)
