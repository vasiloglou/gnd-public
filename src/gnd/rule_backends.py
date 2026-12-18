"""Qualified selected constraint verdicts over a prepared physical snapshot."""

from __future__ import annotations

import json
import time

from gnd.checker import check as check_population
from gnd.derivation_backend_duckdb_numeric import cell_reason
from gnd.derivation_backends import BackendRefused
from gnd.redaction import RedactionPolicy

MAX_INPUT_CELLS = 100_000
MAX_RESULT_CELLS = 100_000
MAX_RESULT_BYTES = 8 * 1024 * 1024
MAX_REFERENCE_RULES = 256
DEADLINE_SECONDS = 5
_NATIVE_BASE = frozenset({
    "constraint_ref", "constraint_type", "modality", "verdict",
})
_NATIVE_UNCHECKED = frozenset({
    "uncovered-fact", "unsupported-role-sequence", "unsupported-constraint",
    "unsupported-uniqueness-scope", "uncovered-instance-roster",
})
_PRIMITIVES = frozenset({"String", "Boolean", "Integer"})


def _refuse(backend, reason):
    raise BackendRefused(backend, reason)


def _bound_snapshot(index, population, backend):
    """Cap physical inputs before the full reference checker runs."""
    roles = index.role_object_types()
    cells = 0
    bytes_seen = 0
    for name, rows in population.facts.items():
        if name not in roles:
            _refuse(backend, "invalid-snapshot")
        width = len(roles[name])
        for row in rows:
            if type(row) is not dict:
                _refuse(backend, "invalid-snapshot")
            cells += width
            if cells > MAX_INPUT_CELLS:
                _refuse(backend, "resource-limit")
            for value in row.values():
                if type(value) is str:
                    try:
                        bytes_seen += len(value.encode("utf-8"))
                    except UnicodeError:
                        _refuse(backend, "unsupported-value")
                    if bytes_seen > MAX_RESULT_BYTES:
                        _refuse(backend, "resource-limit")
    for values in population.instances.values():
        cells += len(values)
        if cells > MAX_INPUT_CELLS:
            _refuse(backend, "resource-limit")
        for value in values:
            if type(value) is str:
                try:
                    bytes_seen += len(value.encode("utf-8"))
                except UnicodeError:
                    _refuse(backend, "unsupported-value")
                if bytes_seen > MAX_RESULT_BYTES:
                    _refuse(backend, "resource-limit")


def _native_scope(index, population, selected, backend):
    """Prove the direct checker's whole contributing scope before native work."""
    roles = index.role_object_types()
    facts, rosters = set(), set()
    for constraint, parent in selected.values():
        family = constraint["type"]
        if family == "uniqueness" and parent is not None:
            name = parent["id"]
            keys = index.constraint_roles(constraint)
            if (constraint.get("scope") == "external" or not keys
                    or any(key not in roles[name] for key in keys)):
                _refuse(backend, "unsupported-constraint")
            facts.add(name)
        elif family == "mandatory" and parent is not None:
            name = parent["id"]
            role = constraint.get("role")
            if role not in roles[name]:
                _refuse(backend, "unsupported-constraint")
            obj = roles[name][role]
            rosters.add(obj)
            facts.update(
                fact for fact, columns in roles.items()
                if obj in columns.values()
            )
        elif family == "subset" and parent is None:
            sequences = []
            for field in ("subset_role_seq", "superset_role_seq"):
                seq = constraint.get(field)
                if not isinstance(seq, list) or not seq:
                    _refuse(backend, "unsupported-constraint")
                names = {part.get("fact_type") for part in seq
                         if isinstance(part, dict)}
                if len(names) != 1 or len(seq) != sum(
                    isinstance(part, dict) for part in seq
                ):
                    _refuse(backend, "unsupported-constraint")
                name = names.pop()
                if name not in roles or any(
                    part.get("role") not in roles[name] for part in seq
                ):
                    _refuse(backend, "unsupported-constraint")
                facts.add(name)
                sequences.append(tuple(roles[name][part["role"]] for part in seq))
            if sequences[0] != sequences[1]:
                _refuse(backend, "unsupported-shape")
        else:
            _refuse(backend, "unsupported-constraint")
    if not facts <= set(population.covers):
        _refuse(backend, "incomplete-coverage")
    for name in facts:
        columns = roles.get(name)
        if not columns:
            _refuse(backend, "unsupported-shape")
        primitives = [index.primitive(obj, variant="strict")
                      for obj in columns.values()]
        if any(kind not in _PRIMITIVES for kind in primitives):
            _refuse(backend, "unsupported-shape")
        for row in population.facts.get(name, ()):
            if type(row) is not dict or set(row) != set(columns):
                _refuse(backend, "unsupported-shape")
            if any(cell_reason(row[role], kind) is not None
                   for role, kind in zip(columns, primitives, strict=True)):
                _refuse(backend, "unsupported-value")
    for obj in rosters:
        kind = index.primitive(obj, variant="strict")
        if kind not in _PRIMITIVES:
            _refuse(backend, "unsupported-shape")
        if any(cell_reason(value, kind) is not None
               for value in population.instances.get(obj, ())):
            _refuse(backend, "unsupported-value")
    return facts, rosters


