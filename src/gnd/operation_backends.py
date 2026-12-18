"""Selected operation verdicts over the authoritative GND transition walk."""

from __future__ import annotations

from collections.abc import Mapping

from gnd import transition
from gnd.checker import check
from gnd.compiled_obligations import compiled_entries
from gnd.derivation_backend_duckdb_numeric import cell_reason
from gnd.derivation_backends import BackendRefused
from gnd.rule_backends import MAX_RESULT_BYTES, _bound_snapshot
from gnd.values import identity_key

_PRIMITIVES = frozenset({"String", "Boolean", "Integer"})
_MAX_STATES = 501
_MAX_CELLS = 100_000
_MAX_STRING_BYTES = MAX_RESULT_BYTES


def _refuse(backend, reason):
    raise BackendRefused(backend, reason)


def _declarations(model, steps):
    """Build exact known locators from declarations and validated occurrences."""
    selected = {}
    operations = {op["id"]: op for op in model.operations}
    for number, step in enumerate(steps, 1):
        operation = operations[step["op"]]
        prefix = f"$.steps[{number}]"
        for rule in operation.get("preconditions") or []:
            locator = f"{prefix}.preconditions[id={rule['id']}]"
            if locator in selected:
                raise ValueError("duplicate operation locator")
            selected[locator] = (operation["id"], number, "precondition", rule["modality"])
        touched = transition._touched_by(operation)
        for index, rule in enumerate(operation.get("dynamic_rules") or []):
            if rule["subject"]["fact_type"] in touched:
                locator = f"{prefix}.dynamic_rules[{index}]"
                if locator in selected:
                    raise ValueError("duplicate operation locator")
                selected[locator] = (operation["id"], number, "dynamic-rule", rule["modality"])
    for operation, entry in compiled_entries(model):
        locator = entry["locator"]
        if locator in selected:
            raise ValueError("duplicate operation locator")
        selected[locator] = (operation["id"], None, "compiled-subset", entry["modality"])
    return selected


def _typed_shape(model, index, states, steps, backend):
    """Admit a lossless asserted, covered, exact primitive representation."""
    objects = {row["id"]: row for row in model.object_types}
    if any(fact.get("derivation") in ("derived", "semiderived")
           or fact.get("derivation_rule") for fact in model.fact_types):
        _refuse(backend, "unsupported-derived-state")
    for obj in model.object_types:
        if obj.get("subtype_of") or obj.get("inherits_reference"):
            _refuse(backend, "unsupported-shape")
        kind = index.primitive(obj["id"], variant="strict")
        if kind not in _PRIMITIVES:
            _refuse(backend, "unsupported-shape")
        if obj.get("kind") == "entity":
            reference = obj.get("reference") or {}
            target = objects.get(reference.get("value_type"))
            if (reference.get("mode") != "popular" or target is None
                    or target.get("kind") != "value" or target.get("primitive") != kind):
                _refuse(backend, "unsupported-shape")
        elif obj.get("kind") != "value" or obj.get("reference"):
            _refuse(backend, "unsupported-shape")
    roles = index.role_object_types()
    total = 0
    for state in states:
        if state is None:
            _refuse(backend, "missing-intermediate-state")
        if set(state.covers) != set(roles):
            _refuse(backend, "incomplete-coverage")
        _bound_snapshot(index, state, backend)
        for fact_type, columns in roles.items():
            kinds = {role: index.primitive(obj, variant="strict")
                     for role, obj in columns.items()}
            seen = set()
            for row in state.facts.get(fact_type, ()):
                total += len(columns)
                if total > _MAX_CELLS:
                    _refuse(backend, "resource-limit")
                if type(row) is not dict or set(row) != set(columns):
                    _refuse(backend, "unsupported-shape")
                if any(cell_reason(row[role], kinds[role]) is not None
                       for role in columns):
                    _refuse(backend, "unsupported-value")
                key = tuple(identity_key(row[role]) for role in columns)
                if key in seen:
                    _refuse(backend, "duplicate-physical-row")
                seen.add(key)
        for object_type, values in state.instances.items():
            kind = index.primitive(object_type, variant="strict")
            if kind not in _PRIMITIVES or any(
                cell_reason(value, kind) is not None for value in values
            ):
                _refuse(backend, "unsupported-value")
    for step in steps:
        for param in next(op for op in model.operations if op["id"] == step["op"]).get("parameters") or []:
            kind = index.primitive(param["object_type"], variant="strict")
            if kind not in _PRIMITIVES or cell_reason(step["bindings"][param["name"]], kind) is not None:
                _refuse(backend, "unsupported-value")


