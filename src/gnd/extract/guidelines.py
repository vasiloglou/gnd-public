"""The optional extraction guideline file of ``gnd extract --guidelines`` (MG4).

Per fact type: its readings, the fact types that share its role players, and
per role the object type, its description core keys, how an entity is
identified and the primitive. Constraint-blind by construction, like
``gnd.vocabulary.render_verbalization``: no constraint is read except the
external uniqueness that IS an entity's composite reference scheme (through
``gnd.refscheme.entity_reference``), and value constraints are omitted in blind mode
(MG-D6). Opted-in callers supply a separately selected String dictionary. The layout is normative in the gnd-extract extraction contract
("Guideline file").

Every model string passes through ``verbalize.neutralize_text`` inside quotes
or backticks, so no description, reading or name can start a line, and a
heading can only come from this generator (IK1-Q4). The file is plain text in
Markdown layout: raw HTML in a description is not escaped, so it is read as
text and never rendered (review R-F5). Model reads go through
``ModelIndex`` only (MG-R6).
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any, Final

from gnd.documents import Model
from gnd.model_index import ModelIndex
from gnd.refscheme import entity_reference, fact_type_signatures
from gnd.verbalize import description_lines, line_text, neutralize_text

GUIDELINES_SUFFIX: Final = ".guidelines.md"

_IDENTITY_SENTENCES: Final = {
    "composite": "a combination of roles (composite reference)",
    "unmatchable": "no printable reference value",
}


def _code(value: Any) -> str:
    """An id or role name as inline code that cannot close its backticks."""
    return "`" + neutralize_text(value).replace("`", "\\x60") + "`"


def _quoted(value: Any) -> str:
    return f"'{neutralize_text(value)}'"


def _role_lines(index: ModelIndex, model: Model, role_name: str, object_type_id: str,
                identities: dict[str, tuple[str, str | None]]) -> list[str]:
    object_type = index.object_type(object_type_id) or {}
    kind = object_type.get("kind")
    name = object_type.get("name") or object_type_id
    lines = [
        f"### Role {_code(role_name)}",
        "",
        f"- Object type: {_quoted(name)} ({_code(object_type_id)}), {neutralize_text(kind)}",
    ]
    lines.extend(f"- {label}: '{text}'" for label, text in description_lines(object_type.get("description")))
    reference = object_type.get("reference")
    if kind == "entity" and isinstance(reference, dict) and isinstance(reference.get("mode"), str):
        lines.append(f"- Reference mode: {neutralize_text(reference['mode'])}")
    if kind == "entity":
        # Once per entity, not per role (review R-F6): reference_identity walks
        # the model's constraints, and a large model repeats its entities.
        if object_type_id not in identities:
            identities[object_type_id] = entity_reference(object_type_id, model)
        identity, value_type = identities[object_type_id]
        sentence = (
            f"the value of {_code(value_type)}" if identity == "direct" else _IDENTITY_SENTENCES[identity]
        )
        lines.append(f"- Identified by: {sentence}")
    primitive = index.primitive(object_type_id, variant="truthy")
    if primitive is not None:
        lines.append(f"- Primitive: {neutralize_text(primitive)}")
    lines.append("")
    return lines


def _type_wide_string_lists(index: ModelIndex) -> Iterator[tuple[str, dict[str, Any], str, list[Any]]]:
    for location, rule, _owner in index.iter_constraints_shared():
        if rule.get("type") != "value" or "role_ref" in rule:
            continue
        target = rule.get("object_type")
        allowed = rule.get("allowed")
        if not isinstance(target, str) or not isinstance(allowed, list) or not allowed:
            continue
        if (index.object_type(target) or {}).get("kind") == "value" and index.primitive(
            target, variant="truthy"
        ) == "String":
            yield location, rule, target, allowed


def string_code_lists(model: Model) -> dict[str, tuple[str, ...]]:
    """Intersect confirmed type-wide String enumerations on each declared target."""
    index = ModelIndex.for_model(model)
    values: dict[str, set[str]] = {}
    declared: set[str] = set()
    for _, rule, target, allowed in _type_wide_string_lists(index):
        if rule.get("status") != "confirmed" or rule.get("modality", "alethic") != "alethic":
            continue
        strings = {code for code in allowed if isinstance(code, str)}
        if all(isinstance(code, str) for code in allowed):
            declared.add(target)
        if target in values:
            values[target].intersection_update(strings)
        else:
            values[target] = strings
    # Only directly declared vocabularies are disclosed. Supertype constraints
    # can narrow them because the checker counts values on descendant roles.
    for parent, allowed_codes in values.items():
        for child in index.descendants(parent) & declared:
            if child != parent:
                values[child].intersection_update(allowed_codes)
    return {target: tuple(sorted(values[target])) for target in sorted(declared)}


def labelled_code_lines(model: Model) -> tuple[str, ...]:
    """Render each directly declared proposed or deontic String list independently."""
    lines = []
    for location, rule, target, allowed in _type_wide_string_lists(ModelIndex.for_model(model)):
        status, modality = rule.get("status"), rule.get("modality")
        if (status, modality) not in (("proposed", "deontic"), ("proposed", "alethic"), ("confirmed", "deontic")):
            continue
        if not all(isinstance(code, str) for code in allowed):
            continue
        reference = rule.get("id") or location
        label = "constraint" if rule.get("id") else "location"
        line = (
            f"String vocabulary for {json.dumps(target)} ({label} {json.dumps(reference)}, "
            f"status {status}, modality {modality}): {json.dumps(sorted(set(allowed)))}"
        )
        lines.append((target, reference, location, line))
    return tuple(line for _, _, _, line in sorted(lines))


def code_dictionary(code_lists: dict[str, tuple[str, ...]], *, labelled_lines: tuple[str, ...] = ()) -> str:
    lines = ["String code vocabulary"]
    for target, codes in code_lists.items():
        lines.append(f"String codes for {json.dumps(target)}: {json.dumps(codes)}")
    lines.extend(labelled_lines)
    return "\n".join(lines) + "\n"


def render_guidelines(
    model: Model, *, code_lists: dict[str, tuple[str, ...]] | None = None, labelled_lines: tuple[str, ...] = (),
) -> str:
    """The guideline file for one loaded model; deterministic bytes."""

    index = ModelIndex.for_model(model)
    signatures = fact_type_signatures(index)
    shared: dict[tuple[str, ...], list[str]] = {}
    for fact_type_id, signature in signatures.items():
        shared.setdefault(signature, []).append(fact_type_id)
    role_players = index.role_object_types()
    identities: dict[str, tuple[str, str | None]] = {}
    lines = [
        "# Extraction guidelines",
        "",
        "Derived mechanically from the ORM model by `gnd extract --guidelines`.",
    ]
    if code_lists is None:
        lines.extend([
            "Constraint-blind: readings, role players, object-type descriptions,",
            "reference modes and primitives only. A description is the modeller's",
            "prose and can restate a rule; it is guidance about meaning, never a rule",
            "to enforce. Extract what the document says, even when it breaks a rule.",
        ])
    else:
        lines.extend([
            "Use each role's type ID to look up String labels in the vocabulary.",
            "Extract what the document says, even when it breaks a rule.",
        ])
    lines.append("")
    for fact_type in index.iter_fact_types_shared():
        fact_type_id = str(fact_type.get("id"))
        lines.extend([f"## Fact type {_code(fact_type_id)}", ""])
        lines.append(f"- Reading: {_quoted(fact_type.get('reading'))}")
        inverse = fact_type.get("inverse_reading")
        if isinstance(inverse, str) and inverse:
            lines.append(f"- Inverse reading: {_quoted(inverse)}")
        if fact_type.get("derivation") == "derived":
            lines.append("- Derived by a rule: not extracted from documents")
        others = [other for other in shared.get(signatures.get(fact_type_id, ()), []) if other != fact_type_id]
        if others:
            lines.append(f"- Same role players as: {', '.join(_code(other) for other in sorted(others))}")
        lines.append("")
        for role_name, object_type_id in role_players.get(fact_type_id, {}).items():
            lines.extend(_role_lines(index, model, role_name, object_type_id, identities))
    if code_lists is not None:
        lines.extend(code_dictionary(code_lists, labelled_lines=labelled_lines).splitlines())
    return "\n".join(line_text(line) for line in lines).rstrip("\n") + "\n"


__all__ = ["GUIDELINES_SUFFIX", "render_guidelines"]
