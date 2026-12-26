from __future__ import annotations

import functools
import json
import sys
from pathlib import Path
from typing import Any

from jsonschema import Draft202012Validator
from ruamel.yaml.error import YAMLError

from gnd import api as api_module
from gnd import input_policy as _rf7_input
from gnd import report as report_module
from gnd import resolve_version, verbalize
from gnd.checker import check
from gnd.commands._output import (
    _print_admission_text,
    _print_issues,
    _print_model_identity,
    _print_projected_check_text,
    _print_projected_transition_text,
    _print_report,
    _print_trace,
    _print_transition,
    print_baseline,
    print_vacuous_acceptance,
)
from gnd.exits import EXIT_COLLISION, EXIT_INTERNAL, EXIT_IO, EXIT_NO_INPUT, EXIT_USAGE
from gnd.model import ModelLoadError, ModelValidationError, ValidationIssue, load_model
from gnd.trace_service import accepting, trace_lines

_DEFAULT_CHECK = check


def _read_validate_documents(paths: list[str]) -> tuple[dict[str, bytes], int | None, str | None]:
    """The ``--document`` bytes by path, or the exit and message of the first unreadable one."""
    from gnd.anchors import MAX_DOCUMENT_BYTES

    documents: dict[str, bytes] = {}
    for raw in paths:
        path = Path(raw)
        if not path.exists():
            return {}, EXIT_NO_INPUT, f"document {raw} does not exist"
        try:
            if not path.is_file():
                raise OSError("not a regular file")
            with path.open("rb") as handle:
                data = handle.read(MAX_DOCUMENT_BYTES + 1)
        except OSError as error:
            return {}, EXIT_IO, f"document {raw} could not be read: {error}"
        if len(data) > MAX_DOCUMENT_BYTES:
            # Refused before hashing a truncated prefix (review R-F4).
            return {}, 3, f"document {raw} exceeds the {MAX_DOCUMENT_BYTES}-byte document cap"
        documents[raw] = data
    return documents, None, None


def _cmd_validate_documents(
    model_path: str, output_format: str, result: Any, paths: list[str], *, require: bool = False,
    unredacted: bool = False,
) -> tuple[int, Any]:
    """MG5: re-hash the model's source spans over the supplied documents (exit 3 on any issue).

    UG3: also count the spans that were not re-hashed, as one
    ``unattended:spans-unchecked`` warning, or an error under ``require``.
    Returns ``(exit, result)``. A document that cannot be read is reported here
    and returns its exit with ``None``; otherwise the result is rebuilt through
    the validate pipeline with the walk's issues and warnings, for the caller
    to print (exit 0 with nothing to add returns the original result)."""
    from gnd.model import (
        included_rows,
        remap_issues,
        unattended_span_coverage,
        unattended_span_issues,
    )

    documents, exit_code, message = _read_validate_documents(paths)
    if exit_code is not None:
        # The model's own warnings ride along on the refusal (review R-F3).
        if output_format == "json":
            report_module.emit(report_module.build_validate_payload(
                exit_code, model_path, schema_version=result.payload["schema_version"],
                warnings=list(result.warnings), error=RuntimeError(message)))
            return exit_code, None
        for warning in result.warnings:
            print(f"WARNING at {warning.path}: {warning.message} [{warning.rule_id}]")
        print(f"ERROR: {message}")
        return exit_code, None
    document = result.model.model_dump(exclude={"warnings"})
    origins = result.model._provenance
    included = included_rows(document, origins)  # VG3: the rule walk's origin test, over this dump
    issues = remap_issues(unattended_span_issues(document, documents, included=included), origins)
    coverage = unattended_span_coverage(document, documents, included=included)
    entry = None if coverage is None else coverage.issue(severity="error" if require else "warning")
    warnings = list(result.warnings)
    if entry is not None:
        (issues if require else warnings).append(entry)
    if not issues and entry is None:
        return result.exit_code, result
    rebuilt = api_module._run_validate_with_documents(
        model_path, result.model, issues=issues, warnings=warnings, unredacted=unredacted)
    return rebuilt.exit_code, rebuilt


def _is_unattended(model: Any) -> bool:
    from gnd.model import UNATTENDED_MODE

    source = model.source
    return isinstance(source, dict) and source.get("mode") == UNATTENDED_MODE


def _print_include_attribution(model: Any) -> None:
    """VG3 (D5): one text line per include of an unattended root; counts and a digest, never a value."""
    if model is None or not _is_unattended(model):
        return
    from gnd.model import include_attribution

    for row in include_attribution(model):
        print(f"INCLUDE {row['id']} sha256={row['sha256']}: {row['object_type_count']} object types, "
              f"{row['fact_type_count']} fact types, {row['sample_rows']} sample rows, "
              f"{row['constraints']} constraints ({row['confirmed']} confirmed, {row['alethic']} alethic, "
              f"{row['explicit_or_user_supplied']} explicit or user-supplied), "
              f"{row['deontic_notes']} deontic notes")


def _cmd_validate(
    model_path: str,
    output_format: str,
    *,
    trace: bool = False,
    unredacted: bool = False,
    documents: list[str] | None = None,
    identity: bool = False,
    require_documents: bool = False,
) -> int:
    result = accepting(lambda model: api_module._run_validate(model, unredacted=unredacted), model_path)
    if identity and result.exit_code == 0 and result.model is not None:
        return _print_model_identity(result.model)
    if result.exit_code == 0 and result.model is not None and (
        documents or (require_documents and _is_unattended(result.model))
    ):
        # UG3: the flag alone walks only an unattended model; for any other model it is a no-op.
        refused, rebuilt = _cmd_validate_documents(
            model_path, output_format, result, documents or [], require=require_documents, unredacted=unredacted)
        if rebuilt is None:
            return refused
        result = rebuilt
    if output_format == "json":
        try:
            report_module.emit(result.payload)
        except report_module.NonJsonValueError as error:
            fallback = report_module.build_validate_payload(
                EXIT_INTERNAL,
                model_path,
                schema_version=result.payload["schema_version"],
                error=error,
            )
            report_module.emit(fallback)
            return EXIT_INTERNAL
        return result.exit_code
    mechanical_payload = result.payload.get("report", result.payload)
    if "redaction" in mechanical_payload:
        if trace and result.model is not None and not result.issues and result.error is None:
            _print_trace(result.model, model_path, result.trace_rules)
        if result.exit_code == 0:
            _print_include_attribution(result.model)
        _print_projected_check_text(mechanical_payload)
        return result.exit_code
    for warning in result.warnings:
        print(f"WARNING at {warning.path}: {warning.message} [{warning.rule_id}]")
    if result.issues:
        _print_issues(list(result.issues))
        return result.exit_code
    if result.error is not None:
        prefix = "INTERNAL ERROR" if result.exit_code == EXIT_INTERNAL else "ERROR"
        print(f"{prefix}: {result.error}")
        return result.exit_code
    if trace:
        _print_trace(result.model, model_path, result.trace_rules)
    _print_include_attribution(result.model)
    print(f"OK: {model_path} is a valid GND ORM model")
    return result.exit_code

