"""Shared checking, admission and report orchestration below entry points."""
from __future__ import annotations

import copy
import hashlib
import os
from collections.abc import Callable
from dataclasses import dataclass, replace
from pathlib import Path
from typing import Any

from gnd import checker as checker_module
from gnd import model as model_module
from gnd import payloads as report_module
from gnd import redaction as redaction_module
from gnd import transition as transition_module
from gnd.address import Addressing, declared_constraint_address
from gnd.assurance import (
    AssuranceBlockV1,
    _mint_execution,
    certify_result,
    derive_assurance_scope,
    semantic_decision_for_band,
)
from gnd.assurance_evidence import load_assurance_evidence
from gnd.checker import CheckReport
from gnd.exits import EXIT_INTERNAL
from gnd.model import (
    Model,
    ModelValidationError,
    ValidationIssue,
    load_model,
    structured_derivation_ids,
)
from gnd.model_index import ModelIndex
from gnd.model_index import scoped as _index_scoped
from gnd.population import (
    Population,
    PopulationValidationError,
    load_population,
    load_population_bytes,
    read_population_bytes,
)
from gnd.references import BoundReferenceContext
from gnd.semantic_registry import capture_branches
from gnd.terms import uses_temporal


@dataclass(frozen=True)
class _RunResult:
    payload: dict[str, Any]
    json_text: str
    exit_code: int
    model: Model | None = None
    populations: tuple[Population, ...] = ()
    report: Any = None
    warnings: tuple[ValidationIssue, ...] = ()
    issues: tuple[ValidationIssue, ...] = ()
    error: BaseException | None = None
    steps: tuple[dict[str, Any], ...] = ()
    execution: Any = None
    #: The rules of a trace model. ``model`` itself never carries them.
    trace_rules: tuple[dict[str, Any], ...] = ()


def _path(value: object, *, name: str) -> str:
    if not isinstance(value, (str, os.PathLike)):
        raise TypeError(f"{name} must be a path or loaded GND object")
    coordinate = os.fspath(value)
    if not isinstance(coordinate, str):
        raise TypeError(f"{name} path must resolve to str, not bytes")
    return coordinate


def _resolve_model(
    value: str | os.PathLike[str] | Model, *, safe: bool = False
) -> tuple[Model, str | None]:
    if isinstance(value, Model):
        if value.version == 6 and (value.includes or value.fact_type_constraints or value._included):
            from gnd.model._includes import direct_declarations, refuse_unresolved
            from gnd.values import vocabulary_digest

            if (not value._included or direct_declarations(value._included) != value.includes
                    or value._composed_vocabulary_digest != vocabulary_digest(value)):
                refuse_unresolved()
        return value, None
    coordinate = _path(value, name="model")
    return (
        model_module._load_model_no_follow(Path(coordinate)) if safe else load_model(coordinate)
    ), coordinate


def _resolve_population(
    value: str | os.PathLike[str] | Population,
    *,
    model: Model,
    name: str,
) -> tuple[Population, str | None]:
    if isinstance(value, Population):
        return value, None
    coordinate = _path(value, name=name)
    return load_population(coordinate, model=model), coordinate


def _finalize(
    payload: dict[str, Any],
    *,
    exit_code: int,
    fallback,
    **result: Any,
) -> _RunResult:
    try:
        rendered = report_module.render_json(payload)
    except report_module.NonJsonValueError as failure:
        payload = fallback(failure)
        rendered = report_module.render_json(payload)
        exit_code = EXIT_INTERNAL
        result["error"] = failure
    return _RunResult(
        payload=payload,
        json_text=rendered + "\n",
        exit_code=exit_code,
        **result,
    )


def _certify_assurance(
    model: Model,
    populations: list[Population],
    result: Any,
    band: int,
    trace: set[str],
    *,
    steps: list[dict[str, Any]] | None = None,
    extraction_route: str = "not-applicable",
    report_only: bool = False,
) -> tuple[AssuranceBlockV1, Any]:
    """Authenticate installed evidence without preparing a receipt emission."""
    try:
        # Only a report can dispense with producer binding, and only after this
        # call's reader has found no authenticated evidence to compare against.
        evidence = load_assurance_evidence() if report_only else None
        execution = _mint_execution(
            model,
            populations,
            result,
            band,
            trace,
            steps=steps,
            extraction_route=extraction_route,
            require_producer=evidence is None or evidence.available,
        )
        scope = derive_assurance_scope(execution, consumer="report")
        if not report_only:
            evidence = load_assurance_evidence()
        block = certify_result(execution, scope=scope, evidence=evidence)
        return block, execution
    except (ValueError, TypeError, OverflowError):
        return AssuranceBlockV1(semantic_decision_for_band(band)), None


