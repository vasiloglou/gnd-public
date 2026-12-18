"""Version-bound generated operation query worker; imports no GND package."""

from __future__ import annotations

import hashlib
import importlib.util
import json
import sys
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

MAX_WIRE = 8 * 1024 * 1024
RUNTIME = {"relationalai": "2.5.0", "duckdb": "1.5.6", "ruamel.yaml": "0.19.1"}


def wire(value):
    return json.dumps(value, ensure_ascii=False, allow_nan=False, sort_keys=True,
                      separators=(",", ":")).encode("utf-8")


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError
        result[key] = value
    return result


def _rows(found, key, step, plan_size):
    if key not in found or type(found[key]) is not list:
        raise ValueError
    result = []
    for row in found[key]:
        if (type(row) is not list or not row or type(row[0]) is not int
                or not 0 <= row[0] <= plan_size):
            raise ValueError
        if row[0] == step:
            result.append(row)
    return result


def _evaluate(module, request, found):
    plan = request["plan"]
    states = request["states"]
    if (type(plan) is not list or type(states) is not list
            or len(states) != len(plan) + 1 or len(plan) > 500
            or type(found) is not dict):
        raise ValueError
    known = {}
    checks = module.STEP_CHECKS
    compiled = module.COMPILED
    if type(checks) is not list or type(compiled) is not list:
        raise ValueError
    for number, step in enumerate(plan, 1):
        if (type(step) is not list or len(step) != 2 or type(step[0]) is not str
                or type(step[1]) is not dict):
            raise ValueError
        for check in checks:
            if check["op"] != step[0] or check["kind"] not in {"precondition", "dynamic-rule"}:
                continue
            locator = f"$.steps[{number}].{check['locator']}"
            if locator in known:
                raise ValueError
            known[locator] = (check, number, step[0])
    for entry in compiled:
        if entry["locator"] in known or "op" not in entry:
            raise ValueError
        known[entry["locator"]] = (entry, None, entry["op"])
    outcomes = []
    for selection in request["selection"]:
        if (type(selection) is not dict
                or set(selection) != {"locator", "operation", "step", "kind", "modality"}
                or selection["locator"] not in known):
            raise ValueError
        check, number, op = known[selection["locator"]]
        kind = check.get("kind", "compiled-subset")
        if (selection["step"] != number or selection["kind"] != kind
                or selection["modality"] != check["modality"]
                or selection["operation"] != op):
            raise ValueError
        if kind == "precondition":
            hits = _rows(found, check["key"], number, len(plan))
            verdict = ("fail" if check["modality"] == "alethic" else "warning") if hits else "pass"
        elif kind == "dynamic-rule":
            if check.get("functional") is not True:
                raise ValueError
            old = _rows(found, check["key"] + ":old", number, len(plan))
            new = _rows(found, check["key"] + ":new", number, len(plan))
            hits = _rows(found, check["key"], number, len(plan))
            if len(old) > 1 or len(new) > 1 or len(hits) > 1:
                raise ValueError
            if not old or not new:
                verdict = "vacuous"
            else:
                verdict = ("fail" if check["modality"] == "alethic" else "warning") if hits else "pass"
        elif kind == "compiled-subset":
            if check["key"] not in found:
                raise ValueError
            state = states[0]
            if {check["of"], check["in"]} - set(state["population"]["covers"]):
                raise ValueError
            left = state["facts"].get(check["of"], [])
            hits = _rows(found, check["key"], 0, len(plan))
            verdict = ("vacuous" if not left else
                       ("fail" if check["modality"] == "alethic" else "warning") if hits else "pass")
        else:
            raise ValueError
        outcomes.append({**selection, "verdict": verdict})
    return outcomes


def main(input_path, output_path):
    try:
        with input_path.open("rb") as stream:
            raw = stream.read(MAX_WIRE + 1)
        if len(raw) > MAX_WIRE:
            raise ValueError
        request = json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)
        if type(request) is not dict or set(request) != {
            "schema", "digest", "runtime", "model_digest", "operations_digest",
            "program", "states", "plan", "selection"
        } or type(request["schema"]) is not int or request["schema"] != 1:
            raise ValueError
        digest = request.pop("digest")
        if type(digest) is not str or hashlib.sha256(wire(request)).hexdigest() != digest:
            raise ValueError
        if request["runtime"] != RUNTIME:
            raise ValueError
        try:
            available = all(version(name) == required for name, required in RUNTIME.items())
        except PackageNotFoundError:
            available = False
        if not available:
            response = {"error": "runtime"}
        else:
            program = request["program"]
            if type(program) is not str or len(program.encode("utf-8")) > MAX_WIRE:
                raise ValueError
            script = input_path.parent / "generated_rules.py"
            script.write_text(program, encoding="utf-8")
            spec = importlib.util.spec_from_file_location("_gnd_generated_operations", script)
            if spec is None or spec.loader is None:
                raise ValueError
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            if (module.MODEL_DIGEST != request["model_digest"]
                    or module.OPERATIONS_DIGEST != request["operations_digest"]):
                raise ValueError
            from relationalai.config import Config
            config = Config(
                connections={"local": {"type": "duckdb", "path": ":memory:"}},
                default_connection="local",
                deployment={"identity": {"internal_schema": "gnd_internal"},
                            "public_schema": module.SCHEMA, "auto_deploy": True},
            )
            found = module.build(request["states"], request["plan"], config)
            response = {"schema": 1, "digest": digest, "runtime": RUNTIME,
                        "selection": _evaluate(module, request, found)}
        data = wire(response)
        output_path.write_bytes(data if len(data) <= MAX_WIRE else wire({"error": "execution"}))
    except Exception:  # noqa: BLE001 -- closed, value-free worker protocol
        output_path.write_bytes(wire({"error": "execution"}))


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(2)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