def _cmd_coverage(
    model_path: str,
    experiments: list[str],
    check_sources: list[str],
    verify_sources: list[str],
    conformance_sources: list[str],
    transition_sources: list[str],
    output_format: str,
) -> int:
    """Compute the read-only element roadmap; never write an artifact."""

    from gnd.coverage import (
        CoverageInputError,
        CoverageMissingError,
        CoveragePathError,
        build_coverage,
        build_payload,
        canonical_payload,
        guard_named_source,
        render_coverage,
    )

    model_file = Path(model_path)
    try:
        guard_named_source(model_file, directory=False)
        model = load_model(model_file)
    except CoverageMissingError as error:
        print(f"MISSING: {error}")
        return EXIT_NO_INPUT
    except CoveragePathError as error:
        print(f"IO ERROR: {error}")
        return EXIT_IO
    except ModelValidationError as error:
        _print_issues(error.issues)
        return 3
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"ERROR: {error}")
        return 3

    try:
        result = build_coverage(
            model,
            model_path=model_path,
            experiments=[Path(path) for path in experiments],
            check=[Path(path) for path in check_sources],
            verify=[Path(path) for path in verify_sources],
            conformance=[Path(path) for path in conformance_sources],
            transition=[Path(path) for path in transition_sources],
        )
    except CoverageMissingError as error:
        print(f"MISSING: {error}")
        return EXIT_NO_INPUT
    except CoveragePathError as error:
        print(f"IO ERROR: {error}")
        return EXIT_IO
    except CoverageInputError as error:
        print(f"ERROR: {error}")
        return 3

    payload = build_payload(result, gnd_version=resolve_version())
    if output_format == "json":
        print(canonical_payload(payload))
    else:
        print(render_coverage(payload), end="")
    return 0

def _cmd_transition(
    model_path: str,
    pre_path: str,
    steps_path: str,
    post_path: str | None,
    output_format: str,
    *,
    unredacted: bool = False,
) -> int:
    result = api_module._run_transition(
        model_path,
        pre_path,
        steps_path,
        post_path,
        unredacted=unredacted,
    )
    if output_format == "json":
        if result.execution is not None:
            from gnd.assurance_transport import prepare_execution

            prepare_execution(result.execution)
        report_module.emit(result.payload)
        return result.exit_code
    trace = result.payload.get("trace")
    mechanical_payload = result.payload.get("report") or result.payload
    if "redaction" in mechanical_payload:
        _print_projected_transition_text(mechanical_payload)
    elif result.report is not None:
        _print_transition(
            result.report,
            list(result.warnings),
            computed_post=(
                mechanical_payload["transition"]["computed_post"] if post_path is None else None
            ),
        )
    if trace is not None:
        print("\n".join(trace_lines(trace)))
    if "redaction" in mechanical_payload or result.report is not None:
        return result.exit_code
    if "trace" in result.payload:
        # A refused call log. The payload is what redaction left of its messages.
        issues = [ValidationIssue(
            path=verbalize.line_text(row["path"]), rule_id=row["rule_id"], severity=row["severity"],
            message=verbalize.line_text(row["message"]) + (f" (call {verbalize.line_text(row['call_id'])})" if row.get("call_id") else ""))
            for row in result.payload["issues"]]
        if issues:
            _print_issues(issues)
        elif result.payload["error"] is not None:
            print(f"ERROR: {result.payload['error']['message']}")
        return result.exit_code
    for warning in result.warnings:
        print(f"WARNING at {warning.path}: {warning.message} [{warning.rule_id}]")
    if result.issues:
        _print_issues(list(result.issues))
    elif result.error is not None:
        prefix = "INTERNAL ERROR" if result.exit_code == EXIT_INTERNAL else "ERROR"
        print(f"{prefix}: {result.error}")
    return result.exit_code

def _declared_from_payload(
    payload: dict,
) -> dict[str, tuple[str, str | None, str, str | None]] | None:
    """(address, remedy, message, novelty) per positional ref, read back from a version-15 payload."""
    if payload.get("schema_version") not in (15, 16, 17):
        return None
    return {
        row["constraint_ref"]: (row["address"], row["remedy"], row["message"], row["novelty"])
        for row in payload["verdicts"]
    }


def _cmd_check(
    model_path: str,
    population_path: str,
    output_format: str,
    *,
    unredacted: bool = False,
    anchors_path: str | None = None,
    document_path: str | None = None,
    admission: bool = False,
    compiled_operations: bool = False,
    composition: str | None = None,
    sources: str | None = None,
    rule_ids: bool = False,
    baseline: str | None = None,
    allow_vacuous: bool = False,
    guarded_diagnostics: bool = False,
) -> int:
    run_check = functools.partial(
        api_module._run_check,
        population_input=population_path,
        unredacted=unredacted,
        evaluator=check if check is not _DEFAULT_CHECK else None,
        anchors=anchors_path,
        document=document_path,
        admission=admission,
        **({"compiled_operations": True} if compiled_operations else {}),
        **({"composition": composition, "sources": sources} if composition is not None else {}),
        **({"rule_ids": True} if rule_ids else {}),
        **({"baseline": baseline} if baseline is not None else {}),
        **({"allow_vacuous": True} if allow_vacuous else {}),
        **({"guarded_diagnostics": True} if guarded_diagnostics else {}),
    )
    # A composition is re-derived from the model file, so it keeps the loader's refusal.
    result = run_check(model_path) if composition is not None else accepting(run_check, model_path, judges=False)
    if output_format == "json":
        if result.execution is not None:
            from gnd.assurance_transport import prepare_execution

            prepare_execution(result.execution)
        report_module.emit(result.payload)
        return result.exit_code
    mechanical_payload = result.payload.get("report", result.payload)
    if "redaction" in mechanical_payload:
        _print_projected_check_text(mechanical_payload)
        if admission:
            _print_admission_text(result.payload.get("report", result.payload))
        _print_lineage(result.payload)
        return result.exit_code
    if result.report is not None:
        for warning in result.warnings:
            print(f"WARNING at {warning.path}: {warning.message} [{warning.rule_id}]")
        _print_report(result.report, _declared_from_payload(result.payload))
        print_baseline(result.payload.get("baseline"))
        print_vacuous_acceptance(result.payload)
        if guarded_diagnostics:
            for row in result.payload["verdicts"]:
                observation = row.get("guarded_antecedent")
                if observation is None:
                    continue
                count = observation["binding_count"]
                index = observation["first_empty_atom_index"]
                detail = "unavailable" if count is None else str(count)
                if index is not None:
                    detail += f" (first empty antecedent atom {index})"
                print(f"GUARDED {row['address']}: bindings={detail}")
                for failure in row.get("guarded_alternatives", []):
                    print(f"  {failure['binding']}")
                    for alternative in failure["alternatives"]:
                        facts = ", ".join(alternative["fact_types"])
                        detail = f" ({facts})" if facts else ""
                        print(f"    [{alternative['index']}] {alternative['reason']}{detail}")
        if admission:
            _print_admission_text(result.payload.get("report", result.payload))
        _print_lineage(result.payload)
        return result.exit_code
    for warning in result.warnings:
        print(f"WARNING at {warning.path}: {warning.message} [{warning.rule_id}]")
    if result.issues:
        _print_issues(list(result.issues))
    elif result.error is not None:
        prefix = "INTERNAL ERROR" if result.exit_code == EXIT_INTERNAL else "ERROR"
        print(f"{prefix}: {result.error}")
    return result.exit_code

