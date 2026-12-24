"""Stable in-process access to GND validation and checking reports."""

from __future__ import annotations

import copy
import functools
import json  # noqa: F401 -- historical compatibility binding
import os
from collections.abc import Callable, Mapping  # noqa: F401 -- historical compatibility binding
from dataclasses import (  # noqa: F401 -- historical compatibility binding  # noqa: F401 -- historical compatibility binding
    dataclass,
    field,
    replace,
)
from pathlib import Path
from typing import Any

from gnd import checker as checker_module
from gnd import input_policy as _rf7_input
from gnd import model as model_module
from gnd import redaction as redaction_module
from gnd import report as report_module
from gnd import trace_service
from gnd import transition as transition_module
from gnd.assurance import (
    AssuranceBlockV1,  # noqa: F401 -- historical compatibility binding
    _mint_execution,  # noqa: F401 -- historical compatibility binding
    certify_result,  # noqa: F401 -- historical compatibility binding
    derive_assurance_scope,  # noqa: F401 -- historical compatibility binding
    semantic_decision_for_band,  # noqa: F401 -- historical compatibility binding
)
from gnd.assurance_evidence import (
    load_assurance_evidence,  # noqa: F401 -- historical compatibility binding
)
from gnd.checker import CheckReport
from gnd.checking_service import (
    RunResult as _RunResult,
)
from gnd.checking_service import (
    certify_assurance as _certify_assurance,
)
from gnd.checking_service import (
    compare_rule_editions as _compare_rule_editions,  # noqa: F401 -- CLI gateway
)
from gnd.checking_service import (
    finalize as _finalize,
)
from gnd.checking_service import (
    path as _path,
)
from gnd.checking_service import (
    project_result as _project_result,
)
from gnd.checking_service import (
    projection_failure_base as _projection_failure_base,  # noqa: F401 -- historical helper import
)
from gnd.checking_service import (
    reference_wrap as _reference_wrap,
)
from gnd.checking_service import (
    resolve_model as _resolve_model,
)
from gnd.checking_service import (
    resolve_population as _resolve_population,
)
from gnd.checking_service import (
    run_check as _run_check,
)
from gnd.checking_service import (
    run_check_raw as _run_check_raw,  # noqa: F401 -- historical helper import
)
from gnd.disclosure import DisclosureRefused
from gnd.disclosure import values_allowed as _values_allowed
from gnd.errors import TraceModelUnsupportedError
from gnd.exits import EXIT_INTERNAL
from gnd.export.service import (
    compile_lean as compile_lean,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    export_lean as export_lean,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    export_souffle as export_souffle,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    run_souffle as run_souffle,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    souffle_witness as souffle_witness,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    verify_lean as verify_lean,  # noqa: PLC0414 -- compatibility surface
)
from gnd.export.service import (
    verify_souffle as verify_souffle,  # noqa: PLC0414 -- compatibility surface
)
from gnd.extension_preparation import calculation_scope
from gnd.model import (
    Model,
    ModelValidationError,
    TraceModel,
    ValidationIssue,
    load_model,  # noqa: F401 -- historical compatibility binding
    structured_derivation_ids,
)
from gnd.model_index import ModelIndex, index_scope
from gnd.model_index import scoped as _index_scoped
from gnd.population import (
    Population,
    PopulationLoadError,  # noqa: F401 -- historical compatibility binding
    PopulationValidationError,
    load_population,  # noqa: F401 -- historical compatibility binding
)
from gnd.references import BoundReferenceContext
from gnd.semantic_registry import capture_branches, record_branch
from gnd.terms import uses_temporal  # noqa: F401 -- historical compatibility binding
from gnd.values import _content_digest
from gnd.witness.service import (
    replay as replay,  # noqa: PLC0414 -- compatibility surface
)
from gnd.witness.service import (
    why_not as why_not,  # noqa: PLC0414 -- compatibility surface
)
from gnd.witness.service import (
    witness as witness,  # noqa: PLC0414 -- compatibility surface
)
from gnd.witness.service import (
    witness_inputs as _witness_inputs,  # noqa: F401 -- compatibility surface
)

__all__ = ("validate", "check", "transition", "verbalize", "diff", "witness", "replay", "check_with_receipt", "CheckReceipt", "ReceiptRefused", "EvaluationSession", "why_not", "DisclosureRefused", "verbalize_rules", "compose", "verbalize_model", "snapshot_verdict", "check_with_extensions", "check_duckdb", "graph_paths", "prepare_derivations")  # noqa: RUF022 - approved stable order






_RECEIPT_TOKEN = object()


@dataclass(frozen=True, init=False)
class CheckReceipt:
    """Proof, held in this process only, that GND checked a population against a model.

    A transition may skip only its pre-state check. This binds the model object,
    ModelIndex key, population content digest and validation marker, default check
    options, internal CheckReport and recorded branch ids. Callers cannot construct
    or serialize it. Reuse requires exit 0 or 2, a non-anchored model and a cacheable
    key. References and other check modes are unsupported. This guards accidental
    stale reuse, not hostile code in the same process.
    """

    model: Model
    model_key: str | None
    population_digest: str
    options: tuple
    report: CheckReport | None
    branches: frozenset[str]
    reusable: bool
    _token: object
    _checked_report: CheckReport | None = field(default=None, repr=False, compare=False)

    def __new__(cls):
        raise TypeError("CheckReceipt is minted by check_with_receipt")

    def __reduce__(self):
        raise TypeError("CheckReceipt cannot be serialized")


class ReceiptRefused(ValueError):
    """A checked pre-state receipt cannot be reused for this transition."""

    def __init__(self, reason: str):
        self.reason = reason
        super().__init__(reason)


