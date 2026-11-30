"""The two outputs of ``gnd discover``: the evolve proposal and the report (IK4 §6).

The report is ``gnd-discover/1`` (``src/gnd/discover.schema.json``, closed); every
key is always present. The proposal is an ordinary schema-3 evolve proposal of
ADD constraint operations, built with evolve's own replay so the candidate it
carries is exactly what ``gnd evolve preview`` will recompute.
"""

from __future__ import annotations

import hashlib
import io
import json
from datetime import datetime
from pathlib import Path
from typing import Any

from ruamel.yaml import YAML

from gnd.discover.candidates import Candidate
from gnd.evolve.models import (
    CommittedText,
    ConstraintLocator,
    EvolutionOperation,
    EvolutionOperationAudit,
    EvolutionOperationKind,
    EvolutionProposal,
)
from gnd.evolve.service import _apply_declared_operations

REPORT_SCHEMA_VERSION = "gnd-discover/1"
INDUCER = "gnd-discover"


def canonical_bytes(document: Any) -> bytes:
    return (json.dumps(document, indent=2, sort_keys=True, ensure_ascii=False, allow_nan=False)
            + "\n").encode("utf-8")


def induced(candidate: Candidate, *, version: str, digest: str, ref: str) -> dict[str, Any]:
    """The candidate as an induced, proposed, deontic constraint (IK2 envelope)."""
    subjects = candidate.subjects
    assert subjects is not None and subjects.count > 0
    induction = {
        "inducer": {"name": INDUCER, "version": version},
        "method": INDUCER,
        "manifest_sha256": digest,
        "examples": list(subjects.examples),
        "support": {"numerator": subjects.count - subjects.violations,
                    "denominator": subjects.count},
        "counterexamples": list(subjects.counterexamples),
        "evidence": [{"ref": ref, "sha256": digest}],
    }
    return {**candidate.core, "source": "induced", "status": "proposed", "modality": "deontic",
            "provenance": {"induction": induction}}


def operations(constraints: list[tuple[Candidate, dict[str, Any]]], *, included_hosts=frozenset()) -> tuple[EvolutionOperation, ...]:
    return add_operations([(candidate.host, constraint) for candidate, constraint in constraints],
                          included_hosts=included_hosts)


def add_operations(
    constraints: list[tuple[str | None, dict[str, Any]]], *, prefix: str = "discover",
    included_hosts=frozenset()
) -> tuple[EvolutionOperation, ...]:
    """One ADD operation per (host fact type or None for the top level, constraint).

    Shared by ``gnd discover`` and ``gnd import ilp-rules`` (IK5), so both
    proposals go through one builder and evolve's one replay."""
    result = []
    for number, (host, constraint) in enumerate(constraints):
        locator = (
            ConstraintLocator(host="included_fact_type" if host in included_hosts else "fact_type",
                              host_id=host, family=constraint["type"])
            if host is not None
            else ConstraintLocator(host="model", family=constraint["type"])
        )
        result.append(
            EvolutionOperation(
                operation_id=f"{prefix}-{number:04d}",
                kind=EvolutionOperationKind.ADD,
                locator=locator,
                after=constraint,
            )
        )
    return tuple(result)


def candidate_document(before: dict[str, Any], ops: tuple[EvolutionOperation, ...]) -> dict[str, Any]:
    return _apply_declared_operations(before, ops)


def _kept(character: str) -> str:
    """``character`` as YAML keeps it inside a double-quoted JSON string."""
    if character == " " or character.isprintable():
        return character
    code = ord(character)
    return f"\\u{code:04x}" if code < 0x10000 else f"\\U{code:08x}"


def candidate_text(document: dict[str, Any]) -> str:
    """JSON is a YAML subset; the shipped proposal fixtures carry the same form.

    A valid YAML model may hold values JSON cannot spell, such as an unquoted
    date; such a document is written as block YAML instead, which evolve parses
    back to the same values its replay produces (review R7).

    A character YAML does not keep raw (a control, NEL, DEL, a line separator,
    a byte-order mark) is written as an escape, so evolve reads the constant
    discover checked (IK5-Q4)."""
    try:
        text = json.dumps(document, ensure_ascii=False, separators=(",", ":"), allow_nan=False)
        return "".join(_kept(character) for character in text) + "\n"
    except (TypeError, ValueError):
        # ValueError: a non-finite float, which YAML spells .inf or .nan (IKE-Q1).
        stream = io.StringIO()
        yaml = YAML(typ="safe")
        yaml.default_flow_style = False
        yaml.width = 4096
        # The emitter writes NEL and line separators raw, which its reader then
        # folds; ASCII-only output escapes them (IK5-Q4).
        yaml.allow_unicode = False
        # No anchors: an aliased node would load as an anchored scalar subclass,
        # which the model loader rightly refuses for exact integers.
        yaml.representer.ignore_aliases = lambda *_: True
        yaml.dump(document, stream)
        return stream.getvalue()


