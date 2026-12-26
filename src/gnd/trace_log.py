"""The call log: a steps document with ``steps_schema: 2``.

It lists one session's calls, their outcomes and the end, in order. This
module decides whether a log is legal and what is known about each call:
its status, whether the state it started from is known, and whether its
effects happened. It evaluates nothing.

``read_log`` takes a whole document and reports the first group of issues in
full. ``CallLog.record`` takes one event. Both run the same checks. Messages
name keys, calls and fields and never an argument or a result value.
"""
from __future__ import annotations

import json
from collections.abc import Iterator, Mapping
from dataclasses import dataclass, field
from functools import cache
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator

from gnd import artifacts, transition
from gnd import input_policy as _rf7_input
from gnd.documents import Model
from gnd.errors import TraceIssue, TraceLogError, TransitionLoadError, ValidationIssue
from gnd.exact_numbers import KINDS, normalized
from gnd.model import derivation_dependency_closure, structured_derivation_ids
from gnd.model._trace import result_fields, trace_rules_digest
from gnd.model_index import ModelIndex
from gnd.model_queries import named_fact_types
from gnd.population import Population
from gnd.popvalidate import accepts_population_scalar
from gnd.universe import resolve_primitive
from gnd.values import canonical

LOG_SCHEMA = 2
_SCHEMA_PATH = Path(__file__).parent / "schema" / "call-log.schema.json"


def log_digest(events: list[Any]) -> str:
    """``sha256:`` over the canonical JSON of a list of events."""
    return _digest(list(events), "$.events")


def call_digest(op: str, bindings: Mapping[str, Any]) -> str:
    """``sha256:`` over the canonical JSON of one operation and its arguments."""
    return _digest({"op": op, "bindings": dict(bindings)}, "$")


def _digest(value: Any, path: str) -> str:
    text = artifacts.canonical_json_text(canonical(value, path))
    return "sha256:" + artifacts.sha256_hex(text.encode("utf-8"))


# --- shape ------------------------------------------------------------------- #


@cache
def _validators() -> tuple[Draft202012Validator, Draft202012Validator, Draft202012Validator]:
    schema = _rf7_input.loads(_SCHEMA_PATH.read_text(encoding="utf-8"))
    part = lambda name: Draft202012Validator({"$ref": f"#/$defs/{name}", "$defs": schema["$defs"]})
    return Draft202012Validator(schema), part("event"), part("proposed")


def _shape_message(error: Any) -> str:
    """What the schema wants. ``error.message`` would quote what it got."""
    keyword, wanted = error.validator, error.validator_value
    if keyword == "required":
        return "missing " + ", ".join(repr(key) for key in wanted if key not in error.instance)
    if keyword == "additionalProperties":
        known = error.schema.get("properties", {})
        return "unexpected " + ", ".join(repr(key) for key in sorted(error.instance) if key not in known)
    if keyword == "type":
        return "expected " + (wanted if isinstance(wanted, str) else " or ".join(wanted))
    if keyword == "enum":
        return "expected one of " + ", ".join(repr(value) for value in wanted)
    if keyword == "const":
        return f"expected {wanted!r}"
    if keyword == "pattern":
        return "expected sha256: and 64 lowercase hexadecimal digits"
    return f"does not satisfy {keyword} {wanted!r}"


def _shape(validator: Draft202012Validator, value: Any, path: str, call_id: str | None = None) -> list[TraceIssue]:
    issues = []
    for error in sorted(validator.iter_errors(value), key=lambda e: [str(part) for part in e.absolute_path]):
        where, named = path, call_id
        parts = list(error.absolute_path)
        if parts[:1] == ["events"] and len(parts) > 1:
            named = _call_id(value["events"][parts[1]])
            where, parts = f"{path}.events[{parts[1] + 1}]", parts[2:]
        for part in parts:
            if isinstance(part, int):
                break  # a list inside a result: the field is the location
            where += f".{part}"
        issues.append(TraceIssue(path=where, message=_shape_message(error),
                                 rule_id="transition:steps-shape", call_id=named))
    return issues