def _witness_rows(row, constraint, parent, index, backend):
    """Normalize actual checker evidence into the direct query's typed columns."""
    family = constraint["type"]
    if family == "uniqueness":
        columns = index.role_object_types()[parent["id"]]
        names = tuple(columns)
        kinds = tuple(index.primitive(obj, variant="strict")
                      for obj in columns.values())
    elif family == "mandatory":
        obj = index.role_object_types()[parent["id"]][constraint["role"]]
        kinds = (index.primitive(obj, variant="strict"),)
    else:
        seq = constraint["subset_role_seq"]
        columns = index.role_object_types()
        kinds = tuple(index.primitive(
            columns[part["fact_type"]][part["role"]], variant="strict"
        ) for part in seq)
    projected = []
    for witness in row.offending_facts:
        if family == "uniqueness":
            if type(witness) is not dict or set(witness) != set(names):
                _refuse(backend, "reference-error")
            values = tuple(witness[name] for name in names)
        elif family == "mandatory":
            values = (witness,)
        else:
            if type(witness) not in (list, tuple):
                _refuse(backend, "reference-error")
            values = tuple(witness)
        if len(values) != len(kinds) or any(
            cell_reason(value, kind) is not None
            for value, kind in zip(values, kinds, strict=True)
        ):
            _refuse(backend, "reference-error")
        projected.append(values)
    if family in {"mandatory", "subset"}:
        projected = list(set(projected))
    return sorted(projected), kinds


def _native_rows(rows, refs, selected, reference, index, backend):
    """Validate the closed native envelope and compare full counts and prefixes."""
    if type(rows) is not list or len(rows) != len(refs):
        _refuse(backend, "malformed-native-result")
    by_ref = {}
    for row in rows:
        if type(row) is not dict or not _NATIVE_BASE <= row.keys():
            _refuse(backend, "malformed-native-result")
        ref = row["constraint_ref"]
        verdict = row["verdict"]
        reason = row.get("reason_code")
        if (type(ref) is not str or ref not in refs or ref in by_ref
                or type(row["constraint_type"]) is not str
                or type(row["modality"]) is not str
                or type(verdict) is not str
                or verdict not in {"pass", "fail", "warning", "vacuous", "unchecked"}
                or set(row) - (_NATIVE_BASE | {
                    "reason_code", "violation_count", "examples", "truncated",
                })):
            _refuse(backend, "malformed-native-result")
        if reason is not None and type(reason) is not str:
            _refuse(backend, "malformed-native-result")
        if verdict == "vacuous":
            valid = reason == "empty-scope" and set(row) == _NATIVE_BASE | {"reason_code"}
        elif verdict == "unchecked":
            valid = reason in _NATIVE_UNCHECKED and set(row) == _NATIVE_BASE | {"reason_code"}
        else:
            valid = (reason is None and set(row) == _NATIVE_BASE | {
                "violation_count", "examples", "truncated",
            } and type(row["violation_count"]) is int
                and 0 <= row["violation_count"] <= MAX_INPUT_CELLS
                and type(row["examples"]) is list
                and len(row["examples"]) <= 100
                and type(row["truncated"]) is bool
                and row["truncated"] == (row["violation_count"] > len(row["examples"])))
        if not valid:
            _refuse(backend, "malformed-native-result")
        by_ref[ref] = row
    if len(by_ref) != len(refs):
        _refuse(backend, "malformed-native-result")
    try:
        size = len(json.dumps(rows, ensure_ascii=False, allow_nan=False).encode("utf-8"))
    except (TypeError, ValueError, OverflowError, UnicodeError):
        _refuse(backend, "malformed-native-result")
    if size > MAX_RESULT_BYTES:
        _refuse(backend, "resource-limit")
    cells = sum(len(row) - 1 for row in rows)
    for ref in refs:
        actual = by_ref[ref]
        expected = reference[ref]
        if actual["verdict"] == "unchecked":
            _refuse(backend, "native-unsupported")
        if (actual["constraint_type"] != expected.constraint_type
                or actual["modality"] != expected.modality
                or actual["verdict"] != expected.verdict):
            _refuse(backend, "native-disagreement")
        if actual["verdict"] == "vacuous":
            if expected.offending_facts:
                _refuse(backend, "native-disagreement")
            continue
        constraint, parent = selected[ref]
        witnesses, kinds = _witness_rows(expected, constraint, parent, index, backend)
        examples = actual["examples"]
        count = actual["violation_count"]
        cells += sum(len(item) for item in examples if type(item) is list)
        if cells > MAX_RESULT_CELLS:
            _refuse(backend, "resource-limit")
        if (len(examples) != min(count, 100)
                or count != len(witnesses)
                or (actual["verdict"] in {"fail", "warning"}) != bool(count)):
            _refuse(backend, "native-disagreement")
        for item in examples:
            if (type(item) is not list or len(item) != len(kinds)
                    or any(cell_reason(value, kind) is not None
                           for value, kind in zip(item, kinds, strict=True))):
                _refuse(backend, "malformed-native-result")
        if examples != [list(item) for item in witnesses[:100]]:
            _refuse(backend, "native-disagreement")
    return by_ref


