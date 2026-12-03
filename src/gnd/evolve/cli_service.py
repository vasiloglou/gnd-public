from __future__ import annotations

import json
import os
import stat
import sys
from pathlib import Path
from typing import Any

from gnd.exits import (
    EXIT_COLLISION,
    EXIT_EVOLUTION_OPERATIONS_GATED,
    EXIT_INTERNAL,
    EXIT_IO,
    EXIT_NO_INPUT,
)
from gnd.model import ModelValidationError
from gnd.model._parsing import (
    parse_scoped as parse_scoped,  # noqa: PLC0414 -- GO1: gnd.commands.evolve opens its scope through this service
)


class _EvolutionCLIError(Exception):
    """One closed public evolution exit before a service stage can run."""

    def __init__(self, exit_code: int, message: str) -> None:
        super().__init__(message)
        self.exit_code = exit_code

_EVOLUTION_CLAIM_MAX_BYTES = 10 * 1024 * 1024

def _evolve_reject_unsafe_spelling(value: str, *, label: str) -> None:
    from pathlib import PurePosixPath, PureWindowsPath

    if not value or "\x00" in value:
        raise _EvolutionCLIError(EXIT_IO, f"{label} is empty or contains a NUL byte")
    posix = PurePosixPath(value)
    windows = PureWindowsPath(value)
    if ".." in posix.parts or ".." in windows.parts:
        raise _EvolutionCLIError(EXIT_IO, f"{label} contains a refused '..' component")
    if windows.drive and not windows.is_absolute():
        raise _EvolutionCLIError(EXIT_IO, f"{label} is a refused drive-relative path")

def _evolve_absolute_path(value: str, *, label: str) -> Path:
    _evolve_reject_unsafe_spelling(value, label=label)
    supplied = Path(value)
    return supplied if supplied.is_absolute() else Path.cwd() / supplied

def _evolve_reject_existing_symlinks(path: Path, *, label: str) -> None:
    """Reject every existing symlink component in one argv-supplied path."""

    current = Path(path.anchor)
    parts = path.parts[1:] if path.anchor else path.parts
    for part in parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            return
        except OSError as error:
            raise _EvolutionCLIError(
                EXIT_IO, f"{label} could not be inspected at {current}: {error}"
            ) from error
        if stat.S_ISLNK(info.st_mode):
            raise _EvolutionCLIError(EXIT_IO, f"{label} crosses symlink {current}")

def _evolve_workspace(value: str) -> Path:
    workspace = _evolve_absolute_path(value, label="workspace")
    _evolve_reject_existing_symlinks(workspace, label="workspace")
    try:
        info = workspace.lstat()
    except FileNotFoundError as error:
        raise _EvolutionCLIError(EXIT_NO_INPUT, f"workspace {workspace} does not exist") from error
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"workspace {workspace} could not be inspected: {error}"
        ) from error
    if not stat.S_ISDIR(info.st_mode):
        raise _EvolutionCLIError(EXIT_IO, f"workspace {workspace} is not a real directory")
    try:
        return workspace.resolve(strict=True)
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"workspace {workspace} could not be resolved: {error}"
        ) from error

def _evolve_rooted_path(
    root: Path,
    value: str,
    *,
    root_label: str,
    label: str,
    required: bool,
    regular: bool = True,
) -> tuple[Path, str]:
    candidate = _evolve_absolute_path(value, label=label)
    try:
        relative = candidate.relative_to(root)
    except ValueError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"{label} {candidate} is outside {root_label} {root}"
        ) from error
    if not relative.parts:
        raise _EvolutionCLIError(EXIT_IO, f"{label} cannot be the {root_label}")

    current = root
    missing = False
    for part in relative.parts:
        current = current / part
        try:
            info = current.lstat()
        except FileNotFoundError:
            missing = True
            break
        except OSError as error:
            raise _EvolutionCLIError(
                EXIT_IO, f"{label} could not be inspected at {current}: {error}"
            ) from error
        if stat.S_ISLNK(info.st_mode):
            raise _EvolutionCLIError(EXIT_IO, f"{label} crosses symlink {current}")

    try:
        resolved = candidate.resolve(strict=False)
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"{label} {candidate} could not be resolved: {error}"
        ) from error
    if not resolved.is_relative_to(root):
        raise _EvolutionCLIError(
            EXIT_IO, f"{label} {candidate} resolves outside {root_label} {root}"
        )
    if required and missing:
        raise _EvolutionCLIError(EXIT_NO_INPUT, f"required {label} {candidate} is missing")
    if required:
        try:
            info = candidate.lstat()
        except FileNotFoundError as error:
            raise _EvolutionCLIError(
                EXIT_NO_INPUT, f"required {label} {candidate} is missing"
            ) from error
        except OSError as error:
            raise _EvolutionCLIError(
                EXIT_IO, f"required {label} {candidate} could not be inspected: {error}"
            ) from error
        if regular and not stat.S_ISREG(info.st_mode):
            raise _EvolutionCLIError(EXIT_IO, f"required {label} {candidate} is not a regular file")
    return candidate, relative.as_posix()