def check_with_receipt(
    model: Model, population: Population, *, unredacted: bool = False
) -> tuple[dict[str, Any], CheckReceipt]:
    """Return the check payload and an opaque, in-process CheckReceipt."""
    unredacted = _values_allowed(unredacted, "unredacted=True")
    if not isinstance(model, Model) or not isinstance(population, Population):
        raise TypeError("check_with_receipt requires loaded Model and Population objects")
    with index_scope(), calculation_scope(model, population):
        anchored = any(c.get("type") == "anchored"
                       for ft in ModelIndex.for_model(model).iter_fact_types_shared()
                       for c in ft.get("constraints") or [])
        # The direct route pre-runs the transition's own pre-check once and feeds that
        # report to the api.check builder. Anything that cannot yield a reusable receipt
        # (an anchored model, an unvalidated population, or a pre-run that raises) takes
        # the normal api.check route instead, so the payload always equals api.check's.
        direct = not anchored and population.matches_validation_marker(model)
        report = None
        failure = None
        if direct:
            try:
                with capture_branches() as branches:
                    report = checker_module.check(model, population)
            except Exception as error:  # noqa: BLE001 -- api.check maps the same failure to a payload
                direct = False
                failure = error
        if direct:
            def precomputed(_model, _population):
                # Re-record the pre-run's branch ids inside the builder's own trace capture,
                # so assurance certification sees the same trace as api.check (TP3 review B1).
                for branch_id in branches:
                    record_branch(branch_id)
                return report

            result = _run_check(model, population, unredacted=unredacted,
                                evaluator=precomputed)
        else:
            fallback = {}
            if failure is not None:
                def failed(_model, _population, branch_ids=tuple(branches)):
                    for branch_id in branch_ids:
                        record_branch(branch_id)
                    raise failure
                fallback["evaluator"] = failed
            with capture_branches() as branches:
                result = _run_check(model, population, unredacted=unredacted, **fallback)
            report = result.report
        key = ModelIndex.for_model(model).digest
        receipt = object.__new__(CheckReceipt)
        try:
            private_report = copy.deepcopy(report)
        except Exception:  # noqa: BLE001 -- check payload still owns normal error mapping
            private_report = None
        for name, value in {
            "model": model, "model_key": key, "population_digest": _content_digest(population),
            "options": (), "report": report, "branches": frozenset(branches),
            "reusable": direct and result.exit_code in (0, 2) and key is not None and private_report is not None,
            "_token": _RECEIPT_TOKEN, "_checked_report": private_report,
        }.items():
            object.__setattr__(receipt, name, value)
    return result.payload, receipt


def _validate_pre_receipt(receipt, model, pre, references) -> None:
    if not isinstance(receipt, CheckReceipt) or getattr(receipt, "_token", None) is not _RECEIPT_TOKEN:
        raise ReceiptRefused("foreign")
    if not isinstance(model, Model) or not isinstance(pre, Population):
        raise ReceiptRefused("path-inputs")
    if not receipt.reusable:
        raise ReceiptRefused("not-reusable")
    if references is not None or receipt.options != ():
        raise ReceiptRefused("options")
    if model is not receipt.model:
        raise ReceiptRefused("model-object")
    if ModelIndex.for_model(model).digest != receipt.model_key:
        raise ReceiptRefused("model-changed")
    if not pre.matches_validation_marker(model):
        raise ReceiptRefused("population-unvalidated")
    if _content_digest(pre) != receipt.population_digest:
        raise ReceiptRefused("population-changed")


def _check_model_input(value: object, *, traced: bool = False) -> None:
    """``traced`` for the calls that support a model with trace rules."""
    if not isinstance(value, (Model, TraceModel) if traced else Model):
        _path(value, name="model")


def _check_population_input(value: object, *, name: str) -> None:
    if not isinstance(value, Population):
        _path(value, name=name)


def _check_steps_input(value: object) -> None:
    if not isinstance(value, Mapping):
        _path(value, name="steps")










def _run_validate_raw(
    model_input: str | os.PathLike[str] | Model, *, references: BoundReferenceContext | None = None
) -> _RunResult:
    coordinate = None if isinstance(model_input, Model) else _path(model_input, name="model")
    schema_version = report_module.BASE_PAYLOAD_SCHEMA_VERSION
    model = None

    def build(
        exit_code: int,
        *,
        issues: list[ValidationIssue] | None = None,
        warnings: list[ValidationIssue] | None = None,
        error: BaseException | None = None,
    ) -> dict[str, Any]:
        return report_module.build_validate_payload(
            exit_code,
            coordinate,
            schema_version=schema_version,
            issues=issues,
            warnings=warnings,
            error=error,
        )

    try:
        model, _ = _resolve_model(model_input)
        if model.reference_populations:
            from gnd.references import resolve_context

            model._references = resolve_context(model, references)
        if coordinate is None:
            document = model.model_dump(exclude={"warnings"})
            if model.version == 6 and model.includes:
                from gnd.model._documents import model_wire

                issues = model_module._model_warnings(model_wire(model), model._provenance)
            else:
                issues = model_module.semantic_validate(document)
            errors = [issue for issue in issues if issue.severity == "error"]
            if errors:
                raise ModelValidationError(
                    errors,
                    [issue for issue in issues if issue.severity == "warning"],
                )
    except ModelValidationError as error:
        return _finalize(
            build(3, issues=error.issues, warnings=error.warnings),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            warnings=tuple(error.warnings),
            issues=tuple(error.issues),
            model=model or getattr(error, "model", None),
            error=error,
        )
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _finalize(
            build(3, error=error),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model or getattr(error, "model", None),
            error=error,
        )

    schema_version = report_module.payload_schema_version(model)
    from gnd.vocabulary import reading_collisions

    warnings = list(model.warnings)
    for group in reading_collisions(model):
        warnings.append(ValidationIssue(
            path="fact_types", rule_id="fact:identical-reading", severity="warning",
            message="Identical forward reading and ordered role players: " + ", ".join(group["members"]),
        ))
    payload = build(0, warnings=warnings)
    return _finalize(
        payload,
        exit_code=0,
        fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
        model=model,
        warnings=tuple(warnings),
    )




