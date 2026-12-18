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
from gnd.export.souffle import Unsupported, count_filter_supported, parse, render_souffle, token
from gnd.export.souffle_integer import filter_shape_supported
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

    directory: tempfile.TemporaryDirectory | None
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
        if self.directory is not None:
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


def _clause_supported(kind: str, clause, roles=None) -> bool:
    """Preflight the selected clause using the exporter's accepted forms."""
    if kind not in {"positive", "negation", "aggregate", "filter", "recursive"}:
        return False
    rule = clause.rule
    if where_uses_membership(rule.get("where")) or not count_filter_supported(rule):
        return False
    if rule.get("where") and not rule.get("aggregate") and not filter_shape_supported(rule, roles):
        return False
    sites = [(clause.head, rule["head"])]
    sites.extend((atom["fact_type"], atom["bind"])
                 for atom in (*rule.get("body", ()), *rule.get("negate", ())))
    for name, terms in sites:
        for role, value in terms.items():
            if isinstance(value, (dict, list)):
                return False
            if roles is not None and not (type(value) is str and value.startswith("$")):
                try:
                    primitive = dict(roles[name])[role]
                    if isinstance(value, int) and not isinstance(value, bool):
                        value = int(value)
                    token(value, primitive)
                except (Unsupported, ValueError, TypeError, KeyError):
                    return False
    return True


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
    counts = {name: len(relation.rows) for name, relation in plan.base.items()}
    count_dependent: set[str] = set()
    count_value_width = 0
    total = 0
    for component in plan.components:
        members = set(component.heads)
        recursive = any(
            atom["fact_type"] in members
            for clause in component.clauses
            for atom in clause.rule.get("body", ())
        )
        own_count_width = 0
        for clause in component.clauses:
            if not clause.rule.get("aggregate"):
                continue
            size = 1
            for atom in clause.rule.get("body", ()):
                name = atom["fact_type"]
                # Validated models cannot have an aggregate edge inside its SCC.
                if name in members:
                    raise BackendRefused(_BACKEND, "resource-limit")
                if name not in counts:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                size *= counts[name]
                if size > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
            own_count_width += size
            if own_count_width > MAX_INTERMEDIATE_ROWS:
                raise BackendRefused(_BACKEND, "resource-limit")
        # Count results in this SCC can circulate through its positive edges.
        dependent = any(
            atom["fact_type"] in count_dependent
            for clause in component.clauses
            for atom in clause.rule.get("body", ())
        ) or (recursive and own_count_width > 0)
        role_bounds = {}
        for head in members:
            roles = plan.roles[head]
            cardinality = 0
            for clause in head_clauses[head]:
                aggregate = clause.rule.get("aggregate")
                count_roles = {
                    role for role, term in clause.rule["head"].items()
                    if aggregate and term == aggregate["as"]
                }
                contribution = 1
                for role, primitive in roles:
                    if role in count_roles:
                        continue
                    width = widths.get(str(primitive), 0)
                    if dependent and primitive in {"Integer", "Number"}:
                        width += count_value_width + own_count_width
                    contribution = min(
                        contribution * max(1, width), MAX_INTERMEDIATE_ROWS + 1
                    )
                cardinality = min(
                    cardinality + contribution, MAX_INTERMEDIATE_ROWS + 1
                )
            role_bounds[head] = max(1, cardinality)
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
            if clause.rule.get("aggregate"):
                # The emitted aggregate anchors on each contribution row and
                # scans the contribution relation again for the same group.
                work = size * size + 2 * size
            else:
                work = size
            total += work * rounds
            if total > MAX_INTERMEDIATE_ROWS:
                raise BackendRefused(_BACKEND, "resource-limit")
        if dependent or own_count_width:
            count_dependent.update(members)
        count_value_width = min(
            count_value_width + own_count_width, MAX_INTERMEDIATE_ROWS + 1
        )
    return total

