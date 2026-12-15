"""Expand opt-in authoring forms and explain errors in authored readings."""
from __future__ import annotations

import json
from collections import Counter
from copy import deepcopy
from dataclasses import dataclass
from importlib.resources import files
from typing import Any

from gnd import input_policy
from gnd.errors import ModelValidationError, ValidationIssue


@dataclass(frozen=True)
class DefaultOrigin:
    source: str
    address: str
    fields: tuple[str, ...]


class _Inherited(dict):
    """The mapping serializes as the ordinary rule. Metadata survives include composition."""
    origin: DefaultOrigin


def _refuse(source, address, message):
    raise ModelValidationError([ValidationIssue(path=address, message=f"{source}: {message}", rule_id="authoring:defaults")])


def iter_constraint_lists(document):
    """Yield ordinary rule lists with both schema-index and semantic-selector locations."""
    yield "$.constraints", "$.constraints", document.get("constraints")
    for section in ("fact_types", "fact_type_constraints"):
        elements = document.get(section)
        if not isinstance(elements, list):
            continue
        for position, element in enumerate(elements):
            if isinstance(element, dict):
                path = f"$.{section}[{position}].constraints"
                alternate = f"$.fact_types[id={element.get('id')}].constraints" if section == "fact_types" else path
                yield path, alternate, element.get("constraints")


def _origins(document):
    if not isinstance(document, dict):
        return
    for path, alternate, rules in iter_constraint_lists(document):
        if isinstance(rules, list):
            for i, rule in enumerate(rules):
                if isinstance(rule, _Inherited):
                    yield (f"{path}[{i}]", f"{alternate}[{i}]"), rule.origin


def default_origins(document):
    return tuple(dict.fromkeys(origin for _, origin in _origins(document)))


def _origin_lookup(document):
    return {path: origin for paths, origin in _origins(document) for path in paths}


def _hint(path, origins):
    for prefix, origin in origins.items():
        if path == prefix or path.startswith((prefix + ".", prefix + "[")):
            return (f" (rule {origin.address} in {origin.source}; "
                    f"inherited from $.defaults.constraints: {', '.join(origin.fields)})")
    return ""


def default_hint(path, document):
    return _hint(path, _origin_lookup(document))


def explain_defaults(issues, document):
    if not issues or not (origins := _origin_lookup(document)):
        return issues
    result = []
    for issue in issues:
        hint = _hint(issue.path, origins)
        result.append(issue.model_copy(update={"message": issue.message + hint}) if hint else issue)
    return result


def _load_meta_schema():
    schema = files("gnd").joinpath("schema/orm-meta.schema.json").read_text(encoding="utf-8")
    return input_policy.loads(schema)


load_meta_schema = _load_meta_schema


def _compact_fact(fact):
    return isinstance(fact, dict) and (
        "generate_reading" in fact or isinstance(fact.get("derivation_rule"), list)
    )


def _expand_fact(fact, position, source):
    clauses = fact.get("derivation_rule")
    if isinstance(clauses, list):
        fact["derivation_rule"] = {"clauses": clauses}
    if "generate_reading" not in fact:
        return
    directive = fact.pop("generate_reading")
    path = f"$.fact_types[{position}].generate_reading"
    roles = fact.get("roles")
    if directive is not True or "reading" in fact:
        reason = "requires true and an omitted reading"
    elif not isinstance(fact.get("id"), str) or not isinstance(roles, list) or not all(
        isinstance(role, dict) and isinstance(role.get("object_type"), str)
        and isinstance(role.get("role_name"), str) for role in roles
    ):
        reason = "requires a fact id and named roles with object types"
    else:
        labels = ["{" + role["object_type"] + ":" + role["role_name"] + "}" for role in roles]
        fact["reading"] = " ".join([fact["id"], *labels])
        return
    raise ModelValidationError([ValidationIssue(path=path, message=f"{source}: {reason}",
                                               rule_id="authoring:reading")])


