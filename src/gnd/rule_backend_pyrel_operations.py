"""Isolated generated PyRel operation checks over GND-authored states."""

from __future__ import annotations

import hashlib
import os
import tempfile
import time
from pathlib import Path

from gnd.derivation_backend_pyrel import _run_worker
from gnd.derivation_backends import BackendRefused
from gnd.export.pyrel_rules import render
from gnd.input_policy import loads
from gnd.rule_backend_pyrel import MAX_WIRE, RUNTIME, _wire
from gnd.rule_backends import DEADLINE_SECONDS
from gnd.transition import operations_digest, transition_model_identity

BACKEND = "pyrel"
WORKER = Path(__file__).with_name("rule_backend_pyrel_operations_worker.py")


def _refuse(reason):
    raise BackendRefused(BACKEND, reason)


def evaluate_operations(model, documents, states, steps, reference, adapter):
    """Use the existing renderer and generated build, never generated plan_states."""
    try:
        available = adapter.runtime_available()
    except (OSError, ValueError, TypeError, RuntimeError):
        _refuse("unsupported-runtime")
    if not available:
        _refuse("unsupported-runtime")
    if not isinstance(documents, dict) or type(documents.get("model")) is not bytes:
        _refuse("missing-source-document")
    suffix = documents.get("model_format")
    if suffix not in {".json", ".yaml", ".yml"}:
        _refuse("unsupported-model-format")
    deadline = time.monotonic() + DEADLINE_SECONDS
    try:
        with tempfile.TemporaryDirectory(prefix="gnd-pyrel-operations-") as directory:
            root = Path(directory)
            model_path = root / ("model.orm" + suffix)
            model_path.write_bytes(documents["model"])
            program = render(model_path, "duckdb")
            serial_states = [
                {"population": {"covers": list(state.covers)},
                 "facts": {key: [dict(row) for row in rows]
                           for key, rows in state.facts.items()},
                 "instances": {key: list(values) for key, values in state.instances.items()}}
                for state in states
            ]
            request = {
                "schema": 1, "runtime": RUNTIME,
                "model_digest": transition_model_identity(model),
                "operations_digest": operations_digest(model.operations),
                "program": program, "states": serial_states,
                "plan": [[step["op"], step["bindings"]] for step in steps],
                "selection": [
                    {key: row[key] for key in ("locator", "operation", "step", "kind", "modality")}
                    for row in reference
                ],
            }
            encoded = _wire(request)
            if len(encoded) > MAX_WIRE:
                _refuse("resource-limit")
            digest = hashlib.sha256(encoded).hexdigest()
            request["digest"] = digest
            encoded = _wire(request)
            if len(encoded) > MAX_WIRE:
                _refuse("resource-limit")
            input_path, output_path = root / "input.json", root / "output.json"
            input_path.write_bytes(encoded)
            env = {"PATH": os.defpath, "HOME": directory, "TMPDIR": directory,
                   "RAI_BUILD_DIR": str(root / "build")}
            if time.monotonic() >= deadline:
                _refuse("deadline-exceeded")
            try:
                run = _run_worker(
                    (adapter.interpreter, "-I", str(WORKER),
                     str(input_path), str(output_path)),
                    directory, env, deadline - time.monotonic(),
                )
            except (OSError, ValueError, TypeError, RuntimeError):
                _refuse("unsupported-runtime")
            if run.status == "timed-out" or time.monotonic() >= deadline:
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
        response = loads(raw, max_bytes=MAX_WIRE)
    except BackendRefused:
        raise
    except (OSError, ValueError, TypeError, RuntimeError, OverflowError, UnicodeError):
        _refuse("native-error")
    if response == {"error": "runtime"}:
        _refuse("unsupported-runtime")
    if response == {"error": "unsupported"}:
        _refuse("native-unsupported")
    if response == {"error": "execution"}:
        _refuse("native-error")
    if (type(response) is not dict or set(response) != {"schema", "digest", "runtime", "selection"}
            or type(response["schema"]) is not int or response["schema"] != 1
            or response["digest"] != digest or response["runtime"] != RUNTIME
            or type(response["selection"]) is not list
            or len(response["selection"]) != len(reference)):
        _refuse("malformed-native-result")
    outcomes = []
    for expected, actual in zip(request["selection"], response["selection"], strict=True):
        if (type(actual) is not dict
                or set(actual) != {*expected, "verdict"}
                or any(actual[key] != value for key, value in expected.items())
                or type(actual["verdict"]) is not str
                or actual["verdict"] not in {"pass", "fail", "warning", "vacuous"}):
            _refuse("malformed-native-result")
        outcomes.append(actual["verdict"])
    return outcomes