def _print_lineage(payload: dict) -> None:
    for fact in (payload.get("composition") or {}).get("lineage", []):
        sources = ", ".join(f"{item['source']}:{item['fact_type']}#{item['fact_index']}" for item in fact["sources"])
        print(f"lineage {fact['fact_type']}#{fact['index']}: {sources}")


def _cmd_verbalize_model(model_path: str, *, for_growth: bool = False) -> int:
    try:
        text = api_module.verbalize_model(model_path, for_growth=True) if for_growth else api_module.verbalize_model(model_path)
    except FileNotFoundError as error:
        print(f"MISSING: {verbalize.line_text(error)}", file=sys.stderr)
        return EXIT_NO_INPUT
    except ModelValidationError as error:
        _print_issues(error.issues)
        return 3
    except (ModelLoadError, YAMLError, OSError, ValueError, TypeError, RecursionError) as error:
        print(f"ERROR: {verbalize.line_text(error)}", file=sys.stderr)
        return 3
    except Exception as error:  # noqa: BLE001 -- unexpected defects retain the internal band
        print(f"INTERNAL ERROR: {verbalize.line_text(error)}", file=sys.stderr)
        return EXIT_INTERNAL
    if for_growth and getattr(sys.stdout, 'buffer', None) is not None:
        sys.stdout.buffer.write(text.encode('utf-8'))
    else:
        print(text, end='')
    return 0


def _cmd_verbalize_population(
    model_path: str, population_path: str, output_format: str, *,
    anchors_path: str | None = None, document_path: str | None = None,
    unredacted: bool = False,
) -> int:
    emitter_id = f"cli-population-verbalization-{output_format}"
    result = api_module._run_verbalize(
        model_path, population_path, anchors=anchors_path, document=document_path,
        unredacted=unredacted, emitter_id=emitter_id,
    )
    if result["exit_code"]:
        print(result["error"]["message"], file=sys.stderr)
        return result["exit_code"]
    for row in result["rows"]:
        if output_format == "jsonl":
            print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))
            continue
        ref = row["fact_ref"]
        suffix = f" | excerpt: {row['excerpt']}" if "excerpt" in row else ""
        print(f"FACT {verbalize.path_segment(ref['fact_type'])}[{ref['index']}]: {row['sentence']}{suffix}")
    return 0


def _cmd_compare_rule_editions(head: str, population: str, base: str, output_format: str) -> int:
    exit_code, payload = api_module._compare_rule_editions(head, population, base)
    if output_format == "json":
        report_module.emit(payload)
        return exit_code
    print(f"RULE EDITIONS {base} -> {head}")
    if payload["reason"] is not None:
        print(f"Comparison: {payload['reason']}")
    for side in ("base", "head"):
        if payload[side]["exit_code"] is not None:
            print(f"{side} check exit {payload[side]['exit_code']}")
    for issue in payload["issues"]:
        print(f"{issue['side']} {issue['path']}: {issue['message']} [{issue['rule_id']}]")
    for row in payload["rules"]:
        delta = row["delta"]
        detail = row["reason"] or ""
        if delta is not None:
            detail = (
                f"{len(delta['base_only'])} base-only, {len(delta['head_only'])} head-only, "
                f"{len(delta['standing'])} standing"
            )
        outcomes = " ".join(
            f"{side}={result['verdict']}/{result['modality']}"
            for side in ("base", "head") if (result := row[side]) is not None
        )
        print(f"{row['address']} [{row['pairing']}] {outcomes} {detail}".rstrip())
        if delta is not None:
            for direction in ("base_only", "head_only"):
                for witness in delta[direction]:
                    value = json.dumps(witness, sort_keys=True, separators=(",", ":"))
                    print(f"  {direction.replace('_', '-')} {value}")
    return exit_code


def _cmd_diff(
    model_a: str, model_b: str, populations: str | None, output_format: str,
    unredacted: bool, seed: int,
) -> int:
    from gnd.diff import DiffError

    try:
        payload = api_module.diff(model_a, model_b, populations=populations,
                                  unredacted=unredacted, seed=seed)
    except (DiffError, ModelValidationError) as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return 3
    except OSError as error:
        print(f"ERROR: {error}", file=sys.stderr)
        return EXIT_IO
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"INTERNAL ERROR: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    if output_format == "json":
        print(json.dumps(payload, ensure_ascii=False, sort_keys=True, separators=(",", ":")))
    else:
        payload = payload["report"] if payload.get("schema_version") == 12 else payload

        def shown(text: object) -> str:
            """A file name or a sentence on one line: a line break in it cannot start a forged line.
            A text with such a character is printed as a quoted JSON string, so it stays distinct."""
            return str(text) if str(text).isprintable() else json.dumps(str(text), ensure_ascii=True)

        print(f"DIFF {payload['model_a_digest']} {payload['model_b_digest']}")
        print(f"Entailment rows: {len(payload['entailment'])}")
        for row in payload["entailment"]:
            print(f"  {row['from_model']}->{row['to_model']} {row['left_ref']} {row['result']}")
        for row in payload["populations"]:
            print(f"POPULATION {shown(row['population_ref'])}: A={row['a'].get('band')} B={row['b'].get('band')}")
            for direction in ("a_to_b", "b_to_a"):
                for gap in row[direction]:
                    print(f"  {direction} {shown(gap['target_ref'])} {gap['verdict']} {shown(gap['witness_sentence'] or '')}")
        for row in payload["not_derivable"]:
            print(f"NOT DERIVABLE {row['source']}: {shown(row['reason'])}")
        # IK1-Q2: description changes, as escaped canonical JSON so untrusted
        # text cannot forge a line (IK-R5).
        for row in payload.get("annotations", ()):
            print(f"ANNOTATION {row['object_type']} description")
            for side in ("before", "after"):
                value = json.dumps(row[side], ensure_ascii=True, sort_keys=True, separators=(",", ":"))
                print(f"  {side} {value}")
        # Names come from the models, so they are written as JSON strings and cannot forge a line.
        for row in payload.get("operations", ()):
            where = [row[key] for key in ("operation", "part", "id") if row[key] is not None]
            print(" ".join(["OPERATION", *(json.dumps(name, ensure_ascii=True) for name in where), row["change"]]))
    return 0

def _cmd_rai_import(
    model_path: str,
    output_dir: str,
    source_artifact: str,
    source_commit: str | None,
) -> int:
    """Import one admitted RAI ORM document and publish its evidence pair."""

    from gnd.rai_import import (
        RaiImportCollision,
        RaiImportError,
        RaiImportIO,
        RaiImportMissing,
        RaiImportRequest,
        plan_rai_import,
        publish_rai_import,
    )

    request = RaiImportRequest(Path(model_path), Path(output_dir), source_artifact, source_commit)
    try:
        result = plan_rai_import(request)
        publish_rai_import(request, result)
    except RaiImportCollision as error:
        print(error, file=sys.stderr)
        return EXIT_COLLISION
    except RaiImportMissing as error:
        print(error, file=sys.stderr)
        return EXIT_NO_INPUT
    except RaiImportIO as error:
        print(error, file=sys.stderr)
        return EXIT_IO
    except RaiImportError as error:
        print(error, file=sys.stderr)
        return 3
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"INTERNAL ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    print(f"IMPORTED {model_path} -> {output_dir}")
    return 0

