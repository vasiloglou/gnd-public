"""Source-bound, dependency-closed inputs for the private Soufflé bridge."""
from __future__ import annotations

import hashlib
from dataclasses import dataclass

from ruamel.yaml import YAML

from gnd import input_policy
from gnd.derivation_backends import BackendRefused, Plan
from gnd.export.souffle import INPUT_ERRORS, wire
from gnd.export.souffle_types import SouffleLimits
from gnd.terms import where_uses_membership


@dataclass(frozen=True)
class Projection:
    model: bytes
    population: bytes
    model_format: str
    population_format: str
    identity: str
    selected: bool


def _references(value):
    """Find typed fact references inside a validated constraint tree."""
    if isinstance(value, dict):
        if "fact_type" in value:
            yield value["fact_type"]
        for child in value.values():
            yield from _references(child)
    elif isinstance(value, list):
        for child in value:
            yield from _references(child)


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
        for component in plan.components:
            for clause in component.clauses:
                if clause.source_rule != by_id[clause.head].get("derivation_rule"):
                    source_rule = by_id[clause.head].get("derivation_rule") or {}
                    clauses = source_rule.get("clauses", [source_rule])
                    if any(where_uses_membership(item.get("where")) for item in clauses):
                        raise BackendRefused("souffle", "unsupported-feature")
                    raise ValueError("changed source clause")
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ())):
                    if atom["fact_type"] not in selected:
                        raise ValueError("missing dependency")
                aggregate = clause.rule.get("aggregate")
                if aggregate and aggregate.get("domain") and aggregate["domain"]["fact_type"] not in selected:
                    raise ValueError("missing aggregate domain")
        for head in plan.heads:
            if head not in by_id or not by_id[head].get("derivation"):
                raise ValueError("head mismatch")
        identity = projection_identity(snapshot, selected)
        if set(plan.heads) == original_heads and selected == set(by_id):
            return Projection(snapshot["model"], snapshot["population"],
                              "yaml" if snapshot["model_format"] in {".yaml", ".yml"} else "json",
                              "yaml" if snapshot["population_format"] in {".yaml", ".yml"} else "json",
                              identity, False)
        # A guarded constraint touching a retained fact may not disappear with
        # an excluded relation. An unidentifiable guard is treated as applicable.
        for constraint in model.get("constraints", ()):
            refs = set(_references(constraint))
            if constraint.get("type") == "guarded" and (not refs or refs & selected):
                raise BackendRefused("souffle", "unsupported-closure")
        for fact in facts:
            if fact["id"] not in selected:
                continue
            for constraint in fact.get("constraints", ()):
                if constraint.get("type") == "guarded":
                    raise BackendRefused("souffle", "unsupported-closure")
        projected_model = dict(model)
        projected_model["fact_types"] = [fact for fact in facts if fact["id"] in selected]
        projected_model["constraints"] = [
            constraint for constraint in model.get("constraints", ())
            if set(_references(constraint)) <= selected
        ]
        projected_population = dict(population)
        projected_population["facts"] = {
            name: rows for name, rows in population.get("facts", {}).items() if name in selected
        }
        header = dict(population["population"])
        header["covers"] = [name for name in header.get("covers", ()) if name in selected]
        projected_population["population"] = header
        # Assertions for excluded derived heads are never silently discarded.
        if any(population.get("facts", {}).get(name) for name in original_heads - selected):
            raise BackendRefused("souffle", "unsupported-closure")
        return Projection(wire(projected_model), wire(projected_population),
                          "json", "json", identity, True)
    except BackendRefused:
        raise
    except (*INPUT_ERRORS, AttributeError, OverflowError) as error:
        raise BackendRefused("souffle", "malformed-result") from error