def _evolve_workspace_path(
    workspace: Path,
    value: str,
    *,
    label: str,
    required: bool,
    regular: bool = True,
) -> tuple[Path, str]:
    return _evolve_rooted_path(
        workspace,
        value,
        root_label="workspace",
        label=label,
        required=required,
        regular=regular,
    )

def _evolve_records_root(value: str) -> Path:
    records = _evolve_absolute_path(value, label="records root")
    _evolve_reject_existing_symlinks(records, label="records root")
    try:
        info = records.lstat()
    except FileNotFoundError:
        pass
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"records root {records} could not be inspected: {error}"
        ) from error
    else:
        if not stat.S_ISDIR(info.st_mode):
            raise _EvolutionCLIError(EXIT_IO, f"records root {records} is not a real directory")
    try:
        return records.resolve(strict=False)
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"records root {records} could not be resolved: {error}"
        ) from error

def _evolve_read_claim(
    path: Path,
    model_type: Any,
    *,
    label: str,
    anchor: Path | None = None,
    relative: str | None = None,
) -> Any:
    from gnd.evolve import (
        EvolutionFinalizationState,
        EvolutionIntent,
        EvolutionPreview,
        EvolutionProposal,
        EvolutionRecord,
        read_evolution_finalization_state,
        read_evolution_intent,
        read_evolution_preview,
        read_evolution_proposal,
        read_evolution_record,
    )

    readers = {
        EvolutionFinalizationState: read_evolution_finalization_state,
        EvolutionIntent: read_evolution_intent,
        EvolutionPreview: read_evolution_preview,
        EvolutionProposal: read_evolution_proposal,
        EvolutionRecord: read_evolution_record,
    }
    reader = readers.get(model_type)
    if reader is None:
        raise _EvolutionCLIError(
            EXIT_INTERNAL,
            f"{label} has no claim-specific evolution reader",
        )
    try:
        return reader(path, anchor=anchor, relative=relative)
    except Exception as error:  # closed service refusal translation
        raise _EvolutionCLIError(
            _evolve_error_exit(error),
            f"{label} {path} is malformed: {error}",
        ) from error

def _evolve_validate_proposal_roots(proposal: Any) -> None:
    from pathlib import PurePosixPath, PureWindowsPath

    for project in proposal.linked_projects:
        raw = str(project.root)
        if "\x00" in raw or PurePosixPath(raw).is_absolute() or PureWindowsPath(raw).is_absolute():
            raise _EvolutionCLIError(
                3,
                f"linked project {project.project_id!r} must use a workspace-relative root",
            )

def _evolve_service_exit(error: Exception) -> int:
    """Translate the service's closed refusal vocabulary into public exits.

    The service predates typed refusal subclasses. Causes take precedence; the
    remaining exact message families are a compatibility adapter, and an
    unknown refusal fails as the internal-error band instead of being guessed.
    """

    from pydantic import ValidationError

    from gnd.safefs import InstallError, InstallPathError

    cause: BaseException | None = error
    while cause is not None:
        if isinstance(cause, FileNotFoundError):
            return EXIT_NO_INPUT
        if isinstance(cause, InstallPathError):
            return EXIT_IO
        if isinstance(cause, InstallError):
            return EXIT_COLLISION
        if isinstance(cause, OSError):
            return EXIT_IO
        if isinstance(
            cause,
            (
                json.JSONDecodeError,
                UnicodeDecodeError,
                ValidationError,
                ModelValidationError,
            ),
        ):
            return 3
        cause = cause.__cause__

    message = str(error)
    io_markers = (
        " is a symlink",
        " is not a regular file",
        "could not be inspected",
        "could not be read",
        "cannot be resolved",
        "escapes allowed root",
        "is not a directory",
        "unsupported special entry",
        "linked project exceeds ",
    )
    stale_markers = (
        "stale ",
        # An incomplete evolution refused a new one. 11 is reused rather than
        # newly allocated: "a write was refused, nothing was destroyed" is the
        # claim band 11 already makes (03-04 precedent), so no disjointness
        # obligation arises. D-11 forbids completing the state we found.
        "incomplete evolution ",
        "accepted blast radius",
        "breaking evolution requires explicit acceptance",
        "immutable evidence conflict",
        "changed before",
        "differs from immutable evidence",
        "does not match staged",
        "completed record differs",
        "live model bytes differ",
        "evidence changed",
        "verbalization changed",
        "blast radius changed",
        "identity differs",
        "identity changed",
        "inventory is incomplete",
        "do not match pending identities",
        "changed during",
    )
    malformed_markers = (
        "invalid ",
        "validation failed",
        "not UTF-8",
        "candidate model is not",
        # Any model's YAML refusal, current or staged, is input (review H1).
        "is not valid YAML",
        "declared operations",
        "declared before value",
        "stable locator",
        "add target",
        "duplicate stable blast-radius reference",
        "candidate model media type",
        "operation audit actor/origin/time",
        "new llm-inferred constraints",
        # VG2 (issue 218): the sample and common-sense D-12 refusal.
        "new sample and common-sense constraints",
        "owner-approved user-supplied constraints",
        "new or changed constraints",
        # IK2 D-12 refusals for induced provenance (spec R-I1..R-I4).
        "provenance.induction",
        "new induced constraints",
        "induced constraints become confirmed",
        "fact_types[",
        "evolution proposal exceeds ",
    )
    if any(marker in message for marker in io_markers):
        return EXIT_IO
    if any(marker in message for marker in stale_markers):
        return EXIT_COLLISION
    if any(marker in message for marker in malformed_markers):
        return 3
    return EXIT_INTERNAL