def proposal(
    *,
    model_bytes: bytes,
    document: dict[str, Any],
    ops: tuple[EvolutionOperation, ...],
    actor: str,
    requested_at: datetime,
    population_name: str = "",
    origin: str = "gnd discover",
    prefix: str = "discover",
    rationale: str | None = None,
) -> EvolutionProposal:
    text = candidate_text(document)
    digest = hashlib.sha256(text.encode("utf-8")).hexdigest()
    if rationale is None:
        rationale = f"gnd discover: {len(ops)} candidate constraints observed in {population_name}"
    return EvolutionProposal(
        proposal_id=f"{prefix}-{digest[:16]}",
        expected_model_sha256=hashlib.sha256(model_bytes).hexdigest(),
        candidate_model=CommittedText.from_text(text, media_type="application/yaml"),
        operations=ops,
        rationale=rationale,
        audit=EvolutionOperationAudit(
            actor_id=actor, origin=origin, requested_at=requested_at
        ),
    )


def write(path: Path, data: bytes) -> None:
    """Write one output; a symbolic link at ``path`` is refused, never followed."""
    if path.is_symlink():
        raise PermissionError(f"refusing to write through symbolic link {path}")
    path.write_bytes(data)


def render_text(report: dict[str, Any]) -> str:
    lines = [
        "GND DISCOVER",
        f"MODEL {report['model']['path']}",
        f"POPULATION {report['population']['path']}",
        f"EMITTED {len(report['emitted'])}",
    ]
    lines.extend(f"  {row['ref']} {row['family']} support={row['support']['numerator']}"
                 for row in report["emitted"])
    lines.append(f"NEAR MISSES {len(report['near_misses'])}")
    lines.extend(
        f"  {row['family']} violations={row['violations']}/{row['subjects']}"
        for row in report["near_misses"]
    )
    lines.append("REJECTED " + " ".join(f"{k}={v}" for k, v in report["rejected"].items()))
    lines.append("SUPPRESSED " + " ".join(f"{k}={v}" for k, v in report["suppressed"].items() if v))
    if "fact_type_proposals" in report:
        family = report["fact_type_proposals"]
        lines.append(f"FACT TYPES {len(family['proposed'])}")
        lines.extend(f"  {row['fact_type']} support={row['support']['numerator']}" for row in family["proposed"])
        lines.extend(f"  shape of {row['existing']}" for row in family["shape_matches"])
    if "numeric_join" in report:
        numeric = report["numeric_join"]
        detail = numeric.get("reason") or f"support={numeric['support']} templates={len(numeric['templates'])}"
        lines.append(f"NUMERIC JOIN {numeric['status']} {detail}")
    if "solver" in report:
        solver = report["solver"]
        lines.append(f"SOLVER {solver['backend']}")
        if "completion" in solver:
            completion = solver["completion"]
            lines.append(f"COMPLETION {completion['status']} {completion.get('reason', '')}".rstrip())
            for fit in completion["alternatives"]:
                lines.append(f"  {fit['base']} + {fit['fee']} when {fit['role']} = {fit['equals']!r}")
        if "question" in solver:
            question = solver["question"]
            lines.append(f"HYPOTHETICAL {question['status']} {question.get('reason', '')}".rstrip())
            if "facts" in question:
                lines.append(json.dumps(question["facts"], ensure_ascii=False, sort_keys=True))
        if "audit" in solver:
            for group in solver["audit"]["groups"]:
                lines.append(f"RULE AUDIT {group['object_type']} {group['status']}")
                if group.get("core"):
                    lines.append("  conflict " + ", ".join(group["core"]))
                for row in group.get("rules", []):
                    lines.append(f"  {row['left']} {row['rule']} {row['right']} {row['status']}")
                    if row.get("core"):
                        lines.append("    " + ", ".join(row["core"]))
    if "joined_rules" in report:
        joined = report["joined_rules"]
        lines.append(f"GUARDED JOIN {joined['reason'] or 'compared=' + str(joined['compared'])}")
    lines.append(f"WORK total={report['work']['total']}")
    lines.append(f"PROPOSAL {report['proposal'] or '(none)'}")
    return "\n".join(lines) + "\n"
