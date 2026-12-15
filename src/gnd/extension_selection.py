"""Select bounded rows observed during a checker execution, respecting coverage and disclosure."""
from __future__ import annotations

from contextlib import contextmanager

from gnd.extension_preparation import CHECKED_EXTENSIONS
from gnd.model import _derivation_dependency_closures
from gnd.model_index import ModelIndex
from gnd.redaction import RedactionPolicy


def extension_request(fact_types, max_rows):
    """Validate the joint selection before accepting other check inputs."""
    if not isinstance(fact_types, (tuple, list)) or not 1 <= len(fact_types) <= 64:
        raise ValueError("fact_types must contain between one and 64 identifiers")
    requested = tuple(fact_types)
    if (not all(isinstance(identifier, str) and identifier for identifier in requested)
            or len(set(requested)) != len(requested)):
        raise ValueError("fact_types must contain distinct nonempty identifiers")
    if type(max_rows) is not int or not 0 <= max_rows <= 10_000:
        raise ValueError("max_rows must be an integer between zero and 10000")
    return requested


@contextmanager
def selected_extensions(requested, max_rows, *, raw=False):
    """Capture bounded, complete derived rows from a single checker execution."""
    selected = {key: {"fact_type": key, "status": "unavailable"} for key in requested}

    def observe(checked_model, checked_population, extensions):
        index = ModelIndex.for_model(checked_model)
        policy = RedactionPolicy.from_model(checked_model)
        closures = _derivation_dependency_closures(checked_model.model_dump())
        covered = set(checked_population.covers)
        unavailable = getattr(extensions, "unavailable", {})
        possible = getattr(extensions, "possible", {})
        remaining = max_rows
        for key in requested:
            fact = index.fact_type(key)
            if fact is None or not isinstance(fact.get("derivation_rule"), dict):
                continue
            item = selected[key]
            if not raw and (policy.fact_roles(key) or policy.derivation_roles(key)):
                item["status"] = "protected"
                continue
            inputs, complete, _reason = closures.get(key, ((), False, None))
            relation = extensions.get(key)
            if (not complete or not covered.issuperset(inputs) or relation is None
                    or key in unavailable or possible.get(key)):
                continue
            if len(relation.rows) > remaining:
                item["status"] = "output-limit"
                continue
            roles = tuple(role for role, _primitive in relation.roles)
            item.update(status="complete", rows=[dict(zip(roles, row, strict=True)) for row in relation.rows])
            remaining -= len(relation.rows)

    token = CHECKED_EXTENSIONS.set(observe)
    try:
        yield selected
    finally:
        CHECKED_EXTENSIONS.reset(token)