def _evolve_json_bytes(claim: Any) -> bytes:
    return (
        json.dumps(
            claim.model_dump(mode="json"),
            indent=2,
            ensure_ascii=False,
            sort_keys=True,
            allow_nan=False,
        )
        + "\n"
    ).encode("utf-8")

def _evolve_emit_claim(claim: Any, output_format: str, *, stage: str) -> None:
    if output_format == "json":
        sys.stdout.write(_evolve_json_bytes(claim).decode("utf-8"))
        return
    if stage == "preview":
        print(f"PREVIEW {claim.preview_sha256}")
        print(f"  proposal: {claim.proposal_sha256}")
        print(f"  before: {claim.before_model.sha256}")
        print(f"  candidate: {claim.candidate_model.sha256}")
        print(f"  blast-radius: {claim.blast_radius.report_sha256}")
        print(f"  breaking: {str(claim.breaking).lower()}")
        for reference in claim.affected_references:
            print(f"  affected: {reference}")
        if claim.policy is not None:
            print(f"  policy: {claim.policy}")
            print(f"  populated: {' '.join(claim.populated) or '-'}")
            for issue in claim.policy_issues:
                print(f"  policy-issue: {issue.operation_index} {issue.cell} {issue.reference}")
            if getattr(claim, "population_check", None) is not None:
                print(f"  population: {claim.population_check.sha256}")
                for row in claim.population_check.admitted:
                    print(f"  population-admitted: {row.operation_index} {row.reference}")
        if claim.kind_report is not None:
            report = claim.kind_report
            print(f"  kind-report complete={report.complete} work={report.work.model_dump()} limit={report.limit}")
            reuse = getattr(report, "seed_reuse", None)
            if reuse:
                print(f"  seed reuse: {reuse.status} ({reuse.reason or 'authenticated seed'})")
                for finding in reuse.findings:
                    print(f"  {finding.seed_kind} ({finding.seed_uses} facts) and {finding.grown_kind} "
                          f"({finding.grown_uses} facts): {finding.basis.row_meaning!r} "
                          f"({finding.basis.reference_mode} reference to {finding.basis.value_type})")
            for entity in report.entities:
                print(f"  {entity.id}: {entity.evidence_grade}, {entity.distinct_references} distinct"
                      f" ({entity.sample_source}), unresolved={entity.unresolved_bindings}, reference={entity.singleton_reference!r},"
                      f" added supertypes={','.join(entity.new_supertypes)}")
            for alt in report.alternatives:
                print(f"  {alt.added} resembles {alt.existing}: {', '.join(alt.signals)}")
            for match in getattr(report, "fact_matches", ()):
                print(f"  {match.added} matches base {match.existing} {match.reading!r} via {dict(match.substitutions)}"
                      f" (candidate={match.candidate_fact}, same reading and players={match.candidate_reading_and_players_match})")
        for collision in claim.reading_collisions or ():
            print(f"  identical reading: {', '.join(collision.members)}")
        for group in claim.shape_matches or ():
            added = ",".join(member.fact_type for member in group.added)
            existing = ",".join(member.fact_type for member in group.existing) or "-"
            print(f"  shape-group: {','.join(group.signature)} added {added} existing {existing}")
    elif stage == "apply":
        print(f"PENDING {claim.state_identity_sha256}")
        print(f"  proposal: {claim.proposal_id}")
        print(f"  preview: {claim.preview_sha256}")
        print(f"  model: {claim.old_model_sha256} -> {claim.new_model_sha256}")
    else:
        label = "PUBLISHED-WITH-DRIFT" if claim.published_with_drift else "RECORDED"
        print(f"{label} {claim.record_identity_sha256}")
        print(f"  model: {claim.old_model_sha256} -> {claim.new_model_sha256}")
        print(f"  conformance-exit: {claim.conformance_exit_code}")