def _call_id(event: Any) -> str | None:
    found = event.get("call_id") if isinstance(event, Mapping) else None
    return found if isinstance(found, str) else None


def _broken_text(value: Any, path: str, call_id: str | None = None) -> TraceIssue | None:
    """A key or a value that cannot be written as UTF-8. JSON can escape such a text, and no report could show it."""
    if isinstance(value, str):
        try:
            value.encode("utf-8")
        except UnicodeEncodeError:
            return TraceIssue(path=path, rule_id="transition:steps-shape", call_id=call_id,
                              message="a text holds half of a surrogate pair, which is no character")
    elif isinstance(value, Mapping):
        named = _call_id(value)
        if call_id is None and named is not None and _broken_text(named, path) is None:
            call_id = named
        for key, child in value.items():
            found = _broken_text(key, path, call_id) or _broken_text(child, f"{path}.{key}", call_id)
            if found is not None:
                return found
    elif isinstance(value, (list, tuple)):
        for number, child in enumerate(value, start=1):
            found = _broken_text(child, f"{path}[{number}]" if path == "$.events" else path, call_id)
            if found is not None:
                return found
    return None


def json_copy(value: Any, path: str) -> Any:
    """A private copy made of plain JSON values, so later changes by the caller do not reach it."""
    try:
        broken = _broken_text(value, path)
        if broken is not None:
            raise TraceLogError([broken])
        return _rf7_input.loads(json.dumps(
            dict(value) if isinstance(value, Mapping) else value,
            allow_nan=False, ensure_ascii=False, separators=(",", ":")))
    except (TypeError, ValueError, RecursionError) as error:
        raise TraceLogError([TraceIssue(path=path, message="not valid JSON", rule_id="transition:steps-shape")]) from error


# --- one session --------------------------------------------------------------- #


@dataclass(slots=True)
class Call:
    """One call and what the log says about it so far."""

    call_id: str
    event: int | None
    operation: dict[str, Any]
    #: As they were sent, like ``result``. The place that a value is compared with decides how it is spelled.
    bindings: dict[str, Any]
    status: str = "running"
    result: dict[str, Any] | None = None
    start_known: bool = True
    #: The order of this call and another write is not known, for good.
    order_unknown: bool = False
    applied: bool = False
    #: The event that settled this call.
    settled_at: int | None = None
    #: Every earlier call was settled when this one was sent.
    quiet: bool = True

    @property
    def writes(self) -> bool:
        return bool(self.operation.get("effects"))

    @property
    def settled(self) -> bool:
        return self.status in ("succeeded", "failed")

    @property
    def effects(self) -> str:
        if not self.writes or self.status == "failed":
            return "none"
        if self.status == "proposed":
            return "assumed"
        if self.status != "succeeded":
            return "unknown"
        return "applied" if self.applied else "not-applied"

    @property
    def needs_state(self) -> bool:
        return self.writes or bool(self.operation.get("preconditions"))


