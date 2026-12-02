"""Expand opt-in authoring forms before validating a single source document."""
from __future__ import annotations

import json
from copy import deepcopy
from dataclasses import dataclass
from importlib.resources import files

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
