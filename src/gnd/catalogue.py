"""The catalogue of a closed list: what each allowed value means.

A closed list is a type-wide value constraint on a String value type. Its
catalogue is held as fixed reference facts, in fact types a declared
reference population owns. No model field names a catalogue: a binary
reference-owned fact type is a *catalogue fact type* of the type that plays
one of its roles when its other role is named ``definition``, ``alias``,
``exclusion`` or ``example`` and is played by a String value type. The
normative home is ``catalogue-format.md`` in the gnd-orm-core references.

Model reads go through ``ModelIndex``; reference rows come from the model's
bound reference context, so no reference file is read a second time. A role
that declares ``redact`` is never read: its field is reported ``protected``.
"""

from __future__ import annotations

import json
from collections.abc import Iterator
from typing import Any, Final

from gnd.documents import Model
from gnd.extraction_scope import reference_owned_ids
from gnd.model_index import ModelIndex
from gnd.model_queries import ordered_declared_roles

__all__ = [
    "FIELDS",
    "REPORT_FORMAT",
    "catalogue_lines",
    "check",
    "read_lists",
    "run",
    "type_wide_string_lists",
]

REPORT_FORMAT: Final = "gnd-catalogue-report-v1"

#: The role names that make a reference-owned binary fact type a catalogue
#: fact type, each with the plural its many-valued field is printed under.
FIELDS: Final[dict[str, str]] = {
    "definition": "definition",
    "alias": "aliases",
    "exclusion": "exclusions",
    "example": "examples",
}

MISSING_DEFINITION: Final = "missing-definition"
UNLISTED_VALUE: Final = "unlisted-value"
SEVERAL_DEFINITIONS: Final = "several-definitions"


def type_wide_string_lists(index: ModelIndex) -> Iterator[tuple[str, dict[str, Any], str, list[Any]]]:
    """Every type-wide value constraint on a String value type: location, rule, target, allowed."""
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


def _is_string_value_type(index: ModelIndex, object_type_id: str) -> bool:
    return ((index.object_type(object_type_id) or {}).get("kind") == "value"
            and index.primitive(object_type_id, variant="truthy") == "String")


def _catalogue_fact_types(model: Model, index: ModelIndex) -> dict[str, dict[str, list[tuple[str, str, str]]]]:
    """Per value type, per field: the catalogue fact types as (fact type, value role, field role)."""
    owned = reference_owned_ids(model)
    found: dict[str, dict[str, list[tuple[str, str, str]]]] = {}
    for fact_type in index.iter_fact_types_shared():
        fact_type_id = str(fact_type.get("id"))
        roles = ordered_declared_roles(fact_type)
        if fact_type_id not in owned or len(roles) != 2:
            continue
        named = [role for role in roles if role.get("role_name") in FIELDS]
        if len(named) != 1:
            continue
        (field_role,) = named
        (value_role,) = [role for role in roles if role is not field_role]
        target = str(value_role.get("object_type"))
        if not _is_string_value_type(index, target) or not _is_string_value_type(index, str(field_role.get("object_type"))):
            continue
        entry = (fact_type_id, str(value_role.get("role_name")), str(field_role.get("role_name")))
        found.setdefault(target, {}).setdefault(str(field_role.get("role_name")), []).append(entry)
    return found


def _reference_rows(model: Model) -> dict[str, list[dict[str, Any]]]:
    if not model.reference_populations:
        return {}
    from gnd.model import resolve_context

    context = resolve_context(model)
    return {fact_type: list(rows) for population in context._populations for fact_type, rows in population.facts.items()}


def _protected_roles(model: Model) -> frozenset[tuple[str, str]]:
    from gnd.redaction import RedactionPolicy

    return frozenset(RedactionPolicy.from_model(model).effective_roles)


def read_lists(model: Model) -> list[dict[str, Any]]:
    """Each type-wide String list of MODEL with what its catalogue holds.

    An entry carries ``object_type``, ``constraint`` (the rule's id or its
    location), ``status``, ``modality``, ``allowed`` (its String values,
    sorted), ``sources`` (field to catalogue fact types), ``protected``
    (the fields with a fact type a ``redact`` declaration hides),
    ``other_values`` (how many allowed values are not strings) and
    ``entries``: per value the texts of each field from the fact types that
    may be read, including values the list does not allow.
    """
    index = ModelIndex.for_model(model)
    catalogues = _catalogue_fact_types(model, index)
    rows = _reference_rows(model) if catalogues else {}
    hidden = _protected_roles(model) if catalogues else frozenset()
    lists = []
    for location, rule, target, allowed in type_wide_string_lists(index):
        fields = catalogues.get(target, {})
        closed = {fact_type for sources in fields.values() for fact_type, value_role, field_role in sources
                  if (fact_type, value_role) in hidden or (fact_type, field_role) in hidden}
        protected = sorted(field for field, sources in fields.items() if any(source[0] in closed for source in sources))
        entries: dict[str, dict[str, list[str]]] = {}
        for field, sources in fields.items():
            for fact_type, value_role, field_role in sources:
                if fact_type in closed:  # one protected fact type hides its own rows and no other's
                    continue
                for row in rows.get(fact_type, ()):
                    value, text = row.get(value_role), row.get(field_role)
                    if isinstance(value, str) and isinstance(text, str):
                        entries.setdefault(value, {}).setdefault(field, []).append(text)
        lists.append({
            "object_type": target,
            "constraint": rule.get("id") or location,
            "status": rule.get("status"),
            "modality": rule.get("modality"),
            "allowed": sorted({value for value in allowed if isinstance(value, str)}),
            "sources": {field: sorted(fact_type for fact_type, _, _ in held) for field, held in sorted(fields.items())},
            "protected": protected,
            "other_values": sum(1 for value in allowed if not isinstance(value, str)),
            "entries": {value: {field: sorted(set(texts)) for field, texts in sorted(held.items())}
                        for value, held in sorted(entries.items())},
        })
    return sorted(lists, key=lambda entry: (entry["object_type"], str(entry["constraint"])))


