"""One privately owned model and population evaluation snapshot."""

from __future__ import annotations

import copy
import os
import shutil
from collections.abc import Mapping
from dataclasses import replace
from pathlib import Path
from threading import Lock

from gnd.derivation_backends import (
    BackendRefused,
    PythonAdapter,
    build_plan,
    check_compile_budget,
    check_support,
    resolve,
)
from gnd.disclosure import values_allowed
from gnd.extension_selection import extension_request
from gnd.extensions import _base_relations, _calculate_prepared_relations, _prepare_opaque_base
from gnd.input_policy import require_byte_bound
from gnd.model import _derivation_dependency_closures, derivation_dependencies, load_model
from gnd.model_index import ModelIndex
from gnd.operation_backends import check_selected_operations
from gnd.population import load_population
from gnd.redaction import RedactionPolicy
from gnd.rule_backends import check_selected_constraints


def run_backend(adapter, model, index, dependencies, heads, base, documents,
                backend: str, calculator, *, session=None, snapshot_base=None,
                max_rows=1000, requested=None):
    """Execute the selected adapter after its applicable preflight checks."""
    if isinstance(adapter, PythonAdapter):
        return adapter.execute(model, base, heads, calculator)
    plan = build_plan(model, index, dependencies, heads, base, backend)
    if session is not None and backend == "duckdb" and requested is not None:
        plan = replace(plan, requested=tuple(requested))
    check_support(adapter, plan, backend)
    preflight = getattr(adapter, "preflight_plan", None)
    if preflight is not None:
        preflight(plan)
    check_compile_budget(plan, backend)
    if session is not None:
        return session.execute(
            adapter, plan, snapshot_base, dependencies, backend, max_rows
        )
    from gnd.derivation_backend_process import execute

    return execute(adapter, plan, documents, backend)