def check_selected_constraints(model, population, index, backend, adapter, refs,
                               *, max_examples, raw):
    """Project authoritative checker rows; qualify DuckDB by native parity."""
    if backend not in {"python", "duckdb", "pyrel"}:
        _refuse(backend, "unsupported-backend")
    if not population.matches_validation_marker(model):
        _refuse(backend, "invalid-snapshot")
    all_rules = {
        ref: (constraint, parent)
        for ref, constraint, parent in index.iter_constraints_shared()
    }
    if any(ref not in all_rules for ref in refs):
        _refuse(backend, "unknown-constraint")
    if len(all_rules) > MAX_REFERENCE_RULES:
        _refuse(backend, "resource-limit")
    _bound_snapshot(index, population, backend)
    selected = {ref: all_rules[ref] for ref in refs}
    facts, rosters = set(), set()
    pyrel_prepared = None
    if backend == "duckdb":
        if any(obj.get("kind") != "value" or obj.get("subtype_of")
               for obj in index.object_types_by_id().values()):
            _refuse(backend, "unsupported-model")
        if any(fact.get("derivation") in {"derived", "semiderived"}
               for fact in index.iter_fact_types_shared()):
            _refuse(backend, "unsupported-model")
        facts, rosters = _native_scope(index, population, selected, backend)
    deadline = time.monotonic() + DEADLINE_SECONDS
    if backend == "pyrel":
        from gnd.rule_backend_pyrel import prepare_selected

        pyrel_prepared = prepare_selected(model, population, index, refs)
        if time.monotonic() >= deadline:
            _refuse(backend, "deadline-exceeded")
    try:
        report = check_population(model, population)
    except (ValueError, TypeError, RuntimeError, OSError):
        _refuse(backend, "reference-error")
    if time.monotonic() >= deadline:
        _refuse(backend, "deadline-exceeded")
    reference = {row.constraint_ref: row for row in report.verdicts}
    if len(reference) != len(report.verdicts) or any(ref not in reference for ref in refs):
        _refuse(backend, "reference-error")
    for ref in refs:
        row = reference[ref]
        constraint, _parent = selected[ref]
        if (row.constraint_type != constraint["type"]
                or row.modality != constraint["modality"]
                or row.verdict not in {"pass", "fail", "warning", "vacuous", "unchecked"}
                or (row.verdict == "unchecked") != (row.reason_code is not None)):
            _refuse(backend, "reference-error")
    native_rows = None
    if backend == "duckdb":
        if any(reference[ref].verdict == "unchecked" for ref in refs):
            _refuse(backend, "reference-unchecked")
        try:
            if not adapter.runtime_available():
                _refuse(backend, "unsupported-runtime")
        except BackendRefused:
            raise
        except (ValueError, TypeError, RuntimeError, OSError):
            _refuse(backend, "unsupported-runtime")
        from gnd.duckdb_check import BindingError, _evaluate_population

        try:
            native = _evaluate_population(
                index, population, refs, facts, rosters, deadline=deadline,
            )
        except BindingError as error:
            if str(error) in {"deadline-exceeded", "memory-limit", "resource-limit",
                              "duckdb-unavailable", "unsupported-value",
                              "unsupported-shape", "native-error"}:
                _refuse(backend, str(error))
            _refuse(backend, "native-error")
        except (ValueError, TypeError, RuntimeError, OSError):
            _refuse(backend, "native-error")
        if time.monotonic() >= deadline:
            _refuse(backend, "deadline-exceeded")
        native_rows = _native_rows(native, refs, selected, reference, index, backend)
    if backend == "pyrel":
        if any(reference[ref].verdict == "unchecked" for ref in refs):
            _refuse(backend, "reference-unchecked")
        from gnd.rule_backend_pyrel import evaluate_selected

        native_statuses = evaluate_selected(pyrel_prepared, adapter, deadline=deadline)
        for ref in refs:
            native = native_statuses[ref]
            modality = selected[ref][0]["modality"]
            outcome = {
                "satisfied": "pass",
                "violated": "warning" if modality == "deontic" else "fail",
                "vacuous": "vacuous",
            }[native]
            if outcome != reference[ref].verdict:
                _refuse(backend, "native-disagreement")
    disclosed = raw and not RedactionPolicy.from_model(model).active
    result = []
    for ref in refs:
        row = reference[ref]
        projected = {
            "constraint_ref": ref,
            "constraint_type": row.constraint_type,
            "modality": row.modality,
            "verdict": row.verdict,
            "reason_code": row.reason_code,
        }
        if disclosed and native_rows is not None and row.verdict in {
            "pass", "fail", "warning",
        }:
            evidence = native_rows[ref]
            projected.update(
                examples=evidence["examples"][:max_examples],
                violation_count=evidence["violation_count"],
                truncated=evidence["violation_count"] > max_examples,
            )
        result.append(projected)
    return result