def _evolve_publish_preview(
    workspace: Path,
    destination: Path,
    relative: str,
    data: bytes,
) -> None:
    from gnd.artifacts import ArtifactError, read_regular_file_bytes
    from gnd.safefs import InstallError, InstallPathError, LeafIdentity
    from gnd.safefs import atomic_write as _atomic_write

    try:
        existing = read_regular_file_bytes(
            workspace,
            relative,
            label="preview output",
        )
    except ArtifactError as error:
        cause: BaseException | None = error
        while cause is not None and not isinstance(cause, FileNotFoundError):
            cause = cause.__cause__
        if isinstance(cause, FileNotFoundError):
            existing = None
        else:
            raise _EvolutionCLIError(
                EXIT_IO,
                f"preview output could not be read through the workspace anchor: {error}",
            ) from error
    if existing is not None:
        if existing == data:
            return
        raise _EvolutionCLIError(
            EXIT_COLLISION,
            f"preview output {destination} already contains different owner bytes",
        )
    try:
        _atomic_write(
            workspace,
            relative,
            data,
            expected=LeafIdentity(kind="absent"),
        )
    except InstallPathError as error:
        raise _EvolutionCLIError(EXIT_IO, f"preview output path was refused: {error}") from error
    except InstallError as error:
        raise _EvolutionCLIError(
            EXIT_COLLISION, f"preview output changed before publication: {error}"
        ) from error
    except OSError as error:
        raise _EvolutionCLIError(
            EXIT_IO, f"preview output {destination} could not be published: {error}"
        ) from error

def _evolve_same_review_identity(reviewed: Any, staged: Any) -> bool:
    """Whether a staged accepted preview is the exact reviewed preview lineage."""

    # The shape report is advice (MG3, review R-F4): a reviewed preview with or
    # without it is the same review lineage, as the fresh/reviewed path admits.
    excluded = {"accepted_blast_radius_sha256", "preview_sha256", "shape_matches"}
    if reviewed.model_dump(mode="json", exclude=excluded) != staged.model_dump(
        mode="json", exclude=excluded
    ):
        return False
    return reviewed.accepted_blast_radius_sha256 in {
        None,
        staged.accepted_blast_radius_sha256,
    }

def _evolve_error_exit(error: Exception) -> int:
    from gnd.evolve import (
        EvolutionError,
        EvolutionIncludeError,
        EvolutionOperationsGatedError,
        EvolutionPolicyGapError,
        EvolutionPolicyRefusedError,
        EvolutionReadOnlyCompatibilityError,
    )
    from gnd.evolve.population_check import EvolutionPopulationError
    from gnd.safefs import InstallPathError

    if isinstance(error, _EvolutionCLIError):
        return error.exit_code
    if isinstance(error, EvolutionIncludeError):
        return 3
    # Before the generic EvolutionError arm, and by TYPE rather than by message
    # substring: the gate's refusal text names user-supplied element ids, and a
    # message-family match over those is how an id containing "stale " would
    # silently become exit 11.
    if isinstance(error, EvolutionOperationsGatedError):
        return EXIT_EVOLUTION_OPERATIONS_GATED
    # By type as well: the additive policy's refusal at apply names
    # user-supplied ids, and 3 is the band for a valid request refused by
    # policy (MG-D12).
    if isinstance(error, EvolutionPolicyRefusedError):
        return 3
    # By type (UG3): a locator kind the policy has no rule for fails closed.
    if isinstance(error, EvolutionPolicyGapError):
        return 3
    # By type: the population check's refusal carries its own band and a
    # fixed, value-free message (UG2, UG-R6).
    if isinstance(error, EvolutionPopulationError):
        return error.exit_code
    # Before the generic arm, and by TYPE for the same reason: a pending state
    # this tool can read but cannot finish is a collision with existing
    # evidence, not a malformed input (D-P3.5).
    if isinstance(error, EvolutionReadOnlyCompatibilityError):
        return EXIT_COLLISION
    if isinstance(error, EvolutionError):
        return _evolve_service_exit(error)
    if isinstance(error, InstallPathError):
        return EXIT_IO
    if isinstance(error, FileNotFoundError):
        return EXIT_NO_INPUT
    if isinstance(error, OSError):
        return EXIT_IO
    return EXIT_INTERNAL

def _evolve_policy_arguments(
    policy: str | None, populated: list[str] | None, check_population: str | None = None
) -> None:
    """``--populated`` and ``--check-population`` mean something only under a policy (3)."""

    if populated and policy is None:
        raise _EvolutionCLIError(3, "--populated requires --policy additive")


def _reviewed_population_sha256(reviewed: Any) -> str | None:
    check = getattr(reviewed, "population_check", None)
    return None if check is None else check.sha256


def _evolve_population_relative(workspace: Path, value: str | None) -> str | None:
    """The population path as given, made absolute lexically, or None without the option (UG2).

    No filesystem access here: containment, symlinks and existence are judged
    by the service's read, after every proposal refusal (UG2 spec §6.4, review R8).
    """

    if value is None:
        return None
    return os.path.abspath(value)


