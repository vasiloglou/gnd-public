"""Project a validated asserted snapshot into the finite graph traversal."""
from __future__ import annotations

from collections.abc import Mapping

from gnd import disclosure
from gnd.checking_service import resolve_model, resolve_population
from gnd.errors import ModelLoadError, ModelValidationError, PopulationLoadError
from gnd.graphs import (
    MAX_GRAPH_EDGES,
    GraphInputError,
    count_simple_paths,
    graph_scalar,
    path_limits,
)
from gnd.model_index import ModelIndex
from gnd.model_queries import reference_fact_ids
from gnd.popvalidate import _PRIMITIVE_PREDICATES
from gnd.redaction import RedactionPolicy


def _empty(status, reason, coverage=None):
    return {"status":status, "reason":reason, "coverage":coverage, "count":None, "shortest_edge_ids":None,
            "work_used":None}


def _binding(index, binding, owned):
    if not isinstance(binding, Mapping) or set(binding) != {"fact_type", "id", "source", "target"}:
        raise GraphInputError("invalid-binding")
    if not all(type(value) is str for value in binding.values()):
        raise GraphInputError("invalid-binding")
    name = binding["fact_type"]
    roles = (binding["id"], binding["source"], binding["target"])
    fact = index.fact_type(name)
    if fact is None or len(set(roles)) != 3:
        raise GraphInputError("invalid-binding")
    if fact.get("derivation", "asserted") != "asserted" or name in owned:
        raise GraphInputError("unsupported-relation")
    types = tuple(index.role_object_type(name, role) for role in roles)
    if None in types or types[1] != types[2]:
        raise GraphInputError("incompatible-role-binding")
    primitives = tuple(index.primitive(obj, variant="strict") for obj in types)
    if any(primitive not in _PRIMITIVE_PREDICATES or primitive in {"Decimal", "Rational"} for primitive in primitives):
        raise GraphInputError("unsupported-endpoint-or-id-type")
    return name, roles, types, primitives[1]


def graph_paths(model, population, source, target, *, edges, terminal=None, max_hops=16, max_work=100_000):
    """Count routes through explicitly bound, covered relations. All refusals use fixed reasons."""
    try:
        mode = disclosure.resolve()
        if mode == "customer":
            return _empty("withheld", "disclosure-policy")
        checked_model, _ = resolve_model(model, safe=True)
        if RedactionPolicy.from_model(checked_model).active:
            return _empty("withheld", "disclosure-policy")
        path_limits(max_hops, max_work)
        graph_scalar(source)
        graph_scalar(target)
        index = ModelIndex.for_model(checked_model)
        owned = {name for declaration in checked_model.reference_populations for name in reference_fact_ids(declaration)}
        main = _binding(index, edges, owned)
        end = None if terminal is None else _binding(index, terminal, owned)
        if end is not None and end[2] != main[2]:
            raise GraphInputError("incompatible-terminal-binding")
        validator = _PRIMITIVE_PREDICATES[main[3]]
        if not validator(source) or not validator(target):
            raise GraphInputError("endpoint-type-mismatch")
        pop, _ = resolve_population(population, model=checked_model, name="population")
        if not pop.matches_validation_marker(checked_model):
            raise GraphInputError("unvalidated-snapshot")
        relations = [main] if end is None else [main, end]
        covered = set(pop.covers)
        coverage = {name:name in covered for name, *_ in relations}
        if not all(coverage.values()):
            return _empty("indeterminate", "uncovered-relation", coverage)
        if sum(len(pop.facts.get(name, ())) for name, *_ in relations) > MAX_GRAPH_EDGES:
            raise GraphInputError("edge-input-limit")
        projected = []
        for name, roles, *_ in relations:
            rows = []
            for row in pop.facts.get(name, ()):
                values = tuple(row[role] for role in roles)
                if any(isinstance(value, dict) and set(value) == {"$opaque"} for value in values):
                    return _empty("indeterminate", "opaque-value", coverage)
                rows.append(values)
            projected.append(rows)
        result = count_simple_paths(projected[0], source, target, max_hops=max_hops, max_work=max_work,
                                    terminal_edges=projected[1] if end is not None else ())
        if not pop.matches_validation_marker(checked_model):
            raise GraphInputError("unvalidated-snapshot")
        return {**result, "coverage":coverage}
    except GraphInputError as error:
        return _empty("refused", str(error))
    except (ModelValidationError, ModelLoadError, PopulationLoadError, OSError, ValueError, TypeError):
        return _empty("refused", "invalid-input")