@dataclass(slots=True)
class CallLog:
    """The calls of one session, built event by event."""

    model: Model
    session_id: str
    history: str = "complete"
    calls: dict[str, Call] = field(default_factory=dict)
    end: str | None = None
    events: int = 0
    #: Two writes overlapped, so no later state is known.
    order_lost: bool = False
    _open_writes: set[str] = field(default_factory=set)
    _unsettled: set[str] = field(default_factory=set)
    _operations: dict[str, dict[str, Any]] = field(default_factory=dict)
    #: The decimal and rational parameters and result fields of each operation.
    _exact: dict[str, dict[str, str]] = field(default_factory=dict)

    def __post_init__(self) -> None:
        self._operations = {str(op.get("id")): op for op in self.model.operations}
        for op_id, operation in self._operations.items():
            for kind in ("parameters", "results"):
                self._exact[f"{kind}:{op_id}"] = {
                    str(row["name"]): primitive for row in operation.get(kind) or []
                    if (primitive := str(resolve_primitive(str(row["object_type"]), self.model))) in KINDS}

    def exact(self, kind: str, op_id: str) -> dict[str, str]:
        """The decimals and rationals among the ``parameters`` or ``results`` of an operation."""
        return self._exact.get(f"{kind}:{op_id}", {})

    def result_primitives(self, op_id: str) -> dict[str, str | None]:
        """The primitive of every result field of an operation."""
        return {str(row["name"]): resolve_primitive(str(row["object_type"]), self.model)
                for row in self._operations[op_id].get("results") or []}

    def one_spelling(self, kind: str, op_id: str, values: Mapping[str, Any]) -> dict[str, Any]:
        """``values`` with every decimal and rational written as a loaded population writes it."""
        exact = self.exact(kind, op_id)
        return {name: [normalized(exact.get(name), item) for item in value] if isinstance(value, list)
                else normalized(exact.get(name), value) for name, value in values.items()}

    @property
    def state_known(self) -> bool:
        """Whether a call sent now would start from a known state."""
        return self.history == "complete" and not self.order_lost and not self._open_writes

    # checks, in reporting order

    def check_order(self, event: Mapping[str, Any], path: str) -> Iterator[TraceIssue]:
        kind, call_id = event["event"], event.get("call_id")

        def issue(where: str, rule_id: str, message: str) -> TraceIssue:
            return TraceIssue(path=path + where, message=message, rule_id=rule_id, call_id=call_id)

        if kind == "end":
            if self.end is not None and event["session"] != self.end:
                yield issue(".session", "trace:end-conflict", f"the session already ended as '{self.end}'")
        elif kind == "call":
            if call_id in self.calls:
                yield issue(".call_id", "trace:duplicate-call-id", "another call has this ID")
            if self.end is not None:
                yield issue("", "trace:end-conflict", "the session has ended")
        elif call_id not in self.calls:
            yield issue(".call_id", "trace:unknown-call-id", "no earlier call has this ID")
        else:
            status = self.calls[call_id].status
            if status != "running" and (status != "unknown" or event["status"] == "unknown"):
                yield issue(".status", "trace:outcome-conflict", f"the call already has the outcome '{status}'")

    def check_arguments(self, event: Mapping[str, Any], path: str) -> list[TraceIssue]:
        if event.get("event", "call") != "call":
            return []
        issues = transition.operation_binding_issues(
            self.model, declared=self._operations, operation_id=event["op"], bindings=event["bindings"],
            operation_path=f"{path}.op", bindings_path=f"{path}.bindings", subject="the call",
            require_exact=True, show_values=False)
        return [TraceIssue(**issue.model_dump(), call_id=event["call_id"]) for issue in issues]

    def check_result(self, event: Mapping[str, Any], path: str) -> Iterator[TraceIssue]:
        if "result" not in event or event["event"] != "outcome":
            return
        call_id = event["call_id"]
        if event["status"] != "succeeded":
            yield TraceIssue(path=f"{path}.result", call_id=call_id, rule_id="trace:inconsistent-status",
                             message="only a succeeded call has a result")
            return
        operation = self.calls[call_id].operation
        fields = result_fields(operation)
        for name in sorted(event["result"]):
            rule_id, message = self._result_defect(fields.get(name), event["result"][name], str(operation["id"]))
            if rule_id:
                yield TraceIssue(path=f"{path}.result.{name}", message=message, rule_id=rule_id, call_id=call_id)

    def _result_defect(self, declared: dict[str, Any] | None, value: Any, operation: str) -> tuple[str, str]:
        if declared is None:
            return "trace:unknown-result-field", f"'{operation}' does not declare this result field"
        many = bool(declared.get("many"))
        if value is None:
            if declared.get("nullable"):
                return "", ""
            return "trace:result-null", ("the field is a list; [] records that it is empty" if many
                                         else "the field is not nullable; leave it out if it was not recorded")
        if isinstance(value, list) != many:
            return "trace:result-type", "the field is a list" if many else "the field is a single value"
        primitive = resolve_primitive(str(declared["object_type"]), self.model)
        for item in value if many else [value]:
            if item is None or isinstance(item, (list, dict)) or (
                    primitive is not None and not accepts_population_scalar(str(primitive), item)):
                return "trace:result-type", f"not a value of '{declared['object_type']}' ({primitive})"
        return "", ""

    # changes

    def apply(self, event: Mapping[str, Any]) -> Call | None:
        """Take one checked event and return the call it is about."""
        self.events += 1
        if event["event"] == "end":
            self.end = event["session"]
            return None
        if event["event"] == "call":
            return self._open(event)
        call = self.calls[event["call_id"]]
        call.status = event["status"]
        if "result" in event:
            call.result = event["result"]
        if call.settled:
            call.settled_at = self.events
            self._unsettled.discard(call.call_id)
        if call.settled and call.call_id in self._open_writes:
            self._open_writes.discard(call.call_id)
            call.applied = call.status == "succeeded" and not self.order_lost and self.history == "complete"
        return call

    def _open(self, event: Mapping[str, Any]) -> Call:
        call = Call(event["call_id"], self.events, self._operations.get(event["op"], {}),
                    event["bindings"], start_known=self.state_known, quiet=not self._unsettled)
        self._unsettled.add(call.call_id)
        if call.writes:
            self.order_lost = self.order_lost or bool(self._open_writes)
            self._open_writes.add(call.call_id)
        call.order_unknown = self.order_lost
        self.calls[call.call_id] = call
        return call

    def propose(self, proposed: Mapping[str, Any]) -> Call:
        """The call this would be if it were sent now. The log does not change."""
        proposed = json_copy(proposed, "$.proposed")
        path = "$.proposed"
        issues = _shape(_validators()[2], proposed, path, _call_id(proposed))
        if not issues:
            issues = list(self.check_order({"event": "call", **proposed}, path))
        if not issues:
            issues = self.check_arguments(proposed, path)
        if issues:
            raise TraceLogError(issues)
        return Call(proposed["call_id"], None, self._operations[proposed["op"]],
                    proposed["bindings"],
                    status="proposed", start_known=self.state_known, order_unknown=self.order_lost)

    def record(self, event: Mapping[str, Any]) -> Call | None:
        """Check and take one event. A refused event leaves the log unchanged."""
        path = f"$.events[{self.events + 1}]"
        event = json_copy(event, path)
        issues = _shape(_validators()[1], event, path, _call_id(event))
        for check in (self.check_order, self.check_arguments, self.check_result):
            if not issues:
                issues = list(check(event, path))
        if issues:
            raise TraceLogError(issues)
        return self.apply(event)

    # what is known

    @property
    def session(self) -> str:
        return self.end or "open"

    def state_summary(self) -> dict[str, Any]:
        """Whether every logged call was judged and every effect is known."""
        def incomplete(reason: str, call: Call | None) -> dict[str, Any]:
            return {"complete": False, "reason_code": reason, "about": call.call_id if call else None}

        if self.history == "partial":
            return incomplete("trace:partial-history", None)
        for call in self.calls.values():
            if not call.start_known and call.needs_state:
                return incomplete("trace:overlapping-calls" if call.order_unknown else "trace:unsettled-call", call)
        for call in self.calls.values():
            if call.effects == "unknown":
                waiting = call.status == "running" and self.end is None
                return incomplete("trace:awaiting-result" if waiting else "trace:unsettled-call", call)
        return {"complete": True, "reason_code": None, "about": None}


