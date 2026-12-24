"""Repair hints: what a failed check says, tied to the policy text it came from.

Experimental. ``docs/reference/python-api.md`` owns the contract. A hint holds
text the model's author wrote and positions, never a population value: this
module does not read ``message``, ``offending_facts``, ``value``, ``bindings``
or a finding's ``locator`` text beyond an exact match with a declared one.
"""

from __future__ import annotations

from collections import Counter
from collections.abc import Iterable, Iterator, Mapping, Sequence
from dataclasses import dataclass
from graphlib import CycleError, TopologicalSorter
from typing import Any, Literal

from gnd import disclosure
from gnd.address import constraint_address, declared_constraint_address, derivation_address
from gnd.artifacts import canonical_json_bytes, sha256_hex
from gnd.branches import REGISTRY
from gnd.compiled_obligations import compiled_entries
from gnd.documents import Model, structured_derivation_ids
from gnd.exp.session_eval import _wire_band
from gnd.model_index import ModelIndex
from gnd.transition import operations_digest
from gnd.values import model_identity_matches

FORMAT = "gnd-repair-hints/1"
Audience = Literal["candidate", "operator"]

_VIOLATED = frozenset({"fail", "warning"})
_SETTLED = frozenset({"pass", "vacuous"})
_EXIT_CODES = frozenset({0, 1, 2, 3, 4, 70})
_REFUSED = frozenset({3, 70})
_RULE_KINDS = {"precondition": "preconditions", "dynamic-rule": "dynamic_rules"}
_EFFECT_KINDS = frozenset(
    {"create-freshness", "retract-target", "assert-redundant", "intermediate-unloadable"}
)
_DIRECTIONS = frozenset({"undeclared-assert", "undeclared-retract"})
_MODALITIES = frozenset({"alethic", "deontic"})
_WALK_PARTS = ("pre_snapshot", "pre_snapshot_verdicts", "steps", "frame_verdicts", "post_snapshot")


def _registered_reasons() -> dict[str, frozenset[str]]:
    """The checker's reasons by what they are about: a rule, a derivation or a walk finding."""
    found: dict[str, set[str]] = {}
    about = {"snapshot": "constraint", "applicability": "constraint", "derivation": "derivation"}
    for row in REGISTRY:
        if row.reason_code is not None and (row.surface in about or row.surface == "transition"):
            found.setdefault(about.get(row.surface, row.family), set()).add(row.reason_code)
    return {name: frozenset(reasons) for name, reasons in found.items()}


_REASONS = _registered_reasons()


class HintError(ValueError):
    """The report cannot be turned into hints; the message carries no value."""


@dataclass(frozen=True)
class _Origin:
    """Where a finding comes from in the model, in model order."""

    order: tuple[int, ...]
    key: str
    basis: Literal["rule", "operation", "derivation", "none"]
    kind: str
    rule: str | None = None
    declared: Mapping[str, Any] | None = None
    owner: str = "candidate"
    reasons: frozenset[str] = frozenset()