def _cmd_check_batch(model_path: str, populations_dir: str, *, unredacted: bool = False,
                     compiled_operations: bool = False) -> int:
    """Emit the canonical one-model/many-population matrix."""

    from importlib.resources import files

    from gnd.batch import (
        BatchInternalError,
        BatchIOError,
        BatchMissingError,
        BatchUsageError,
        build_batch_payload,
        canonical_batch_bytes,
        check_population_directory,
    )

    try:
        result = check_population_directory(
            Path(model_path), Path(populations_dir),
            **({"compiled_operations": True} if compiled_operations else {}),
        )
        payload = build_batch_payload(result)
        batch_model = None
        if not any(i.get("rule_id") == "include:unsupported-route" for i in result.issues):
            try:
                batch_model = load_model(model_path)
            except Exception:  # noqa: BLE001 -- preserve predecessor refusal contract
                batch_model = None
        if batch_model is not None:
            from gnd.redaction import RedactionPolicy, project_output

            policy = RedactionPolicy.from_model(batch_model)
            payload = project_output(
                "batch",
                payload,
                policy=policy,
                mode="unredacted" if unredacted else "applied",
                emitter_id="cli-batch-json",
            )
        schema = _rf7_input.loads(
            files("gnd").joinpath("batch-report.schema.json").read_text(encoding="utf-8")
        )
        Draft202012Validator(schema).validate(payload)
        sys.stdout.buffer.write(canonical_batch_bytes(payload))
        return result.aggregate_exit
    except BatchUsageError as error:
        print(f"gnd check: error: {error}", file=sys.stderr)
        return EXIT_USAGE
    except BatchMissingError as error:
        print(f"gnd check: error: {error}", file=sys.stderr)
        return EXIT_NO_INPUT
    except BatchIOError as error:
        print(f"gnd check: error: {error}", file=sys.stderr)
        return EXIT_IO
    except BatchInternalError as error:
        print(f"INTERNAL ERROR: {error}", file=sys.stderr)
        return EXIT_INTERNAL
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        print(f"INTERNAL ERROR: {type(error).__name__}: {error}", file=sys.stderr)
        return EXIT_INTERNAL

_cmd_validate.__module__ = "gnd.cli"
_cmd_coverage.__module__ = "gnd.cli"
_cmd_transition.__module__ = "gnd.cli"
_cmd_check.__module__ = "gnd.cli"
_cmd_verbalize_population.__module__ = "gnd.cli"
_cmd_diff.__module__ = "gnd.cli"
_cmd_rai_import.__module__ = "gnd.cli"
_cmd_check_batch.__module__ = "gnd.cli"

from pathlib import PurePosixPath, PureWindowsPath

from gnd.commands._arguments import _add_format_argument, _add_unredacted_argument, _byte_bound


def _cmd_import_ossie(model: str, out: str, loss_report: str | None, max_input_bytes: int | None = None) -> int:
    from gnd.artifacts import ArtifactError
    from gnd.exits import EXIT_ILL_FORMED
    from gnd.input_policy import MAX_BYTES
    from gnd.ossie_import import OssieImportError, plan_ossie_import
    from gnd.safefs import publish_new_files

    try:
        result = plan_ossie_import(
            Path(model), max_input_bytes=MAX_BYTES if max_input_bytes is None else max_input_bytes
        )
    except OssieImportError as error:
        print(error.rule_id, file=sys.stderr)
        return EXIT_ILL_FORMED
    try:
        publish_new_files([
            (Path(loss_report or out + ".loss.json"), result.loss_report),
            (Path(out), result.model),
        ])
    except FileExistsError:
        print("ossie-import:output-exists", file=sys.stderr)
        return EXIT_COLLISION
    except (ArtifactError, OSError, ValueError):
        print("ossie-import:output", file=sys.stderr)
        return EXIT_ILL_FORMED
    return 0


def _register_import(subparsers):
    import_parser = subparsers.add_parser(
        "import", help="import a supported foreign ORM dialect create-once"
    )
    import_subparsers = import_parser.add_subparsers(dest="import_command", required=True)
    rai_import_parser = import_subparsers.add_parser(
        "rai-orm",
        help="import the bounded rai-orm-from-schema dialect",
    )
    rai_import_parser.add_argument("model", help="path to the source RAI ORM YAML file")
    rai_import_parser.add_argument(
        "--out", required=True, help="new directory for model.orm.yaml and aliases.json"
    )
    rai_import_parser.add_argument(
        "--source-artifact",
        help="stable relative POSIX source path recorded in provenance",
    )
    rai_import_parser.add_argument(
        "--source-commit",
        help="source repository commit required when provenance must be synthesized",
    )

    ilp_import_parser = import_subparsers.add_parser(
        "ilp-rules",
        help="admit learned ILP clauses as induced guarded constraints (IK5)",
        description=(
            "Rewrite each learned clause wrong(X) :- B1, ..., Bn in the declared fragment "
            "into one guarded constraint (source induced, status proposed, modality "
            "deontic), re-run the checker over the manifest's populations, and write an "
            "evolve proposal only if, for every clause, the set of example ids GND covers "
            "equals the set the run record reports. Admission is all-or-nothing. Exits 0 "
            "when the proposal is written, 3 on any refusal (a construct outside the "
            "fragment, a binding or coverage mismatch, invalid input), 5 when a population "
            "fails to load, 11 when --out exists, 64 on a usage error, 66 on a missing "
            "input, 70 on an internal defect, 74 on a refused path."
        ),
    )
    ilp_import_parser.add_argument("model", help="path to the model file")
    ilp_import_parser.add_argument(
        "clauses", help="learned clauses: Popper's printed program, an ILASP hypothesis, a printed "
                   "rule set (rules), or gnd-ilp-clauses/1 JSON"
    )
    ilp_import_parser.add_argument("--labels", required=True, help="the class-mode label manifest")
    ilp_import_parser.add_argument(
        "--reported-coverage", required=True, help="the learner run record (gnd-ilp-run/1)"
    )
    ilp_import_parser.add_argument(
        "--target", required=True, choices=("popper", "neutral", "ilasp", "llm", "rules"), help="the adapter CLAUSES is in"
    )
    ilp_import_parser.add_argument("--out", required=True, help="write the evolve proposal here")
    ilp_import_parser.add_argument(
        "--actor", type=_ilp_actor, default="gnd import ilp-rules",
        help="who requests the proposal (its audit actor_id)",
    )
    ilp_import_parser.add_argument(
        "--requested-at", type=_ilp_requested_at, default=None,
        help="the audit time, ISO-8601 with a UTC offset (default: now); fix it for reproducible output",
    )
    _add_format_argument(ilp_import_parser)

    mined_import_parser = import_subparsers.add_parser(
        "mined-rules",
        help="admit mined Horn rules that hold as induced guarded constraints (IL4)",
        description=(
            "Map each printed rule B1, ..., Bn => r(x, y) of a rule miner into one guarded "
            "constraint with an atom consequent (source induced, status proposed, modality "
            "deontic), count its support over the population's distinct head pairs, and write "
            "an evolve proposal only if every rule's count equals the miner's and every rule "
            "holds. Admission is all-or-nothing. Exits 0 when the proposal is written, 3 on any "
            "refusal (a shape outside the mapping, a binding or count mismatch, a rule that does "
            "not hold, invalid input), 5 when the population fails to load, 11 when --out "
            "exists, 64 on a usage error, 66 on a missing input, 70 on an internal defect, 74 "
            "on a refused path."
        ),
    )
    mined_import_parser.add_argument("model", help="path to the model file")
    mined_import_parser.add_argument("rules", help="the miner's printed rule lines (amie)")
    mined_import_parser.add_argument("--population", required=True, help="the mined population")
    mined_import_parser.add_argument(
        "--reported", required=True, help="the miner run record (gnd-mined-run/1)"
    )
    mined_import_parser.add_argument(
        "--target", required=True, choices=("amie",), help="the miner RULES come from"
    )
    mined_import_parser.add_argument("--out", required=True, help="write the evolve proposal here")
    mined_import_parser.add_argument(
        "--actor", type=_ilp_actor, default="gnd import mined-rules",
        help="who requests the proposal (its audit actor_id)",
    )
    mined_import_parser.add_argument(
        "--requested-at", type=_ilp_requested_at, default=None,
        help="the audit time, ISO-8601 with a UTC offset (default: now); fix it for reproducible output",
    )
    _add_format_argument(mined_import_parser)

    ossie_import_parser = import_subparsers.add_parser(
        "ossie", help="import a pinned Apache Ossie ontology and write a loss report"
    )
    ossie_import_parser.add_argument("model", help="path to the source Ossie JSON or YAML ontology")
    ossie_import_parser.add_argument("--out", required=True, help="new GND ORM model path")
    ossie_import_parser.add_argument("--loss-report", help="new loss report path (default: OUT.loss.json)")
    ossie_import_parser.add_argument(
        "--max-input-bytes", type=_byte_bound, default=None, metavar="N",
        help="largest size in bytes of each input file (default 10485760; at most 268435456)",
    )

    return {'import_parser': import_parser, 'rai_import_parser': rai_import_parser,
            'ilp_import_parser': ilp_import_parser, 'mined_import_parser': mined_import_parser,
            'ossie_import_parser': ossie_import_parser}