def check(model: Model) -> tuple[int, dict[str, Any]]:
    """The catalogue report of MODEL and its exit code.

    Exit 1 when a catalogued list has a finding, else 4 when a list could
    not be checked whole (a definition fact type declares ``redact``, or the
    list allows a value that is not a string), else 0. What can be read is
    still checked: a protected fact type hides no finding of another. A list
    with no ``definition`` fact type is not catalogued and does not fail.
    The report names values and counts texts; it prints no catalogue text.
    """
    reported = []
    lists = read_lists(model)
    # A type's lists share its catalogue: a row is unlisted only when no list of the type allows its value.
    listed: dict[str, set[str]] = {}
    for entry in lists:
        listed.setdefault(entry["object_type"], set()).update(entry["allowed"])
    for entry in lists:
        catalogued = "definition" in entry["sources"]
        findings: list[dict[str, str]] = []
        if not catalogued:
            outcome = "no-catalogue"
        else:
            hidden = "definition" in entry["protected"]  # a definition may sit where it cannot be read
            allowed = listed[entry["object_type"]]
            for value in entry["allowed"]:
                definitions = entry["entries"].get(value, {}).get("definition", [])
                if not definitions and not hidden:
                    findings.append({"finding": MISSING_DEFINITION, "value": value})
                elif len(definitions) > 1:
                    findings.append({"finding": SEVERAL_DEFINITIONS, "value": value})
            findings.extend({"finding": UNLISTED_VALUE, "value": value}
                            for value in entry["entries"] if value not in allowed)
            outcome = "fail" if findings else "unchecked" if hidden or entry["other_values"] else "pass"
        reported.append({
            "object_type": entry["object_type"],
            "constraint": entry["constraint"],
            "status": entry["status"],
            "modality": entry["modality"],
            "outcome": outcome,
            "sources": entry["sources"],
            "protected": entry["protected"],
            "other_values": entry["other_values"],
            "values": [{"value": value,
                        **{FIELDS[field]: len(entry["entries"].get(value, {}).get(field, []))
                           for field in entry["sources"] if field not in entry["protected"]}}
                       for value in entry["allowed"]] if catalogued else [],
            "findings": sorted(findings, key=lambda finding: (finding["finding"], finding["value"])),
        })
    counts: dict[str, int] = {}
    for entry in reported:
        counts[entry["outcome"]] = counts.get(entry["outcome"], 0) + 1
    code = 1 if counts.get("fail") else 4 if counts.get("unchecked") else 0
    return code, {"format": REPORT_FORMAT, "lists": reported, "counts": dict(sorted(counts.items()))}


def catalogue_lines(model: Model) -> tuple[str, ...]:
    """One line per allowed value of each catalogued list, for the disclosed vocabulary block.

    Every model and reference string is written by ``json.dumps``, so no text
    can start a line or close its quotes. A protected field is left out; a
    list whose definitions are protected renders no line.
    """
    lines = []
    for entry in read_lists(model):
        if "definition" not in entry["sources"] or "definition" in entry["protected"]:
            continue
        for value in entry["allowed"]:
            held = entry["entries"].get(value, {})
            parts = []
            for field, label in FIELDS.items():
                if field not in entry["sources"] or field in entry["protected"]:
                    continue
                texts = held.get(field, [])
                if field == "definition":
                    shown: Any = texts[0] if len(texts) == 1 else texts or None
                else:
                    shown = texts
                parts.append(f"{label} {json.dumps(shown)}")
            lines.append(
                f"String catalogue for {json.dumps(entry['object_type'])} value {json.dumps(value)} "
                f"(status {entry['status']}, modality {entry['modality']}): " + "; ".join(parts)
            )
    return tuple(lines)


def run(model_path: str) -> tuple[int, dict[str, Any] | None, str | None]:
    """``gnd catalogue check MODEL``: the exit code, and the report or the reason there is none."""
    from ruamel.yaml.error import YAMLError

    from gnd.datafile import load_model_file
    from gnd.errors import (
        ModelLoadError,
        ModelValidationError,
        PopulationLoadError,
        ReferenceInputError,
    )
    from gnd.exits import EXIT_ILL_FORMED, EXIT_IO, EXIT_NO_INPUT

    try:
        model = load_model_file(model_path)
        code, report = check(model)
    except FileNotFoundError as error:
        return EXIT_NO_INPUT, None, str(error)
    except ModelValidationError as error:
        return EXIT_ILL_FORMED, None, "invalid model: " + ", ".join(sorted({issue.rule_id for issue in error.issues}))
    except (ModelLoadError, PopulationLoadError, ReferenceInputError, YAMLError):
        return EXIT_ILL_FORMED, None, "could not load the model or its references"
    except OSError as error:
        return EXIT_IO, None, str(error)
    return code, report, None
