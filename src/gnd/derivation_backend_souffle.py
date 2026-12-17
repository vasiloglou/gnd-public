"""Private verified Soufflé bridge for prepared dependency closures.

Registration is deliberately external: the public reserved name stays unavailable
until a caller explicitly injects this adapter.
"""
from __future__ import annotations

import json
import shutil
import signal
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path

from gnd.derivation_backend_souffle_projection import Projection, project, projection_identity
from gnd.derivation_backends import (
    DEADLINE_SECONDS,
    MAX_INTERMEDIATE_ROWS,
    MAX_OUTPUT_BYTES,
    MAX_RETURNED_CELLS,
    BackendRefused,
    Plan,
    check_compile_budget,
)
from gnd.export.souffle import parse, render_souffle
from gnd.export.souffle_io import verify_souffle_bundle, write_souffle_bundle
from gnd.export.souffle_runtime import run_souffle
from gnd.export.souffle_types import DEFAULT_LIMITS, SouffleLimits, checked_limits
from gnd.terms import where_uses_membership

_BACKEND = "souffle"
_SUPPORTED = frozenset({"String", "Boolean", "Integer", "Number", "Date"})


def _terminate(_signum, _frame):
    """Unwind native command cleanup when the shared parent terminates a worker."""
    raise SystemExit(1)


@dataclass
class PreparedBundle:
    """An exclusively owned, verified bundle bound to original snapshot bytes."""

    directory: tempfile.TemporaryDirectory
    path: Path
    files: dict[str, bytes]
    heads: tuple[str, ...]
    roles: dict[str, tuple[tuple[str, str | None], ...]]
    intermediate_rows: int
    projection: Projection | None = None
    source: dict | None = None
    plan: Plan | None = None
    fit: dict | None = None

    def close(self) -> None:
        self.directory.cleanup()


def _refusal(code: int) -> BackendRefused:
    return BackendRefused(
        _BACKEND,
        {2: "unsupported-feature", 3: "malformed-result", 4: "resource-limit"}.get(
            code, "malformed-result"
        ),
    )


def _format(suffix: str) -> str:
    if suffix == ".json":
        return "json"
    if suffix in {".yaml", ".yml"}:
        return "yaml"
    raise BackendRefused(_BACKEND, "unsupported-feature")


def _work_bound(plan: Plan) -> int:
    """Prove a bound for positive joins, count helpers and recursive rounds."""
    domains: dict[str, set[str]] = {}
    for relation in plan.base.values():
        for row in relation.rows:
            for value, (_role, primitive) in zip(row, relation.roles, strict=True):
                domains.setdefault(str(primitive), set()).add(json.dumps(value, sort_keys=True))
    relation_roles = {name: relation.roles for name, relation in plan.base.items()}
    relation_roles.update(plan.roles)
    head_clauses = {head: [] for head in plan.heads}
    for component in plan.components:
        for clause in component.clauses:
            head_clauses[clause.head].append(clause)
            sites = [(clause.head, clause.rule["head"])]
            sites.extend(
                (atom["fact_type"], atom["bind"])
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ()))
            )
            for name, terms in sites:
                if name not in relation_roles:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                for role, primitive in relation_roles[name]:
                    value = terms[role]
                    if type(value) is str and value.startswith("$"):
                        continue
                    domains.setdefault(str(primitive), set()).add(
                        json.dumps(value, sort_keys=True)
                    )
    widths = {primitive: len(values) for primitive, values in domains.items()}
    if any(clause.rule.get("aggregate") for cs in head_clauses.values() for clause in cs):
        # A count may range over a derived relation, beyond input cardinality.
        widths["Integer"] = MAX_INTERMEDIATE_ROWS
        widths["Number"] = MAX_INTERMEDIATE_ROWS
    counts = {name: len(relation.rows) for name, relation in plan.base.items()}
    role_bounds = {}
    for head, roles in plan.roles.items():
        clauses = head_clauses[head]
        count_roles = set()
        if clauses and all(clause.rule.get("aggregate") for clause in clauses):
            count_roles = {
                role
                for clause in clauses
                for role, term in clause.rule["head"].items()
                if term == clause.rule["aggregate"]["as"]
            }
        cardinality = max(1, len(clauses)) if count_roles else 1
        for role, primitive in roles:
            if role not in count_roles:
                cardinality *= max(1, widths.get(str(primitive), 0))
                cardinality = min(cardinality, MAX_INTERMEDIATE_ROWS + 1)
        role_bounds[head] = cardinality
    total = 0
    for component in plan.components:
        members = set(component.heads)
        recursive = any(
            atom["fact_type"] in members
            for clause in component.clauses
            for atom in clause.rule.get("body", ())
        )
        if recursive:
            for head in members:
                counts[head] = role_bounds[head]
                if counts[head] > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
        sizes = {head: 0 for head in members}
        clause_sizes = []
        for clause in component.clauses:
            size = 1
            for atom in clause.rule.get("body", ()):
                name = atom["fact_type"]
                if name not in counts:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                size *= counts[name]
                if size > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
            sizes[clause.head] += size
            clause_sizes.append((clause, size))
        if not recursive:
            for head in members:
                # A head cannot emit more rows than its supplying joins. This
                # keeps an unrelated aggregate's Integer domain from inflating
                # a copy head while retaining the role-domain ceiling.
                counts[head] = min(role_bounds[head], sizes[head])
        rounds = 1 + sum(counts[head] for head in members) if recursive else 1
        for clause, size in clause_sizes:
            # Count materializes both a contribution and an aggregate relation.
            total += size * rounds * (2 if clause.rule.get("aggregate") else 1)
            if total > MAX_INTERMEDIATE_ROWS:
                raise BackendRefused(_BACKEND, "resource-limit")
    return total

