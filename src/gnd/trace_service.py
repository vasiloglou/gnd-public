"""Check a call log: read it, replay the state checks and build report 18.

Also the one place that lets ``gnd validate`` and ``gnd check`` accept a model
with trace rules. Every other command keeps the refusal of the model loader.
"""
from __future__ import annotations

import os
from collections.abc import Callable, Mapping
from dataclasses import replace
from typing import Any

from gnd import payloads
from gnd import transition as transition_module
from gnd.checking_service import (
    _path,
    _project_result,
    _resolve_model,
    _resolve_population,
    _RunResult,
)
from gnd.documents import Model
from gnd.errors import (
    ModelValidationError,
    PopulationValidationError,
    TraceIssue,
    TraceModelUnsupportedError,
    TransitionLoadError,
    ValidationIssue,
)
from gnd.exits import EXIT_ILL_FORMED, EXIT_INTERNAL
from gnd.model import load_model, structured_derivation_ids
from gnd.model._trace import TraceModel, trace_rules_digest
from gnd.population import Population, load_population
from gnd.semantic_registry import capture_branches
from gnd.trace_log import (
    COVER_ADVICE,
    LOG_SCHEMA,
    Call,
    CallLog,
    coverage_issues,
    json_copy,
    log_digest,
    read_log,
    refuse_unsupported,
)
from gnd.trace_rules import DEFAULT_MAX_WORK, TraceSession, check_max_work

REPORT_SCHEMA = 18

UNJUDGED_WARNING = ValidationIssue(
    path="$.trace_rules", rule_id="trace:not-judged", severity="warning",
    message="this command checks no session, so the trace rules were not judged; "
            "use gnd check with --pre and --steps")


def load_trace_model(path: str | os.PathLike[str]) -> TraceModel:
    """Load a model of any version for a caller that evaluates trace rules."""
    try:
        return TraceModel(load_model(path), [])
    except TraceModelUnsupportedError as error:
        if error.traced is None:
            raise
        return error.traced


def load_trace_population(policy: TraceModel, path: str | os.PathLike[str]) -> Population:
    """Load a population for a trace model."""
    return load_population(path, model=policy._model)


def is_call_log(document: Any) -> bool:
    return isinstance(document, Mapping) and document.get("steps_schema") == LOG_SCHEMA


def accepting(run: Callable[[Any], _RunResult], model_input: Any, *, judges: bool = True) -> _RunResult:
    """``run(model)`` for a command that supports trace models.

    ``judges`` False adds the warning that no trace rule was judged.
    """
    if isinstance(model_input, TraceModel):
        policy, coordinate = model_input, None
    else:
        first = run(model_input)
        policy = getattr(first.error, "traced", None)
        if policy is None:
            return first
        coordinate = first.payload.get("model")
    result = run(policy._model)
    payload = dict(result.payload)
    payload["model"] = coordinate
    warnings = result.warnings
    if not judges and policy._rules:
        warnings = (*warnings, UNJUDGED_WARNING)
        payload["warnings"] = [*payload["warnings"], UNJUDGED_WARNING.model_dump()]
    return replace(result, payload=payload, warnings=warnings, trace_rules=tuple(policy._rules),
                   json_text=payloads.render_json(payload) + "\n")


# --- report 18 ------------------------------------------------------------------ #


def _envelope(result: _RunResult, exit_code: int, *, trace: dict[str, Any] | None) -> _RunResult:
    """Report 18 around ``result``, whose payload already went through redaction."""
    inner = result.payload
    payload = {
        "schema_version": REPORT_SCHEMA,
        "command": "check",
        "outcome": payloads._OUTCOMES[exit_code],
        "exit_code": exit_code,
        "model": inner["model"],
        "issues": inner["issues"],
        "issues_total": inner["issues_total"],
        "warnings": inner["warnings"],
        "error": inner["error"],
        "report": inner if trace is not None else None,
        "trace": trace,
    }
    return replace(result, payload=payload, exit_code=exit_code, execution=None,
                   json_text=payloads.render_json(payload) + "\n")