def _run_transition_raw(
    model_input: str | os.PathLike[str] | Model,
    pre_input: str | os.PathLike[str] | Population,
    steps_input: str | os.PathLike[str] | Mapping[str, Any],
    post_input: str | os.PathLike[str] | Population | None = None,
    *,
    references: BoundReferenceContext | None = None,
    pre_receipt: CheckReceipt | None = None,
) -> _RunResult:
    plan_mode = post_input is None
    model_coordinate = None if isinstance(model_input, Model) else _path(model_input, name="model")
    model: Model | None = None
    populations: dict[str, Population] = {}
    model_digest: str | None = None
    structured = False

    def build(
        exit_code: int,
        *,
        evaluated: bool = False,
        supplied: dict[str, Any] | None = None,
        transition_report: Any = None,
        issues: list[ValidationIssue] | None = None,
        warnings: list[ValidationIssue] | None = None,
        error: BaseException | None = None,
    ) -> dict[str, Any]:
        if plan_mode:
            planned = (
                transition_report
                if isinstance(transition_report, transition_module.ComputedTransition)
                else None
            )
            return report_module.build_plan_transition_payload(
                exit_code,
                model_coordinate,
                evaluated=evaluated,
                model_digest=model_digest,
                structured=structured,
                supplied_digests=supplied,
                transition_report=planned.report if planned is not None else None,
                computed_post=planned.computed_post if planned is not None else None,
                post_snapshot_evaluated=planned is None or planned.post is not None,
                issues=issues,
                warnings=warnings,
                error=error,
            )
        return report_module.build_transition_payload(
            exit_code,
            model_coordinate,
            evaluated=evaluated,
            schema_version=7,
            model_digest=model_digest,
            structured=structured,
            supplied_digests=supplied,
            transition_report=transition_report,
            issues=issues,
            warnings=warnings,
            error=error,
        )

    try:
        model, _ = _resolve_model(model_input)
        if model.reference_populations:
            from gnd.references import resolve_context

            model._references = resolve_context(model, references)
    except ModelValidationError as error:
        return _finalize(
            build(3, issues=error.issues, warnings=error.warnings),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            warnings=tuple(error.warnings),
            issues=tuple(error.issues),
            error=error,
        )
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _finalize(
            build(3, error=error),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=getattr(error, "model", None),
            error=error,
        )

    model_digest = transition_module.transition_model_identity(model)
    structured = bool(structured_derivation_ids(model))
    try:
        populations["pre"], pre_coordinate = _resolve_population(pre_input, model=model, name="pre")
        if post_input is not None:
            populations["post"], _ = _resolve_population(post_input, model=model, name="post")
        if model.reference_populations:
            from gnd.references import bind_population

            for population in populations.values():
                bind_population(model, population, references=model._references)
    except PopulationValidationError as error:
        warnings = [*model.warnings, *error.warnings]
        return _finalize(
            build(3, issues=error.issues, warnings=warnings),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=tuple(populations.values()),
            warnings=tuple(warnings),
            issues=tuple(error.issues),
            error=error,
        )
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _finalize(
            build(3, error=error),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=tuple(populations.values()),
            error=error,
        )

    try:
        if isinstance(steps_input, Mapping):
            document = transition_module.validate_steps_document(steps_input)
        else:
            document = transition_module.read_steps_document(_path(steps_input, name="steps"))
        transition_module.verify_digests(document, model, pre_coordinate)
        steps = transition_module.validate_steps(document, model)
        multi_clause = any(
            isinstance(rule := fact_type.get("derivation_rule"), dict)
            and "clauses" in rule
            for fact_type in ModelIndex.for_model(model).iter_fact_types_shared()
        )
        if multi_clause:
            transition_module.assert_dynamic_derivation_coverage(
                model, steps, populations, transition_module._supplied_digests(document)
            )
        transition_module.assert_frame_coverage(
            transition_module.touched_fact_types(model, steps),
            populations,
            transition_module._supplied_digests(document),
        )
        transition_module.assert_static_derivation_coverage(
            model,
            steps,
            populations,
            transition_module._supplied_digests(document),
        )
        if not multi_clause:
            transition_module.assert_dynamic_derivation_coverage(
                model, steps, populations, transition_module._supplied_digests(document)
            )
    except transition_module.TransitionLoadError as error:
        return _finalize(
            build(3, supplied=error.supplied, issues=error.issues, warnings=model.warnings),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=tuple(populations.values()),
            warnings=tuple(model.warnings),
            issues=tuple(error.issues),
            error=error,
        )

    try:
        # The keyword is passed only with a receipt, so the default call is unchanged.
        reuse = {} if pre_receipt is None else {"pre_receipt": pre_receipt}
        with capture_branches() as semantic_trace:
            if plan_mode:
                planned = transition_module.evaluate_plan(
                    model, populations["pre"], steps, **reuse)
                walk = planned.report
            else:
                planned = None
                walk = transition_module.evaluate(
                    model, populations["pre"], populations["post"], steps, **reuse
                )
            exit_code = transition_module.band(walk)
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _finalize(
            build(EXIT_INTERNAL, error=error),
            exit_code=EXIT_INTERNAL,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=tuple(populations.values()),
            error=error,
        )

    supplied = transition_module._supplied_digests(document)
    with capture_branches() as projection_trace:
        payload = build(
            exit_code,
            evaluated=True,
            supplied=supplied,
            transition_report=planned or walk,
            warnings=model.warnings,
        )
    if planned is not None:
        if planned.post is not None:
            populations["post"] = planned.post
        _, execution = _certify_assurance(
            model,
            [populations["pre"], *([planned.post] if planned.post is not None else [])],
            walk,
            exit_code,
            semantic_trace | projection_trace,
            steps=steps,
        )
        return _finalize(
            payload,
            exit_code=exit_code,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=(
                (populations["pre"], planned.post)
                if planned.post is not None
                else (populations["pre"],)
            ),
            report=walk,
            warnings=tuple(model.warnings),
            steps=tuple(steps),
            execution=execution,
        )
    assurance, execution = _certify_assurance(
        model,
        [populations["pre"], populations["post"]],
        walk,
        exit_code,
        semantic_trace | projection_trace,
        steps=steps,
    )
    payload["assurance"] = assurance.as_dict()
    return _finalize(
        payload,
        exit_code=exit_code,
        fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
        model=model,
        populations=(populations["pre"], populations["post"]),
        report=walk,
        warnings=tuple(model.warnings),
        steps=tuple(steps),
        execution=execution,
    )








def _run_validate(
    model_input: str | os.PathLike[str] | Model,
    *,
    unredacted: bool = False,
    references: BoundReferenceContext | None = None,
) -> _RunResult:
    return _reference_wrap(
        _project_result(
            _run_validate_raw(model_input, references=references), "validate", unredacted=unredacted
        )
    )


def _run_validate_with_documents(
    model_path: str,
    model: Model,
    *,
    issues: list[ValidationIssue],
    warnings: list[ValidationIssue],
    unredacted: bool = False,
) -> _RunResult:
    """A loaded, valid model's validate result once the ``--document`` walk ran (MG5, UG3).

    The walk's issues refuse the run (3); its warnings ride along otherwise (0).
    Built, projected and reference-wrapped exactly as ``_run_validate`` builds
    its own result, so a redacted or reference-bearing model keeps its report
    variant (UG3 review finding 1)."""
    schema_version = report_module.payload_schema_version(model)
    exit_code = 3 if issues else 0

    def build(code: int, *, error: BaseException | None = None) -> dict[str, Any]:
        if error is not None:
            return report_module.build_validate_payload(code, model_path, schema_version=schema_version, error=error)
        return report_module.build_validate_payload(
            code, model_path, schema_version=schema_version, issues=issues or None, warnings=warnings
        )

    raw = _finalize(
        build(exit_code),
        exit_code=exit_code,
        fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
        model=model,
        warnings=tuple(warnings),
        issues=tuple(issues),
    )
    return _reference_wrap(_project_result(raw, "validate", unredacted=unredacted))