def _ilp_actor(text: str) -> str:
    import argparse

    if not text.strip():
        raise argparse.ArgumentTypeError("--actor must name who requests the proposal")
    return text


def _ilp_requested_at(text: str):
    import argparse
    from datetime import datetime

    try:
        value = datetime.fromisoformat(text)
    except ValueError as error:
        raise argparse.ArgumentTypeError(f"{text!r} is not an ISO-8601 time") from error
    if value.tzinfo is None or value.utcoffset() is None:
        raise argparse.ArgumentTypeError("--requested-at needs a UTC offset")
    return value


def _register_validate(subparsers):
    validate_parser = subparsers.add_parser(
        "validate",
        help="validate a model and bind declared fixed reference populations",
        description="Validate the model; version-4 references bind beneath its parent with disjoint fixed ownership and exact raw hashes.",
    )
    validate_parser.add_argument("model", help="path to the model file")
    validate_parser.add_argument(
        "--trace",
        action="store_true",
        help=(
            "report what a transition run would evaluate, WITHOUT evaluating "
            "anything: the two digests every steps.json must carry, which "
            "preconditions compile to standing obligations and which are "
            "retained per-step and why, and the frame modality each fact type "
            "would be graded with. Reports; never decides, never reads a "
            "population. This is the only shipped producer of "
            "operations_digest, which every steps.json is required to carry"
        ),
    )
    validate_parser.add_argument(
        "--identity",
        action="store_true",
        help=(
            "print the model's canonical identity and the canonical JSON document "
            "it is the sha256 of (two lines), so a caller can recompute it; exit 3 "
            "if the model does not load or has no canonical identity. Text only; "
            "not combined with --trace, --document or --format json"
        ),
    )
    validate_parser.add_argument(
        "--document",
        action="append",
        default=None,
        metavar="PATH",
        help=(
            "re-hash the unattended model's source spans over this declared "
            "document; repeatable; exit 3 on an undeclared document or a span "
            "that is out of range or has a different excerpt digest"
        ),
    )
    validate_parser.add_argument(
        "--require-documents",
        action="store_true",
        help=(
            "exit 3 unless every source span of an unattended model was "
            "re-hashed over a supplied --document; a no-op for a model "
            "without the unattended mode"
        ),
    )
    _add_format_argument(validate_parser)
    _add_unredacted_argument(validate_parser)

    return {'validate_parser': validate_parser}


def _register_diff(subparsers):
    diff_parser = subparsers.add_parser("diff", help="compare two models over one vocabulary")
    diff_parser.add_argument("model_a")
    diff_parser.add_argument("model_b")
    diff_parser.add_argument("--populations", metavar="DIR")
    diff_parser.add_argument("--seed", type=int, default=0)
    _add_format_argument(diff_parser)
    _add_unredacted_argument(diff_parser)

    return {'diff_parser': diff_parser}


def _register_coverage(subparsers):
    coverage_parser = subparsers.add_parser(
        "coverage",
        help="report claims and cited evidence for every addressable model element",
    )
    coverage_parser.add_argument("model", help="path to the model file")
    coverage_parser.add_argument("--experiments", action="append", default=[], metavar="DIR")
    coverage_parser.add_argument("--check", action="append", default=[], metavar="PATH")
    coverage_parser.add_argument("--verify", action="append", default=[], metavar="PATH")
    coverage_parser.add_argument("--conformance", action="append", default=[], metavar="PATH")
    coverage_parser.add_argument("--transition", action="append", default=[], metavar="PATH")
    _add_format_argument(coverage_parser)

    return {'coverage_parser': coverage_parser}


def _register_check(subparsers):
    check_parser = subparsers.add_parser(
        "check",
        help="check a population against a model, or a walk between two populations",
        description=(
            "Two arms, and exactly one runs. SNAPSHOT: a positional population is "
            "checked against the model's constraints. TRANSITION: --pre, --steps "
            "and --post audit a WALK -- the operation invocations claimed to have "
            "carried the pre-population to the post-population -- reporting failed "
            "preconditions, undeclared side effects and illegal intermediate "
            "states. Mixing the two, or supplying part of the transition triple, "
            "is a usage error at 64: they answer different questions, and "
            "silently preferring one would make the other's arguments decorative. "
            "Model version 3 supports guarded Date plus/minus Duration calendar-day "
            "terms (date_add/date_sub), selecting report v11; --admission selects temporal report v13."
        ),
    )
    check_parser.add_argument(
        "model",
        help="path to the model file",
    )
    # nargs="?" so the transition arm can omit it. The parser therefore cannot
    # enforce "one arm or the other" itself -- that check lives in the dispatch,
    # routed back through parser.error so it exits 64 with no payload like every
    # other malformed invocation.
    check_parser.add_argument(
        "population",
        nargs="?",
        help="path to the population file (YAML or JSON) -- the snapshot arm",
    )
    check_parser.add_argument(
        "--populations",
        help="batch arm: directory of sorted .json/.yaml/.yml population projections",
    )
    check_parser.add_argument(
        "--pre",
        help="transition arm: the population the walk starts from",
    )
    check_parser.add_argument(
        "--steps",
        help="transition arm: the steps.json document describing the walk",
    )
    check_parser.add_argument(
        "--post",
        help="transition arm: the population the walk is claimed to end in",
    )
    check_parser.add_argument(
        '--compiled-operations', action='store_true',
        help='check eligible compiled standing subsets; excludes step/frame obligations',
    )
    check_parser.add_argument("--anchors", help="bound source anchor sidecar for snapshot checks")
    check_parser.add_argument("--document", help="source document for anchor spans")
    check_parser.add_argument(
        "--composition", help="composition record of a composed population; needs --sources",
    )
    check_parser.add_argument(
        "--sources", help="composition directory the record was composed from",
    )
    check_parser.add_argument(
        "--admission",
        action="store_true",
        help="include the occurrence admission partition in the check report",
    )
    check_parser.add_argument(
        "--rule-ids",
        action="store_true",
        help="report version 15: each verdict carries the constraint's declared id and remedy",
    )
    check_parser.add_argument(
        "--baseline",
        metavar="BASE",
        help="mark each violation new or standing against the population BASE; implies --rule-ids",
    )
    check_parser.add_argument(
        "--baseline-model",
        metavar="BASE",
        help="compare rule editions on one population by declared rule ID and offending binding",
    )
    check_parser.add_argument(
        "--allow-vacuous",
        action="store_true",
        help="exit 0 when vacuous rules are the only shortfall; implies --rule-ids",
    )
    check_parser.add_argument(
        "--guarded-diagnostics",
        action="store_true",
        help="include guarded binding and disjunction diagnostics; implies --rule-ids",
    )
    _add_format_argument(check_parser)
    _add_unredacted_argument(check_parser)

    return {'check_parser': check_parser}