def _composition_view(model, model_coordinate, population_coordinate, population_bytes, composition, sources, verify):
    """Re-bind, re-derive and compare a composition before checking it (CT2)."""
    from gnd.anchors import MAX_DOCUMENT_BYTES, read_regular_path
    from gnd.artifacts import canonical_json_bytes
    from gnd.composition import MAX_RECORD_BYTES, CompositionError, lineage_index, parse_record

    if sources is None:
        raise CompositionError("a composition check needs its sources directory")
    if model_coordinate is None or population_coordinate is None:
        raise CompositionError("a composition check needs model and population paths")

    def read(path, label, cap):
        try:
            return read_regular_path(path, label=label, max_bytes=cap)
        except Exception as error:
            raise CompositionError(f"{label} could not be read safely") from error

    model_raw = read(model_coordinate, "model", MAX_DOCUMENT_BYTES)
    from gnd.model._includes import guard_bytes
    if getattr(model, "includes", ()) or getattr(model, "reference_populations", ()):
        if hashlib.sha256(model_raw).hexdigest() != model._authored_sha256:
            raise CompositionError("the model changed after its input snapshot was loaded")
    else:
        guard_bytes(model_raw, source=model_coordinate, route="check.composition")
    population_raw = population_bytes if population_bytes is not None else read(
        population_coordinate, "composed population", MAX_DOCUMENT_BYTES)
    if isinstance(composition, dict):
        try:
            encoded = canonical_json_bytes(composition)
        except (TypeError, ValueError) as error:
            raise CompositionError("the composition record is not JSON") from error
        record = parse_record(encoded)
    else:
        record = parse_record(read(composition, "composition record", MAX_RECORD_BYTES))
    derived = verify(model, model_raw, population_raw, record, sources)
    return derived, lineage_index(record)


def _composition_block(composed, population, checked) -> dict[str, Any]:
    """Name the lineage of every offending composed fact; ids and indexes only."""
    derived, lineage = composed
    positions = {
        fact_type: {
            tuple((name, type(value).__name__, repr(value)) for name, value in sorted(row.items())): index
            for index, row in enumerate(rows)
        }
        for fact_type, rows in population.facts.items()
    }
    catalog_types = set(positions).difference(fact_type for fact_type, _ in lineage) if derived.record.get("references") else set()
    named = set()
    for verdict in checked.verdicts:
        # A fact-type constraint offends rows of its own fact type only; a
        # model-level constraint can span fact types.
        owner = verdict.constraint_ref.split("]", 1)[0].removeprefix("fact_types[") if verdict.constraint_ref.startswith("fact_types[") else None
        for fact in verdict.offending_facts or []:
            if not isinstance(fact, dict):
                continue
            # Anchored verdicts name {fact_type, roles}; the other families name
            # the row itself, which identifies one fact in each fact type holding it.
            if set(fact) == {"fact_type", "roles"}:
                # Sorted keys: ("fact_type", name), ("roles", row).
                (_, declared), (_, row) = sorted(fact.items())
                candidates = [str(declared)]
                if not isinstance(row, dict):
                    continue
            else:
                candidates, row = ([owner] if owner is not None else list(positions)), fact
            key = tuple((name, type(value).__name__, repr(value)) for name, value in sorted(row.items()))
            if owner is None and len(candidates) > 1 and any(key in positions[ft] for ft in catalog_types):
                # A value-only verdict cannot establish candidate lineage for an ambiguous match.
                continue
            for fact_type in candidates:
                index = positions.get(fact_type, {}).get(key)
                if index is not None and (fact_type, index) in lineage:
                    named.add((fact_type, index))
    return {
        "record_sha256": hashlib.sha256(derived.record_bytes).hexdigest(),
        "lineage": [
            {"fact_type": fact_type, "index": index, "sources": lineage.get((fact_type, index), [])}
            for fact_type, index in sorted(named)
        ],
    }


