"""Source-bound, dependency-closed inputs for the private Soufflé bridge."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass
from functools import lru_cache

from jsonschema import Draft202012Validator
from ruamel.yaml import YAML

from gnd import input_policy
from gnd.derivation_backends import BackendRefused, Plan, _kinds
from gnd.export.souffle import INPUT_ERRORS, wire
from gnd.export.souffle_types import SouffleLimits
from gnd.extensions import _rows_from_facts
from gnd.model import derivation_strata, iter_derivation_clauses
from gnd.model._authoring import load_meta_schema
from gnd.model_queries import named_elements, ordered_declared_roles, primitive_for


@dataclass(frozen=True)
class Projection:
    model: bytes
    population: bytes
    model_format: str
    population_format: str
    identity: str
    selected: bool
    input_rows: int
    encoded_cells: int


def _semantic_type(value):
    """Treat YAML scalar subclasses as their Python value type."""
    for kind in (dict, list, bool, int, float, str):
        if isinstance(value, kind):
            return kind
    return type(value)


def _same_payload(left, right) -> bool:
    """Compare normalized clauses, retaining Boolean, Integer and Float identity."""
    kind = _semantic_type(left)
    if kind is not _semantic_type(right):
        return False
    if kind is dict:
        return left.keys() == right.keys() and all(
            _same_payload(left[key], right[key]) for key in left
        )
    if kind is list:
        return len(left) == len(right) and all(
            _same_payload(a, b) for a, b in zip(left, right, strict=True)
        )
    return left == right


def _references(value):
    """Use the model validator's declared fact-reference vocabulary."""
    return set(named_elements(value, "fact_types"))


@lru_cache(maxsize=1)
def _inline_validator() -> Draft202012Validator:
    schema = load_meta_schema()
    return Draft202012Validator({
        "$ref": "#/$defs/inline_constraint", "$defs": schema["$defs"],
    })


def _survives(
    value, selected: set[str], objects: set[str], host: str | None = None,
) -> bool:
    refs = _references(value)
    object_refs = set(named_elements(value, "object_types"))
    if host is not None:
        # A fact's ID proves local scope only for a declared inline constraint.
        if not _inline_validator().is_valid(value):
            raise BackendRefused("souffle", "unsupported-closure")
        refs.add(host)
    if not refs and not object_refs:
        raise BackendRefused("souffle", "unsupported-closure")
    inside = bool(refs & selected or object_refs & objects)
    outside = bool(refs - selected or object_refs - objects)
    if inside and outside or value.get("type") == "guarded" and outside:
        raise BackendRefused("souffle", "unsupported-closure")
    return not outside


def projection_identity(snapshot: dict, selected: set[str]) -> str:
    return hashlib.sha256(
        len(snapshot["model"]).to_bytes(8, "big") + snapshot["model"]
        + snapshot["population"] + wire(sorted(selected))
    ).hexdigest()


def _original_document(raw: bytes, suffix: str, limits: SouffleLimits):
    """Read already admitted source bytes without applying witness ceilings."""
    bound = input_policy.require_byte_bound(
        "original document", max(limits.document_bytes, len(raw))
    )
    if suffix == ".json":
        return input_policy.loads(raw, max_bytes=bound)
    if suffix in {".yaml", ".yml"}:
        input_policy.guard_yaml(raw, max_bytes=bound, max_depth=limits.container_depth)
        loader = YAML(typ="safe")
        loader.allow_duplicate_keys = False
        return loader.load(raw)
    raise ValueError("unsupported source format")