def _reference(model, pre, steps, locators, selected, backend):
    states = []
    cells = 0
    string_bytes = 0

    def count_string(value):
        nonlocal string_bytes
        if type(value) is str:
            try:
                string_bytes += len(value.encode("utf-8"))
            except UnicodeError:
                _refuse(backend, "unsupported-value")
            if string_bytes > _MAX_STRING_BYTES:
                _refuse(backend, "resource-limit")

    def remember(index, state):
        nonlocal cells
        if index != len(states) or len(states) >= _MAX_STATES:
            _refuse(backend, "resource-limit")
        if state is None:
            _refuse(backend, "missing-intermediate-state")
        for rows in state.facts.values():
            for row in rows:
                cells += len(row)
                if cells > _MAX_CELLS:
                    _refuse(backend, "resource-limit")
                for value in row.values():
                    count_string(value)
        for values in state.instances.values():
            cells += len(values)
            if cells > _MAX_CELLS:
                _refuse(backend, "resource-limit")
            for value in values:
                count_string(value)
        states.append(state)

    report, _state, _final = transition._evaluate_to_state(
        model, pre, steps, state_observer=remember,
    )
    if len(states) != len(steps) + 1 or len(report.steps) != len(steps):
        _refuse(backend, "incomplete-walk")
    step_rows = {}
    for number, result in enumerate(report.steps, 1):
        if result.index != number or result.operation != steps[number - 1]["op"]:
            _refuse(backend, "incomplete-walk")
        for row in result.verdicts:
            step_rows.setdefault(row.locator, []).append(row)
    compiled = {}
    if any(selected[locator][2] == "compiled-subset" for locator in locators):
        checked = check(model, pre, compiled_operations=True)
        compiled = {row.constraint_ref: row for row in checked.verdicts
                    if row.constraint_type == "compiled-subset"}
    rows = []
    for locator in locators:
        operation, number, kind, modality = selected[locator]
        if kind == "compiled-subset":
            source = compiled.get(locator)
            if source is None or source.modality != modality:
                _refuse(backend, "reference-error")
            verdict, reason = source.verdict, source.reason_code
        else:
            found = step_rows.get(locator, [])
            if len(found) > 1:
                _refuse(backend, "reference-error")
            source = found[0] if found else None
            if source is not None and (source.kind != kind or source.modality != modality):
                _refuse(backend, "reference-error")
            verdict = source.verdict if source is not None else "pass"
            reason = source.reason_code if source is not None else None
        rows.append({"locator": locator, "operation": operation, "step": number,
                     "kind": kind, "modality": modality, "verdict": verdict,
                     "reason_code": reason})
    return states, rows


def check_selected_operations(model, pre, index, backend, adapter, documents, document,
                              locators, *, compiled_operations, raw):
    """Bind, evaluate, and compare; never return a partial selection."""
    if backend not in {"python", "pyrel"}:
        _refuse(backend, "unsupported-operation-backend")
    if not isinstance(document, Mapping):
        _refuse(backend, "invalid-steps")
    try:
        validated = transition.validate_steps_document(document)
        transition.verify_digests(validated, model, None)
        steps = transition.validate_steps(validated, model)
        if len(steps) + 1 > _MAX_STATES:
            _refuse(backend, "resource-limit")
        supplied = transition._supplied_digests(validated)
        populations = {"pre": pre}
        multi_clause = any(isinstance(fact.get("derivation_rule"), dict)
                           and "clauses" in fact["derivation_rule"]
                           for fact in index.iter_fact_types_shared())
        if multi_clause:
            transition.assert_dynamic_derivation_coverage(model, steps, populations, supplied)
        transition.assert_frame_coverage(
            transition.touched_fact_types(model, steps), populations, supplied,
        )
        transition.assert_static_derivation_coverage(model, steps, populations, supplied)
        if not multi_clause:
            transition.assert_dynamic_derivation_coverage(model, steps, populations, supplied)
        known = _declarations(model, steps)
        if any(locator not in known for locator in locators):
            _refuse(backend, "unknown-operation-locator")
        if not compiled_operations and any(
            known[locator][2] == "compiled-subset" for locator in locators
        ):
            _refuse(backend, "compiled-operations-opt-in-required")
        _bound_snapshot(index, pre, backend)
        if backend == "pyrel":
            _typed_shape(model, index, [pre], steps, backend)
        states, reference = _reference(model, pre, steps, locators, known, backend)
        if any(state is None for state in states):
            _refuse(backend, "missing-intermediate-state")
        if backend == "python":
            return reference
        _typed_shape(model, index, states, steps, backend)
        if any(row["verdict"] == "unchecked" for row in reference):
            _refuse(backend, "reference-unchecked")
        from gnd.rule_backend_pyrel_operations import evaluate_operations

        native = evaluate_operations(model, documents, states, steps, reference, adapter)
        if len(native) != len(reference) or any(
            actual != expected["verdict"] for actual, expected in zip(native, reference, strict=True)
        ):
            _refuse(backend, "native-disagreement")
        return reference
    except BackendRefused:
        raise
    except transition.TransitionLoadError:
        _refuse(backend, "invalid-steps")
    except Exception:  # noqa: BLE001 -- closed prepared operation boundary
        _refuse(backend, "reference-error")