def refuse_unsupported(model: Model) -> None:
    if model.reference_populations:
        raise TransitionLoadError([TraceIssue(
            path="$.reference_populations", rule_id="trace:unsupported-section",
            message="a call log cannot be checked against a model with reference populations")])


def read_log(document: Any, model: Model, rules: list[dict[str, Any]], pre_path: str | None) -> CallLog:
    """A legal log, or ``TraceLogError`` with the first group of issues in full.

    ``document`` comes from ``json_copy``."""
    supplied = transition._supplied_digests(document)

    def stop(issues: list[Any]) -> None:
        if issues:
            raise TraceLogError(
                [issue if isinstance(issue, TraceIssue) else TraceIssue(**issue.model_dump()) for issue in issues],
                supplied=supplied)

    stop(_shape(_validators()[0], document, "$"))
    digests: list[ValidationIssue] = list(transition.digest_issues(document, model, pre_path))
    expected = trace_rules_digest(rules)
    if document["trace_rules_digest"] != expected:
        digests.append(ValidationIssue(
            path="$.trace_rules_digest", rule_id="transition:trace-rules-digest-mismatch",
            message=f"the log was made for other trace rules: it says {document['trace_rules_digest']}, "
                    f"the model has {expected}"))
    stop(digests)

    log = CallLog(model, document["session_id"], document["history"])
    located = [(event, f"$.events[{number}]") for number, event in enumerate(document["events"], start=1)]
    order: list[TraceIssue] = []
    for event, path in located:
        found = list(log.check_order(event, path))
        order.extend(found)
        if not found or (event["event"] == "call" and event["call_id"] not in log.calls):
            log.apply(event)
        else:
            log.events += 1
    stop(order)
    stop([issue for event, path in located for issue in log.check_arguments(event, path)])
    stop([issue for event, path in located for issue in log.check_result(event, path)])
    return log