def _run_check_raw(
    model_input: str | os.PathLike[str] | Model,
    population_input: str | os.PathLike[str] | Population,
    *,
    compiled_operations: bool = False,
    evaluator: Callable[[Model, Population], CheckReport] | None = None,
    anchors: Any = None,
    document: bytes | str | os.PathLike[str] | None = None,
    population_bytes: bytes | None = None,
    admission: bool = False,
    references: BoundReferenceContext | None = None,
    composition: Any = None,
    sources: str | os.PathLike[str] | None = None,
    rule_ids: bool = False,
    baseline: str | os.PathLike[str] | None = None,
    allow_vacuous: bool = False,
    guarded_diagnostics: bool = False,
    report_only: bool = False,
) -> _RunResult:
    rule_ids = rule_ids or baseline is not None or allow_vacuous or guarded_diagnostics
    model_coordinate = None if isinstance(model_input, Model) else _path(model_input, name="model")
    population_coordinate = (
        None
        if isinstance(population_input, Population)
        else _path(population_input, name="population")
    )
    model: Model | None = None
    population: Population | None = None
    model_digest: str | None = None
    structured = False
    # Version 15 (--rule-ids) until the model is refused; a refusal keeps version 7
    # so the model's own projection (9, 11, the reference wrapper) still applies.
    wire_version = 15 if rule_ids else 7
    declared: dict[str, tuple[str, Addressing, str | None]] = {}
    extents: dict[str, tuple[list[list[Any]], str]] = {}
    compared: tuple[str, str, Any] | None = None

    def build(
        exit_code: int,
        *,
        report: CheckReport | None = None,
        issues: list[ValidationIssue] | None = None,
        warnings: list[ValidationIssue] | None = None,
        error: BaseException | None = None,
    ) -> dict[str, Any]:
        payload = report_module.build_check_payload(
            exit_code,
            model_coordinate,
            population_coordinate,
            schema_version=wire_version,
            model_digest=model_digest,
            structured=structured,
            report=report,
            issues=issues,
            warnings=warnings,
            error=error,
            declared=declared if wire_version == 15 else None,
            extents=extents if wire_version == 15 else None,
            baseline=compared if wire_version == 15 else None,
            allow_vacuous=allow_vacuous and wire_version == 15,
        )
        if guarded_diagnostics and wire_version == 15:
            disjunctive = model is not None and any(
                constraint.get("type") == "guarded" and "any_of" in (constraint.get("consequent") or {})
                for _, constraint, _ in ModelIndex.for_model(model).iter_constraints_shared()
            )
            payload["schema_version"] = 17 if disjunctive else 16
            if report is not None:
                for row, verdict in zip(payload["verdicts"], report.verdicts, strict=True):
                    if verdict.constraint_type == "guarded":
                        row["guarded_antecedent"] = {
                            "binding_count": verdict.binding_count,
                            "first_empty_atom_index": verdict.first_empty_atom_index,
                        }
                        if verdict.guarded_alternatives:
                            row["guarded_alternatives"] = list(verdict.guarded_alternatives)
        return payload


    def refuse_rule_ids(refused: Model) -> _RunResult | None:
        """The --rule-ids refusal for a model version 15 cannot describe, at version 7."""
        nonlocal wire_version
        refusal = _rule_ids_refusal(refused) if rule_ids else None
        if refusal is None and baseline is not None and structured_derivation_ids(refused):
            refusal = ValidationIssue(
                path="model",
                message=(
                    "--baseline compares rule violations; this model has structured derivations, "
                    "whose findings it cannot compare"
                ),
                rule_id="check:baseline-unsupported",
            )
        if refusal is None:
            return None
        wire_version = 7
        return _finalize(
            build(3, issues=[refusal]),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=refused,
            issues=(refusal,),
        )

    try:
        if composition is not None:
            from gnd.model._includes import refuse_unsupported
            if isinstance(model_input, Model) and (model_input.includes or model_input.fact_type_constraints):
                refuse_unsupported("check.composition")
        model, _ = _resolve_model(model_input)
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
        attached = getattr(error, "model", None)
        # A reference model can fail while binding its references; it is refused
        # under --rule-ids all the same, before its report could be wrapped.
        refused = refuse_rule_ids(attached) if isinstance(attached, Model) else None
        if refused is not None:
            return refused
        return _finalize(
            build(3, error=error),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=attached,
            error=error,
        )

    structured = bool(structured_derivation_ids(model))
    try:
        model_digest = transition_module.transition_model_identity(model)
    except Exception as error:
        if not model.reference_populations:
            raise
        refused = refuse_rule_ids(model)
        if refused is not None:
            return refused
        return _finalize(
            build(3, error=ValueError("reference model identity is invalid")),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            error=error,
        )
    refused = refuse_rule_ids(model)
    if refused is not None:
        return refused
    if rule_ids:
        declared.update(_declared_identities(model))
    try:
        if model.reference_populations:
            from gnd.references import bind_population, resolve_context

            context = resolve_context(model, references)
            model._references = context
        population, _ = _resolve_population(population_input, model=model, name="population")
        if model.reference_populations and composition is None:
            if anchors is not None:
                raise ValueError("reference sidecar combinations are unsupported")
            population = bind_population(model, population, references=context).combined
    except PopulationValidationError as error:
        warnings = [*model.warnings, *error.warnings]
        return _finalize(
            build(3, issues=error.issues, warnings=warnings),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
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
            error=error,
        )
    if baseline is not None:
        # The base is read once: the digest covers exactly the bytes the loader parsed.
        try:
            base_coordinate = _path(baseline, name="baseline")
            base_bytes = read_population_bytes(base_coordinate)
            base_population = load_population_bytes(base_bytes, source=base_coordinate, model=model)
        except PopulationValidationError as error:
            issues = _baseline_named(error.issues)
            return _finalize(
                build(3, issues=issues, warnings=[*model.warnings, *_baseline_named(error.warnings)]),
                exit_code=3,
                fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
                model=model,
                issues=tuple(issues),
                error=error,
            )
        except Exception as error:  # noqa: BLE001 -- the base is reported as ill-formed, as the head is
            return _finalize(
                build(3, error=ValueError(f"baseline: {error}")),
                exit_code=3,
                fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
                model=model,
                error=error,
            )

    composed = None
    if composition is not None:
        from gnd.composition import CompositionError, verify_composition
        from gnd.references import ReferenceInputError

        try:
            composed = _composition_view(
                model, model_coordinate, population_coordinate, population_bytes, composition, sources,
                verify_composition,
            )
            # Check exactly the bytes that were verified, not a separately read object.
            population = load_population_bytes(
                composed[0].population_bytes, source="composed.population.json", model=model,
            )
            if model.reference_populations:
                population = bind_population(model, population, references=context).combined
        except (CompositionError, ModelValidationError, ReferenceInputError) as error:
            return _finalize(
                build(3, issues=getattr(error, "issues", None), error=error),
                exit_code=3,
                fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
                model=model,
                populations=(population,),
                error=error,
            )

    try:
        with capture_branches() as semantic_trace:
            from gnd.anchors import (
                MAX_DOCUMENT_BYTES,
                AnchorError,
                AnchorSidecar,
                bind_anchors,
                read_anchor_sidecar,
                read_regular_path,
                validate_anchor_sidecar,
            )

            selected_anchors = (
                read_anchor_sidecar(anchors) if isinstance(anchors, (str, os.PathLike)) else anchors
            )
            if selected_anchors is not None and not isinstance(selected_anchors, AnchorSidecar):
                raise AnchorError(
                    "anchor:sidecar-invalid: expected a sidecar path or AnchorSidecar"
                )
            if isinstance(selected_anchors, AnchorSidecar):
                selected_anchors = validate_anchor_sidecar(selected_anchors)
            if isinstance(document, (str, os.PathLike)):
                document_path = Path(document)
                try:
                    document_raw = read_regular_path(
                        document_path, label="anchor document", max_bytes=MAX_DOCUMENT_BYTES
                    )
                except Exception as error:
                    raise AnchorError(
                        f"anchor:sidecar-invalid: document could not be read safely: {error}"
                    ) from error
            else:
                document_raw = document
            if selected_anchors is not None:
                if population_bytes is None and population_coordinate is not None:
                    path = Path(population_coordinate)
                    try:
                        population_bytes = read_regular_path(
                            path, label="anchor population", max_bytes=MAX_DOCUMENT_BYTES
                        )
                    except Exception as error:
                        raise AnchorError(
                            f"anchor:sidecar-invalid: population could not be read safely: {error}"
                        ) from error
                bind_anchors(selected_anchors, model, population_bytes, document_raw, population)
            from gnd.extension_preparation import calculation_scope

            with calculation_scope(model, population):
                if composed is not None:
                    checked = checker_module.check_with_composed_anchors(
                        model, population, sources=composed[0].sources, lineage=composed[1],
                        **({"reference_fact_types": frozenset(ft for ft, _ in context._owners)}
                           if model.reference_populations else {}),
                    )
                elif selected_anchors is not None or any(
                    c.get("type") == "anchored"
                    for ft in model.fact_types
                    for c in ft.get("constraints") or []
                ):
                    anchored_evaluator = (
                        checker_module.check_with_anchors_partial
                        if evaluator is checker_module.check_partial
                        else checker_module.check_with_anchors
                    )
                    checked = anchored_evaluator(
                        model,
                        population,
                        anchors=selected_anchors,
                        document_bytes=document_raw,
                    )
                else:
                    checked = (evaluator or checker_module.check)(model, population)
                if compiled_operations:
                    from gnd.compiled_obligations import compose
                    checked = compose(model, population, checked)
            exit_code = checker_module.band(checked, allow_vacuous=allow_vacuous)
    except AnchorError as error:
        return _finalize(
            build(3, error=error),
            exit_code=3,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=(population,),
            error=error,
        )
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _finalize(
            build(EXIT_INTERNAL, error=error),
            exit_code=EXIT_INTERNAL,
            fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
            model=model,
            populations=(population,),
            error=error,
        )

    warnings = [*model.warnings, *population.warnings]
    if baseline is not None:
        warnings.extend(_baseline_named(base_population.warnings))
    if wire_version == 15:
        failing = [
            verdict.constraint_ref for verdict in checked.verdicts
            if verdict.verdict == "fail" and verdict.constraint_type == "ring"
        ]
        if failing:
            from gnd.correspondence import acyclic_extents

            extents.update(acyclic_extents(model, population, failing))
    if baseline is not None:
        from gnd.baseline import compare
        from gnd.correspondence import acyclic_extents

        try:
            base_checked = (evaluator or checker_module.check)(model, base_population)
            base_failing = [
                verdict.constraint_ref for verdict in base_checked.verdicts
                if verdict.verdict == "fail" and verdict.constraint_type == "ring"
            ]
            base_extents = acyclic_extents(model, base_population, base_failing) if base_failing else {}
            comparison = compare(
                report_module.baseline_views(checked, extents),
                report_module.baseline_views(base_checked, base_extents),
                {ref: identity[:2] for ref, identity in declared.items()},
            )
        except Exception as error:  # noqa: BLE001 -- the base's evaluation fails as the head's does
            return _finalize(
                build(EXIT_INTERNAL, error=error),
                exit_code=EXIT_INTERNAL,
                fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
                model=model,
                populations=(population, base_population),
                error=error,
            )
        exit_code = checker_module.band(checked, comparison, allow_vacuous=allow_vacuous)
        compared = (str(base_coordinate), hashlib.sha256(base_bytes).hexdigest(), comparison)
    with capture_branches() as projection_trace:
        payload = build(exit_code, report=checked, warnings=warnings)
    if compiled_operations or baseline is not None or (allow_vacuous and checked.has_vacuous and exit_code == 0):
        # A baseline band, or a vacuous run accepted by --allow-vacuous, is a different
        # claim from the plain one; it is not certified.
        assurance = AssuranceBlockV1(semantic_decision_for_band(exit_code))
        execution = None
    else:
        assurance, execution = _certify_assurance(
            model, [population], checked, exit_code, semantic_trace | projection_trace,
            report_only=report_only,
        )
    payload["assurance"] = assurance.as_dict()
    if composed is not None:
        payload["composition"] = _composition_block(composed, population, checked)
    return _finalize(
        payload,
        exit_code=exit_code,
        fallback=lambda failure: build(EXIT_INTERNAL, error=failure),
        model=model,
        populations=(population,),
        report=checked,
        warnings=tuple(warnings),
        execution=None if report_only else execution,
    )


