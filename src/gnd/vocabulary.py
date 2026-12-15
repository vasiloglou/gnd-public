"""RF3 shared dependency home; algorithms retain predecessor semantics."""
from __future__ import annotations

import re
from typing import Any

from gnd.extraction_scope import reference_owned_ids
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles
from gnd.refscheme import reference_identity
from gnd.universe import resolve_primitive
from gnd.verbalize import _neutralize, description_lines, line_text

__all__ = ["reading_text", "render_verbalization"]


_PLACEHOLDER = re.compile(r"\{([^{}:]+)(?::([^{}]+))?\}")


def reading_text(reading: Any) -> str:
    """A reading with placeholders instantiated as type names — ``{X}`` becomes
    ``X`` and ``{X:role}`` becomes ``X (role)``.

    Public since plan 03-03: ``gnd.codegen.docstrings`` derives each emitted
    tool's docstring from the same instantiated reading this module renders
    into the verbalization. That is a change of VISIBILITY, not of behaviour —
    a second copy next door would fork the one place a reading turns into
    prose, and the fork would show up as two different sentences for one fact
    type (G-03). Note what it does NOT do: neutralization is the caller's, at
    the caller's emission site, exactly as ``_object_type_sentence`` does it
    here."""

    def replace(match: re.Match[str]) -> str:
        name, role = match.group(1), match.group(2)
        return f"{name} ({role})" if role else name

    return _PLACEHOLDER.sub(replace, str(reading or ""))


def exact_reading_key(fact: dict[str, Any]) -> tuple[str, tuple[str, ...]]:
    """The published forward reading and its ordered role-player IDs."""
    return reading_text(fact["reading"]), tuple(
        role["object_type"] for role in ordered_declared_roles(fact)
    )


def reading_collisions(model, *, before=None, renames=()):
    """Group distinct IDs by exact reading and partition members by prior key."""
    old_keys = {} if before is None else {
        fact["id"]: exact_reading_key(fact) for fact in ModelIndex.for_model(before).iter_fact_types_shared()
    }
    for original, replacement in renames:
        if original in old_keys:
            old_keys[replacement] = old_keys.pop(original)
    buckets = {}
    for fact in ModelIndex.for_model(model).iter_fact_types_shared():
        buckets.setdefault(exact_reading_key(fact), []).append(fact["id"])
    result = []
    for (reading, players), members in sorted(buckets.items()):
        if len(members) < 2:
            continue
        existing = {}
        added = []
        for member in sorted(members):
            if member in old_keys:
                existing.setdefault(old_keys[member], []).append(member)
            else:
                added.append(member)
        if before is None or added or len(existing) > 1:
            result.append({
                "reading": reading, "players": players, "members": tuple(sorted(members)),
                "added": tuple(added), "prior_groups": tuple(sorted(map(tuple, existing.values()))),
            })
    return result


def _display(by_id: dict[str, dict[str, Any]], oid: Any) -> str:
    object_type = by_id.get(str(oid)) or {}
    return _neutralize(object_type.get("name") or oid)


def _object_type_sentence(
    object_type: dict[str, Any], by_id: dict[str, dict[str, Any]], model: Any
) -> str:
    oid = str(object_type.get("id"))
    name = _neutralize(object_type.get("name") or oid)

    if object_type.get("kind") == "value":
        primitive = resolve_primitive(oid, model)
        if primitive is not None:
            return f"{name} is a value of type {_neutralize(primitive)}."
        return f"{name} is a value type."

    reference = object_type.get("reference") or {}
    mode = reference.get("mode")
    subtype_of = object_type.get("subtype_of") or []

    if subtype_of and not reference:
        supertypes = " and ".join(_display(by_id, parent) for parent in subtype_of)
        if object_type.get("inherits_reference") is True:
            return (
                f"{name} is a kind of {supertypes}, inheriting the reference "
                f"of {supertypes}."
            )
        return f"{name} is a kind of {supertypes}."

    if mode in ("popular", "general"):
        return f"{name} is identified by {_display(by_id, reference.get('value_type'))}."

    if mode == "unit-based":
        unit = _neutralize(reference.get("unit"))
        measure_type = _neutralize(reference.get("measure_type"))
        return f"{name} is identified by a value in {unit} ({measure_type})."

    if mode == "external":
        # The one sanctioned constraint read (R-08″ scoping): the composite
        # identification phrase derives from external uniqueness role_refs
        # (verbalization-patterns.md:81-89).
        kind, payload = reference_identity(oid, model)
        if kind == "composite":
            parts = " and ".join(
                f"{_neutralize(entry['role'])} (in fact type "
                f"{_neutralize(entry['fact_type'])})"
                for entry in payload
            )
            return f"{name} is identified by the combination of {parts}."
        return (
            f"{name} has an external reference scheme with no anchoring "
            f"external uniqueness constraint."
        )

    return f"{name} is an entity type with no declared reference scheme."


