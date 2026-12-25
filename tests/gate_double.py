"""TEST DOUBLE of milestone 21's checker. It evaluates no rule and proves nothing about policy.

It returns reports in the shape of contract r4 (``trace-interface-r4.md``),
filled from a table that a test writes by hand: what each rule says about each
call. It also keeps the simple bookkeeping of a call log, so that a malformed
call or result is refused as the contract says. The real checker is used in
``test_runtime_monitor.py``.

``gnd.gate`` cannot select this class. Tests patch it in with ``installed``.
"""
from __future__ import annotations

import hashlib
import json
from collections.abc import Callable, Mapping
from contextlib import contextmanager
from copy import deepcopy
from dataclasses import dataclass, field
from typing import Any
from unittest import mock

from gnd import gate, gate_checker


def digest(value: Any) -> str:
    return "sha256:" + hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


@dataclass
class Policy:
    """The model, as far as the double knows it."""

    #: Operation -> {"arguments": {name: type}, "result": {name: type}, "effects": bool, "preconditions": bool}
    operations: Mapping[str, Mapping[str, Any]]
    #: Trace rule -> (type, modality)
    rules: Mapping[str, tuple[str | None, str | None]]
    #: State rule -> modality
    state_rules: Mapping[str, str] = field(default_factory=dict)
    #: What the checker says about a call, by (call ID, number of calls before it), else call ID, else operation:
    #: a verdict for each trace rule, "step" entries, "state" verdicts, "start" and "exit"
    says: Mapping[Any, Mapping[str, Any]] = field(default_factory=dict)
    #: Changes a finished report, or raises. Called with the report and the proposed call.
    fault: Callable[[dict[str, Any], dict[str, Any] | None], dict[str, Any]] | None = None
    version: str = "1"


@dataclass
class Facts:
    count: int = 2
    version: str = "1"
    #: Rule ID of a refusal: at the start, or when a call with preconditions is listed
    refuse_start: str | None = None
    refuse_preconditions: bool = False


TYPES = {"text": lambda v: type(v) is str, "true or false": lambda v: type(v) is bool,
         "whole number": lambda v: type(v) is int}


class Refusal(Exception):
    def __init__(self, rule_id: str, path: str) -> None:
        self.issue = {"path": path, "message": f"{rule_id} at {path}", "rule_id": rule_id, "severity": "error",
                      "call_id": None}