class _Origins:
    """Every place a finding can point to, built once per report."""

    def __init__(self, model: Model):
        index = ModelIndex.for_model(model)
        self.constraints: dict[str, _Origin] = {}
        self.by_id: dict[str, list[_Origin]] = {}
        for order, (ref, row, _fact) in enumerate(index.iter_constraints_shared()):
            identifier = row.get("id")
            origin = _Origin(
                (0, order), declared_constraint_address(ref, row)[0], "rule", str(row.get("type")),
                None if identifier is None else str(identifier), row, row.get("owner", "candidate"),
                _REASONS["constraint"],
            )
            self.constraints[ref] = origin
            if origin.rule is not None:
                self.by_id.setdefault(origin.rule, []).append(origin)
        self.fact_order = {
            str(row["id"]): order for order, row in enumerate(index.iter_fact_types_shared())
        }
        self.structured = bool(structured_derivation_ids(model))
        self.derivations = {
            derivation_address(name): order for name, order in self.fact_order.items()
        }
        self.operations = {
            str(row["id"]): (order, row) for order, row in enumerate(model.operations or [])
        }
        self.rules: dict[tuple[str, str, str], list[_Origin]] = {}
        for operation, (position, declared) in self.operations.items():
            for rank, (kind, section) in enumerate(_RULE_KINDS.items()):
                for order, row in enumerate(declared.get(section) or []):
                    identifier = str(row.get("id"))
                    self.rules.setdefault((operation, kind, identifier), []).append(_Origin(
                        (1, position, rank, order), f"operation:{operation}/{kind}:{identifier}",
                        "rule", kind, identifier, row, reasons=_REASONS[kind],
                    ))
        self.compiled = {
            str(entry["locator"]): (str(operation["id"]), str(entry["obligation"]))
            for operation, entry in compiled_entries(model)
        }

    def constraint(self, row: Mapping[str, Any]) -> _Origin:
        origin = self.constraints.get(_text(row, "constraint_ref"))
        if origin is None:
            raise HintError("a finding names a constraint the model does not have")
        return origin

    def derivation(self, row: Mapping[str, Any]) -> _Origin:
        reference = _text(row, "derivation_ref")
        order = self.derivations.get(reference)
        if order is None:
            raise HintError("a finding names a derivation the model does not have")
        return _Origin((2, order), reference, "derivation", "derivation", reasons=_REASONS["derivation"])

    def rule(self, operation: str, kind: str, identifier: str) -> _Origin:
        found = self.rules.get((operation, kind, identifier), [])
        if len(found) != 1:
            raise HintError(f"a finding names a {kind} the operation does not declare once")
        return found[0]

    def effect(self, operation: str, kind: str, fact_type: str | None) -> _Origin:
        position, declared = self.operations[operation]
        suffix = "" if fact_type is None else f":{fact_type}"
        return _Origin(
            (1, position, len(_RULE_KINDS), sorted(_EFFECT_KINDS).index(kind),
             -1 if fact_type is None else self.fact_order[fact_type]),
            f"operation:{operation}/{kind}{suffix}", "operation", kind, None, declared,
            reasons=_REASONS.get(kind, frozenset()),
        )


def _text(row: Mapping[str, Any], name: str) -> str:
    value = row.get(name)
    if type(value) is not str:
        raise HintError(f"a finding has no text in {name!r}")
    return value


def _rows(
    container: Mapping[str, Any], name: str, *, may_be_null: bool = False
) -> list[Mapping[str, Any]]:
    """The findings under ``name``. A missing list must not read as an empty one."""
    value = container.get(name)
    if value is None and may_be_null:
        return []
    if type(value) is not list or any(type(row) is not dict for row in value):
        raise HintError(f"report member {name!r} is not a list of objects")
    return value


def _walk_findings(
    walk: Mapping[str, Any], origins: _Origins, *, computed: bool
) -> Iterator[tuple[_Origin, Mapping[str, Any], dict[str, Any]]]:
    def snapshot(name: str, holder: Mapping[str, Any], where: dict[str, Any]):
        value = holder.get(name)
        if type(value) is not dict:
            raise HintError(f"report member {name!r} is not an object")
        yield from _snapshot_findings(value, origins, where)

    if any(name not in walk for name in _WALK_PARTS):
        raise HintError("the walk lacks a part of its report")
    yield from snapshot("pre_snapshot", walk, {"family": "pre_snapshot"})
    for row in _rows(walk, "pre_snapshot_verdicts"):
        yield _step_origin(row, origins, None), row, {"family": "pre_snapshot"}
    steps = _rows(walk, "steps")
    for step in steps:
        number, operation = step.get("index"), _text(step, "operation")
        if type(number) is not int or number < 1:
            raise HintError("a step has no number")
        if operation not in origins.operations:
            raise HintError("a step names an operation the model does not have")
        where = {"step": number, "operation": operation}
        for row in _rows(step, "verdicts"):
            yield _step_origin(row, origins, operation), row, {"family": "step", **where}
        yield from snapshot("intermediate", step, {"family": "after_step", **where})
    # A computed final state has no frame, and no snapshot when it could not be loaded.
    for row in _rows(walk, "frame_verdicts", may_be_null=computed):
        yield _step_origin(row, origins, None), row, {"family": "frame"}
    unloaded = computed and steps and any(
        row.get("kind") == "intermediate-unloadable" for row in _rows(steps[-1], "verdicts")
    )
    if not unloaded or walk["post_snapshot"] is not None:
        yield from snapshot("post_snapshot", walk, {"family": "post_snapshot"})


def _snapshot_findings(report: Mapping[str, Any], origins: _Origins, where: dict[str, Any]):
    for row in _rows(report, "verdicts"):
        yield origins.constraint(row), row, where
    # Only a model without structured derivations has a report without their list.
    for row in _rows(report, "derivations", may_be_null=not origins.structured):
        yield origins.derivation(row), row, where