def _register_compose(subparsers):
    compose_parser = subparsers.add_parser(
        "compose",
        help="compose several anchored populations into one, with a lineage record",
        description=(
            "Read DIR/manifest.json and, for each source id it lists, "
            "DIR/<id>/population.json, its adjacent anchor sidecar and "
            "DIR/<id>/document.txt. Bind every sidecar, apply the manifest's "
            "renamings, collapse identical rows, and write the composed "
            "population and a value-free composition record. Nothing is merged "
            "that the manifest does not list. Check the result with gnd check "
            "--composition RECORD --sources DIR."
        ),
    )
    compose_parser.add_argument("model", help="path to the model file")
    compose_parser.add_argument("directory", help="composition directory")
    compose_parser.add_argument("--out", required=True, help="path of the composed population to write")
    compose_parser.add_argument("--record", required=True, help="path of the composition record to write")
    return {'compose_parser': compose_parser}


def _cmd_compose(model_path: str, directory: str, out: str, record: str) -> int:
    from gnd import api

    result, dependencies = api._compose_with_inputs(model_path, directory)
    if result["exit_code"]:
        print(f"ERROR: {result['error']['message']}", file=sys.stderr)
        return result["exit_code"]
    from gnd.artifacts import canonical_json_bytes

    targets = [Path(out).resolve(), Path(record).resolve()]
    inputs = Path(directory).resolve()
    model = Path(model_path).resolve()
    if (_same_file(targets[0], targets[1]) or any(_same_file(source, target) for source in (model, *dependencies) for target in targets)
            or any(_within(target, inputs) for target in targets)):
        subject = "a model input" if dependencies else "the model"
        print(f"ERROR: --out and --record must be two different paths, neither {subject} nor inside the composition directory",
              file=sys.stderr)
        return 64
    # Refuse before staging so a failure cannot leave one output replaced
    # and the other not (close review).
    if any(target.is_dir() for target in targets):
        print("ERROR: could not write composition output: Is a directory", file=sys.stderr)
        return 74
    try:
        _atomic_write_all([(Path(out), canonical_json_bytes(result["population"])),
                           (Path(record), canonical_json_bytes(result["record"]))])
    except OSError as error:
        print(f"ERROR: could not write composition output: {error.strerror or 'write failed'}", file=sys.stderr)
        return 74
    facts = len(result["record"]["facts"])
    print(f"Composed {facts} fact(s) from {len(result['record']['sources'])} source(s).")
    return 0


def _same_file(first: Path, second: Path) -> bool:
    """Whether two paths name one file, also on a case-insensitive filesystem (close review)."""
    import os

    if first.exists() and second.exists():
        return os.path.samefile(first, second)
    return (first.name.casefold() == second.name.casefold()
            and (first.parent == second.parent
                 or (first.parent.exists() and second.parent.exists() and os.path.samefile(first.parent, second.parent))))


def _within(target: Path, directory: Path) -> bool:
    """Whether ``target`` is ``directory`` or lies below it, compared by identity."""
    import os

    if not directory.exists():
        return directory == target or directory in target.parents
    return any(candidate.exists() and os.path.samefile(candidate, directory) for candidate in (target, *target.parents))


def _atomic_write_all(outputs: list[tuple[Path, bytes]]) -> None:
    """Stage every output first, then rename each into place."""
    import os
    import tempfile

    staged: list[tuple[str, Path]] = []
    umask = os.umask(0)
    os.umask(umask)
    try:
        for target, data in outputs:
            fd, temporary = tempfile.mkstemp(prefix=".compose-", dir=target.parent if str(target.parent) else ".")
            staged.append((temporary, target))
            with os.fdopen(fd, "wb") as stream:
                stream.write(data)
            # mkstemp creates 0600; give the outputs the ordinary umask mode.
            os.chmod(temporary, 0o666 & ~umask)
        for temporary, target in staged:
            os.replace(temporary, target)
    finally:
        for temporary, _ in staged:
            Path(temporary).unlink(missing_ok=True)


def _register_verbalize(subparsers):
    verbalize_parser = subparsers.add_parser(
        "verbalize",
        help="render supplied facts as deterministic sentences",
    )
    verbalize_targets = verbalize_parser.add_subparsers(dest="verbalize_target", required=True)
    verbalize_population_parser = verbalize_targets.add_parser(
        "population",
        help="render one population in text or JSONL",
    )
    verbalize_population_parser.add_argument("model")
    verbalize_population_parser.add_argument("population")
    verbalize_population_parser.add_argument("--anchors")
    verbalize_population_parser.add_argument("--document")
    verbalize_population_parser.add_argument("--format", choices=("text", "jsonl"), default="text")
    _add_unredacted_argument(verbalize_population_parser)

    verbalize_model_parser = verbalize_targets.add_parser(
        "model", help="Render the complete model for review."
    )
    verbalize_model_parser.add_argument("model")
    verbalize_model_parser.add_argument("--for-growth", action="store_true",
                                        help="Emit the compact UTF-8 JSON vocabulary for a growth round.")

    return {'verbalize_parser': verbalize_parser, 'verbalize_population_parser': verbalize_population_parser,
            'verbalize_model_parser': verbalize_model_parser}


def _register_rules(subparsers):
    parser = subparsers.add_parser("rules", help="check question rules against independent cases")
    actions = parser.add_subparsers(dest="rules_action", required=True)
    check = actions.add_parser("check", help="compare complete typed answers to expected rows",
                               description="Exit 0 for complete passing coverage, 1 for incomplete or wrong answers, "
                                           "3 for invalid inputs, 66 for a missing file and 74 for I/O errors.")
    check.add_argument("model", help="model file")
    check.add_argument("rules", help="question rules file")
    check.add_argument("--population", required=True, help="population to evaluate")
    check.add_argument("--cases", required=True, help="independent cases and expected answers")
    return {"rules_parser": parser}