@_index_scoped
def _run_transition(
    model_input: str | os.PathLike[str] | Model,
    pre_input: str | os.PathLike[str] | Population,
    steps_input: str | os.PathLike[str] | Mapping[str, Any],
    post_input: str | os.PathLike[str] | Population | None = None,
    *,
    unredacted: bool = False,
    references: BoundReferenceContext | None = None,
    pre_receipt: CheckReceipt | None = None,
    proposed: Mapping[str, Any] | None = None,
    max_work: int | None = None,
) -> _RunResult:
    if pre_receipt is not None:
        _validate_pre_receipt(pre_receipt, model_input, pre_input, references)

    def call_log(steps: Any) -> _RunResult:
        return trace_service.run_call_log(
            model_input, pre_input, steps, post_input, proposed=proposed,
            unredacted=unredacted, pre_receipt=pre_receipt,
            max_work=trace_service.DEFAULT_MAX_WORK if max_work is None else max_work)

    document = steps_input
    if not isinstance(document, Mapping):
        try:
            document = transition_module.parse_steps_file(_path(steps_input, name="steps"))
        except transition_module.TransitionLoadError:
            document = None  # the walk below reports it, after the model and the populations
    if (isinstance(model_input, TraceModel) or trace_service.is_call_log(document)
            or (document is None and proposed is not None)):
        return call_log(steps_input if document is None else document)
    if proposed is not None:
        raise ValueError("proposed applies to a call log, a steps document with steps_schema 2")
    if max_work is not None:
        raise ValueError("max_work applies to a call log, a steps document with steps_schema 2")
    raw = _run_transition_raw(
        model_input, pre_input, steps_input, post_input, references=references, pre_receipt=pre_receipt)
    if isinstance(raw.error, TraceModelUnsupportedError):
        return call_log(steps_input if document is None else document)
    kind: redaction_module.OutputKind = "plan" if post_input is None else "transition"
    return _reference_wrap(_project_result(raw, kind, unredacted=unredacted))


def validate(
    model: str | os.PathLike[str] | Model,
    *,
    unredacted: bool = False,
    references: BoundReferenceContext | None = None,
) -> dict[str, Any]:
    """Validate a model path or reuse a loaded model, returning its report."""
    unredacted = _values_allowed(unredacted, "unredacted=True")
    _check_model_input(model, traced=True)
    return trace_service.accepting(
        lambda selected: _run_validate(selected, unredacted=unredacted, references=references), model
    ).payload


def check(
    model: str | os.PathLike[str] | Model,
    population: str | os.PathLike[str] | Population,
    *,
    compiled_operations: bool = False,
    unredacted: bool = False,
    anchors: Any = None,
    document: bytes | str | os.PathLike[str] | None = None,
    population_bytes: bytes | None = None,
    admission: bool = False,
    references: BoundReferenceContext | None = None,
    composition: str | os.PathLike[str] | dict[str, Any] | None = None,
    sources: str | os.PathLike[str] | None = None,
    allow_vacuous: bool = False,
) -> dict[str, Any]:
    """Check one population and return the same payload emitted by the CLI.

    ``composition`` (a record path or parsed record) with ``sources`` (the
    composition directory) checks a composed population: every source is
    re-bound and the composition re-derived first, and anchored values are
    checked against their own sources.
    """
    return _check_unresolved(
        model, population, compiled_operations=compiled_operations,
        unredacted=_values_allowed(unredacted, "unredacted=True"), anchors=anchors,
        document=document, population_bytes=population_bytes, admission=admission,
        references=references, composition=composition, sources=sources, allow_vacuous=allow_vacuous,
        traced=True,
    )


def _check_unresolved(
    model, population, *, compiled_operations=False, unredacted=False, anchors=None,
    document=None, population_bytes=None, admission=False, references=None,
    composition=None, sources=None, allow_vacuous=False, traced=False,
) -> dict[str, Any]:
    """``check`` with ``unredacted`` taken as given; for internal callers whose
    output the disclosure mode does not govern."""
    if not isinstance(allow_vacuous, bool):
        raise TypeError("allow_vacuous must be a boolean")
    if allow_vacuous and (admission or compiled_operations or composition is not None
                          or anchors is not None or document is not None):
        raise ValueError("allow_vacuous applies to the plain snapshot check only")
    if not isinstance(compiled_operations, bool):
        raise TypeError('compiled_operations must be a boolean')
    if compiled_operations and admission:
        raise ValueError('compiled_operations cannot be combined with admission')
    _check_model_input(model, traced=traced)
    _check_population_input(population, name="population")
    if (composition is None) != (sources is None):
        raise ValueError("composition and sources must be supplied together")
    if composition is not None and (
        anchors is not None or document is not None or references is not None or compiled_operations
        or admission or population_bytes is not None
    ):
        raise ValueError(
            "composition cannot be combined with anchors, document, references, compiled_operations, "
            "admission or population_bytes"
        )
    run = functools.partial(
        _run_check,
        population_input=population,
        report_only=True,
        compiled_operations=compiled_operations,
        unredacted=unredacted,
        anchors=anchors,
        document=document,
        population_bytes=population_bytes,
        admission=admission,
        references=references,
        **({"allow_vacuous": True} if allow_vacuous else {}),
        **({"composition": composition, "sources": sources} if composition is not None else {}),
    )
    if traced and composition is None:
        return trace_service.accepting(run, model, judges=False).payload
    return run(model).payload


def graph_paths(model, population, source, target, *, edges, terminal=None, max_hops=16, max_work=100_000):
    """Count bounded directed paths in explicitly covered asserted graph relations."""
    from gnd.graph_snapshot import graph_paths as run

    return run(model, population, source, target, edges=edges, terminal=terminal,
               max_hops=max_hops, max_work=max_work)


def check_duckdb(model: str | Path, database: str | Path, *, bindings: dict,
                 max_examples: int = 20, timeout_seconds: int = 30) -> dict:
    """Check supported constraints against an existing read-only local DuckDB snapshot."""
    from gnd.duckdb_check import run

    return run(model, database, bindings, max_examples, timeout_seconds)


def check_with_extensions(
    model: str | os.PathLike[str] | Model,
    population: str | os.PathLike[str] | Population,
    *,
    fact_types: list[str] | tuple[str, ...],
    max_rows: int = 1000,
    unredacted: bool = False,
) -> dict[str, Any]:
    """Check a snapshot and select bounded derived rows from that execution."""
    from gnd.extension_selection import extension_request, selected_extensions

    requested = extension_request(fact_types, max_rows)
    raw = _values_allowed(unredacted, "unredacted=True")
    _check_model_input(model)
    _check_population_input(population, name="population")
    with selected_extensions(requested, max_rows, raw=raw) as selected:
        result = _run_check(model, population, unredacted=raw)
    if result.exit_code in (3, 70):
        selected = {key: {"fact_type": key, "status": "unavailable"} for key in requested}
    return {"report": result.payload, "extensions": list(selected.values())}