def _evolve_outcome_target(
    workspace_path: str, preview_path: str, operation_outcomes: bool, outcome_report: str | None
) -> tuple[Path, Path, str] | None:
    """Where a refused preview's outcome report goes (GO2): a workspace path the
    CLI confines as it confines ``--out``, never the preview path itself."""

    if outcome_report is None:
        return None
    if not operation_outcomes:
        raise _EvolutionCLIError(3, "--outcome-report requires --operation-outcomes")
    workspace = _evolve_workspace(workspace_path)
    target, relative = _evolve_workspace_path(
        workspace, outcome_report, label="outcome report output", required=False
    )
    preview, _preview_relative = _evolve_workspace_path(
        workspace, preview_path, label="preview output", required=False
    )
    if target == preview:
        raise _EvolutionCLIError(3, "--outcome-report must not be the preview output path")
    return workspace, target, relative


def _evolve_write_outcome_report(error: Exception, target: tuple[Path, Path, str] | None) -> None:
    """Write the outcome report of a refused preview (GO2), with the exit and
    message the refusal prints. A failure to write it is reported and changes
    neither the refusal nor its exit."""

    pending = getattr(error, "outcome_refusal", None)
    if target is None or pending is None:
        return
    workspace, path, relative = target
    try:
        report = pending.report(exit_code=_evolve_error_exit(error), message=str(error))
        _evolve_publish_preview(workspace, path, relative, _evolve_json_bytes(report))
    except Exception as write_error:  # noqa: BLE001 -- the refusal below is the result
        print(f"outcome report not written: {write_error}", file=sys.stderr)


def _evolve_fail(error: Exception, *, stage: str) -> int:
    exit_code = _evolve_error_exit(error)
    print(f"EVOLUTION {stage.upper()} REFUSED ({exit_code}): {error}", file=sys.stderr)
    return exit_code

def _evolve_finish_apply(service: Any, pending: Any, output_format: str) -> int:
    """Complete the published evolution inside the same ``apply`` invocation.

    R-02 (MODEL-02): ``run_conformance`` is reachable only from
    ``EvolutionService.finalize``, and ``apply``/``finalize`` are separate
    user-facing subcommands, so "stopped after apply" was an ordinary user state
    in which a model change was published with no downstream recheck. The staged
    two-phase *service* protocol is deliberately unchanged (04-05…04-07 locked
    the model CAS as the explicit commit point, with conformance following it
    without rollback and the record published last); the gap closes here, at the
    command boundary.

    The two claims stay two payloads — D-24 forbids presenting the publication
    claim and the conformance claim as one verdict — and the command's exit is
    finalize's raw aggregate conformance exit, so drift is a published model
    with a reported problem rather than a failed apply.
    """

    _evolve_emit_claim(pending, output_format, stage="apply")
    try:
        record = service.finalize(pending)
    except Exception as error:  # closed public exit mapping
        raise _EvolutionCLIError(
            _evolve_error_exit(error),
            "model CAS committed, but the chained finalization was refused; the model "
            "is published and its downstream recheck is incomplete — complete it with "
            f"`gnd evolve finalize`: {error}",
        ) from error
    _evolve_emit_claim(record, output_format, stage="finalize")
    return record.conformance_exit_code

def _evolve_previous_includes(workspace, model, relative, proposal, flags):
    if flags is None or flags == []:
        return None
    from gnd.artifacts import sha256_hex
    from gnd.evolve import EvolutionIncludeError
    from gnd.evolve._includes import guard_nested_repin, previous_bindings, provided_history
    from gnd.evolve.service import _include_input, _regular_bytes
    from gnd.model import parse_model_document

    raw = _regular_bytes(workspace, relative, label='model')
    if sha256_hex(raw) != proposal.expected_model_sha256:
        raise _EvolutionCLIError(EXIT_COLLISION, 'stale expected model identity before preview')
    document = _include_input(parse_model_document, raw, source=model)
    _include_input(guard_nested_repin, document, proposal.operations)
    paths = _include_input(previous_bindings, document, flags)
    _include_input(provided_history, proposal, {identifier: b'' for identifier in paths})
    snapshots = {}
    for identifier, path in paths.items():
        try:
            selected = Path(path) if Path(path).is_absolute() else workspace / path
            _, source = _evolve_workspace_path(workspace, str(selected), label='previous include', required=True)
        except _EvolutionCLIError as error:
            raise EvolutionIncludeError(str(error)) from error
        snapshots[identifier] = _include_input(_regular_bytes, workspace, source, label='previous include')
    return snapshots


