"""Bounded selected-constraint bridge to the existing application oracle."""

from __future__ import annotations

import hashlib
import json
import os
import tempfile
import time
from copy import deepcopy
from pathlib import Path

from gnd.address import positional_constraint_ref
from gnd.artifacts import is_sha256_hex
from gnd.derivation_backend_pyrel import _run_worker
from gnd.derivation_backends import BackendRefused
from gnd.export.pyrel_runtime import (
    ExportInputError,
    ProfileRefusal,
    _constraint_entries,
    _profile_admit,
    admit_model,
    admit_population,
)
from gnd.input_policy import loads

BACKEND = "pyrel"
RUNTIME = {"relationalai": "2.5.0", "duckdb": "1.5.6", "ruamel.yaml": "0.19.1"}
WORKER = Path(__file__).with_name("rule_backend_pyrel_worker.py")
SOURCE = Path(__file__).parent / "export" / "pyrel_runtime.py"
MAX_WIRE = 8 * 1024 * 1024


def _refuse(reason):
    raise BackendRefused(BACKEND, reason)


def _wire(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _rows_digest(rows):
    """Typed canonical multiset identity; preserve multiplicity."""
    entries = sorted(_wire(row).decode("utf-8") for row in rows)
    return hashlib.sha256(_wire(entries)).hexdigest()


def _project(model, population, index, refs):
    """Keep validated semantics and physical rows; remove only unrelated rules."""
    source = model.model_dump(exclude_none=True)
    ignored = {"operations", "reference_populations", "includes",
               "fact_type_constraints", "rejected_proposals", "deontic_notes",
               "warnings"}
    if any(source.get(key) for key in ignored - {"warnings"}):
        _refuse("unsupported-model")
    allowed = {"version", "model_id", "source", "object_types",
               "fact_types", "constraints"} | ignored
    if set(source) - allowed:
        _refuse("unsupported-model")
    document = {key: deepcopy(value) for key, value in source.items() if key not in ignored}
    object_fields = {"id", "name", "kind", "primitive", "reference",
                     "inherits_reference", "subtype_of", "description"}
    fact_fields = {"id", "reading", "roles", "constraints",
                   "derivation", "storage", "derivation_rule"}
    for obj in document["object_types"]:
        if (set(obj) - object_fields or obj.get("kind") != "value"
                or obj.get("subtype_of") or obj.get("reference")):
            _refuse("unsupported-model")
    external_by_native = {}
    for fact in document["fact_types"]:
        if set(fact) - fact_fields or any(
                set(role) - {"role_name", "object_type"} for role in fact["roles"]):
            _refuse("unsupported-model")
        chosen = []
        for ordinal, rule in enumerate(fact.get("constraints", [])):
            external = positional_constraint_ref(fact["id"], ordinal)
            if external in refs:
                native = positional_constraint_ref(fact["id"], len(chosen))
                external_by_native[native] = external
                chosen.append(rule)
        fact["constraints"] = chosen
    chosen = []
    for ordinal, rule in enumerate(document.get("constraints", [])):
        external = positional_constraint_ref(None, ordinal)
        if external in refs:
            external_by_native[positional_constraint_ref(None, len(chosen))] = external
            chosen.append(rule)
    document["constraints"] = chosen
    try:
        selected = _constraint_entries(admit_model(document))
    except (ExportInputError, KeyError, TypeError, ValueError):
        _refuse("unsupported-shape")
    original = {ref: (constraint, parent)
                for ref, constraint, parent in index.iter_constraints_shared()}
    ordered = []
    for native_ref, constraint, parent in selected:
        external = external_by_native.get(native_ref)
        if (external not in original or original[external][0] != constraint
                or (original[external][1] or {}).get("id") != parent):
            _refuse("selection-mismatch")
        ordered.append({"ref": external, "native_ref": native_ref,
                        "family": constraint["type"],
                        "modality": constraint["modality"]})
    if len(ordered) != len(refs) or {row["ref"] for row in ordered} != set(refs):
        _refuse("selection-mismatch")
    covers = list(population.covers)
    facts = {}
    for fact in document["fact_types"]:
        name = fact["id"]
        if name not in covers:
            _refuse("incomplete-coverage")
        facts[name] = [dict(row) for row in population.facts.get(name, [])]
    if set(population.facts) - set(facts):
        _refuse("unsupported-model")
    projected = {
        "population": {"model_id": document.get("model_id"), "covers": covers},
        "facts": facts, "instances": population.instances,
    }
    for fact in document["fact_types"]:
        if fact.get("derivation") == "derived":
            claim = facts[fact["id"]]
            if len({_wire(row) for row in claim}) != len(claim):
                _refuse("unsupported-shape")
    try:
        native_index = admit_model(document)
        admit_population(projected, native_index)
        _profile_admit(native_index, projected)
    except (ExportInputError, ProfileRefusal, KeyError, TypeError, ValueError):
        _refuse("unsupported-shape")
    return document, projected, ordered


def prepare_selected(model, population, index, refs):
    """Admit a selected profile before the full reference check."""
    try:
        return _project(model, population, index, refs)
    except BackendRefused:
        raise
    except (KeyError, TypeError, ValueError, OverflowError, UnicodeError):
        _refuse("unsupported-value")


def evaluate_selected(prepared, adapter, *, deadline):
    """Return validated native statuses and computed-row identities."""
    try:
        available = adapter.runtime_available()
    except (OSError, ValueError, TypeError, RuntimeError):
        _refuse("unsupported-runtime")
    if not available:
        _refuse("unsupported-runtime")
    document, projected, selection = prepared
    try:
        request = {"schema": 1, "runtime": RUNTIME, "source": str(SOURCE),
                   "model": document, "population": projected, "selection": selection}
        encoded = _wire(request)
    except BackendRefused:
        raise
    except (TypeError, ValueError, OverflowError, UnicodeError):
        _refuse("unsupported-value")
    if len(encoded) > MAX_WIRE:
        _refuse("resource-limit")
    digest = hashlib.sha256(encoded).hexdigest()
    request["digest"] = digest
    encoded = _wire(request)
    if len(encoded) > MAX_WIRE:
        _refuse("resource-limit")
    if time.monotonic() >= deadline:
        _refuse("deadline-exceeded")
    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-rule-") as directory:
        root = Path(directory)
        input_path, output_path = root / "input.json", root / "output.json"
        input_path.write_bytes(encoded)
        env = {"PATH": os.defpath, "HOME": directory, "TMPDIR": directory,
               "RAI_BUILD_DIR": str(root / "build")}
        remaining = deadline - time.monotonic()
        try:
            run = _run_worker((adapter.interpreter, "-I", str(WORKER),
                               str(input_path), str(output_path)),
                              directory, env, remaining)
        except (OSError, ValueError, TypeError, RuntimeError):
            _refuse("unsupported-runtime")
        if time.monotonic() >= deadline or run.status == "timed-out":
            _refuse("deadline-exceeded")
        if run.status == "spawn-failed":
            _refuse("unsupported-runtime")
        if run.status != "succeeded" or not run.process_group_cleaned:
            _refuse("native-error")
        try:
            with output_path.open("rb") as stream:
                raw = stream.read(MAX_WIRE + 1)
        except OSError:
            _refuse("malformed-native-result")
    if len(raw) > MAX_WIRE:
        _refuse("resource-limit")
    try:
        response = loads(raw, max_bytes=MAX_WIRE)
    except (TypeError, ValueError):
        _refuse("malformed-native-result")
    if response == {"error": "runtime"}:
        _refuse("unsupported-runtime")
    if response == {"error": "unsupported"}:
        _refuse("native-unsupported")
    if response == {"error": "execution"}:
        _refuse("native-error")
    if type(response) is not dict or set(response) != {
        "schema", "digest", "runtime", "selection", "computed"
    } or response["schema"] != 1 or type(response["schema"]) is not int:
        _refuse("malformed-native-result")
    if (type(response["digest"]) is not str or response["digest"] != digest
            or response["runtime"] != RUNTIME):
        _refuse("malformed-native-result")
    rows = response["selection"]
    if type(rows) is not list or len(rows) != len(selection):
        _refuse("malformed-native-result")
    statuses = {}
    for expected, actual in zip(selection, rows, strict=True):
        if type(actual) is not dict or set(actual) != {
            "ref", "native_ref", "family", "modality", "status"
        } or any(actual[key] != expected[key] for key in expected):
            _refuse("malformed-native-result")
        if type(actual["status"]) is not str:
            _refuse("malformed-native-result")
        if actual["status"] not in {"satisfied", "violated", "vacuous"}:
            _refuse("native-unsupported")
        statuses[actual["ref"]] = actual["status"]
    computed = response["computed"]
    derived = {fact["id"] for fact in document["fact_types"]
               if fact.get("derivation") == "derived"}
    if type(computed) is not dict or set(computed) != derived:
        _refuse("malformed-native-result")
    for name in derived:
        claim = projected["facts"][name]
        if len({_wire(row) for row in claim}) != len(claim):
            _refuse("unsupported-shape")
        actual = computed[name]
        if not is_sha256_hex(actual):
            _refuse("malformed-native-result")
        if actual != _rows_digest(claim):
            _refuse("derived-claim-mismatch")
    if time.monotonic() >= deadline:
        _refuse("deadline-exceeded")
    return statuses