def prepare_derivations(model, population, *, max_input_bytes=None, backend="python",
                        backend_runtime=None):
    """Open one private model/population pair for repeated structured queries."""
    from gnd.prepared_derivations import prepare_derivations as prepare

    return prepare(model, population, max_input_bytes=max_input_bytes, backend=backend,
                   backend_runtime=backend_runtime)


def snapshot_verdict(report: dict[str, Any]) -> dict[str, Any]:
    """Interpret an existing versioned check report without evaluating a population."""
    from copy import deepcopy

    from jsonschema import Draft202012Validator

    from gnd.disclosure import resolve
    from gnd.payloads import _OUTCOMES
    from gnd.report_schema import load_report_schema

    result = {"status": "invalid-report", "exit_code": None, "constraints": [],
              "derivations": [], "warnings": [], "diagnostics": []}
    if not isinstance(report, dict) or report.get("command") != "check":
        return result
    version = report.get("schema_version")
    if not isinstance(version, int) or isinstance(version, bool):
        return result
    version = int(version)
    if version not in (7, 9, 10, 11, 12, 13, 14, 15, 16, 17):
        result["status"] = "unsupported-schema"
        return result
    if not Draft202012Validator(load_report_schema()).is_valid(report):
        return result
    wrapped = version in (12, 14)
    body = report["report"] if wrapped else report
    code = report["exit_code"]
    if (isinstance(code, bool) or report["outcome"] != _OUTCOMES.get(code)
            or body.get("command") != "check"):
        return result
    if wrapped and ((version == 14 and int(body["schema_version"]) != 13)
                    or (version == 12 and int(body["schema_version"]) not in (7, 9, 10, 11))):
        result["status"] = "unsupported-schema"
        return result
    if code not in (3, 70) and (body["exit_code"] != code or body["outcome"] != report["outcome"]):
        return result
    result.update(exit_code=code, status={0: "accepted", 1: "violated", 2: "inadequate",
                  3: "invalid-input", 4: "unchecked", 70: "internal-error"}[code])
    # An outer failure cannot turn a nested successful check into acceptance.
    if wrapped and code in (3, 70) and body["exit_code"] != code:
        return result
    if code == 2 and body["counts"]["vacuous"]:
        result["status"] = "vacuous"
    if resolve() == "customer":
        # A supplied report may have been issued under a different disclosure mode.
        # Project only closed schema verdict tags, never incoming messages or witnesses.
        for field, source in (("constraints", "verdicts"), ("derivations", "derivations")):
            result[field] = [{"verdict": item["verdict"]} for item in (body.get(source, []) or [])]
        return result
    result.update(constraints=deepcopy(body["verdicts"]), derivations=deepcopy(body.get("derivations") or []),
                  warnings=deepcopy(body["warnings"]), diagnostics=deepcopy(body["issues"]))
    if body["error"] is not None:
        result["diagnostics"].append(deepcopy(body["error"]))
    return result


def diff(
    model_a: str | os.PathLike[str] | Model,
    model_b: str | os.PathLike[str] | Model,
    *,
    populations: str | os.PathLike[str] | None = None,
    unredacted: bool = False,
    seed: int = 0,
    references: BoundReferenceContext | None = None,
    references_b: BoundReferenceContext | None = None,
) -> dict[str, Any]:
    """Read two models and optionally one directory of population documents."""
    from gnd.artifacts import ArtifactError

    unredacted = _values_allowed(unredacted, "unredacted=True")
    from dataclasses import replace  # noqa: F811 -- historical compatibility binding
    from importlib.resources import files

    from jsonschema import Draft202012Validator

    from gnd.diff import DiffError, diff_models
    from gnd.extract.anchors import vocabulary_digest
    from gnd.population import MAX_POPULATION_BYTES
    from gnd.redaction import RedactionPolicy, project_output
    from gnd.verbalize_population import validate_model_object

    _check_model_input(model_a)
    _check_model_input(model_b)
    for value in (model_a, model_b):
        if not isinstance(value, Model):
            path = Path(_path(value, name="model"))
            if any(part.is_symlink() for part in (path, *path.parents)):
                raise DiffError("diff:model-symlink")
    try:
        left, _ = _resolve_model(model_a, safe=True)
        right, _ = _resolve_model(model_b, safe=True)
        from gnd.references import resolve_context

        for bound_model, context in ((left, references), (right, references_b)):
            if bound_model.reference_populations:
                bound_model._references = resolve_context(bound_model, context)
    except (OSError, TraceModelUnsupportedError):
        raise
    except ArtifactError as error:
        # Artifact subclasses carry internal detail. The diff API exposes the family.
        raise DiffError("diff:invalid-model:ArtifactError") from error
    except Exception as error:  # model parser boundary
        raise DiffError(f"diff:invalid-model:{type(error).__name__}") from error
    try:
        validate_model_object(left)
        validate_model_object(right)
    except Exception as error:  # public in-memory model boundary
        raise DiffError(f"diff:invalid-model:{type(error).__name__}") from error
    if vocabulary_digest(left) != vocabulary_digest(right):
        raise DiffError("diff:vocabulary-mismatch")
    provided: list[tuple[str, bytes]] = []
    if populations is not None:
        root = Path(_path(populations, name="populations"))
        if any(part.is_symlink() for part in (root, *root.parents)) or not root.is_dir():
            raise DiffError("diff:population-directory-invalid")
        paths = sorted(root.iterdir(), key=lambda item: item.name)
        if len(paths) > 1024:
            raise DiffError("diff:too-many-populations")
        for path in paths:
            if any(part.is_symlink() for part in (path, *path.parents)) or not path.is_file() or path.suffix.lower() not in {".json", ".yaml", ".yml"}:
                raise DiffError(f"diff:population-entry-invalid:{path.name}")
            if path.stat().st_size > MAX_POPULATION_BYTES:
                raise DiffError(f"diff:population-too-large:{path.name}")
            with path.open("rb") as stream:
                raw = stream.read(MAX_POPULATION_BYTES + 1)
            if len(raw) > MAX_POPULATION_BYTES:
                raise DiffError(f"diff:population-too-large:{path.name}")
            provided.append((path.name, raw))
    report = diff_models(left, right, populations=provided, seed=seed)
    first, second = RedactionPolicy.from_model(left), RedactionPolicy.from_model(right)
    policy = replace(first, declarations=first.declarations + second.declarations,
                     effective_roles=first.effective_roles | second.effective_roles)
    projected = project_output("diff", report, policy=policy,
                               mode="unredacted" if unredacted else "applied",
                               emitter_id="api-diff")
    schema = _rf7_input.loads((files("gnd") / "diff.schema.json").read_text(encoding="utf-8"))
    Draft202012Validator(schema).validate(projected)
    if left.reference_populations or right.reference_populations:
        from gnd.references import reference_model_digest, resolve_context

        context = resolve_context(left) if left.reference_populations else None
        return {
            "schema_version": 12,
            "command": "diff",
            "outcome": "accepted",
            "exit_code": 0,
            "model_digest": reference_model_digest(left),
            "reference_binding": {
                "identity_version": 1,
                "references": [
                    {"id": origin.id, "sha256": origin.raw_sha256}
                    for origin, _path, _raw in (context._snapshots if context else ())
                ],
            },
            "report": projected,
            "occurrence_origins": [],
        }
    return projected