def _call_row(call: Call, step: int | None) -> dict[str, Any]:
    return {"call_id": call.call_id, "event": call.event, "operation": str(call.operation["id"]),
            "status": call.status, "start_state": "known" if call.start_known else "unknown",
            "effects": call.effects, "step": step}


def _exit_code(inner: int, trace: Mapping[str, Any]) -> int:
    verdicts = [row["verdict"] for row in trace["findings"]]
    undecided = any(row["verdict"] == "unchecked" and row["modality"] == "alethic" for row in trace["findings"])
    if inner == 1 or "fail" in verdicts:
        return 1
    if inner == 4 or undecided or trace["pending"] or not trace["state"]["complete"]:
        return 4
    return inner


class _Run:
    """One checked call log. Holds what a refusal must still report."""

    def __init__(self, coordinate: str | None, plan: bool, unredacted: bool) -> None:
        self.coordinate = coordinate
        self.plan = plan
        self.unredacted = unredacted
        self.model: Model | None = None
        self.supplied: dict[str, Any] | None = None

    def inner(self, exit_code: int, **fields: Any) -> _RunResult:
        """The walk report as schema 1 walks have it, after redaction."""
        evaluated = fields.pop("evaluated", None)
        common: dict[str, Any] = {
            "evaluated": evaluated is not None,
            "model_digest": None if self.model is None else transition_module.transition_model_identity(self.model),
            "structured": self.model is not None and bool(structured_derivation_ids(self.model)),
            "supplied_digests": self.supplied,
            "issues": fields.get("issues"),
            "warnings": fields.get("warnings") or (self.model.warnings if self.model is not None else None),
            "error": fields.get("error"),
        }
        if self.plan:
            payload = payloads.build_plan_transition_payload(
                exit_code, self.coordinate,
                transition_report=evaluated.report if evaluated is not None else None,
                computed_post=evaluated.computed_post if evaluated is not None else None,
                post_snapshot_evaluated=evaluated is None or evaluated.post is not None, **common)
        else:
            payload = payloads.build_transition_payload(
                exit_code, self.coordinate, schema_version=7, transition_report=evaluated,
                assurance=payloads.AssuranceBlockV1(payloads.semantic_decision_for_band(exit_code)), **common)
        payloads.render_json(payload)
        report = evaluated.report if self.plan and evaluated is not None else evaluated
        result = _RunResult(payload, "", exit_code, model=self.model, report=report,
                            warnings=tuple(common["warnings"] or ()), issues=tuple(common["issues"] or ()),
                            error=common["error"])
        return _project_result(result, "plan" if self.plan else "transition", unredacted=self.unredacted)

    def refused(self, issues: list[Any] | None = None, *, warnings: list[Any] | None = None,
                error: BaseException | None = None, exit_code: int = EXIT_ILL_FORMED) -> _RunResult:
        issues = [issue if isinstance(issue, TraceIssue) else TraceIssue(**issue.model_dump()) for issue in issues or []]
        return _envelope(self.inner(exit_code, issues=issues, warnings=warnings, error=error),
                         exit_code, trace=None)


def _refusal(path: str, rule_id: str, message: str) -> TransitionLoadError:
    return TransitionLoadError([TraceIssue(path=path, rule_id=rule_id, message=message)])