# --- coverage --------------------------------------------------------------------- #


#: What to do about a relation that a computed relation or a rule needs.
COVER_ADVICE = "add each of these to `covers`, with its rows at the start under `facts`"


def asserted_inputs(model: Model, fact_type: str) -> set[str]:
    """The facts that someone must supply before FACT_TYPE is known: itself, or what GND computes it from."""
    if fact_type not in structured_derivation_ids(model):
        return {fact_type}
    leaves, _, _ = derivation_dependency_closure(model.model_dump(), fact_type)
    semiderived = any(str(ft["id"]) == fact_type and ft.get("derivation") == "semiderived"
                      for ft in ModelIndex.for_model(model).iter_fact_types())
    return set(leaves) | ({fact_type} if semiderived else set())


def coverage_issues(model: Model, populations: Mapping[str, Population],
                    operations: list[dict[str, Any]]) -> list[TraceIssue]:
    """Inputs that the state checks would read as absent although nobody claimed so."""
    fact_types = list(ModelIndex.for_model(model).iter_fact_types())

    def inputs(fact_type: str) -> set[str]:
        return asserted_inputs(model, fact_type)

    issues = []
    rules = [[constraint for ft in fact_types for constraint in ft.get("constraints") or []], model.constraints]
    read = named_fact_types(rules) | {str(ft["id"]) for ft in fact_types if ft.get("constraints")}
    heads = sorted(read & set(structured_derivation_ids(model)))
    helpers = {leaf for fact_type in heads for leaf in inputs(fact_type)}
    for name, population in populations.items():
        gaps = sorted(helpers - set(population.covers or []))
        if gaps:
            issues.append(TraceIssue(
                path=f"$.{name}.covers", rule_id="trace:helper-inputs-uncovered",
                message=f"a state rule reads {[head for head in heads if set(gaps) & inputs(head)]}, which GND computes, "
                        f"and the population does not cover {gaps}; {COVER_ADVICE}"))
    needed = {leaf for operation in operations for fact_type in named_fact_types(operation.get("preconditions"))
              for leaf in inputs(fact_type)}
    gaps = sorted(needed - set(populations["pre"].covers or []))
    if gaps:
        issues.append(TraceIssue(
            path="$.pre.covers", rule_id="trace:precondition-inputs-uncovered",
            message=f"a call in this log has a precondition that reads {gaps}, which the population does not cover"))
    return issues