def prepare_bundle(snapshot: dict, plan: Plan, *, limits: SouffleLimits = DEFAULT_LIMITS) -> PreparedBundle:
    """Render and verify a source-bound selected closure from retained bytes."""
    checked_limits(limits)
    check_compile_budget(plan, _BACKEND)
    if not isinstance(snapshot, dict) or set(snapshot) != {
        "model", "population", "model_format", "population_format"
    }:
        raise BackendRefused(_BACKEND, "malformed-result")
    _format(snapshot["model_format"])
    _format(snapshot["population_format"])
    if not plan.heads:
        raise BackendRefused(_BACKEND, "unsupported-closure")
    projection = project(snapshot, plan, limits)
    derived = set(plan.heads)
    if not derived or set(plan.roles) != derived:
        raise BackendRefused(_BACKEND, "unsupported-closure")
    for roles in (*plan.roles.values(), *(relation.roles for relation in plan.base.values())):
        if any(primitive not in _SUPPORTED for _role, primitive in roles):
            raise BackendRefused(_BACKEND, "unsupported-feature")
    work = _work_bound(plan)
    rendered = render_souffle(
        projection.model, projection.population,
        model_format=projection.model_format,
        candidate_format=projection.population_format, limits=limits,
    )
    if rendered.exit_code:
        raise _refusal(rendered.exit_code)
    files = rendered.files
    if (files.get("inputs/model.json") != projection.model
            or files.get("inputs/candidate.json") != projection.population):
        raise BackendRefused(_BACKEND, "malformed-result")
    symbols = parse(files["symbols.json"], "json", limits)
    relations = symbols.get("relations", ())
    mapped = {
        relation["fact_type"]: relation for relation in relations if relation["derived"]
    }
    if set(mapped) != derived or len(mapped) != len(derived):
        raise BackendRefused(_BACKEND, "malformed-result")
    for head in plan.heads:
        actual_roles = tuple(
            (role["name"], role["primitive"]) for role in mapped[head]["roles"]
        )
        if actual_roles != plan.roles[head]:
            raise BackendRefused(_BACKEND, "malformed-result")
    private = tempfile.TemporaryDirectory(prefix="gnd-derivation-souffle-")
    path = Path(private.name) / "bundle"
    try:
        published = write_souffle_bundle(rendered, path, raw=True)
        if published.exit_code:
            raise _refusal(published.exit_code)
        verified = verify_souffle_bundle(path, limits=limits)
        if verified.exit_code or verified.files != files:
            raise BackendRefused(_BACKEND, "malformed-result")
        fit = {
            "projection_identity": projection.identity,
            "projected": projection.selected,
            "input_bytes": len(projection.population),
            "input_rows": rendered.counts["input_rows"],
            "encoded_cells": rendered.counts["encoded_cells"],
            "emission_visits": rendered.counts["emission_visits"],
            "intermediate_rows": work,
            "bundle_bytes": sum(map(len, files.values())),
        }
        return PreparedBundle(private, path, files, plan.heads, plan.roles, work,
                              projection, dict(snapshot), plan, fit)
    except BaseException:
        private.cleanup()
        raise


