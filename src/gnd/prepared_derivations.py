"""One privately owned model and population evaluation snapshot."""

from __future__ import annotations

import copy
import os
from pathlib import Path
from threading import Lock

from gnd.disclosure import values_allowed
from gnd.extension_selection import extension_request
from gnd.extensions import _base_relations, _calculate_prepared_relations, _prepare_opaque_base
from gnd.input_policy import require_byte_bound
from gnd.model import _derivation_dependency_closures, derivation_dependencies, load_model
from gnd.model_index import ModelIndex
from gnd.population import load_population
from gnd.redaction import RedactionPolicy


class PreparedDerivations:
    """Evaluate structured heads against one validated, exclusively owned snapshot."""

    def __init__(self, model, population, base):
        self._model = model
        self._base, self._affected = _prepare_opaque_base(model, base, population=population)
        self._dependencies = derivation_dependencies(model.model_dump())
        self._covered = frozenset(population.covers)
        self._index = ModelIndex.for_model(model)
        self._closures = _derivation_dependency_closures(model.model_dump())
        self._policy = RedactionPolicy.from_model(model)
        self._lock = Lock()
        self._closed = False

    def __enter__(self):
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if self._closed:
                raise RuntimeError("prepared derivations are closed")
            return self
        finally:
            self._lock.release()

    def __exit__(self, _type, _value, _traceback):
        self.close()

    def close(self):
        """Idempotently release the snapshot; a concurrent evaluation refuses."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if not self._closed:
                self._closed = True
                self._model = None
                self._base = None
                self._affected = frozenset()
                self._dependencies = None
                self._index = None
                self._closures = None
                self._policy = None
                self._covered = frozenset()
        finally:
            self._lock.release()

    def _selection(self, requested):
        """Close all structured dependencies once for the whole request."""
        reachable = set()
        pending = [head for head in requested if head in self._dependencies]
        while pending:
            head = pending.pop()
            if head in reachable:
                continue
            reachable.add(head)
            pending.extend(dependency for dependency in self._dependencies.get(head, ())
                           if dependency not in reachable)
        heads = reachable.intersection(self._dependencies)
        base = {name: relation for name, relation in self._base.items()
                if name in reachable}
        return heads, base

    def evaluate(self, *, fact_types, max_rows=1000, unredacted=False):
        """Return bounded inferred rows in request order, without claim verdicts."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if self._closed:
                raise RuntimeError("prepared derivations are closed")
            requested = extension_request(fact_types, max_rows)
            raw = values_allowed(unredacted, "unredacted=True")
            heads, base = self._selection(requested)
            relations = _calculate_prepared_relations(self._model, base, heads=heads)
            unavailable = {
                head: failure
                for head, failure in getattr(relations, "unavailable", {}).items()
                if head not in self._affected
            }
            possible = getattr(relations, "possible", {})
            remaining = max_rows
            results = []
            for key in requested:
                item = {"fact_type": key, "status": "unavailable"}
                fact = self._index.fact_type(key)
                if fact is None or not isinstance(fact.get("derivation_rule"), dict):
                    item["reason"] = "unsupported-head"
                elif not raw and (
                    self._policy.fact_roles(key) or self._policy.derivation_roles(key)
                ):
                    item["status"] = "protected"
                else:
                    leaves, complete, _reason = self._closures.get(key, ((), False, None))
                    if not complete or not self._covered.issuperset(leaves):
                        item["reason"] = "incomplete-coverage"
                    elif key in unavailable:
                        item["reason"] = unavailable[key].reason
                    elif key in self._affected or possible.get(key):
                        item["reason"] = "opaque-value"
                    elif (relation := relations.get(key)) is None:
                        item["reason"] = "missing-relation"
                    elif len(relation.rows) > remaining:
                        item["status"] = "output-limit"
                    else:
                        roles = tuple(role for role, _primitive in relation.roles)
                        item["status"] = "complete"
                        item["rows"] = [
                            {role: copy.deepcopy(value) for role, value in zip(roles, row, strict=True)}
                            for row in relation.rows
                        ]
                        remaining -= len(relation.rows)
                results.append(item)
            return results
        finally:
            self._lock.release()


def prepare_derivations(model, population, *, max_input_bytes=None):
    """Open two paths once. The population bound never raises the model cap."""
    if not isinstance(model, (str, os.PathLike)) or isinstance(model, bytes):
        raise TypeError("model must be a text path")
    if not isinstance(population, (str, os.PathLike)) or isinstance(population, bytes):
        raise TypeError("population must be a text path")
    model_path = os.fspath(model)
    population_path = os.fspath(population)
    if not isinstance(model_path, str) or not isinstance(population_path, str):
        raise TypeError("model and population must be text paths")
    if max_input_bytes is not None:
        require_byte_bound("max_input_bytes", max_input_bytes)
    model_file = Path(model_path)
    population_file = Path(population_path)
    for path in (model_file, population_file):
        try:
            # Path.resolve translates ELOOP to RuntimeError before Python 3.13.
            # Check both paths but keep their original names for format selection.
            os.path.realpath(path, strict=True)
        except FileNotFoundError:
            pass
    loaded_model = load_model(model_file)
    if loaded_model.includes or loaded_model.reference_populations or loaded_model._references is not None:
        raise ValueError("prepared derivations require a standalone model")
    loaded_population = load_population(
        population_file, model=loaded_model, max_input_bytes=max_input_bytes
    )
    if loaded_population._reference_combined or loaded_population._reference_context is not None:
        raise ValueError("prepared derivations require a standalone population")
    if not loaded_population.matches_validation_marker(loaded_model):
        raise ValueError("population validation marker does not match model")
    return PreparedDerivations(
        loaded_model, loaded_population, _base_relations(loaded_model, loaded_population)
    )