def _cmd_evolve_preview(
    model_path: str,
    proposal_path: str,
    workspace_path: str,
    records_path: str,
    preview_path: str,
    output_format: str,
    *,
    policy: str | None = None,
    populated: list[str] | None = None,
    shape_report: bool = False,
    kind_report: bool = False,
    seed_model: str | None = None,
    seed_sha256: str | None = None,
    check_population: str | None = None,
    sample_documents: tuple[str, ...] = (),
    previous_include: list[str] | None = None,
    operation_outcomes: bool = False,
    outcome_report: str | None = None,
) -> int:
    """Validate one proposal through ``EvolutionService.preview`` and publish its claim.

    Under ``--policy additive`` the preview is published even when the policy
    refuses operations, so the issues are reviewable; the exit is then 3.

    With ``--operation-outcomes`` (GO2) the preview names an outcome per
    operation; a refused preview writes the outcome report to
    ``--outcome-report`` and exits exactly as without it.
    """

    from gnd.evolve import EvolutionIncludeAnalysis, EvolutionService, read_evolution_proposal

    report_target = None
    try:
        _evolve_policy_arguments(policy, populated, check_population)
        if sample_documents and policy is None:
            raise _EvolutionCLIError(3, "--sample-document requires --policy additive")
        report_target = _evolve_outcome_target(workspace_path, preview_path, operation_outcomes, outcome_report)
        workspace = _evolve_workspace(workspace_path)
        model, _model_relative = _evolve_workspace_path(
            workspace, model_path, label="model", required=True
        )
        population_relative = _evolve_population_relative(workspace, check_population)
        proposal_file, proposal_relative = _evolve_workspace_path(
            workspace, proposal_path, label="proposal", required=True
        )
        preview_file, preview_relative = _evolve_workspace_path(
            workspace, preview_path, label="preview output", required=False
        )
        records = _evolve_records_root(records_path)
        proposal = read_evolution_proposal(
            proposal_file,
            anchor=workspace,
            relative=proposal_relative,
        )
        _evolve_validate_proposal_roots(proposal)
        service = EvolutionService(
            model_path=model,
            evidence_root=records,
            allowed_project_root=workspace,
            sample_documents=tuple(os.path.abspath(path) for path in sample_documents),
        )
        seed = None
        if seed_model is not None or seed_sha256 is not None:
            if not kind_report or seed_model is None or seed_sha256 is None:
                raise _EvolutionCLIError(64, "--seed-model and --seed-sha256 require each other and --kind-report")
            from gnd.artifacts import is_sha256_hex
            from gnd.evolve.models import SeedLocator

            if not is_sha256_hex(seed_sha256):
                raise _EvolutionCLIError(3, "invalid seed model digest")
            _, relative = _evolve_workspace_path(workspace, str(workspace / seed_model),
                                                  label="seed model", required=True)
            outputs = (model, preview_file) if report_target is None else (model, preview_file, report_target[1])
            seed = service.seed_snapshot(SeedLocator(path=relative, sha256=seed_sha256), outputs)
        history = _evolve_previous_includes(workspace, model, _model_relative, proposal, previous_include)
        try:
            preview = service.preview(
                proposal, policy=policy, populated=populated or (), shape_report=shape_report, kind_report=kind_report, seed=seed,
                check_population=population_relative, previous_includes=history,
                operation_outcomes=operation_outcomes,
            )
        except EvolutionIncludeAnalysis as error:
            from gnd.evolve._includes import exclude_input_outputs
            from gnd.evolve.service import _include_input

            outputs = (preview_file,) if report_target is None else (preview_file, report_target[1])
            _include_input(exclude_input_outputs, model, error.inputs, outputs)
            from gnd.evolve.service import _include_claim_cap
            from gnd.verbalize import line_text

            rendered = _evolve_json_bytes(error.radius)
            _include_claim_cap(rendered)
            _evolve_publish_preview(workspace, preview_file, preview_relative, rendered)
            _evolve_write_outcome_report(error, report_target)
            if output_format == 'json':
                print(rendered.decode('utf-8'), end='')
            else:
                print(str(error))
                for entry in error.radius.entries:
                    print(line_text(entry.reference))
            return 3
        rendered = _evolve_json_bytes(preview)
        if preview.before_includes is not None:
            from gnd.evolve._includes import exclude_input_outputs
            from gnd.evolve.service import _include_claim_cap, _include_input

            _include_input(exclude_input_outputs, model,
                           (*preview.before_includes, *preview.candidate_includes), (preview_file,))
            _include_claim_cap(rendered)
        _evolve_publish_preview(workspace, preview_file, preview_relative, rendered)
        _evolve_emit_claim(preview, output_format, stage="preview")
        if preview.policy_issues:
            print(
                f"EVOLUTION PREVIEW REFUSED (3): {policy} policy refused "
                f"{len(preview.policy_issues)} operation(s); see policy_issues in {preview_file}",
                file=sys.stderr,
            )
            return 3
        return 0
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        _evolve_write_outcome_report(error, report_target)
        return _evolve_fail(error, stage="preview")

def _cmd_evolve_summary(
    round_file: str,
    *,
    proposal: str | None = None,
    preview: str | None = None,
    outcome_report: str | None = None,
    record: str | None = None,
) -> int:
    """GO5 (#227): print one round summary; see the evolution contract, "Round summary"."""
    from gnd.evolve import (
        EvolutionError,
        read_evolution_outcome_report,
        read_evolution_preview,
        read_evolution_proposal,
        read_evolution_record,
    )
    from gnd.evolve.summary import RoundFileError, read_round_file, round_summary

    try:
        summary = round_summary(
            read_round_file(round_file),
            proposal=None if proposal is None else read_evolution_proposal(proposal),
            preview=None if preview is None else read_evolution_preview(preview),
            report=None if outcome_report is None else read_evolution_outcome_report(outcome_report),
            record=None if record is None else read_evolution_record(record),
        )
    except (RoundFileError, EvolutionError) as error:
        print(f"EVOLUTION SUMMARY REFUSED (3): {error}", file=sys.stderr)
        return 3
    sys.stdout.write(_evolve_json_bytes(summary).decode("utf-8"))
    return 0