class PreparedDerivations:
    """Evaluate structured heads against one validated, exclusively owned snapshot."""

    def __init__(self, model, population, base, *, backend="python", adapter=None,
                 documents=None):
        self._backend = backend
        self._adapter = adapter
        self._documents = documents
        self._model = model
        self._population = population
        self._base, self._affected = _prepare_opaque_base(model, base, population=population)
        self._dependencies = derivation_dependencies(model.model_dump())
        self._covered = frozenset(population.covers)
        self._index = ModelIndex.for_model(model)
        self._closures = _derivation_dependency_closures(model.model_dump())
        self._policy = RedactionPolicy.from_model(model)
        self._lock = Lock()
        self._closed = False
        self._session = None
        self._snapshot_base = self._base
        if getattr(adapter, "snapshot_session", False):
            from gnd.derivation_backend_process import SnapshotSession

            needed = set().union(*self._dependencies.values()) if self._dependencies else set()
            self._snapshot_base = {
                name: relation for name, relation in self._base.items() if name in needed
            }
            self._session = SnapshotSession()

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
                if self._session is not None:
                    self._session.close()
                    self._session = None
                self._model = None
                self._population = None
                self._base = None
                self._snapshot_base = None
                self._affected = frozenset()
                self._dependencies = None
                self._index = None
                self._closures = None
                self._policy = None
                self._covered = frozenset()
                self._documents = None
                self._adapter = None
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
        """Return legacy ordered items, raising a safe exception on refusal."""
        result = self.evaluate_result(fact_types=fact_types, max_rows=max_rows,
                                      unredacted=unredacted)
        if result["status"] == "refused":
            raise BackendRefused(result["backend"], result["reason"])
        return result["extensions"]

    def evaluate_result(self, *, fact_types, max_rows=1000, unredacted=False):
        """Return an envelope with ordered items or an empty, safe refusal."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if self._closed:
                raise RuntimeError("prepared derivations are closed")
            requested = extension_request(fact_types, max_rows)
            raw = values_allowed(unredacted, "unredacted=True")
            try:
                results = self._evaluate_locked(requested, max_rows, raw)
            except BackendRefused as error:
                return {"backend": self._backend, "status": "refused",
                        "reason": error.reason, "extensions": []}
            return {"backend": self._backend, "status": "ok", "reason": None,
                    "extensions": results}
        finally:
            self._lock.release()

    def check_constraints(self, *, constraint_refs, max_examples=20, unredacted=False):
        """Return selected verdicts, raising the safe backend refusal on failure."""
        result = self.check_constraints_result(
            constraint_refs=constraint_refs, max_examples=max_examples,
            unredacted=unredacted,
        )
        if result["status"] == "refused":
            raise BackendRefused(result["backend"], result["reason"])
        return result["verdicts"]

    def check_constraints_result(self, *, constraint_refs, max_examples=20,
                                 unredacted=False):
        """Compare one selected rule set against the validated snapshot."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if self._closed:
                raise RuntimeError("prepared derivations are closed")
            if (type(constraint_refs) not in (list, tuple)
                    or not 1 <= len(constraint_refs) <= 64
                    or any(type(ref) is not str or not ref for ref in constraint_refs)
                    or len(set(constraint_refs)) != len(constraint_refs)):
                raise ValueError("constraint_refs must be 1 to 64 distinct nonempty strings")
            if type(max_examples) is not int or not 0 <= max_examples <= 100:
                raise ValueError("max_examples must be an integer from 0 to 100")
            if type(unredacted) is not bool:
                raise TypeError("unredacted must be a boolean")
            raw = values_allowed(unredacted, "unredacted=True")
            envelope = {"backend": self._backend, "kind": "constraints",
                        "status": "refused", "reason": None, "verdicts": []}
            try:
                envelope["verdicts"] = self._check_constraints_locked(tuple(constraint_refs), max_examples, raw)
            except BackendRefused as error:
                envelope["reason"] = error.reason
                return envelope
            envelope["status"] = "ok"
            return envelope
        finally:
            self._lock.release()

    def check_operations(self, steps, *, locators, compiled_operations=False,
                         max_examples=20, unredacted=False):
        """Return selected operation verdicts or raise a safe refusal."""
        result = self.check_operations_result(
            steps, locators=locators, compiled_operations=compiled_operations,
            max_examples=max_examples, unredacted=unredacted,
        )
        if result["status"] == "refused":
            raise BackendRefused(result["backend"], result["reason"])
        return result["verdicts"]

    def check_operations_result(self, steps, *, locators, compiled_operations=False,
                                max_examples=20, unredacted=False):
        """Compare bound step occurrences and standing obligations on this snapshot."""
        if not self._lock.acquire(blocking=False):
            raise RuntimeError("prepared derivations are busy")
        try:
            if self._closed:
                raise RuntimeError("prepared derivations are closed")
            if not isinstance(steps, Mapping):
                raise TypeError("steps must be a mapping")
            if (type(locators) not in (list, tuple) or not 1 <= len(locators) <= 64
                    or any(type(ref) is not str or not ref for ref in locators)
                    or len(set(locators)) != len(locators)):
                raise ValueError("locators must be 1 to 64 distinct nonempty strings")
            if type(max_examples) is not int or not 0 <= max_examples <= 100:
                raise ValueError("max_examples must be an integer from 0 to 100")
            if type(unredacted) is not bool or type(compiled_operations) is not bool:
                raise TypeError("unredacted and compiled_operations must be booleans")
            raw = values_allowed(unredacted, "unredacted=True")
            result = {"backend": self._backend, "kind": "operations",
                      "status": "refused", "reason": None, "verdicts": []}
            try:
                result["verdicts"] = check_selected_operations(
                    self._model, self._population, self._index, self._backend,
                    self._adapter, self._documents, steps, tuple(locators),
                    compiled_operations=compiled_operations, raw=raw,
                )
            except BackendRefused as error:
                result["reason"] = error.reason
                return result
            result["status"] = "ok"
            return result
        finally:
            self._lock.release()

    def _check_constraints_locked(self, refs, max_examples, raw):
        return check_selected_constraints(
            self._model, self._population, self._index, self._backend,
            self._adapter, refs, max_examples=max_examples, raw=raw,
        )

    def _head_status(self, key, raw):
        fact = self._index.fact_type(key)
        if fact is None or not isinstance(fact.get("derivation_rule"), dict):
            return {"fact_type": key, "status": "unavailable", "reason": "unsupported-head"}
        if not raw and (self._policy.fact_roles(key) or self._policy.derivation_roles(key)):
            return {"fact_type": key, "status": "protected"}
        leaves, complete, _reason = self._closures.get(key, ((), False, None))
        if not complete or not self._covered.issuperset(leaves):
            return {"fact_type": key, "status": "unavailable", "reason": "incomplete-coverage"}
        return None

    def _evaluate_locked(self, requested, max_rows, raw):
        classified = {key: self._head_status(key, raw) for key in requested}
        eligible = [key for key in requested if classified[key] is None
                    and key not in self._affected]
        selection = requested if isinstance(self._adapter, PythonAdapter) else eligible
        relations, unavailable, possible = {}, {}, {}
        if selection:
            heads, base = self._selection(selection)
            relations = run_backend(
                self._adapter, self._model, self._index, self._dependencies,
                heads, base, self._documents, self._backend,
                _calculate_prepared_relations, session=self._session,
                snapshot_base=self._snapshot_base, max_rows=max_rows,
                requested=selection,
            )
            unavailable = {head: failure
                           for head, failure in getattr(relations, "unavailable", {}).items()
                           if head not in self._affected}
            possible = getattr(relations, "possible", {})
        overflow = getattr(relations, "overflow", frozenset())
        remaining = max_rows
        results = []
        for key in requested:
            item = classified[key]
            if item is None:
                item = {"fact_type": key, "status": "unavailable"}
                if key in unavailable:
                    item["reason"] = unavailable[key].reason
                elif key in self._affected or possible.get(key):
                    item["reason"] = "opaque-value"
                elif (relation := relations.get(key)) is None:
                    item["reason"] = "missing-relation"
                elif key in overflow or len(relation.rows) > remaining:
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