#: The mark under the reading of a fact type that a reference population owns.
FIXED_FACTS_LINE = "  Fixed supplied facts: not extracted from documents."


def render_verbalization(model: Any) -> str:
    """The constraint-blind verbalization document for ``model``.

    Sections per ``verbalization-patterns.md``'s document shape, minus every
    constraint-bearing section: a derivation header (the third header form),
    ``=== Object Types ===`` (one reference-scheme sentence per object type),
    and ``=== Fact Types ===`` (each reading with its roles' primitive
    shapes). Every emitted line passes through ``verbalize.line_text`` so
    model-supplied control characters cannot forge line structure.
    """
    by_id = {str(entry.get("id")): entry for entry in model.object_types}

    lines: list[str] = [
        "=== Header ===",
        "Derived mechanically from the ORM model by `gnd extract` (R-08\").",
        "Constraint-blind by specification: object types, reference schemes,",
        "fact-type readings and primitive shapes only — no constraint",
        "sentences, no modality, no provenance. Hand-authoring this file is",
        "banned; regenerate it with `gnd extract MODEL --out DIR`.",
        "",
        "=== Object Types ===",
    ]
    for object_type in model.object_types:
        lines.append(_object_type_sentence(object_type, by_id, model))
        # Description core keys in full; extras are never rendered (IK1).
        lines.extend(f"  {label}: '{text}'" for label, text in description_lines(object_type.get("description")))
    lines.append("")
    lines.append("=== Fact Types ===")
    # A fact type a reference population owns is supplied, never extracted.
    # The mark is emitted only for such a fact type, so a model that declares
    # no reference population renders byte-identically.
    owned = reference_owned_ids(model)
    for fact_type in ModelIndex.for_model(model).iter_fact_types_shared():
        lines.append(reading_text(fact_type.get("reading")))
        for role in ordered_declared_roles(fact_type):
            oid = str(role.get("object_type"))
            primitive = resolve_primitive(oid, model)
            suffix = f" ({_neutralize(primitive)})" if primitive is not None else ""
            lines.append(
                f"  - {_neutralize(role.get('role_name'))}: "
                f"{_display(by_id, oid)}{suffix}"
            )
        if str(fact_type.get("id")) in owned:
            lines.append(FIXED_FACTS_LINE)
        lines.append("")

    # ORM+ v2 operations, under the SAME blindness rule as everything above:
    # the reading and the parameter phrases, and nothing else. Preconditions,
    # dynamic rules, effects and every frame or obligation modality are
    # withheld, for the reason the module docstring gives — a seed that recites
    # the rules teaches the extractor to emit the population the checker wants
    # rather than the one the document contains, and an operation's obligations
    # are exactly such rules. Emitted only when the model declares operations,
    # so a v1 model renders byte-identically to what it rendered before v2.
    operations = getattr(model, "operations", None) or []
    if operations:
        lines.append("=== Operations ===")
        for operation in operations:
            lines.append(reading_text(operation.get("reading")))
            for parameter in operation.get("parameters") or []:
                oid = str(parameter.get("object_type"))
                primitive = resolve_primitive(oid, model)
                suffix = f" ({_neutralize(primitive)})" if primitive is not None else ""
                lines.append(
                    f"  - {_neutralize(parameter.get('name'))}: "
                    f"{_display(by_id, oid)}{suffix}"
                )
            lines.append("")

    return "\n".join(line_text(line) for line in lines).rstrip("\n") + "\n"


PLACEHOLDER = _PLACEHOLDER
display = _display
object_type_sentence = _object_type_sentence

reading_text.__module__ = 'gnd.extract.vocabulary'

_display.__module__ = 'gnd.extract.vocabulary'

_object_type_sentence.__module__ = 'gnd.extract.vocabulary'

render_verbalization.__module__ = 'gnd.extract.vocabulary'