def _step_origin(row: Mapping[str, Any], origins: _Origins, operation: str | None) -> _Origin:
    """The one place that says what each kind of walk finding is about."""
    kind = _text(row, "kind")
    if kind == "compiled-subset":
        found = origins.compiled.get(_text(row, "locator"))
        if found is None or found[1] != row.get("obligation"):
            raise HintError("a finding names a compiled rule the model does not have")
        return origins.rule(found[0], "precondition", found[1])
    if operation is not None and kind in _RULE_KINDS:
        return origins.rule(operation, kind, _text(row, "obligation"))
    fact_type = row.get("fact_type")
    if fact_type is not None and (type(fact_type) is not str or fact_type not in origins.fact_order):
        raise HintError("a finding names a fact type the model does not have")
    if operation is not None and kind in _EFFECT_KINDS:
        return origins.effect(operation, kind, fact_type)
    if operation is None and kind == "frame-delta" and fact_type is not None:
        direction = _text(row, "direction")
        if direction in _DIRECTIONS:
            order = (3, origins.fact_order[fact_type], sorted(_DIRECTIONS).index(direction))
            return _Origin(order, f"frame:{fact_type}/{direction}", "none", kind)
    raise HintError("a finding has a kind this version cannot explain")


def _state(row: Mapping[str, Any]) -> str | None:
    verdict = _text(row, "verdict")
    if verdict in _VIOLATED:
        return "violated"
    if verdict == "unchecked":
        return "undecided"
    if verdict in _SETTLED:
        return None
    raise HintError("a finding has an unknown verdict")


def _reason(row: Mapping[str, Any], origin: _Origin) -> str:
    """Only a reason the checker registers for this kind of finding; other text could be a value."""
    code = _text(row, "reason_code")
    if code not in origin.reasons:
        raise HintError("an undecided finding has no reason registered for its kind")
    return code


def _agrees(report: Mapping[str, Any], rows: Sequence[Mapping[str, Any]], *, walk: bool) -> bool:
    """Whether the findings are all there, by the report's own totals."""
    code = report["exit_code"]
    if walk:
        return _wire_band(rows) == code
    found = Counter(row["verdict"] for row in rows)
    counts = report.get("counts")
    if type(counts) is not dict or {k: v for k, v in counts.items() if v} != dict(found):
        return False
    return report["command"] == "verify" or code != 1 or bool(found["fail"])


def _payload(report: object, model: Model, audience: str) -> tuple[Mapping[str, Any], bool]:
    """The checked report and whether it is a walk; it must describe exactly this model."""
    if type(report) is not dict:
        raise HintError("the report is not a JSON object")
    inner = report.get("report", report)
    if type(inner) is not dict or inner.get("tool", "gnd") != "gnd" or "transition" not in inner:
        raise HintError("the report is not a GND check report")
    if inner.get("command") not in ("check", "verify"):
        raise HintError("the report is not a GND check report")
    code = inner.get("exit_code")
    if type(code) is not int or code not in _EXIT_CODES:
        raise HintError("the report has no GND exit code")
    block, evaluated = inner["transition"], False
    if block is not None:
        if type(block) is not dict or type(block.get("evaluated")) is not bool:
            raise HintError("report member 'transition' is not a walk")
        evaluated = block["evaluated"]
        if not evaluated and any(block.get(name) is not None for name in _WALK_PARTS):
            raise HintError("a walk that was not evaluated has findings")
    # Newer snapshot reports carry an empty walk; a refused walk is one without a population.
    walk = evaluated or (block is not None and code in _REFUSED and inner.get("population") is None)
    if walk and audience == "candidate":
        raise HintError("transition feedback is closed: a candidate gets no hints for a walk")
    if any(
        model_identity_matches(holder.get("model_digest"), model) is None
        for holder in ((report,) if inner is report else (report, inner))
    ):
        raise HintError("the report does not carry this model's digest")
    if evaluated and block.get("operations_digest") != operations_digest(model.operations):
        raise HintError("the report does not carry the digest of this model's operations")
    return inner, walk


def _prerequisites(
    first: Mapping[str, Iterable[str]] | None, origins: _Origins
) -> dict[str, list[str]]:
    """Rule key to the keys to repair before it."""
    declared: dict[str, list[str]] = {}
    if first is not None and not isinstance(first, Mapping):
        raise HintError("the declared order must map a rule ID to the rule IDs before it")
    for rule, before in (first or {}).items():
        if isinstance(before, str) or not isinstance(before, Iterable):
            raise HintError("the declared order must map a rule ID to the rule IDs before it")
        names = [rule, *before]
        found = [origins.by_id.get(name, []) if isinstance(name, str) else [] for name in names]
        if any(len(rows) != 1 for rows in found):
            raise HintError("the declared order names a rule ID the model does not have exactly once")
        declared[found[0][0].key] = [rows[0].key for rows in found[1:]]
    try:
        TopologicalSorter(declared).prepare()
    except CycleError:
        raise HintError("the declared order has a cycle") from None
    return declared