def _projection_failure_base(
    result: _RunResult,
    kind: redaction_module.OutputKind,
    failure: BaseException,
) -> dict[str, Any]:
    model = result.model
    if model is None:
        raise ValueError("projection failure requires a loaded model")
    digest = transition_module.transition_model_identity(model)
    structured = bool(structured_derivation_ids(model))
    if kind == "validate":
        payload = report_module.build_validate_payload(
            EXIT_INTERNAL,
            result.payload.get("model"),
            error=failure,
        )
        payload["model_digest"] = digest
        payload["assurance"] = AssuranceBlockV1(semantic_decision_for_band(EXIT_INTERNAL)).as_dict()
        return payload
    if kind in {"transition", "plan"}:
        if kind == "plan":
            return report_module.build_plan_transition_payload(
                EXIT_INTERNAL,
                result.payload.get("model"),
                evaluated=False,
                model_digest=digest,
                structured=structured,
                error=failure,
            )
        return report_module.build_transition_payload(
            EXIT_INTERNAL,
            result.payload.get("model"),
            evaluated=False,
            schema_version=7,
            model_digest=digest,
            structured=structured,
            error=failure,
        )
    payload = report_module.build_check_payload(
        EXIT_INTERNAL,
        result.payload.get("model"),
        result.payload.get("population"),
        schema_version=7,
        model_digest=digest,
        structured=structured,
        error=failure,
    )
    if kind == "admission":
        payload["admission"] = {"admitted": [], "blocked": []}
    return payload