def _run_verbalize(
    model: str | os.PathLike[str] | Model,
    population: str | os.PathLike[str] | Population,
    *,
    anchors: Any = None,
    document: bytes | str | os.PathLike[str] | None = None,
    population_bytes: bytes | None = None,
    unredacted: bool = False,
    emitter_id: str = "api-population-verbalization",
) -> dict[str, Any]:
    """Return projected fact sentences without running a checker or a model."""
    from gnd.extract.anchors import (
        MAX_DOCUMENT_BYTES,
        AnchorError,
        AnchorSidecar,
        read_anchor_sidecar,
        read_regular_path,
        validate_anchor_sidecar,
    )
    from gnd.population import PopulationLoadError  # noqa: F811 -- local compatibility binding
    from gnd.redaction import RedactionProjectionError
    from gnd.verbalize_population import (
        PopulationVerbalizationError,
        UnsupportedRecordVerbalization,
        validate_model_object,
        verbalize_population,
    )

    def failure(exit_code: int, kind: str, message: str) -> dict[str, Any]:
        return {"rows": [], "exit_code": exit_code, "error": {"kind": kind, "message": message}}

    try:
        _check_model_input(model)
        _check_population_input(population, name="population")
        if (anchors is None) != (document is None):
            raise ValueError("anchors and document must be supplied together")
        selected_model, _ = _resolve_model(model)
        if isinstance(model, Model):
            validate_model_object(selected_model)
        selected_population, population_path = _resolve_population(
            population, model=selected_model, name="population",
        )
        if not selected_population.matches_validation_marker(selected_model):
            raise ValueError("population validation marker is stale")
        if isinstance(anchors, (str, os.PathLike)):
            selected_anchors = read_anchor_sidecar(anchors)
        elif isinstance(anchors, AnchorSidecar):
            selected_anchors = validate_anchor_sidecar(anchors)
        elif anchors is None:
            selected_anchors = None
        else:
            raise ValueError("invalid anchor sidecar")
        if selected_anchors is not None:
            if population_bytes is None and population_path is not None:
                population_bytes = read_regular_path(
                    population_path, label="anchor population", max_bytes=MAX_DOCUMENT_BYTES,
                )
            if isinstance(document, (str, os.PathLike)):
                document_bytes = read_regular_path(
                    document, label="anchor document", max_bytes=MAX_DOCUMENT_BYTES,
                )
            elif isinstance(document, bytes):
                document_bytes = document
            else:
                raise ValueError("invalid document")
        else:
            document_bytes = None
        rows = verbalize_population(
            selected_model, selected_population,
            anchors=selected_anchors, population_bytes=population_bytes,
            document_bytes=document_bytes, unredacted=unredacted,
            emitter_id=emitter_id,
        )
        return {"rows": list(rows), "exit_code": 0, "error": None}
    except UnsupportedRecordVerbalization:
        return failure(3, "unsupported", "population verbalization does not support named record values")
    except RedactionProjectionError:
        return failure(70, "projection", "projection failed")
    except TraceModelUnsupportedError as error:
        return failure(3, "input", str(error))
    except (
        AnchorError, ModelValidationError, model_module.ModelLoadError,
        PopulationLoadError, PopulationVerbalizationError,
        ValueError, TypeError, OSError,
    ):
        return failure(3, "input", "invalid model, population, anchors, or document")
    except Exception:  # noqa: BLE001 -- preserve predecessor refusal contract
        return failure(70, "projection", "projection failed")


def verbalize(
    model: str | os.PathLike[str] | Model,
    population: str | os.PathLike[str] | Population,
    *,
    anchors: Any = None,
    document: bytes | str | os.PathLike[str] | None = None,
    population_bytes: bytes | None = None,
    unredacted: bool = False,
) -> dict[str, Any]:
    """Public population sentence view; applied redaction is the default."""
    unredacted = _values_allowed(unredacted, "unredacted=True")
    return _run_verbalize(
        model, population, anchors=anchors, document=document,
        population_bytes=population_bytes, unredacted=unredacted,
    )


_RULE_VERBALIZATION_SCHEMA = "gnd-rule-verbalization/1"


def _rule_verbalization_refusal(message: str) -> dict[str, Any]:
    return {
        "schema": _RULE_VERBALIZATION_SCHEMA,
        "exit_code": 3,
        "error": {"kind": "input", "message": message},
    }


def compose(
    model: str | os.PathLike[str],
    directory: str | os.PathLike[str],
) -> dict[str, Any]:
    """Compose a composition directory's sources into one population (CT2).

    Returns the composed population and its value-free record; writes
    nothing. An invalid input returns ``exit_code`` 3 with a message that
    names sources and indexes, never values.
    """
    return _compose_with_inputs(model, directory)[0]