def execute_bundle(
    bundle: PreparedBundle, *, executable: str = "souffle",
    limits: SouffleLimits = DEFAULT_LIMITS, deadline: float | None = None,
) -> dict:
    """Execute only verified bytes and return complete raw rows for validation."""
    checked_limits(limits)
    if deadline is None:
        deadline = time.monotonic() + min(DEADLINE_SECONDS, limits.native_seconds)
    if time.monotonic() >= deadline:
        raise BackendRefused(_BACKEND, "timeout")
    if getattr(bundle, "projection", None) is not None:
        selected = set(bundle.plan.heads) | set(bundle.plan.base)
        if (projection_identity(bundle.source, selected) != bundle.projection.identity
                or bundle.files.get("inputs/model.json") != bundle.projection.model
                or bundle.files.get("inputs/candidate.json") != bundle.projection.population):
            raise BackendRefused(_BACKEND, "malformed-result")
    verified = verify_souffle_bundle(bundle.path, limits=limits)
    if verified.exit_code or verified.files != bundle.files:
        raise BackendRefused(_BACKEND, "malformed-result")
    if time.monotonic() >= deadline:
        raise BackendRefused(_BACKEND, "timeout")
    timings = {}
    result = run_souffle(
        bundle.path, executable=executable, limits=limits,
        deadline=deadline, strict_rows=True, timings=timings,
    )
    if getattr(bundle, "fit", None) is not None:
        bundle.fit["runtime_seconds"] = timings
    if result["exit_code"]:
        reason = result["reason"]
        if reason in {"tool-timeout"}:
            safe = "timeout"
        elif reason in {"tool-absent", "tool-version-unsupported", "tool-platform-unsupported"}:
            safe = "missing-runtime"
        elif reason in {"output-limit", "work-limit"}:
            safe = "resource-limit"
        elif reason in {"output-invalid", "output-partial", "input-invalid"}:
            safe = "malformed-result"
        else:
            safe = "execution-failure"
        raise BackendRefused(_BACKEND, safe)
    if result["tool"]["version"] != "2.5" or result["tool"]["word_size"] != 64:
        raise BackendRefused(_BACKEND, "missing-runtime")
    values = result["extensions"]
    if not isinstance(values, dict) or set(values) != set(bundle.heads):
        raise BackendRefused(_BACKEND, "malformed-result")
    rows = {}
    returned_cells = 0
    for head in bundle.heads:
        expected = bundle.roles[head]
        collected = []
        for row in values[head]:
            if len(row) != len(expected):
                raise BackendRefused(_BACKEND, "malformed-result")
            if any(
                cell.get("primitive") != primitive
                for cell, (_role, primitive) in zip(row, expected, strict=True)
            ):
                raise BackendRefused(_BACKEND, "malformed-result")
            returned_cells += len(row)
            if returned_cells > MAX_RETURNED_CELLS:
                raise BackendRefused(_BACKEND, "resource-limit")
            collected.append([cell["value"] for cell in row])
        rows[head] = collected
    payload = {"relations": rows, "intermediate_rows": bundle.intermediate_rows}
    try:
        encoded = json.dumps(
            {"result": payload}, ensure_ascii=False, allow_nan=False,
            separators=(",", ":"),
        ).encode("utf-8")
    except (TypeError, ValueError):
        raise BackendRefused(_BACKEND, "malformed-result") from None
    if len(encoded) > MAX_OUTPUT_BYTES:
        raise BackendRefused(_BACKEND, "resource-limit")
    return payload


@dataclass
class SouffleAdapter:
    """Picklable private adapter; the caller owns registration and qualification."""

    executable: str = "souffle"
    limits: SouffleLimits = DEFAULT_LIMITS
    _bundle: PreparedBundle | None = None
    _prior_handler: object | None = None

    def runtime_available(self) -> bool:
        return shutil.which(self.executable) is not None

    def supports(self, kind, clause) -> bool:
        return (
            kind in {"positive", "negation", "aggregate", "filter", "recursive"}
            and not where_uses_membership(clause.rule.get("where"))
        )

    def compile(self, plan: Plan, documents: dict) -> PreparedBundle:
        self._prior_handler = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, _terminate)
        self._bundle = prepare_bundle(documents, plan, limits=self.limits)
        return self._bundle

    def execute(self, compiled: PreparedBundle, _base: dict) -> dict:
        return execute_bundle(
            compiled, executable=self.executable, limits=self.limits,
            deadline=time.monotonic() + min(4.0, self.limits.native_seconds),
        )

    def close(self) -> None:
        try:
            if self._bundle is not None:
                self._bundle.close()
                self._bundle = None
        finally:
            if self._prior_handler is not None:
                signal.signal(signal.SIGTERM, self._prior_handler)
                self._prior_handler = None