def _project_result(
    result: _RunResult,
    kind: redaction_module.OutputKind,
    *,
    unredacted: bool,
) -> _RunResult:
    if result.model is None:
        return result
    policy = redaction_module.RedactionPolicy.from_model(result.model)
    temporal = uses_temporal(result.model) and kind in {"check", "transition", "plan"}
    if not policy.active and not temporal:
        return result
    mode: redaction_module.RedactionMode = "unredacted" if unredacted else "applied"
    source = dict(result.payload)
    if kind == "validate":
        source["model_digest"] = transition_module.transition_model_identity(result.model)
        source["assurance"] = AssuranceBlockV1(
            semantic_decision_for_band(result.exit_code)
        ).as_dict()
    try:
        if kind == "validate":
            payload = redaction_module.project_output(
                kind,
                source,
                policy=policy,
                mode=mode,
                emitter_id="api-validate",
            )
        elif kind == "check":
            payload = redaction_module.project_output(
                kind,
                source,
                policy=policy,
                mode=mode,
                emitter_id="api-check",
            )
        elif kind == "transition":
            payload = redaction_module.project_output(
                kind,
                source,
                policy=policy,
                mode=mode,
                emitter_id="api-transition-full",
            )
        else:
            payload = redaction_module.project_output(
                kind,
                source,
                policy=policy,
                mode=mode,
                emitter_id="api-transition-plan",
            )
        if temporal:
            redaction_module._select_successor(kind, payload)
            payload["schema_version"] = 11
            payload["redaction"] = policy.metadata(mode)
        rendered = report_module.render_json(payload) + "\n"
        return replace(result, payload=payload, json_text=rendered)
    except Exception as failure:  # noqa: BLE001 -- preserve predecessor refusal contract
        base = _projection_failure_base(result, kind, failure)
        payload = redaction_module.project_failure(kind, base, policy=policy, mode=mode)
        rendered = report_module.render_json(payload) + "\n"
        return replace(
            result,
            payload=payload,
            json_text=rendered,
            exit_code=EXIT_INTERNAL,
            report=None,
            issues=(),
            error=failure,
            execution=None,
        )