def _compose_with_inputs(model, directory):
    """Compose and retain dependency write exclusions from the same loaded snapshot."""
    from gnd.anchors import MAX_DOCUMENT_BYTES, read_regular_path
    from gnd.composition import CompositionError
    from gnd.composition import compose as compose_sources
    from gnd.errors import ReferenceHashMismatch

    if not isinstance(model, (str, os.PathLike)) or not isinstance(directory, (str, os.PathLike)):
        raise TypeError("compose takes a model path and a directory path")
    try:
        raw = read_regular_path(model, label="model", max_bytes=MAX_DOCUMENT_BYTES)
    except Exception:  # noqa: BLE001 -- a read failure is not an invalid model (close review)
        return {"schema": "gnd-compose/1", "exit_code": 3,
                "error": {"kind": "input", "message": "model could not be read safely"}}, ()
    try:
        from gnd.model._includes import guard_bytes, include_reason
        try:
            guard_bytes(raw, source=model, route='api:980')
        except ModelValidationError as error:
            if include_reason(error) != 'include:unsupported-route':
                raise
            selected = model_module.load_model_bytes_composed(raw, source=model, root=Path(model).parent)
        else:
            selected = model_module.load_model_bytes(raw, source=model)
            model_module.bind_declared_references(selected, root=Path(model).parent, attach=True)
    except TraceModelUnsupportedError as error:
        return {"schema": "gnd-compose/1", "exit_code": 3, "error": {"kind": "input", "message": str(error)}}, ()
    except ModelValidationError as error:
        return {"schema": "gnd-compose/1", "exit_code": 3,
                "error": {"kind": "input", "message": include_reason(error) or "invalid model"}}, ()
    except model_module.ReferenceInputError as error:
        detail = str(error) if isinstance(error, ReferenceHashMismatch) else "reference catalog could not be bound"
        return {"schema": "gnd-compose/1", "exit_code": 3,
                "error": {"kind": "input", "message": str(CompositionError(detail))}}, ()
    except Exception:  # noqa: BLE001 -- one value-free refusal for an invalid model
        return {"schema": "gnd-compose/1", "exit_code": 3, "error": {"kind": "input", "message": "invalid model"}}, ()
    inputs = tuple(Path(model).parent / entry['path']
                   for entry in (*selected.includes, *selected.reference_populations))
    try:
        composed = compose_sources(selected, raw, directory)
    except CompositionError as error:
        return {"schema": "gnd-compose/1", "exit_code": 3, "error": {"kind": "input", "message": str(error)}}, ()
    return {
        "schema": "gnd-compose/1",
        "exit_code": 0,
        "population": _rf7_input.loads(composed.population_bytes),
        "record": composed.record,
    }, inputs


def verbalize_model(model: str | os.PathLike[str] | Model, *, for_growth: bool = False) -> str:
    """Render the complete model for review, or its canonical growth-prompt inventory."""
    from gnd.model_verbalization import render_growth_view, render_model_verbalization

    if not isinstance(for_growth, bool):
        raise TypeError("for_growth must be a bool")

    _check_model_input(model)
    selected, _ = _resolve_model(model)
    if for_growth and isinstance(model, Model):
        # Model is frozen at the top level, but its nested rows are mutable.
        if model.includes or model._included or model._composed_vocabulary_digest is not None:
            from gnd.model._includes import refuse_unresolved
            from gnd.values import vocabulary_digest

            if model._composed_vocabulary_digest != vocabulary_digest(model):
                refuse_unresolved()
        document = model.model_dump(exclude={"warnings"}, exclude_defaults=True)
        selected = model_module._finish_model(document, model._provenance, model._included)
    return render_growth_view(selected) if for_growth else render_model_verbalization(selected)


def verbalize_rules(
    model: str | os.PathLike[str] | Model,
    *,
    fact_types: list[str] | tuple[str, ...] | None = None,
) -> dict[str, Any]:
    """Render derived fact types' rules in GND's controlled language.

    Each rendered ``text`` is the sentence the full model verbalization prints
    for that rule. A prose rule is reported as ``unsupported``. Argument types
    raise ``TypeError``; an invalid model or unknown id returns ``exit_code`` 3.
    """
    from gnd import model_verbalization

    _check_model_input(model)
    model_verbalization.check_fact_type_selection(fact_types)
    try:
        selected, _ = _resolve_model(model)
    except TraceModelUnsupportedError as error:
        return _rule_verbalization_refusal(str(error))
    except (ModelValidationError, model_module.ModelLoadError, OSError):
        return _rule_verbalization_refusal("invalid model")
    try:
        # The renderer re-validates an in-memory Model; any other exception is
        # a defect and propagates rather than reading as an input error.
        rules = model_verbalization.render_rule_verbalizations(selected, fact_types=fact_types)
    except model_verbalization.VerbalizationError as error:
        return _rule_verbalization_refusal(str(error))
    return {
        "schema": _RULE_VERBALIZATION_SCHEMA,
        "exit_code": 0,
        "model_id": selected.model_id,
        "rules": [
            {"fact_type": rule.fact_type, "status": rule.status, "text": rule.text}
            if rule.status == "rendered"
            else {
                "fact_type": rule.fact_type,
                "status": rule.status,
                "reason": rule.reason,
                "path": "/derivation_rule",
            }
            for rule in rules
        ],
    }


def transition(
    model: str | os.PathLike[str] | Model,
    pre: str | os.PathLike[str] | Population,
    steps: str | os.PathLike[str] | Mapping[str, Any],
    post: str | os.PathLike[str] | Population | None = None,
    *,
    unredacted: bool = False,
    references: BoundReferenceContext | None = None,
    pre_receipt: CheckReceipt | None = None,
    proposed: Mapping[str, Any] | None = None,
    max_work: int | None = None,
) -> dict[str, Any]:
    """Audit a declared post, or compute it when ``post`` is omitted.

    A steps document with ``steps_schema: 2`` is a call log and gives report 18.
    ``proposed`` is one more call, judged against that log and not recorded.
    ``max_work`` bounds the trace rules of a call log, as in ``gnd.trace.check_trace``.
    """
    unredacted = _values_allowed(unredacted, "unredacted=True")
    _check_model_input(model, traced=True)
    _check_population_input(pre, name="pre")
    _check_steps_input(steps)
    if post is not None:
        _check_population_input(post, name="post")
    return _run_transition(
        model, pre, steps, post, unredacted=unredacted, references=references,
        pre_receipt=pre_receipt, proposed=proposed, max_work=max_work
    ).payload