def build_hints(
    report: object,
    model: Model,
    *,
    audience: Audience,
    first: Mapping[str, Iterable[str]] | None = None,
) -> dict[str, Any]:
    """Turn a check report into hints that cite the rules of ``model``.

    ``report`` is the JSON document of ``gnd check`` or ``gnd.api.check``.
    ``first`` maps a constraint ID to the IDs that must be repaired before it.
    Raises :class:`HintError`, or ``DisclosureRefused`` in customer mode.
    """
    if disclosure.resolve() == "customer":
        raise disclosure.DisclosureRefused("repair hints are refused in customer disclosure mode")
    if audience not in ("candidate", "operator"):
        raise HintError("audience must be 'candidate' or 'operator'")
    inner, walk = _payload(report, model, audience)
    code = inner["exit_code"]
    origins = _Origins(model)
    before = _prerequisites(first, origins)
    findings: list[tuple[_Origin, Mapping[str, Any], dict[str, Any]]] = []
    if code not in _REFUSED:
        findings = list(
            _walk_findings(inner["transition"], origins, computed=inner.get("post") == "computed")
            if walk else _snapshot_findings(inner, origins, {"family": "snapshot"})
        )
        states = [_state(row) for _origin, row, _where in findings]
        if not _agrees(inner, [row for _origin, row, _where in findings], walk=walk):
            raise HintError("the report's findings do not add up to its result")
    else:
        states = []
    hints: dict[tuple[tuple[int, ...], str], dict[str, Any]] = {}
    for (origin, row, where), state in zip(findings, states, strict=True):
        if state is None or (audience == "candidate" and origin.owner != "candidate"):
            continue
        modality = _text(row, "modality")
        if modality not in _MODALITIES:
            raise HintError("a finding has an unknown modality")
        place = dict(where)
        if state == "undecided":
            place["reason"] = _reason(row, origin)
        hint = hints.setdefault((origin.order, state), _hint(origin, state, modality))
        if place not in hint["where"][-1:]:
            hint["where"].append(place)
    # Only rules this audience was shown can be named here.
    violated = {hint["key"] for hint in hints.values() if hint["state"] == "violated"}
    for hint in hints.values():
        hint["repair_first"] = [key for key in before.get(hint["key"], []) if key in violated]
    try:
        report_sha256 = sha256_hex(canonical_json_bytes(report))
    except (TypeError, ValueError, RecursionError):
        raise HintError("the report is not a JSON document") from None
    return {
        "format": FORMAT,
        "audience": audience,
        "model_digest": inner["model_digest"],
        "report_sha256": report_sha256,
        "exit_code": code,
        "hints": _ordered(hints),
    }


def _hint(origin: _Origin, state: str, modality: str) -> dict[str, Any]:
    declared = origin.declared or {}
    provenance = declared.get("provenance")
    quote = provenance.get("user_quote") if isinstance(provenance, Mapping) else None
    remedy = declared.get("remedy")
    return {
        "key": origin.key,
        "state": state,
        "kind": origin.kind,
        "modality": modality,
        "where": [],
        "basis": origin.basis,
        "rule": origin.rule,
        "source": declared.get("source"),
        "status": declared.get("status"),
        "quote": quote if isinstance(quote, str) else None,
        "remedy": remedy if isinstance(remedy, str) and origin.basis == "rule" else None,
        "repair_first": [],
    }


def _ordered(hints: Mapping[tuple[tuple[int, ...], str], dict[str, Any]]) -> list[dict[str, Any]]:
    """Model order, with a hint moved behind the ones to repair first."""
    remaining = [hints[key] for key in sorted(hints)]
    sorter: TopologicalSorter[int] = TopologicalSorter()
    positions = {hint["key"]: at for at, hint in enumerate(remaining) if hint["state"] == "violated"}
    for at, hint in enumerate(remaining):
        sorter.add(at, *(positions[key] for key in hint["repair_first"]))
    sorter.prepare()
    ordered: list[dict[str, Any]] = []
    ready: list[int] = []
    while sorter.is_active():
        ready = sorted([*ready, *sorter.get_ready()])
        at = ready.pop(0)
        ordered.append(remaining[at])
        sorter.done(at)
    return ordered