def _reference_wrap(result: _RunResult) -> _RunResult:
    model = result.model
    if model is None or not model.reference_populations:
        return result
    from gnd.references import ReferenceInputError, reference_model_digest, resolve_context

    try:
        context = resolve_context(model)
        digest = reference_model_digest(model)
    except (ReferenceInputError, ValueError, TypeError):
        context = None
        digest = None
    owners = dict(context._owners) if context is not None else {}
    payload = copy.deepcopy(result.payload)
    if context is None and "model_digest" in payload:
        payload["model_digest"] = None
    if "admission" in payload:
        for kind in ("admitted", "blocked"):
            payload["admission"][kind] = [
                row
                for row in payload["admission"][kind]
                if row["fact_ref"]["fact_type"] not in owners
            ]
    origins = []
    if result.populations and context is not None and result.exit_code != 3:
        from gnd.references import bind_population, is_bound_population

        population = (
            result.populations[-1] if "transition" in result.payload else result.populations[0]
        )
        if not is_bound_population(model, population, context):
            population = bind_population(model, population, references=context).combined
        for ft, rows in population.facts.items():
            owner = owners.get(ft)
            origins.extend(
                {
                    "origin": {
                        "kind": "reference" if owner else "candidate",
                        "reference_id": owner,
                    },
                    "fact_type": ft,
                    "index": index,
                }
                for index in range(len(rows))
            )
    origins.sort(
        key=lambda row: (
            row["origin"]["kind"],
            row["origin"]["reference_id"] or "",
            row["fact_type"],
            row["index"],
        )
    )
    wrapper = {
        "schema_version": 14 if payload.get("schema_version") == 13 else 12,
        "command": payload["command"],
        "outcome": payload["outcome"],
        "exit_code": payload["exit_code"],
        "model_digest": digest,
        "reference_binding": {
            "identity_version": 1,
            "references": [
                {"id": origin.id, "sha256": origin.raw_sha256}
                for origin, _path, _raw in (context._snapshots if context is not None else ())
            ],
        },
        "report": payload,
        "occurrence_origins": origins,
    }
    return replace(result, payload=wrapper, json_text=report_module.render_json(wrapper) + "\n")