def _cmd_evolve_apply(
    model_path: str,
    proposal_path: str,
    preview_path: str,
    workspace_path: str,
    records_path: str,
    output_format: str,
    *,
    policy: str | None = None,
    populated: list[str] | None = None,
    check_population: str | None = None,
    sample_documents: tuple[str, ...] = (),
) -> int:
    """Revalidate an exact preview, publish the model CAS, and complete it.

    One command, one whole operation (R-02): ``EvolutionService.apply`` then
    ``EvolutionService.finalize`` in the same process, returning finalize's raw
    aggregate conformance exit.
    """

    from gnd.evolve import EvolutionPreview, EvolutionService, read_evolution_proposal

    try:
        _evolve_policy_arguments(policy, populated, check_population)
        if sample_documents and policy is None:
            raise _EvolutionCLIError(3, "--sample-document requires --policy additive")
        populated_args = tuple(sorted(set(populated or ())))
        workspace = _evolve_workspace(workspace_path)
        model, model_relative = _evolve_workspace_path(
            workspace, model_path, label="model", required=True
        )
        proposal_file, proposal_relative = _evolve_workspace_path(
            workspace, proposal_path, label="proposal", required=True
        )
        preview_file, preview_relative = _evolve_workspace_path(
            workspace, preview_path, label="preview", required=True
        )
        records = _evolve_records_root(records_path)
        proposal = read_evolution_proposal(
            proposal_file,
            anchor=workspace,
            relative=proposal_relative,
        )
        _evolve_validate_proposal_roots(proposal)
        reviewed = _evolve_read_claim(
            preview_file,
            EvolutionPreview,
            label="preview",
            anchor=workspace,
            relative=preview_relative,
        )
        if reviewed.proposal != proposal:
            raise _EvolutionCLIError(
                EXIT_COLLISION,
                "reviewed preview belongs to a different explicit proposal identity",
            )
        # Before the retry branch and before the fresh/reviewed equality: the
        # additive guarantee holds only when apply repeats the preview's
        # policy, and the retry branch never rebuilds a preview (MG2, r2-A).
        if reviewed.policy != policy:
            raise _EvolutionCLIError(
                3,
                "--policy differs from the reviewed preview: "
                f"preview {reviewed.policy or 'none'}, apply {policy or 'none'}",
            )
        if policy is not None and (reviewed.populated_args or ()) != populated_args:
            raise _EvolutionCLIError(
                3,
                "--populated differs from the reviewed preview: "
                f"preview {list(reviewed.populated_args or ())}, apply {list(populated_args)}",
            )
        if (reviewed.population_check is None) != (check_population is None):
            raise _EvolutionCLIError(
                3,
                "--check-population differs from the reviewed preview: "
                f"preview {'with' if reviewed.population_check is not None else 'without'}, "
                f"apply {'with' if check_population is not None else 'without'}",
            )
        population_relative = _evolve_population_relative(workspace, check_population)
        service = EvolutionService(
            model_path=model,
            evidence_root=records,
            allowed_project_root=workspace,
            sample_documents=tuple(os.path.abspath(path) for path in sample_documents),
        )
        # Ahead of the branch split, not inside ``service.preview``: the
        # candidate-already-live retry branch below never calls ``preview``, and
        # it is exactly the branch a user reaches after an interrupted apply.
        # Installing the check only in ``preview`` would leave that branch
        # outside the guarantee. The proposal that owns the pending state is
        # exempt inside the service, so completing it stays possible.
        service.refuse_inherited_pending_finalization(proposal.proposal_id)
        try:
            from gnd.artifacts import read_regular_file_bytes

            live_model = read_regular_file_bytes(
                workspace,
                model_relative,
                label="model",
            )
        except Exception as error:
            raise _EvolutionCLIError(
                EXIT_IO, f"model {model} could not be read before apply: {error}"
            ) from error
        if live_model == reviewed.candidate_model.text.encode(reviewed.candidate_model.encoding):
            staged_path = records / reviewed.proposal.proposal_id / "preview.json"
            staged_file, staged_relative = _evolve_rooted_path(
                records,
                str(staged_path),
                root_label="records root",
                label="staged preview",
                required=True,
            )
            staged = _evolve_read_claim(
                staged_file,
                EvolutionPreview,
                label="staged preview",
                anchor=records,
                relative=staged_relative,
            )
            if not _evolve_same_review_identity(reviewed, staged):
                raise _EvolutionCLIError(
                    EXIT_COLLISION,
                    "staged accepted preview differs from the reviewed preview identity",
                )
            pending = service.apply(staged, check_population=population_relative)
            return _evolve_finish_apply(service, pending, output_format)
        # The shape report is advice with no apply option (MG3 D6): the fresh
        # preview carries it exactly when the reviewed one does, so the
        # equality below still binds every reviewed byte.
        kind_options = ({"kind_report": True, "kind_limit": reviewed.kind_report.limit,
                         "kind_version": reviewed.kind_report.version}
                        if reviewed.kind_report is not None else {})
        reuse = getattr(reviewed.kind_report, "seed_reuse", None)
        if reuse and reuse.seed:
            kind_options["seed"] = service.seed_snapshot(reuse.seed, (model,))
        shape_report = reviewed.shape_matches is not None
        from gnd.evolve._includes import historical_bytes
        from gnd.evolve.service import _include_input

        history = (_include_input(historical_bytes, proposal, reviewed.before_includes)
                   if reviewed.before_includes is not None else None)
        fresh = service.preview(
            proposal,
            policy=policy,
            populated=populated_args,
            shape_report=shape_report, **kind_options,
            report_collisions=reviewed.reading_collisions is not None,
            check_population=population_relative,
            expected_population_sha256=_reviewed_population_sha256(reviewed),
            previous_includes=history,
            operation_outcomes=reviewed.operation_outcomes is not None,
        )
        if reviewed != fresh:
            raise _EvolutionCLIError(
                EXIT_COLLISION,
                "reviewed preview is stale or belongs to a different proposal/model identity",
            )
        accepted = fresh
        if fresh.breaking:
            print(
                "Enter the exact reviewed blast radius report_sha256 to apply:",
                file=sys.stderr,
            )
            try:
                accepted_digest = input().strip()
            except EOFError as error:
                raise _EvolutionCLIError(
                    EXIT_COLLISION, "breaking evolution requires exact blast radius acceptance"
                ) from error
            accepted = service.preview(
                proposal,
                accepted_blast_radius_sha256=accepted_digest,
                policy=policy,
                populated=populated_args,
                shape_report=shape_report, **kind_options,
                report_collisions=reviewed.reading_collisions is not None,
                check_population=population_relative,
                expected_population_sha256=_reviewed_population_sha256(reviewed),
            previous_includes=history,
            )
        pending = service.apply(accepted, check_population=population_relative)
        return _evolve_finish_apply(service, pending, output_format)
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _evolve_fail(error, stage="apply")