def repeated_failures(
    documents: Sequence[Mapping[str, Any] | None], *, threshold: int = 2
) -> list[dict[str, Any]]:
    """Rules violated in the latest checked attempt, with how often in a row.

    ``documents`` are hint documents in attempt order, ``None`` for an attempt
    that was not checked. An attempt that left a rule undecided, or was not
    checked, neither adds to its count nor clears it. The result changes no
    verdict, ranking or stop.
    """
    if type(threshold) is not int or threshold < 1:
        raise HintError("threshold must be a whole number of at least 1")
    checked: list[tuple[int, dict[str, set[str]]]] = []
    identity: tuple[object, object] | None = None
    for attempt, document in enumerate(documents, 1):
        if document is None:
            continue
        if not isinstance(document, Mapping) or document.get("format") != FORMAT:
            raise HintError("an attempt is not a repair-hint document")
        if identity not in (None, (document["model_digest"], document["audience"])):
            raise HintError("the attempts differ in model or audience")
        identity = document["model_digest"], document["audience"]
        if document["exit_code"] in _REFUSED:
            continue
        states: dict[str, set[str]] = {}
        for hint in document["hints"]:
            states.setdefault(hint["key"], set()).add(hint["state"])
        checked.append((attempt, states))
    if not checked:
        return []
    rows = []
    for key, latest in checked[-1][1].items():
        if "violated" not in latest:
            continue
        failures, since = 0, checked[-1][0]
        for attempt, states in reversed(checked):
            state = states.get(key)
            if state is None:
                break
            if "violated" in state:
                failures, since = failures + 1, attempt
        rows.append({"key": key, "failures": failures, "first_attempt": since,
                     "repeated": failures >= threshold})
    return rows


def render_hints(document: Mapping[str, Any]) -> str:
    """Plain text for a prompt or a terminal."""
    if not isinstance(document, Mapping) or document.get("format") != FORMAT:
        raise HintError("not a repair-hint document")
    code = document["exit_code"]
    if not document["hints"]:
        if code == 0:
            return "The check found nothing to repair. A passed check is not yet an accepted task.\n"
        if code in (3, 70):
            return "The input was not checked. Fix the reported input error first.\n"
        return "The check did not pass, and there is no hint for it here.\n"
    lines = []
    unclaimed = [hint for hint in document["hints"] if _unclaimed(hint)]
    for number, hint in enumerate((row for row in document["hints"] if not _unclaimed(row)), 1):
        subject = hint["rule"] or hint["key"]
        verb = "is violated" if hint["state"] == "violated" else "could not be decided"
        lines.append(f"{number}. {subject} {verb}{_places(hint['where'])}.")
        if hint["quote"] is not None:
            origin = "Policy" if hint["basis"] == "rule" else "Policy for the operation"
            lines.append(f"   {origin}: \"{hint['quote']}\"")
        if hint["source"] is not None:
            lines.append(f"   Source: {hint['source']}, {hint['status']}.")
        if hint["state"] == "undecided":
            reasons = sorted({place["reason"] for place in hint["where"]})
            lines.append(f"   This is not a violation. Supply the missing evidence ({', '.join(reasons)}).")
        elif hint["remedy"] is not None:
            lines.append(f"   Remedy: {hint['remedy']}")
        else:
            lines.append("   No remedy is written in the model.")
        if hint["repair_first"]:
            names = ", ".join(key.removeprefix(constraint_address("")) for key in hint["repair_first"])
            lines.append(f"   Repair first: {names}.")
    if unclaimed:
        names = ", ".join(hint["key"].removeprefix(derivation_address("")) for hint in unclaimed)
        lines.append(f"Computed, with no claim to compare: {names}.")
        lines.append("   This is not a violation, and these results must not be written by hand.")
    return "\n".join(lines) + "\n"


def _unclaimed(hint: Mapping[str, Any]) -> bool:
    """A computed relation that nobody claimed: undecided, but nothing is missing."""
    return hint["basis"] == "derivation" and hint["state"] == "undecided" and all(
        place["reason"] == "derivation-not-covered" for place in hint["where"]
    )


def _places(where: Sequence[Mapping[str, Any]]) -> str:
    steps = list(dict.fromkeys(
        f"{place['step']} ({place['operation']})" for place in where if "step" in place
    ))
    if not steps:
        return ""
    shown = ", ".join(steps[:5]) + (f" and {len(steps) - 5} more" if len(steps) > 5 else "")
    return f" at step {shown}"


__all__ = ["FORMAT", "HintError", "build_hints", "render_hints", "repeated_failures"]