def _baseline_named(issues: Any) -> list[ValidationIssue]:
    """The base population's issues or warnings, each path marked as the base's."""
    return [issue.model_copy(update={"path": f"baseline:{issue.path}"}) for issue in issues]


def _rule_ids_refusal(model: Model) -> ValidationIssue | None:
    """Why version 15 cannot describe this model's report, or None when it can."""
    if report_module.current_payload_schema_version(model) == 7 and not model.reference_populations:
        return None
    return ValidationIssue(
        path="model",
        message=(
            "--rule-ids supports models whose check report is plain version 7; this model "
            "uses temporal terms, an active redaction policy or reference populations"
        ),
        rule_id="check:rule-ids-unsupported",
    )


def _declared_identities(model: Model) -> dict[str, tuple[str, Addressing, str | None]]:
    """Each constraint's positional ref -> (address, addressing, remedy), in one walk."""
    return {
        positional: (*declared_constraint_address(positional, constraint), constraint.get("remedy"))
        for positional, constraint, _ in ModelIndex.for_model(model).iter_constraints_shared()
    }


@_index_scoped
def _run_check(
    model_input: str | os.PathLike[str] | Model,
    population_input: str | os.PathLike[str] | Population,
    *,
    compiled_operations: bool = False,
    unredacted: bool = False,
    evaluator: Callable[[Model, Population], CheckReport] | None = None,
    anchors: Any = None,
    document: bytes | str | os.PathLike[str] | None = None,
    population_bytes: bytes | None = None,
    admission: bool = False,
    references: BoundReferenceContext | None = None,
    composition: Any = None,
    sources: str | os.PathLike[str] | None = None,
    rule_ids: bool = False,
    baseline: str | os.PathLike[str] | None = None,
    allow_vacuous: bool = False,
    guarded_diagnostics: bool = False,
    report_only: bool = False,
) -> _RunResult:
    if (rule_ids or baseline is not None or allow_vacuous or guarded_diagnostics) and (admission or compiled_operations):
        raise ValueError("rule_ids applies to the plain snapshot check only")
    if (admission or compiled_operations) and evaluator is None:
        evaluator = checker_module.check_partial
    if compiled_operations and admission:
        raise ValueError('compiled_operations cannot be combined with admission')
    result = _run_check_raw(
        model_input,
        population_input,
        report_only=report_only,
        compiled_operations=compiled_operations,
        evaluator=evaluator,
        anchors=anchors,
        document=document,
        population_bytes=population_bytes,
        admission=admission,
        references=references,
        composition=composition,
        sources=sources,
        rule_ids=rule_ids,
        **({"baseline": baseline} if baseline is not None else {}),
        **({"allow_vacuous": True} if allow_vacuous else {}),
        **({"guarded_diagnostics": True} if guarded_diagnostics else {}),
    )
    if admission:
        from gnd.admission import build_admission, wire_verdicts

        try:
            payload = copy.deepcopy(result.payload)
            payload["schema_version"] = report_module.requested_check_schema_version(
                result.model,
                admission=True,
            )
            payload["admission"] = {"admitted": [], "blocked": []}
            if result.model is not None and result.populations and result.report is not None:
                payload["admission"] = build_admission(
                    result.model,
                    result.populations[0],
                    result.report,
                    max_cells=1_000_000,
                )
                wire_verdicts(payload, result.report, result.populations[0], result.model)
            rendered = report_module.render_json(payload) + "\n"
        except Exception as failure:  # noqa: BLE001 -- preserve predecessor refusal contract
            payload = report_module.build_check_payload(
                EXIT_INTERNAL,
                result.payload.get("model"),
                result.payload.get("population"),
                schema_version=7,
                model_digest=result.payload.get("model_digest"),
                structured=bool(result.model and structured_derivation_ids(result.model)),
                error=RuntimeError("admission projection failed"),
            )
            payload["schema_version"] = report_module.requested_check_schema_version(
                result.model, admission=True
            )
            payload["admission"] = {"admitted": [], "blocked": []}
            rendered = report_module.render_json(payload) + "\n"
            result = replace(
                result,
                exit_code=EXIT_INTERNAL,
                report=None,
                error=failure,
                execution=None,
            )
        result = replace(result, payload=payload, json_text=rendered)
    return _reference_wrap(
        _project_result(
            result,
            "admission" if admission else "check",
            unredacted=unredacted,
        )
    )