def judgments(
    model_path,
    population_path,
    policy_path,
    receipts_path,
    *,
    trusted_root,
    reference_root=None,
    unredacted=False,
):
    """Evaluate saved opinions without obtaining any external judgment."""
    unredacted = _values_allowed(unredacted, "unredacted=True")
    from pathlib import Path

    from gnd.artifacts import ArtifactError, read_regular_bounded
    from gnd.judgments import (
        JudgmentInputError,
        evaluate_judgments,
        read_judgment_policy,
        read_judgment_receipts,
        redact_policy,
    )
    from gnd.model import (
        ModelLoadError,
        ModelValidationError,
        bind_declared_references,
        load_model_bytes,
    )
    from gnd.population import (  # noqa: F811 -- local compatibility binding
        PopulationLoadError,
        load_population_bytes,
    )

    result = {
        "schema_version": 15,
        "command": "judgments",
        "outcome": 3,
        "error": None,
        "mechanical_report": None,
        "judgment_policy": None,
    }

    def read(path, maximum):
        path = Path(path).absolute()
        try:
            return read_regular_bounded(path.parent, path.name, max_bytes=maximum)[0]
        except ArtifactError as error:
            raise JudgmentInputError(
                "limit" if any(w in str(error) for w in ("cap", "over", "exceed")) else "binding",
                "input unavailable or unstable",
            ) from error

    try:
        policy = read_judgment_policy(read(policy_path, 1024 * 1024))
        receipts = read_judgment_receipts(read(receipts_path, 10 * 1024 * 1024))
        mr, pr = read(model_path, 10 * 1024 * 1024), read(population_path, 10 * 1024 * 1024)
        from gnd.model._includes import bytes_declare_includes
        model_root = None
        if bytes_declare_includes(mr, source=model_path):
            # An include root composes as gnd check composes it; its references
            # are bound below, under --reference-root, like any other model's.
            from gnd.model import load_model_bytes_composed
            model_root = Path(model_path).absolute().parent
            model = load_model_bytes_composed(mr, source=model_path, root=model_root,
                                              bind_references=False)
        else:
            model = load_model_bytes(mr, source=model_path)
        candidate = load_population_bytes(pr, source=population_path, model=model)
        refs = bind_declared_references(model, root=reference_root or Path(model_path).parent)
        raw_mechanical = _check_unresolved(model, candidate, admission=True, references=refs,
                                           unredacted=True)
        result["mechanical_report"] = (
            raw_mechanical
            if unredacted
            else _check_unresolved(model, candidate, admission=True, references=refs,
                                   unredacted=False)
        )
        for payload in (raw_mechanical, result["mechanical_report"]):
            inner = payload.get("report", payload)
            inner["model"], inner["population"] = str(model_path), str(population_path)
        decision = evaluate_judgments(
            policy,
            receipts,
            model=model,
            candidate=candidate,
            mechanical_report=raw_mechanical,
            model_bytes=mr,
            population_bytes=pr,
            trusted_root=trusted_root,
            references=refs,
            model_root=model_root,
        )
        result["outcome"] = 0 if decision["admission"] else 1
        result["judgment_policy"] = decision if unredacted else redact_policy(decision)
    except JudgmentInputError as error:
        result.update(
            outcome=4 if error.reason in {"limit", "io"} else 3,
            error={"reason": error.reason, "message": str(error)},
        )
    except ModelValidationError as error:
        # The report's reason is closed (judgment.schema.json); an include code
        # travels in the message only.
        code = next((i.rule_id for i in error.issues if i.rule_id.startswith("include:")), None)
        result.update(error={"reason": "binding",
                             "message": code or "invalid bound judgment input"})
    except (
        ValueError,
        TypeError,
        OSError,
        ArtifactError,  # an unbindable reference file (IKE-Q3 D2-A)
        ModelLoadError,
        PopulationLoadError,
    ):
        result.update(error={"reason": "binding", "message": "invalid bound judgment input"})
    return result


class EvaluationSession:
    """Opt-in bounded reuse for related checks; reports keep ordinary API semantics."""

    def __init__(self, model: Model, *, max_rows: int = 100_000,
                 max_bytes: int = 32 * 1024 * 1024) -> None:
        from gnd.incremental_state import ReuseState
        self._model = model
        self._state = ReuseState(model, max_rows=max_rows, max_bytes=max_bytes)

    def _call(self, function, *, options=(), fresh=False, attempt=None):
        # An unsupported key deliberately disables both extension and finding
        # reuse while retaining the same busy/closed/rollback boundary.
        fresh = fresh or bool(self._model.reference_populations)
        binding = (object(),) if fresh else options
        with self._state.transaction(self._model, options=binding, sequence=attempt):
            self._state.note("session_calls")
            if fresh:
                self._state.note("session_fresh_calls")
            payload = function()
            result = payload[0] if isinstance(payload, tuple) else payload
            if result.get("exit_code") not in (0, 1, 2):
                self._state.discard()
            return payload

    def check(self, population: Population, *, compiled_operations: bool = False,
              unredacted: bool = False, anchors: Any = None,
              document: bytes | str | os.PathLike[str] | None = None,
              population_bytes: bytes | None = None, admission: bool = False,
              references: BoundReferenceContext | None = None) -> dict[str, Any]:
        def run():
            if not isinstance(population, Population):
                raise TypeError("EvaluationSession requires a loaded Population")
            return check(self._model, population, compiled_operations=compiled_operations,
                         unredacted=unredacted, anchors=anchors, document=document,
                         population_bytes=population_bytes, admission=admission, references=references)
        return self._call(run, options=(compiled_operations, admission),
                          fresh=references is not None or anchors is not None or document is not None
                          or population_bytes is not None or admission or compiled_operations)

    def check_with_receipt(self, population: Population, *, unredacted: bool = False
                           ) -> tuple[dict[str, Any], CheckReceipt]:
        def run():
            if not isinstance(population, Population):
                raise TypeError("EvaluationSession requires a loaded Population")
            return check_with_receipt(self._model, population, unredacted=unredacted)
        return self._call(run, options=(False, False))

    def transition(self, pre: Population, steps, post: Population | None = None, *,
                   unredacted: bool = False, references: BoundReferenceContext | None = None,
                   pre_receipt: CheckReceipt | None = None) -> dict[str, Any]:
        def run():
            if not isinstance(pre, Population) or (post is not None and not isinstance(post, Population)):
                raise TypeError("EvaluationSession requires loaded Population inputs")
            return transition(self._model, pre, steps, post, unredacted=unredacted,
                              references=references, pre_receipt=pre_receipt)
        return self._call(run, options=(False, False), fresh=references is not None)

    def observe(self, population: Population, replacements: dict) -> Population:
        """Validate whole ordered relation replacements between evaluations."""
        from gnd.evaluation_feedback import compose_observation

        with self._state.transaction(self._model, options=(False, False)):
            observed = compose_observation(self._model, population, replacements)
            self._state.discard()
            return observed

    def check_with_feedback(self, population: Population, *, attempt: int
                            ) -> tuple[dict[str, Any], dict[str, Any]]:
        """Check and return separate bounded counts; attempt numbering is lifetime-scoped."""
        from gnd.evaluation_feedback import build_feedback

        def run():
            if not isinstance(population, Population):
                raise TypeError("EvaluationSession requires a loaded Population")
            payload = _check_unresolved(self._model, population, unredacted=False)
            return payload, build_feedback(self._model, population, payload, attempt=attempt)
        return self._call(run, options=(False, False), attempt=attempt)

    def reset(self) -> None:
        self._state.reset()

    def close(self) -> None:
        self._state.close()

    def stats(self) -> dict[str, int]:
        return self._state.stats()

    def __reduce__(self):
        raise TypeError("EvaluationSession cannot be serialized")