def _cmd_rules_check(args):
    from gnd import questionrules

    code, report, message = questionrules.run(args.model, args.rules, args.population, args.cases)
    if report is None:
        print(f"ERROR: {message}", file=sys.stderr)
    else:
        print(json.dumps(report, sort_keys=True, ensure_ascii=False, allow_nan=False))
    return code


def _register_needs(subparsers):
    needs_parser = subparsers.add_parser("needs", help="check a typed needs file against a model")
    actions = needs_parser.add_subparsers(dest="needs_action", required=True)
    check_parser = actions.add_parser(
        "check", help="round-trip each need's binding over made-up populations",
        description=("Builds made-up populations for each need of a gnd-needs-v1 file, evaluates its binding "
                     "over them and names one outcome per need. Exits 0 when every need passes, 1 when a need "
                     "fails, 4 when none fails and one could not be checked, 3 for a refused model, needs file, "
                     "population or binding, 66 for a missing file and 74 for an I/O error."))
    check_parser.add_argument("model", help="path to the model file")
    check_parser.add_argument("needs", help="path to the needs file")
    check_parser.add_argument("--population", help="also report each binding's rows over this population")
    review_parser = actions.add_parser(
        "review", help="report each value a need fixes that its closed list does not allow",
        description=("Reads each value a need of a gnd-needs-v1 file fixes, as a constant or in its binding, with "
                     "the role the binding gives it, and reports a value that the closed list of the role's object "
                     "type does not allow. Exits 0 when there is none, 1 when there is one, 3 for a refused model "
                     "or needs file, 66 for a missing file and 74 for an I/O error."))
    review_parser.add_argument("model", help="path to the model file")
    review_parser.add_argument("needs", help="path to the needs file")
    return {'needs_parser': needs_parser}


def _cmd_needs_check(model: str, needs: str, population: str | None, action: str = "check") -> int:
    from gnd import needs as needs_module

    code, report, message = needs_module.run(model, needs, population=population, action=action)
    if report is None:
        print(f"ERROR: {message}", file=sys.stderr)
        return code
    json.dump(report, sys.stdout, ensure_ascii=False, sort_keys=True)
    sys.stdout.write("\n")
    return code


def _register_catalogue(subparsers):
    catalogue_parser = subparsers.add_parser("catalogue", help="check the catalogue of a model's closed lists")
    actions = catalogue_parser.add_subparsers(dest="catalogue_action", required=True)
    check_parser = actions.add_parser(
        "check", help="check that every value of a catalogued closed list has a definition",
        description=("Reads the catalogue each closed String list holds as fixed reference facts and reports, per "
                     "list, a value with no definition, a value with several and a catalogue row for a value the "
                     "list does not allow. Exits 0 when no catalogued list has a finding, 1 when one has, 4 when "
                     "none has and a catalogue is protected by redact, 3 for a refused model or reference file, "
                     "66 for a missing file and 74 for an I/O error."))
    check_parser.add_argument("model", help="path to the model file")
    return {'catalogue_parser': catalogue_parser}


def _cmd_catalogue_check(model: str) -> int:
    from gnd import catalogue as catalogue_module

    code, report, message = catalogue_module.run(model)
    if report is None:
        print(f"ERROR: {message}", file=sys.stderr)
        return code
    json.dump(report, sys.stdout, ensure_ascii=False, sort_keys=True)
    sys.stdout.write("\n")
    return code