class CheckerDouble:
    started = 0

    def __init__(self, policy: Policy, facts: Facts) -> None:
        self.policy, self.facts = policy, facts

    def header(self) -> dict[str, str]:
        return {"model": "double", "model_digest": digest(["model", self.policy.version]),
                "operations_digest": digest(sorted(self.policy.operations)),
                "trace_rules_digest": digest(sorted(self.policy.rules))}

    def facts_digest(self) -> str:
        return digest(["facts", self.facts.version])

    def roster(self):
        return ({name: gate_checker.Rule(*row) for name, row in self.policy.rules.items()},
                {name: gate_checker.Operation(bool(op.get("effects")), bool(op.get("preconditions")))
                 for name, op in self.policy.operations.items()})

    def state_rules(self):
        return {}

    def unusable_facts(self):
        return None

    def fact_count(self) -> int:
        return self.facts.count

    def log_digest(self, events) -> str:
        return digest(events)

    def judge(self, log, proposed, max_work):
        type(self).started += 1
        assert log["steps_schema"] == 2 and log["history"] == "complete" and max_work > 0
        json.dumps([log, proposed], allow_nan=False)
        try:
            report = self._report(log, proposed)
        except Refusal as refusal:
            report = {"schema_version": 18, "exit_code": 3, "issues": [refusal.issue], "issues_total": 1,
                      "report": None, "trace": None}
        return self.policy.fault(report, proposed) if self.policy.fault else report

    # bookkeeping of a call log

    def _check_call(self, call, path, known) -> None:
        operation = self.policy.operations.get(call["op"])
        if call["call_id"] in known:
            raise Refusal("trace:duplicate-call-id", f"{path}.call_id")
        if operation is None:
            raise Refusal("transition:unknown-operation", f"{path}.op")
        if call["bindings"].keys() != operation["arguments"].keys():
            raise Refusal("transition:bindings-mismatch", f"{path}.bindings")
        for name, kind in operation["arguments"].items():
            if not TYPES[kind](call["bindings"][name]):
                raise Refusal("transition:binding-type", f"{path}.bindings.{name}")
        if operation.get("preconditions") and self.facts.refuse_preconditions:
            raise Refusal("trace:precondition-inputs-uncovered", "$.pre.covers")

    def _report(self, log, proposed):
        if self.facts.refuse_start:
            raise Refusal(self.facts.refuse_start, "$.pre.covers")
        calls: dict[str, dict[str, Any]] = {}
        session = "open"
        for number, event in enumerate(log["events"], start=1):
            path = f"$.events[{number}]"
            if event["event"] == "call":
                self._check_call(event, path, calls)
                calls[event["call_id"]] = {**event, "status": "running", "before": len(calls)}
            elif event["event"] == "outcome":
                call = calls[event["call_id"]]
                if call["status"] not in ("running", "unknown") or event["status"] == call["status"]:
                    raise Refusal("trace:outcome-conflict", path)
                declared = self.policy.operations[call["op"]]["result"]
                for name, value in event.get("result", {}).items():
                    if name not in declared:
                        raise Refusal("trace:unknown-result-field", f"{path}.result.{name}")
                    if not TYPES[declared[name]](value):
                        raise Refusal("trace:result-type", f"{path}.result.{name}")
                call["status"] = event["status"]
            else:
                session = event["session"]
        if proposed is not None:
            self._check_call(proposed, "$.proposed", calls)
            calls[proposed["call_id"]] = {**proposed, "status": "proposed", "before": len(calls)}

        findings, pending, not_applicable, rows, steps = [], [], [], [], []
        known, exit_code = True, 0
        for call_id, call in calls.items():
            operation, status = self.policy.operations[call["op"]], call["status"]
            says = next((self.policy.says[key] for key in ((call_id, call["before"]), call_id, call["op"])
                         if key in self.policy.says), {})
            self._trace_half(call_id, call, says, session, findings, pending, not_applicable)
            start = known and says.get("start", "known") == "known"
            unsettled = status in ("running", "unknown")
            walked = start and status in ("succeeded", "proposed")
            if walked:
                steps.append({"index": len(steps) + 1, "operation": call["op"], "bindings": call["bindings"],
                              "verdicts": [entry(*row) for row in says.get("step", ())],
                              "intermediate": {"verdicts": self._snapshot(says.get("state", {})), "coverage": {}}})
            rows.append({"call_id": call_id, "event": None, "operation": call["op"], "status": status,
                         "start_state": "known" if start else "unknown", "effects": "none",
                         "step": len(steps) if walked else None})
            known = known and not (operation.get("effects") and unsettled)
            exit_code = says.get("exit", exit_code)
        head = self.header()
        return {
            "schema_version": 18, "command": "check", "exit_code": exit_code, "issues": [], "issues_total": 0,
            "warnings": [], "error": None,
            "report": {"schema_version": 8, "transition": {
                "pre_snapshot": {"verdicts": self._snapshot({}), "coverage": {}, "derivations": []}, "pre_snapshot_verdicts": [],
                "steps": steps, "computed_post": {}}},
            "trace": {"steps_schema": 2, "session_id": log["session_id"], "session": session, "history": "complete",
                      **{key: value for key, value in head.items() if key != "model"},
                      "log_digest": self.log_digest(log["events"]), "calls": rows,
                      "state": {"complete": known, "reason_code": None, "about": None},
                      "findings": findings, "pending": pending, "not_applicable": not_applicable}}

    def _snapshot(self, says):
        return [{"constraint_ref": name, "constraint_type": "double", "modality": modality,
                 "verdict": says.get(name, "pass"), "reason_code": None, "message": "", "offending_facts": []}
                for name, modality in self.policy.state_rules.items()]

    def _trace_half(self, call_id, call, says, session, findings, pending, not_applicable) -> None:
        silent = []
        for name, (kind, modality) in self.policy.rules.items():
            verdict, reason, missing = said if isinstance(said := says.get(name), tuple) else (said, None, [])
            if verdict is None:
                silent.append(name)
                continue
            if isinstance(verdict, dict):  # {"pending": what it becomes once it can be judged}
                waits = session == "open" if kind == "requires-later" else call["status"] in ("proposed", "running")
                if waits:
                    pending.append({"rule": name, "about": call_id, "reason": "trace:awaiting-result"})
                    continue
                verdict = verdict["pending"]
            findings.append({
                "rule": name, "type": kind or "requires-earlier", "modality": modality or "alethic", "about": call_id,
                "judged_at": "call", "verdict": verdict, "reason_code": reason, "cause": None, "resolved_by": None,
                "evidence": [], "missing": missing, "message": ""})
        if silent:
            not_applicable.append({"about": call_id, "rules": silent})


def entry(kind, modality, verdict, obligation=None):
    return {"family": "step", "locator": "", "kind": kind, "modality": modality, "verdict": verdict, "message": "",
            "reason_code": None, "offending_facts": [], "direction": None, "fact_type": None,
            "obligation": obligation, "value": None}


@contextmanager
def installed():
    """Use the double for the duration of a test."""
    with mock.patch.object(gate, "Checker", CheckerDouble):
        yield


def changed(change: Callable[[dict[str, Any]], Any]):
    """A fault that edits the report about a proposed call."""
    def fault(report, proposed):
        if proposed is None:
            return report
        report = deepcopy(report)
        replacement = change(report)
        return report if replacement is None else replacement
    return fault