def run_call_log(
    model_input: Any,
    pre_input: Any,
    steps_input: Any,
    post_input: Any = None,
    *,
    proposed: Mapping[str, Any] | None = None,
    unredacted: bool = False,
    pre_receipt: Any = None,
    max_work: int = DEFAULT_MAX_WORK,
) -> _RunResult:
    """Check one call log. ``steps_input`` is a path or a parsed document."""
    check_max_work(max_work)
    loaded = isinstance(model_input, (Model, TraceModel))
    run = _Run(None if loaded else _path(model_input, name="model"), post_input is None, unredacted)
    try:
        if isinstance(model_input, TraceModel):
            model, rules = model_input._model, model_input._rules
        else:
            try:
                (model, _), rules = _resolve_model(model_input), []
            except TraceModelUnsupportedError as error:
                if error.traced is None:
                    raise
                model, rules = error.traced._model, error.traced._rules
        run.model = model
        populations = {"pre": _resolve_population(pre_input, model=model, name="pre")}
        if post_input is not None:
            populations["post"] = _resolve_population(post_input, model=model, name="post")
        document = steps_input if isinstance(steps_input, Mapping) else (
            transition_module.parse_steps_file(_path(steps_input, name="steps")))
        document = json_copy(document, "$")
        run.supplied = transition_module._supplied_digests(document)
        if isinstance(document, Mapping) and document.get("steps_schema") == 1:
            raise _refusal("$.steps_schema", "trace:call-log-required",
                           "this model needs a call log, steps_schema 2; a schema 1 walk has no calls or results")
        refuse_unsupported(model)
        log = read_log(document, model, rules, populations["pre"][1])
        planned = None if proposed is None else log.propose(proposed)
        judged, steps, skipped = _replay_plan(log, planned)
        _refuse_uncovered(log, planned, steps, skipped, {name: found for name, (found, _) in populations.items()})
    except (ModelValidationError, PopulationValidationError, TransitionLoadError) as error:
        return run.refused(error.issues, warnings=[
            *(run.model.warnings if run.model is not None else []), *getattr(error, "warnings", [])], error=error
        ) if error.issues else run.refused(error=error)
    except Exception as error:  # noqa: BLE001 -- any unreadable input is a refusal, as for walks
        return run.refused(error=error)
    try:
        pre = populations["pre"][0]
        with capture_branches():
            if post_input is None:
                evaluated: Any = transition_module.evaluate_plan(
                    model, pre, steps, pre_receipt=pre_receipt, without_effects=skipped)
                band = transition_module.band(evaluated.report)
            else:
                evaluated = transition_module.evaluate(
                    model, pre, populations["post"][0], steps, pre_receipt=pre_receipt, without_effects=skipped)
                band = transition_module.band(evaluated)
            inner = run.inner(band, evaluated=evaluated)
        trace = _trace_block(log, planned, judged, document, TraceModel(model, rules), pre, max_work)
        return _envelope(inner, _exit_code(inner.exit_code, trace), trace=trace)
    except Exception as error:  # noqa: BLE001 -- an internal defect still gets a report
        return run.refused(error=error, exit_code=EXIT_INTERNAL)


def _replay_plan(log: CallLog, planned: Call | None) -> tuple[dict[str, int], list[dict[str, Any]], frozenset[int]]:
    """The calls whose starting state is known, their step numbers, and which leave the state as it is."""
    calls = [call for call in (*log.calls.values(), *([planned] if planned else [])) if call.start_known]
    return (
        {call.call_id: number for number, call in enumerate(calls, start=1)},
        [{"op": str(call.operation["id"]), "bindings": call.bindings} for call in calls],
        frozenset(number for number, call in enumerate(calls, start=1) if call.effects not in ("applied", "assumed")),
    )


def _refuse_uncovered(log: CallLog, planned: Call | None, steps: list[dict[str, Any]],
                      skipped: frozenset[int], populations: dict[str, Population]) -> None:
    issues: list[Any] = []
    if "post" in populations and (planned is not None or not log.state_known):
        issues.append(TraceIssue(
            path="$.post", rule_id="trace:post-not-comparable",
            message="the final state of this log is not known: a write is unsettled or overlaps another, "
                    "calls may be missing, or a call is only proposed"))
    if log.history == "complete":
        touched = transition_module.touched_fact_types(
            log.model, [step for number, step in enumerate(steps, start=1) if number not in skipped])
        for gate in (
            lambda: transition_module.assert_frame_coverage(touched, populations),
            lambda: transition_module.assert_static_derivation_coverage(log.model, steps, populations),
            lambda: transition_module.assert_dynamic_derivation_coverage(
                log.model, steps, populations, without_effects=skipped),
        ):
            try:
                gate()
            except TransitionLoadError as error:
                # The walk gates name the gap. A log's author also needs to know what to do about it.
                issues.extend(issue.model_copy(update={"message": f"{issue.message}; {COVER_ADVICE}"})
                              for issue in error.issues)
    operations = [call.operation for call in (*log.calls.values(), *([planned] if planned else []))]
    issues.extend(coverage_issues(log.model, populations, operations))
    if issues:
        raise TransitionLoadError(issues)