def add_parsers(subparsers, *, command: str | None = None):
    parsers = {}
    if command is None or command == 'import':
        selected = _register_import(subparsers)
        parsers.update(selected)
        selected['import_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'validate':
        selected = _register_validate(subparsers)
        parsers.update(selected)
        selected['validate_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'diff':
        selected = _register_diff(subparsers)
        parsers.update(selected)
        selected['diff_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'coverage':
        selected = _register_coverage(subparsers)
        parsers.update(selected)
        selected['coverage_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'check':
        selected = _register_check(subparsers)
        parsers.update(selected)
        selected['check_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'compose':
        selected = _register_compose(subparsers)
        parsers.update(selected)
        selected['compose_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'verbalize':
        selected = _register_verbalize(subparsers)
        parsers.update(selected)
        selected['verbalize_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'score':
        parser = subparsers.add_parser("score", help="measure raw extraction and accepted question answers")
        parser.add_argument("model", help="model file")
        parser.add_argument("--rules", required=True, help="question rules file")
        parser.add_argument("--cases", required=True, help="cases with expected answers")
        parser.add_argument("--expected", required=True, help="expected population")
        parser.add_argument("--extracted", required=True, help="raw extraction")
        parser.add_argument("--scoring", required=True, help="gnd-scoring-v1 selectors")
        parser.add_argument("--needs", help="gnd-needs-v1 file for explicit links")
        parsers["score_parser"] = parser
        parser.set_defaults(handler=lambda args, selected=parsers: handle(args, selected))
    if command is None or command == 'accept':
        parser = subparsers.add_parser("accept", help="report mandatory exclusions and create an accepted population")
        parser.add_argument("model", help="model file")
        parser.add_argument("population", help="population to assess")
        parser.add_argument("--view", help="new file for the validated accepted population")
        parsers["accept_parser"] = parser
        parser.set_defaults(handler=lambda args, selected=parsers: handle(args, selected))
    if command is None or command == 'rules':
        selected = _register_rules(subparsers)
        parsers.update(selected)
        selected['rules_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'needs':
        selected = _register_needs(subparsers)
        parsers.update(selected)
        selected['needs_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if command is None or command == 'catalogue':
        selected = _register_catalogue(subparsers)
        parsers.update(selected)
        selected['catalogue_parser'].set_defaults(handler=lambda args, selected=selected: handle(args, selected))
    if not parsers:
        raise ValueError(f"unsupported command: {command}")
    return parsers


def handle(args, parsers) -> int:
    check_parser = parsers.get('check_parser')
    rai_import_parser = parsers.get('rai_import_parser')
    verbalize_population_parser = parsers.get('verbalize_population_parser')
    if args.command == "diff":
        return _cmd_diff(
            args.model_a, args.model_b, args.populations, args.format, args.unredacted, args.seed
        )

    if args.command == "import" and args.import_command == "mined-rules":
        from gnd.export.ilp_service import _cmd_import_mined_rules

        return _cmd_import_mined_rules(
            args.model, args.rules, args.population, args.reported,
            target=args.target, out=args.out, actor=args.actor,
            requested_at=args.requested_at, output_format=args.format,
        )

    if args.command == "import" and args.import_command == "ilp-rules":
        from gnd.export.ilp_service import _cmd_import_ilp_rules

        return _cmd_import_ilp_rules(
            args.model, args.clauses, args.labels, args.reported_coverage,
            target=args.target, out=args.out, actor=args.actor,
            requested_at=args.requested_at, output_format=args.format,
        )

    if args.command == "import" and args.import_command == "ossie":
        return _cmd_import_ossie(args.model, args.out, args.loss_report, args.max_input_bytes)

    if args.command == "import":
        source_artifact = args.source_artifact
        if source_artifact is None:
            supplied = args.model
            candidate = PurePosixPath(supplied)
            if (
                Path(supplied).is_absolute()
                or PureWindowsPath(supplied).is_absolute()
                or "\\" in supplied
                or any(part in {"", ".", ".."} for part in supplied.split("/"))
            ):
                rai_import_parser.error(
                    "an absolute or unstable MODEL path requires --source-artifact"
                )
            source_artifact = candidate.as_posix()
        return _cmd_rai_import(args.model, args.out, source_artifact, args.source_commit)

    if args.command == "verbalize":
        if args.verbalize_target == 'model':
            return _cmd_verbalize_model(args.model, for_growth=args.for_growth)
        if (args.anchors is None) != (args.document is None):
            verbalize_population_parser.error("--anchors and --document must be supplied together")
        return _cmd_verbalize_population(
            args.model,
            args.population,
            args.format,
            anchors_path=args.anchors,
            document_path=args.document,
            unredacted=args.unredacted,
        )

    if args.command == "compose":
        return _cmd_compose(args.model, args.directory, args.out, args.record)

    if args.command == "check":
        if (
            args.rule_ids or args.baseline is not None or args.allow_vacuous
            or args.guarded_diagnostics or args.baseline_model is not None
        ):
            conflicting = [
                flag
                for flag, value in (
                    ("--populations", args.populations), ("--pre", args.pre),
                    ("--steps", args.steps), ("--post", args.post),
                    ("--anchors", args.anchors), ("--document", args.document),
                    ("--composition", args.composition), ("--sources", args.sources),
                    ("--admission", args.admission or None),
                    ("--compiled-operations", args.compiled_operations or None),
                )
                if value is not None
            ]
            if args.baseline_model is not None:
                conflicting.extend(flag for flag, enabled in (
                    ("--baseline", args.baseline is not None), ("--rule-ids", args.rule_ids),
                    ("--allow-vacuous", args.allow_vacuous), ("--guarded-diagnostics", args.guarded_diagnostics),
                ) if enabled)
                if conflicting:
                    check_parser.error(f"--baseline-model excludes {', '.join(conflicting)}")
            if conflicting:
                check_parser.error(
                    f"{'--baseline' if args.baseline is not None else '--allow-vacuous' if args.allow_vacuous else '--guarded-diagnostics' if args.guarded_diagnostics else '--rule-ids'} applies to one "
                    f"plain snapshot check; it excludes {', '.join(conflicting)}"
                )
        if (args.composition is None) != (args.sources is None):
            check_parser.error("--composition and --sources must be supplied together")
        if args.composition is not None and (
            args.anchors is not None or args.document is not None or args.compiled_operations
            or args.admission or args.populations is not None or args.pre is not None or args.steps is not None
            or args.post is not None
        ):
            check_parser.error(
                "--composition checks one composed snapshot; it excludes --anchors, "
                "--document, --compiled-operations, --admission, --populations and the transition arm"
            )
        if (args.anchors is None) != (args.document is None):
            check_parser.error("--anchors and --document must be supplied together")
        if (args.anchors is not None or args.document is not None) and (
            args.populations is not None
            or args.pre is not None
            or args.steps is not None
            or args.post is not None
        ):
            check_parser.error("--anchors and --document apply only to snapshot checks")
        if args.compiled_operations and (args.admission or any(
            value is not None for value in (args.pre, args.steps, args.post)
        )):
            check_parser.error('--compiled-operations cannot be combined with admission or a walk')
        transition_arm = {"--pre": args.pre, "--steps": args.steps, "--post": args.post}
        supplied = {flag for flag, value in transition_arm.items() if value is not None}
        if args.populations is not None:
            if args.admission:
                check_parser.error("--admission applies only to snapshot checks")
            if args.population is not None or supplied:
                check_parser.error(
                    "--populations is a distinct batch arm; do not combine it with "
                    "a positional population or --pre/--steps/--post"
                )
            if args.format != "json":
                check_parser.error("--populations requires --format json")
            return _cmd_check_batch(args.model, args.populations, unredacted=args.unredacted,
                                    compiled_operations=args.compiled_operations)
        if supplied and args.population is not None:
            # Not a precedence question. A caller who wrote both asked two
            # questions in one command and is owed the error, not a guess.
            check_parser.error(
                "a positional population and the transition arm (--pre/--steps/--post) "
                "are different questions; supply one or the other"
            )
        plan_arm = supplied == {"--pre", "--steps"}
        if supplied and len(supplied) != len(transition_arm) and not plan_arm:
            missing = sorted(set(transition_arm) - supplied)
            check_parser.error(
                f"the transition arm needs --pre, --steps and --post; missing "
                f"{', '.join(missing)}. A partial triple is a typo, not a mode"
            )
        if not supplied and args.population is None:
            check_parser.error(
                "supply a population to check, or --pre/--steps/--post to audit a walk"
            )
        if supplied:
            if args.admission:
                check_parser.error("--admission applies only to snapshot checks")
            return _cmd_transition(
                args.model,
                args.pre,
                args.steps,
                args.post,
                args.format,
                unredacted=args.unredacted,
            )

    if args.command == "validate":
        if args.identity and (args.trace or args.document or args.format == "json"):
            parsers["validate_parser"].error(
                "--identity prints the identity alone; it is not combined with "
                "--trace, --document or --format json"
            )
        if args.identity and args.require_documents:
            parsers["validate_parser"].error(
                "--identity prints the identity alone; it is not combined with --require-documents"
            )
        return _cmd_validate(
            args.model,
            args.format,
            trace=args.trace,
            unredacted=args.unredacted,
            documents=args.document,
            **({"identity": True} if args.identity else {}),
            **({"require_documents": True} if args.require_documents else {}),
        )

    if args.command == "score":
        from gnd import needs, scoring

        code, report, message = scoring.run(args.model, rules=args.rules, cases=args.cases, expected=args.expected,
                                            extracted=args.extracted, scoring=args.scoring, needs=args.needs,
                                            parse_needs=needs.parse_needs)
        if report is None:
            print(f"ERROR: {message}", file=sys.stderr)
        else:
            print(json.dumps(report, sort_keys=True, ensure_ascii=False, allow_nan=False))
        return code
    if args.command == "accept":
        from gnd import acceptance

        code, report, message = acceptance.run(args.model, args.population, view=args.view)
        if report is None:
            print(f"ERROR: {message}", file=sys.stderr)
        else:
            print(json.dumps(report, sort_keys=True, ensure_ascii=False, allow_nan=False))
        return code
    if args.command == "rules":
        return _cmd_rules_check(args)
    if args.command == "needs":
        return _cmd_needs_check(args.model, args.needs, getattr(args, "population", None), args.needs_action)

    if args.command == "catalogue":
        return _cmd_catalogue_check(args.model)

    if args.command == "coverage":
        return _cmd_coverage(
            args.model,
            args.experiments,
            args.check,
            args.verify,
            args.conformance,
            args.transition,
            args.format,
        )

    if args.baseline_model is not None:
        return _cmd_compare_rule_editions(args.model, args.population, args.baseline_model, args.format)

    return _cmd_check(
        args.model,
        args.population,
        args.format,
        unredacted=args.unredacted,
        anchors_path=args.anchors,
        document_path=args.document,
        admission=args.admission,
        compiled_operations=args.compiled_operations,
        composition=args.composition,
        sources=args.sources,
        rule_ids=args.rule_ids,
        baseline=args.baseline,
        allow_vacuous=args.allow_vacuous,
        **({"guarded_diagnostics": True} if args.guarded_diagnostics else {}),
    )

