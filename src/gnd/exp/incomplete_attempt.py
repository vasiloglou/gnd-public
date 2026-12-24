"""Read a retained session without mistaking its best attempt for a success.

Experimental. ``docs/reference/python-api.md`` owns the contract. The evidence
is replayed with the session runner's own validation before anything is
reported, and nothing is written.
"""

from __future__ import annotations

import stat
from pathlib import Path
from typing import Any

from gnd import disclosure, input_policy
from gnd.exp.repair_hints import HintError, build_hints
from gnd.exp.session_contract import read_session_contract_with_digest
from gnd.exp.session_eval import case_decision, contract_accepts
from gnd.exp.session_records import AttemptRecord, SessionOutcome, SessionResult
from gnd.exp.session_replay import _model, _read, reconstruct
from gnd.exp.session_store import SessionStore


class RunRefused(ValueError):
    """The retained run cannot be described."""


def describe_run(experiment_root: str | Path, run_id: str) -> dict[str, Any]:
    """Describe a version 7 or 8 session: its end, best attempt and unmet rules.

    ``accepted`` is true only when the terminal result says so and the replayed
    evidence agrees. For the operator: hints for transition cases are included.
    """
    if disclosure.resolve() == "customer":
        raise disclosure.DisclosureRefused("a run description is refused in customer disclosure mode")
    root = Path(experiment_root)
    run = _existing_run(root, run_id)
    try:
        return _describe(root, run, run_id)
    except RunRefused:
        raise
    except Exception as error:  # damaged evidence can fail anywhere in the replay
        # A validation error can quote the input it refused, so only its type is named.
        reason = str(error) if type(error) in (ValueError, HintError) else type(error).__name__
        raise RunRefused(f"the retained evidence was refused: {reason}") from error


def _existing_run(root: Path, run_id: str) -> Path:
    """The run's directory. Checked first, because the store creates missing ones."""
    if type(run_id) is not str or run_id in ("", ".", "..") or Path(run_id).name != run_id:
        raise RunRefused("the run ID is not a directory name")
    run = root / "runs" / run_id
    for path in (run, run / "attempts", run / "launches", run / ".staging"):
        try:
            mode = path.lstat().st_mode
        except (OSError, ValueError):
            raise RunRefused("there is no such run, or it is incomplete") from None
        if not stat.S_ISDIR(mode):
            raise RunRefused("a run directory is not a real directory")
    return run


def _describe(root: Path, run: Path, run_id: str) -> dict[str, Any]:
    contract, contract_sha256 = read_session_contract_with_digest(
        root / "session.contract.json", experiment_root=root, experiment_id=root.name
    )
    if not contract.profile.patch:
        raise RunRefused("only session contracts 7 and 8 can be described")
    store = SessionStore(
        run, run_id=run_id, contract_id=contract.experiment_id, portable_media=contract.portable_media
    )
    state = reconstruct(store, contract, allow_terminal=True)
    best, identity = store.best_record(), store.best_identity()
    attempts = state.next_attempt_index - 1
    met = best is not None and contract_accepts(contract, best.evaluation)
    result = None
    if (run / "result.json").exists():
        result = SessionResult.model_validate_json(_read(run, "result.json"))
        accepted = result.disposition is SessionOutcome.accepted
        observed = None if identity is None else (
            identity.attempt_index, identity.attempt_manifest_sha256, identity.candidate_sha256
        )
        named = None if result.best_attempt is None else (
            result.best_attempt, result.best_attempt_manifest_sha256, result.best_candidate_sha256
        )
        if (
            result.run_id != run_id
            or result.contract_sha256 != contract_sha256
            or result.attempt_count != attempts
            or observed != named
            or accepted != met
        ):
            raise RunRefused("the terminal result does not agree with the replayed attempts")
    return {
        "run_id": run_id,
        "disposition": None if result is None else result.disposition.value,
        "terminal_reason": None if result is None else result.terminal_reason,
        "accepted": result is not None and met,
        "attempts": attempts,
        "best_attempt": None if best is None else {
            "attempt": identity.attempt_index,
            "candidate_sha256": identity.candidate_sha256,
            "cases": _cases(root, run, contract, best),
        },
    }


def _cases(root: Path, run: Path, contract: Any, best: AttemptRecord) -> list[dict[str, Any]]:
    declared = {case.case_id: case for case in contract.cases}
    outcomes = {row.case_id: row for row in best.evaluation.results}
    payloads = {leaf.case_id: leaf.path for leaf in best.raw_verifier_payloads}
    rows = []
    for case_id in sorted(declared):
        case = declared[case_id]
        hints = None
        if case.verify is not None and case_id in payloads:
            model, _references = _model(case, root)
            raw = _read(run / "attempts" / f"{best.attempt_index:04d}", payloads[case_id])
            hints = build_hints(input_policy.loads(raw), model, audience="operator")
        outcome = outcomes.get(case_id)
        decision = None if outcome is None else case_decision(case, outcome)
        rows.append({
            "case_id": case_id,
            "role": case.role.value,
            "accepted": decision is not None and decision.accepted,
            "payload_exit": None if outcome is None else outcome.payload_exit,
            # A check can pass while the contract asks for more than it checks.
            "missing_facts": [] if decision is None else [
                {"fact_type": gap.fact_type, "required": gap.required, "observed": gap.observed}
                for gap in decision.coverage_gaps
            ],
            "unmet_operations": [] if decision is None else [
                {"kind": gap.kind, "operation": gap.operation_id} for gap in decision.walk_floor_gaps
            ],
            "hints": hints,
        })
    return rows


__all__ = ["RunRefused", "describe_run"]