_RunResult.__module__ = 'gnd.api'
RunResult = _RunResult
_path.__module__ = 'gnd.api'
path = _path
_resolve_model.__module__ = 'gnd.api'
resolve_model = _resolve_model
_resolve_population.__module__ = 'gnd.api'
resolve_population = _resolve_population
_finalize.__module__ = 'gnd.api'
finalize = _finalize
_certify_assurance.__module__ = 'gnd.api'
certify_assurance = _certify_assurance
_run_check_raw.__module__ = 'gnd.api'
run_check_raw = _run_check_raw
_projection_failure_base.__module__ = 'gnd.api'
projection_failure_base = _projection_failure_base
_project_result.__module__ = 'gnd.api'
project_result = _project_result
_reference_wrap.__module__ = 'gnd.api'
reference_wrap = _reference_wrap
_run_check.__module__ = 'gnd.api'
run_check = _run_check
check_report = _run_check

mint_execution = _mint_execution

# Historical lookup name for the unchanged CLI assurance closure.
_certify_assurance = certify_assurance


@_index_scoped
def compare_rule_editions(
    head_path: str, population_path: str, base_path: str,
) -> tuple[int, dict[str, Any]]:
    """Evaluate one captured population under two editions and compare rule findings."""
    from ruamel.yaml.error import YAMLError

    from gnd.anchors import vocabulary_digest
    from gnd.baseline import EditionComparisonLimit, compare_editions
    from gnd.errors import ModelLoadError, PopulationLoadError

    payload: dict[str, Any] = {
        "schema_version": "gnd-rule-edition-comparison/1",
        "exit_code": 3,
        "reason": None,
        "population": population_path,
        "population_sha256": None,
        "base": {"model": base_path, "model_digest": None, "exit_code": None},
        "head": {"model": head_path, "model_digest": None, "exit_code": None},
        "issues": [],
        "rules": [],
    }

    def refuse(reason: str, side: str | None = None, issues=(), *, exit_code: int = 3):
        payload["exit_code"] = exit_code
        payload["reason"] = reason
        payload["issues"] = [
            {"side": side, "path": issue.path, "rule_id": issue.rule_id, "message": issue.message}
            for issue in issues
        ]
        return exit_code, payload

    models = {}
    for side, path in (("base", base_path), ("head", head_path)):
        try:
            model = load_model(path)
        except ModelValidationError as error:
            return refuse(f"{side}-model-ill-formed", side, error.issues)
        except (ModelLoadError, OSError, YAMLError, ValueError, RecursionError):
            return refuse(f"{side}-model-ill-formed", side)
        refusal = _rule_ids_refusal(model)
        if refusal is not None:
            return refuse(f"{side}-model-unsupported", side, (refusal,))
        models[side] = model

    if vocabulary_digest(models["base"]) != vocabulary_digest(models["head"]):
        return refuse("vocabulary-mismatch")
    try:
        raw = read_population_bytes(population_path)
    except (PopulationLoadError, OSError):
        return refuse("population-ill-formed")
    payload["population_sha256"] = hashlib.sha256(raw).hexdigest()

    populations = {}
    for side, model in models.items():
        try:
            populations[side] = load_population_bytes(raw, source=population_path, model=model)
        except PopulationValidationError as error:
            return refuse(f"{side}-population-ill-formed", side, error.issues)
        except (PopulationLoadError, OSError, YAMLError, ValueError, RecursionError):
            return refuse("population-ill-formed")

    reports = {}
    constraints = {}
    for side, model in models.items():
        result = run_check(model, populations[side], rule_ids=True)
        if result.exit_code not in (0, 1, 2, 4):
            return refuse(f"{side}-check-refused", side, result.issues, exit_code=3 if result.exit_code == 3 else EXIT_INTERNAL)
        report = result.payload
        payload[side].update(model_digest=report["model_digest"], exit_code=result.exit_code)
        reports[side] = report["verdicts"]
        constraints[side] = {
            ref: constraint for ref, constraint, _ in ModelIndex.for_model(model).iter_constraints_shared()
        }
    try:
        rules, incomplete = compare_editions(
            reports["base"], reports["head"], constraints["base"], constraints["head"],
        )
    except EditionComparisonLimit:
        return refuse("comparison-work-limit", exit_code=4)
    incomplete = incomplete or any(payload[side]["exit_code"] == 4 for side in ("base", "head"))
    payload["rules"] = rules
    payload["exit_code"] = 4 if incomplete else 0
    payload["reason"] = "incomplete-comparison" if incomplete else None
    return payload["exit_code"], payload