def _runtime_path(backend, runtime):
    """Validate a caller-selected executable without exposing its path."""
    try:
        path = os.fspath(runtime)
        if (isinstance(path, str) and os.path.isabs(path)
                and os.path.isfile(path) and os.access(path, os.X_OK)):
            return path
    except (OSError, TypeError, ValueError):
        pass
    raise BackendRefused(backend, "missing-runtime")


def _public_adapter(backend, runtime):
    """Construct a fresh adapter at the public request boundary."""
    if backend == "duckdb":
        from gnd.derivation_backend_duckdb import DuckDBAdapter

        return DuckDBAdapter()
    if backend == "pyrel":
        from gnd.derivation_backend_pyrel import PyRelAdapter

        return PyRelAdapter(_runtime_path(backend, runtime))
    if backend == "souffle":
        from gnd.derivation_backend_souffle import SouffleAdapter

        if runtime is None:
            executable = shutil.which("souffle")
            if executable is None:
                raise BackendRefused(backend, "missing-runtime")
            runtime = os.path.abspath(executable)
        return SouffleAdapter(executable=_runtime_path(backend, runtime))
    raise BackendRefused(backend, "unqualified-backend")


def prepare_derivations(model, population, *, max_input_bytes=None, backend="python",
                        backend_runtime=None):
    """Open two paths once with a separately selected optional runtime."""
    if (backend_runtime is not None and isinstance(backend, str)
            and backend in {"python", "duckdb"}):
        raise ValueError("backend_runtime is supported only for pyrel and souffle")
    adapter = resolve(backend, factory=lambda name: _public_adapter(name, backend_runtime))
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
    documents = None
    if isinstance(adapter, PythonAdapter):
        loaded_model = load_model(model_file)
    else:
        from gnd.artifacts import read_regular_bounded
        from gnd.model import MAX_MODEL_BYTES, load_model_bytes
        from gnd.population import load_population_bytes, read_population_bytes

        model_bytes, _snapshot = read_regular_bounded(
            model_file.parent, model_file.name, max_bytes=MAX_MODEL_BYTES
        )
        population_bytes = read_population_bytes(
            population_file, max_input_bytes=max_input_bytes
        )
        loaded_model = load_model_bytes(model_bytes, source=model_file)
        documents = {"model": model_bytes, "population": population_bytes,
                     "model_format": model_file.suffix,
                     "population_format": population_file.suffix}
    if loaded_model.includes or loaded_model.reference_populations or loaded_model._references is not None:
        raise ValueError("prepared derivations require a standalone model")
    if isinstance(adapter, PythonAdapter):
        loaded_population = load_population(
            population_file, model=loaded_model, max_input_bytes=max_input_bytes
        )
    else:
        loaded_population = load_population_bytes(
            population_bytes, source=population_file, model=loaded_model,
            max_input_bytes=max_input_bytes,
        )
    if loaded_population._reference_combined or loaded_population._reference_context is not None:
        raise ValueError("prepared derivations require a standalone population")
    if not loaded_population.matches_validation_marker(loaded_model):
        raise ValueError("population validation marker does not match model")
    return PreparedDerivations(
        loaded_model, loaded_population, _base_relations(loaded_model, loaded_population),
        backend=backend, adapter=adapter, documents=documents,
    )