def expand(document, source, byte_limit):
    if not isinstance(document, dict):
        return document
    facts = document.get("fact_types")
    compact = isinstance(facts, list) and any(_compact_fact(fact) for fact in facts)
    if "defaults" not in document and not compact:
        return document
    result = deepcopy(document)
    if compact:
        for position, fact in enumerate(result["fact_types"]):
            if _compact_fact(fact):
                _expand_fact(fact, position, source)
    if "defaults" not in result:
        return result
    defaults = result.pop("defaults")
    if not isinstance(defaults, dict) or set(defaults) != {"constraints"} or not isinstance(defaults["constraints"], dict):
        _refuse(source, "$.defaults", "expected a constraints mapping")
    values = defaults["constraints"]
    defs = load_meta_schema()["$defs"]
    permitted = {"source": defs["source_kind"]["enum"],
                 **{key: defs["constraint_common"]["properties"][key]["enum"] for key in ("status", "modality")}}
    for field, value in values.items():
        if field == "provenance":
            if not isinstance(value, dict):
                _refuse(source, "$.defaults.constraints.provenance", "provenance must be a mapping")
        elif field not in permitted or value not in permitted[field]:
            _refuse(source, f"$.defaults.constraints.{field}", "unknown field or invalid constraint default")
    costs = {k: len(json.dumps(v, ensure_ascii=True, default=str).encode()) + len(k) + 4 for k, v in values.items()}
    added = 0
    for path, _, rules in iter_constraint_lists(result):
        if not isinstance(rules, list):
            continue
        for i, constraint in enumerate(rules):
            if not isinstance(constraint, dict):
                continue
            fields = tuple(key for key in values if key not in constraint)
            if fields:
                added += sum(costs[key] for key in fields)
                if added > byte_limit:
                    _refuse(source, "$.defaults", "expanded default fields exceed the model byte budget")
                rule = _Inherited(constraint)
                rule.update({key: deepcopy(values[key]) for key in fields})
                rule.origin = DefaultOrigin(str(source), f"{path}[{i}]", fields)
                rules[i] = rule
    return result


def _reading_label(label: str) -> str:
    return "".join(character for character in label.casefold() if character.isalnum())


def reading_spellings(object_types: list[dict[str, Any]]) -> dict[str, set[str]]:
    """Index the normalized type ids and display names accepted in fact readings."""
    return {
        str(item["id"]): {
            _reading_label(str(item["id"])),
            _reading_label(str(item.get("name", item["id"]))),
        }
        for item in object_types
        if isinstance(item, dict) and item.get("id") is not None
    }


def reading_placeholder_error(
    fact_type_id: str,
    placeholders: list[str],
    roles: list[dict[str, Any]],
    spellings: dict[str, set[str]],
) -> str | None:
    """Report the first positional error and a verified reordering if available."""
    if len(placeholders) != len(roles):
        return (
            f"reading of '{fact_type_id}' has {len(placeholders)} placeholder(s) "
            f"but {len(roles)} role(s)"
        )
    parts = []
    for placeholder in placeholders:
        label, _, qualifier = placeholder[1:-1].partition(":")
        parts.append((_reading_label(label), qualifier.strip()))
    for index, ((label, _), role) in enumerate(zip(parts, roles, strict=True)):
        if not isinstance(role, dict):
            continue
        object_type_id = str(role.get("object_type"))
        if object_type_id not in spellings:
            continue  # semantic:role-ref owns undeclared object types
        if label not in spellings[object_type_id]:
            return (
                f"reading placeholder {placeholders[index]!r} at position {index} does "
                f"not name role {index}'s object type '{object_type_id}'"
                + _reading_order_hint(parts, roles, spellings)
            )
    return None


def _reading_order_hint(
    parts: list[tuple[str, str]],
    roles: list[dict[str, Any]],
    spellings: dict[str, set[str]],
) -> str:
    """Suggest a permutation only if every placeholder can claim a distinct role."""
    remaining: dict[str, str] = {}
    for role in roles:
        if not isinstance(role, dict):
            return ""
        name, kind = role.get("role_name"), role.get("object_type")
        if not isinstance(name, str) or name in remaining:
            return ""
        if not isinstance(kind, str) or kind not in spellings:
            return ""
        remaining[name] = kind

    # Reserve named roles before assigning unqualified occurrences of the same type.
    for label, qualifier in parts:
        if qualifier:
            kind = remaining.pop(qualifier, None)
            if kind is None or label not in spellings[kind]:
                return ""

    # An id and a display name can normalize to the same label across types.
    # Resolve unique matches first and avoid guessing between competing types.
    names: dict[str, list[str]] = {}
    for name, kind in reversed(remaining.items()):
        names.setdefault(kind, []).append(name)
    candidates: dict[str, set[str]] = {}
    for kind in names:
        for label in spellings[kind]:
            candidates.setdefault(label, set()).add(kind)
    available = Counter(remaining.values())
    pending = Counter(label for label, qualifier in parts if not qualifier)
    resolved = {}
    ready = [label for label in pending if len(candidates.get(label, ())) == 1]
    while ready:
        label = ready.pop()
        if not candidates[label]:
            return ""
        (kind,) = candidates[label]
        resolved[label] = kind
        available[kind] -= pending.pop(label)
        if available[kind] < 0:
            return ""
        if not available[kind]:
            for alias in spellings[kind]:
                candidates[alias].remove(kind)
                if alias in pending and len(candidates[alias]) == 1:
                    ready.append(alias)
    if pending:
        return ""
    order = [qualifier or names[resolved[label]].pop() for label, qualifier in parts]
    return ". The placeholders are out of order. Suggested role order: " + ", ".join(order)
