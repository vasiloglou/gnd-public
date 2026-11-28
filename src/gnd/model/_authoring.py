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


def _lists(document):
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
    for path, alternate, rules in _lists(document):
        if isinstance(rules, list):
            for i, rule in enumerate(rules):
                if isinstance(rule, _Inherited):
                    yield (f"{path}[{i}]", f"{alternate}[{i}]"), rule.origin


def default_origins(document):
    return tuple(origin for _, origin in _origins(document))


def explain_defaults(issues, document):
    if not issues:
        return issues
    origins = {path: origin for paths, origin in _origins(document) for path in paths}
    if not origins:
        return issues
    result = []
    for issue in issues:
        origin = origins.get(issue.path)
        if origin is None:
            # Existing validators add suffixes like ".provenance.user_quote".
            prefix = issue.path
            while "." in prefix and origin is None:
                prefix = prefix.rpartition(".")[0]
                origin = origins.get(prefix)
        if origin:
            message = (f"{issue.message} (rule {origin.address} in {origin.source}; "
                       f"inherited from $.defaults.constraints: {', '.join(origin.fields)})")
            issue = issue.model_copy(update={"message": message})
        result.append(issue)
    return result


def load_meta_schema():
    schema = files("gnd").joinpath("schema/orm-meta.schema.json").read_text(encoding="utf-8")
    return input_policy.loads(schema)


def expand(document, source, byte_limit):
    if not isinstance(document, dict) or "defaults" not in document:
        return document
    defaults = document["defaults"]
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
    result = deepcopy(document)
    del result["defaults"]
    costs = {k: len(json.dumps(v, ensure_ascii=True, default=str).encode()) + len(k) + 4 for k, v in values.items()}
    added = 0
    for path, _, rules in _lists(result):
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