def _cmd_evolve_finalize(
    model_path: str,
    pending_path: str,
    workspace_path: str,
    records_path: str,
    output_format: str,
) -> int:
    """Complete one pending identity through ``EvolutionService.finalize``."""

    from gnd.evolve import EvolutionFinalizationState, EvolutionService

    try:
        workspace = _evolve_workspace(workspace_path)
        model, _model_relative = _evolve_workspace_path(
            workspace, model_path, label="model", required=True
        )
        records = _evolve_records_root(records_path)
        pending_file, pending_relative = _evolve_rooted_path(
            records,
            pending_path,
            root_label="records root",
            label="pending state",
            required=True,
        )
        pending = _evolve_read_claim(
            pending_file,
            EvolutionFinalizationState,
            label="pending state",
            anchor=records,
            relative=pending_relative,
        )
        service = EvolutionService(
            model_path=model,
            evidence_root=records,
            allowed_project_root=workspace,
        )
        record = service.finalize(pending)
        _evolve_emit_claim(record, output_format, stage="finalize")
        return record.conformance_exit_code
    except Exception as error:  # noqa: BLE001 -- preserve predecessor refusal contract
        return _evolve_fail(error, stage="finalize")

_EvolutionCLIError.__module__ = "gnd.cli"
_evolve_reject_unsafe_spelling.__module__ = "gnd.cli"
_evolve_absolute_path.__module__ = "gnd.cli"
_evolve_reject_existing_symlinks.__module__ = "gnd.cli"
_evolve_workspace.__module__ = "gnd.cli"
_evolve_rooted_path.__module__ = "gnd.cli"
_evolve_workspace_path.__module__ = "gnd.cli"
_evolve_records_root.__module__ = "gnd.cli"
_evolve_read_claim.__module__ = "gnd.cli"
_evolve_validate_proposal_roots.__module__ = "gnd.cli"
_evolve_service_exit.__module__ = "gnd.cli"
_evolve_json_bytes.__module__ = "gnd.cli"
_evolve_emit_claim.__module__ = "gnd.cli"
_evolve_publish_preview.__module__ = "gnd.cli"
_evolve_same_review_identity.__module__ = "gnd.cli"
_evolve_error_exit.__module__ = "gnd.cli"
_evolve_fail.__module__ = "gnd.cli"
_evolve_finish_apply.__module__ = "gnd.cli"
_cmd_evolve_preview.__module__ = "gnd.cli"
_cmd_evolve_apply.__module__ = "gnd.cli"
_cmd_evolve_finalize.__module__ = "gnd.cli"