def _trace_block(log: CallLog, planned: Call | None, judged: dict[str, int], document: Mapping[str, Any],
                 policy: TraceModel, pre: Population, max_work: int = DEFAULT_MAX_WORK) -> dict[str, Any]:
    session = TraceSession(policy, pre, session_id=log.session_id, history=log.history, max_work=max_work)
    for event in document["events"]:
        session._take(event)
    return {
        "steps_schema": LOG_SCHEMA,
        "session_id": log.session_id,
        "session": log.session,
        "history": log.history,
        "model_digest": transition_module.transition_model_identity(log.model),
        "operations_digest": transition_module.operations_digest(log.model.operations),
        "trace_rules_digest": trace_rules_digest(policy._rules),
        "log_digest": log_digest(document["events"]),
        "calls": [_call_row(call, judged.get(call.call_id))
                  for call in (*log.calls.values(), *([planned] if planned else []))],
        "state": log.state_summary(),
        **session._report(planned),
    }


def check_trace(policy: TraceModel, pre: Population, log: Mapping[str, Any], *,
                proposed: Mapping[str, Any] | None = None, max_work: int = DEFAULT_MAX_WORK) -> dict[str, Any]:
    """Judge the trace rules of one call log and nothing else: no precondition, no snapshot rule, and so no
    refusal of a population that those would need.

    It reads no file and changes no input. A log that is refused gives ``exit_code`` 3, ``issues`` and no
    ``trace``. Exit 4 means that an alethic trace rule is undecided or pending."""
    try:
        TraceSession(policy, pre, session_id="check", max_work=max_work)  # wrong arguments raise before a log is read
        document = json_copy(log, "$")
        found = read_log(document, policy._model, policy._rules, None)
        planned = None if proposed is None else found.propose(proposed)
    except TransitionLoadError as error:
        return {"exit_code": EXIT_ILL_FORMED, "issues": [
            issue.model_dump() for issue in error.issues], "trace": None}
    trace = _trace_block(found, planned, {}, document, policy, pre, max_work)
    return {"exit_code": _exit_code(0, {**trace, "state": {"complete": True}}), "issues": [], "trace": trace}


def trace_lines(trace: Mapping[str, Any]) -> list[str]:
    """The text form of the ``trace`` block."""
    from gnd.verbalize import line_text, path_segment

    lines = [f"CALL LOG {line_text(trace['session_id'])}: session {trace['session']}, {trace['history']} history"]
    for row in trace["calls"]:
        where = (f"step {row['step']}" if row["step"] is not None
                 else "not judged, the state it started from is not known")
        lines.append(f"  {line_text(row['call_id'])} {path_segment(row['operation'])}: {row['status']}, "
                     f"effects {row['effects']}, {where}")
    state = trace["state"]
    if not state["complete"]:
        about = f" at {line_text(state['about'])}" if state["about"] is not None else ""
        lines.append(f"  STATE CHECKS INCOMPLETE [{state['reason_code']}]{about}")
    for row in trace["findings"]:
        why = row["reason_code"] or row["cause"] or row["resolved_by"]
        named = [line_text(call_id) for call_id in row["evidence"]]
        lines.append(f"  {row['verdict'].upper()} {path_segment(row['rule'])} at {line_text(row['about'])}"
                     + (f" [{why}]" if why else "") + f": {line_text(row['message'])}"
                     + (f" (calls: {', '.join(named)})" if named else ""))
        for look in row["missing"]:
            lines.append("    look up: " + ", ".join(
                f"{key.replace('_', ' ')} {line_text(value)}" for key, value in look.items()))
    for row in trace["pending"]:
        lines.append(f"  PENDING {path_segment(row['rule'])} at {line_text(row['about'])} [{row['reason']}]")
    return lines
