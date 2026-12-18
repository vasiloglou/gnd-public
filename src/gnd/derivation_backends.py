"""Closed derivation backend selection, typed plans and result validation.

The entry layer supplies qualified adapter factories. Private test adapters can
replace one explicit selection.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from gnd.extensions import _identity_token, _TypedRelation
from gnd.model import derivation_strata, iter_derivation_clauses
from gnd.values import canonical_scalar

RESERVED = frozenset({"duckdb", "pyrel", "souffle"})
NAMES = frozenset({"python", *RESERVED})
# A test may replace one reserved slot with an injected, picklable adapter.
_REGISTERED: dict[str, Any] = {}
DEADLINE_SECONDS = 5.0
CLEANUP_SECONDS = 1.0
MAX_HEADS = 256
MAX_CLAUSES = 1024
MAX_INTERMEDIATE_ROWS = 100_000
MAX_RETURNED_CELLS = 100_000
MAX_OUTPUT_BYTES = 8 * 1024 * 1024


class BackendRefused(RuntimeError):
    """Safe selection or execution refusal; carries no input or engine text."""

    def __init__(self, backend: str, reason: str):
        self.backend = backend
        self.reason = reason
        super().__init__(f"derivation backend {backend}: {reason}")


@dataclass(frozen=True)
class Clause:
    head: str
    index: int
    kinds: tuple[str, ...]
    rule: dict[str, Any]
    source_rule: dict[str, Any]


@dataclass(frozen=True)
class Component:
    heads: tuple[str, ...]
    clauses: tuple[Clause, ...]


@dataclass(frozen=True)
class Plan:
    heads: tuple[str, ...]
    components: tuple[Component, ...]
    roles: dict[str, tuple[tuple[str, str | None], ...]]
    base: dict[str, _TypedRelation]
    requested: tuple[str, ...] | None = None


class PythonAdapter:
    """Dispatch the existing reference calculator without optional process limits."""

    def execute(self, model, base, heads, calculator):
        return calculator(model, base, heads=heads)


_PYTHON = PythonAdapter()


def resolve(backend: str, *, factory=None) -> Any:
    if not isinstance(backend, str) or backend not in NAMES:
        raise BackendRefused("unknown", "unknown-backend")
    if backend == "python":
        return _PYTHON
    adapter = _REGISTERED.get(backend)
    if adapter is None and factory is not None:
        adapter = factory(backend)
    if adapter is None:
        raise BackendRefused(backend, "unqualified-backend")
    try:
        available = adapter.runtime_available()
    except Exception:  # noqa: BLE001 -- do not expose private runtime diagnostics
        raise BackendRefused(backend, "missing-runtime") from None
    if not available:
        raise BackendRefused(backend, "missing-runtime")
    return adapter


def _kinds(rule: dict[str, Any], *, recursive: bool) -> tuple[str, ...]:
    kinds = ["positive"]
    if rule.get("negate"):
        kinds.append("negation")
    if "aggregate" in rule:
        kinds.append("aggregate")
    if rule.get("where"):
        kinds.append("filter")
    if recursive:
        kinds.append("recursive")
    return tuple(kinds)


def build_plan(model, index, dependencies, heads, base, backend: str) -> Plan:
    """Select complete SCCs in dependency order and retain every original clause."""
    selected = set(heads)
    components = []
    roles = {}
    for members in derivation_strata(model.model_dump()):
        if not selected.intersection(members):
            continue
        if not selected.issuperset(members):
            raise BackendRefused(backend, "unsupported-closure")
        recursive = len(members) > 1 or any(head in dependencies.get(head, ()) for head in members)
        clauses = []
        for head in members:
            fact = index.fact_type(head)
            rule = fact["derivation_rule"]
            for number, clause in enumerate(iter_derivation_clauses(rule)):
                clauses.append(Clause(
                    head, number, _kinds(clause, recursive=recursive), clause, rule
                ))
            roles[head] = base[head].roles
        components.append(Component(tuple(members), tuple(clauses)))
    ordered = tuple(head for component in components for head in component.heads)
    return Plan(ordered, tuple(components), roles, dict(base))


def check_support(adapter, plan: Plan, backend: str) -> None:
    supported_primitives = {
        "Boolean", "Integer", "Float", "Number", "String", "Binary", "Date", "DateTime"
    }
    if backend == "duckdb" and getattr(adapter, "supports_exact_primitives", False) is True:
        supported_primitives = {"Boolean", "Integer", "Float", "String", "Decimal", "Rational"}
    if any(primitive not in supported_primitives
           for roles in (*plan.roles.values(), *(relation.roles for relation in plan.base.values()))
           for _name, primitive in roles):
        raise BackendRefused(backend, "unsupported-feature")
    for component in plan.components:
        for clause in component.clauses:
            for kind in clause.kinds:
                try:
                    supported = adapter.supports(kind, clause)
                except Exception:  # noqa: BLE001 -- keep capability failures value-free
                    raise BackendRefused(backend, "unsupported-feature") from None
                if not supported:
                    raise BackendRefused(backend, "unsupported-feature")
    if backend == "duckdb" and hasattr(adapter, "supports_plan"):
        try:
            supported = adapter.supports_plan(plan)
        except Exception:  # noqa: BLE001 -- keep capability failures value-free
            raise BackendRefused(backend, "unsupported-feature") from None
        if not supported:
            raise BackendRefused(backend, "unsupported-feature")


def check_compile_budget(plan: Plan, backend: str) -> None:
    if len(plan.heads) > MAX_HEADS or sum(len(c.clauses) for c in plan.components) > MAX_CLAUSES:
        raise BackendRefused(backend, "resource-limit")


def _valid_cell(value: Any, primitive: str | None) -> bool:
    if primitive == "Boolean":
        return type(value) is bool
    if primitive == "Integer":
        return type(value) is int
    if primitive in {"Float", "Number"}:
        return type(value) in {int, float} and canonical_scalar(value, primitive) is not None
    if primitive in {"String", "Binary", "Date", "DateTime"}:
        return type(value) is str and canonical_scalar(value, primitive) is not None
    # Optional adapters have no admission for exact or composite scalar domains yet.
    return False


def validate_output(payload: Any, plan: Plan, backend: str) -> dict[str, _TypedRelation]:
    """Validate the entire private output before any public projection."""
    def malformed():
        raise BackendRefused(backend, "malformed-result")

    if not isinstance(payload, dict):
        malformed()
    requested = plan.requested if backend == "duckdb" else None
    if requested is not None and (
        type(requested) is not tuple or not requested
        or any(type(head) is not str or head not in plan.heads for head in requested)
        or len(set(requested)) != len(requested)
    ):
        malformed()
    heads = requested if requested is not None else plan.heads
    extended = backend == "duckdb" and "unavailable" in payload
    expected_keys = {"relations", "intermediate_rows"}
    if extended:
        expected_keys.add("unavailable")
    if requested is not None:
        expected_keys.update(("unavailable", "overflow"))
    if set(payload) != expected_keys:
        malformed()
    if extended:
        unavailable = payload["unavailable"]
        if not isinstance(unavailable, dict) or not set(unavailable) <= set(heads):
            malformed()
        from gnd.extensions import RelationUnavailable, _ExactExtensions

        valid_reasons = {
            "term:mod-zero", "term:div-zero", "term:argument-type",
            "term:values-not-comparable", "term:exact-value-too-wide",
            "term:head-non-integral", "term:float-overflow",
            "aggregate:domain-row-limit", "aggregate:contribution-limit",
        }
        if any(type(reason) is not str or reason not in valid_reasons
               for reason in unavailable.values()):
            malformed()
    overflow = payload["overflow"] if requested is not None else []
    if (type(overflow) is not list
            or any(type(head) is not str for head in overflow)
            or tuple(overflow) != tuple(head for head in heads if head in overflow)
            or (extended and set(overflow) & set(unavailable))):
        malformed()
    work = payload["intermediate_rows"]
    if type(work) is not int or work < 0:
        malformed()
    if work > MAX_INTERMEDIATE_ROWS:
        raise BackendRefused(backend, "resource-limit")
    supplied = payload["relations"]
    if not isinstance(supplied, dict) or set(supplied) != set(heads):
        malformed()
    result = {}
    cells = 0
    for head in heads:
        rows = supplied[head]
        if not isinstance(rows, list):
            malformed()
        expected = plan.roles[head]
        seen = set()
        accepted = []
        for row in rows:
            if not isinstance(row, list) or len(row) != len(expected):
                malformed()
            cells += len(row)
            if cells > MAX_RETURNED_CELLS:
                raise BackendRefused(backend, "resource-limit")
            if backend == "duckdb":
                from gnd.derivation_backend_duckdb_numeric import decode

                try:
                    row = [decode(value, primitive)
                           for value, (_name, primitive) in zip(row, expected, strict=True)]
                except ValueError:
                    malformed()
            elif any(not _valid_cell(value, primitive)
                     for value, (_name, primitive) in zip(row, expected, strict=True)):
                malformed()
            try:
                token = tuple(_identity_token(value) for value in row)
            except (TypeError, ValueError):
                malformed()
            if token in seen:
                malformed()
            seen.add(token)
            accepted.append(tuple(row))
        if (extended and head in unavailable and accepted) or (head in overflow and accepted):
            malformed()
        result[head] = _TypedRelation(head, expected, tuple(accepted))
    if extended:
        output = _ExactExtensions(result, unavailable={
            head: RelationUnavailable(head, reason, {})
            for head, reason in unavailable.items()
        })
        if requested is not None:
            output.overflow = frozenset(overflow)
        return output
    return result