def project(snapshot: dict, plan: Plan, limits: SouffleLimits) -> Projection:
    """Project only validated source facts and clauses; retain original identity."""
    try:
        # PreparedDerivations admitted these source bytes. Native ceilings bind
        # the serialized projection below, not the irrelevant original rows.
        model = _original_document(snapshot["model"], snapshot["model_format"], limits)
        population = _original_document(
            snapshot["population"], snapshot["population_format"], limits
        )
        facts = model["fact_types"]
        by_id = {fact["id"]: fact for fact in facts}
        if len(by_id) != len(facts):
            raise ValueError("duplicate fact type")
        original_heads = {name for name, fact in by_id.items() if fact.get("derivation")}
        selected = set(plan.heads) | set(plan.base)
        if not plan.heads or not set(plan.heads) <= original_heads or not selected <= by_id.keys():
            raise ValueError("invalid selection")
        # Bind private role tuples to the same validated source declarations
        # and strict primitive resolver used by common plan construction.
        objects = {item["id"]: item for item in model.get("object_types", ())}
        for name in selected:
            expected_roles = tuple(
                (role["role_name"], primitive_for(role["object_type"], objects,
                                                   variant="strict"))
                for role in ordered_declared_roles(by_id[name])
            )
            if name in plan.roles and plan.roles[name] != expected_roles:
                raise ValueError("changed source roles")
            if name in plan.base and plan.base[name].roles != expected_roles:
                raise ValueError("changed source roles")
        # Prepared derivations admits only standalone models. Direct callers
        # cannot supply the external bytes needed to prove reference ownership.
        if model.get("reference_populations"):
            raise BackendRefused("souffle", "unsupported-closure")
        # The renderer visits every source clause. Bind the plan used for work
        # accounting to the same normalized clauses before computing that bound.
        groups = tuple(
            tuple(members) for members in derivation_strata(model)
            if set(members) & set(plan.heads)
        )
        if (plan.heads != tuple(head for group in groups for head in group)
                or tuple(component.heads for component in plan.components) != groups):
            raise ValueError("changed source components")
        for component in plan.components:
            members = set(component.heads)
            recursive = len(members) > 1 or any(
                atom["fact_type"] in members
                for clause in component.clauses
                for atom in clause.rule.get("body", ())
            )
            expected = {
                (head, index): normalized
                for head in component.heads
                for index, normalized in enumerate(iter_derivation_clauses(
                    by_id[head].get("derivation_rule")
                ))
            }
            seen = set()
            for clause in component.clauses:
                key = (clause.head, clause.index)
                if (clause.head not in component.heads or type(clause.index) is not int
                        or key not in expected or key in seen
                        or not _same_payload(
                            clause.source_rule, by_id[clause.head].get("derivation_rule")
                        )
                        or not _same_payload(clause.rule, expected[key])
                        or clause.kinds != _kinds(expected[key], recursive=recursive)):
                    raise ValueError("changed source clause")
                seen.add(key)
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ())):
                    if atom["fact_type"] not in selected:
                        raise ValueError("missing dependency")
                aggregate = clause.rule.get("aggregate")
                if aggregate and aggregate.get("domain") and aggregate["domain"]["fact_type"] not in selected:
                    raise ValueError("missing aggregate domain")
            if seen != expected.keys():
                raise ValueError("missing source clause")
        for head in plan.heads:
            if head not in by_id or not by_id[head].get("derivation"):
                raise ValueError("head mismatch")
        covered = set(population["population"].get("covers", ()))
        for name, relation in plan.base.items():
            if name in original_heads:
                continue
            if relation.covered != (name in covered):
                raise ValueError("changed base coverage")
            rows = _rows_from_facts(relation.roles, population.get("facts", {}).get(name, ()))
            if rows != relation.rows:
                raise ValueError("changed base rows")
        identity = projection_identity(snapshot, selected)
        projected_facts = {
            name: rows for name, rows in population.get("facts", {}).items() if name in selected
        }
        input_rows = sum(map(len, projected_facts.values()))
        encoded_cells = sum(len(row) for rows in projected_facts.values() for row in rows)
        if set(plan.heads) == original_heads and selected == set(by_id):
            return Projection(snapshot["model"], snapshot["population"],
                              "yaml" if snapshot["model_format"] in {".yaml", ".yml"} else "json",
                              "yaml" if snapshot["population_format"] in {".yaml", ".yml"} else "json",
                              identity, False, input_rows, encoded_cells)
        # Object references can carry a selected fact's meaning through a
        # subtype, an identifying value type, or an objectified fact.
        object_types = model.get("object_types", ())
        objects_by_id = {item["id"]: item for item in object_types}
        retained_objects = {
            role["object_type"] for fact in facts if fact["id"] in selected
            for role in fact.get("roles", ())
        } | {
            fact["objectified_as"] for fact in facts if fact["id"] in selected
            and fact.get("objectified_as")
        }
        children = {}
        for item in object_types:
            for parent in item.get("subtype_of") or ():
                children.setdefault(parent, set()).add(item["id"])
        pending = list(retained_objects)
        while pending:
            item = objects_by_id.get(pending.pop())
            if item is None:
                raise BackendRefused("souffle", "unsupported-closure")
            reference = item.get("reference") or {}
            dependencies = set(item.get("subtype_of") or ())
            dependencies.update(
                reference[key] for key in ("value_type", "measure_type")
                if key in reference
            )
            dependencies.update(children.get(item["id"], ()))
            dependencies.update(named_elements(
                item.get("derivation_rule", {}), "object_types"
            ))
            for name in dependencies - retained_objects:
                retained_objects.add(name)
                pending.append(name)
        if any(
            fact.get("objectified_as") in retained_objects
            for fact in facts if fact["id"] not in selected
        ) or any(
            _references(item.get("derivation_rule", {})) - selected
            for item in object_types if item["id"] in retained_objects
        ):
            raise BackendRefused("souffle", "unsupported-closure")
        retained_constraints = [
            constraint for constraint in model.get("constraints", ())
            if _survives(constraint, selected, retained_objects)
        ]
        for fact in facts:
            for constraint in fact.get("constraints", ()):
                _survives(constraint, selected, retained_objects, fact["id"])
        if model.get("operations"):
            raise BackendRefused("souffle", "unsupported-closure")
        projected_model = dict(model)
        projected_model["fact_types"] = [fact for fact in facts if fact["id"] in selected]
        projected_model["object_types"] = [
            item for item in object_types if item["id"] in retained_objects
        ]
        projected_model["constraints"] = retained_constraints
        projected_population = dict(population)
        projected_population["facts"] = projected_facts
        if "instances" in projected_population:
            projected_population["instances"] = {
                name: rows for name, rows in population["instances"].items()
                if name in retained_objects
            }
        header = dict(population["population"])
        header["covers"] = [name for name in header.get("covers", ()) if name in selected]
        projected_population["population"] = header
        # Assertions for excluded derived heads are never silently discarded.
        if any(population.get("facts", {}).get(name) for name in original_heads - selected):
            raise BackendRefused("souffle", "unsupported-closure")
        return Projection(wire(projected_model), wire(projected_population),
                          "json", "json", identity, True, input_rows, encoded_cells)
    except BackendRefused:
        raise
    except (*INPUT_ERRORS, AttributeError, OverflowError) as error:
        raise BackendRefused("souffle", "malformed-result") from error