def prepare_bundle(
    snapshot: dict, plan: Plan, *, limits: SouffleLimits = DEFAULT_LIMITS,
    private_root: Path | None = None,
) -> PreparedBundle:
    """Render and verify a source-bound selected closure from retained bytes."""
    checked_limits(limits)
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
    relation_roles = {name: relation.roles for name, relation in plan.base.items()}
    relation_roles.update(plan.roles)
    if any(
        not _clause_supported(kind, clause, relation_roles)
        for component in plan.components for clause in component.clauses
        for kind in clause.kinds
    ):
        raise BackendRefused(_BACKEND, "unsupported-feature")
    check_compile_budget(plan, _BACKEND)
    if (
        len(projection.model) > limits.document_bytes
        or len(projection.population) > limits.document_bytes
        or projection.input_rows > limits.input_rows
        or projection.encoded_cells > limits.encoded_cells
    ):
        raise BackendRefused(_BACKEND, "resource-limit")
    # The renderer's bounded admission and Integer proof run before a
    # conflicting join estimate; neither stage executes native code.
    rendered = render_souffle(
        projection.model, projection.population,
        model_format=projection.model_format,
        candidate_format=projection.population_format, limits=limits,
    )
    if rendered.exit_code:
        raise _refusal(rendered.exit_code)
    work = _work_bound(plan)
    files = rendered.files
    if (files.get("inputs/model.json") != projection.model
            or files.get("inputs/candidate.json") != projection.population):
        raise BackendRefused(_BACKEND, "malformed-result")
    symbols = parse(files["symbols.json"], "json", limits)
    relations = symbols.get("relations", ())
    mapped = {relation["fact_type"]: relation for relation in relations}
    expected_roles = {name: relation.roles for name, relation in plan.base.items()}
    expected_roles.update(plan.roles)
    if set(mapped) != set(expected_roles) or len(mapped) != len(expected_roles):
        raise BackendRefused(_BACKEND, "malformed-result")
    for name, expected in expected_roles.items():
        actual_roles = tuple(
            (role["name"], role["primitive"]) for role in mapped[name]["roles"]
        )
        if actual_roles != expected or mapped[name]["derived"] != (name in derived):
            raise BackendRefused(_BACKEND, "malformed-result")
    private = (
        tempfile.TemporaryDirectory(prefix="gnd-derivation-souffle-")
        if private_root is None else None
    )
    path = (Path(private.name) if private is not None else private_root) / "bundle"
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
        if private is not None:
            private.cleanup()
        raise


def execute_bundle(
    bundle: PreparedBundle, *, executable: str = "souffle",
    limits: SouffleLimits = DEFAULT_LIMITS, deadline: float | None = None,
    private_root: Path | None = None, worker_group: bool = False,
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
        private_root=private_root, worker_group=worker_group,
    )
    if getattr(bundle, "fit", None) is not None:
        bundle.fit["runtime_seconds"] = timings
        bundle.fit["tool"] = result["tool"]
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
    if time.monotonic() >= deadline:
        raise BackendRefused(_BACKEND, "timeout")
    return payload


@dataclass
class SouffleAdapter:
    """Picklable private adapter; the caller owns registration and qualification."""

    executable: str = "souffle"
    limits: SouffleLimits = DEFAULT_LIMITS
    _bundle: PreparedBundle | None = None
    _prior_handler: object | None = None
    _request_deadline: float | None = None
    _private_root: Path | None = None
    supervise_group: bool = True

    def configure_worker(self, root: str, deadline: float) -> None:
        self._private_root = Path(root)
        self._request_deadline = deadline

    def runtime_available(self) -> bool:
        return shutil.which(self.executable) is not None

    def supports(self, kind, clause) -> bool:
        return _clause_supported(kind, clause)

    def preflight_plan(self, plan: Plan) -> None:
        """Check selected primitive bindings before the common compile budget."""
        roles = {name: relation.roles for name, relation in plan.base.items()}
        roles.update(plan.roles)
        if any(primitive not in _SUPPORTED for columns in roles.values()
               for _role, primitive in columns):
            raise BackendRefused(_BACKEND, "unsupported-feature")
        if any(not _clause_supported(kind, clause, roles)
               for component in plan.components for clause in component.clauses
               for kind in clause.kinds):
            raise BackendRefused(_BACKEND, "unsupported-feature")

    def compile(self, plan: Plan, documents: dict) -> PreparedBundle:
        self._prior_handler = signal.getsignal(signal.SIGTERM)
        signal.signal(signal.SIGTERM, _terminate)
        if self._request_deadline is not None and time.monotonic() >= self._request_deadline:
            raise BackendRefused(_BACKEND, "timeout")
        options = {"private_root": self._private_root} if self._private_root else {}
        self._bundle = prepare_bundle(documents, plan, limits=self.limits, **options)
        if self._request_deadline is not None and time.monotonic() >= self._request_deadline:
            raise BackendRefused(_BACKEND, "timeout")
        return self._bundle

    def execute(self, compiled: PreparedBundle, _base: dict) -> dict:
        if self._request_deadline is not None and time.monotonic() >= self._request_deadline:
            raise BackendRefused(_BACKEND, "timeout")
        options = (
            {"private_root": self._private_root / "runtime", "worker_group": True}
            if self._private_root else {}
        )
        return execute_bundle(
            compiled, executable=self.executable, limits=self.limits,
            deadline=self._request_deadline, **options,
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
