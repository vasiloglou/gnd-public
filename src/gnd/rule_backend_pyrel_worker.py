"""Isolated selected application-oracle worker; imports no GND package."""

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


def rows_digest(rows):
    entries = sorted(wire(row).decode("utf-8") for row in rows)
    return hashlib.sha256(wire(entries)).hexdigest()


def write(path, value):
    data = wire(value)
    if len(data) > MAX_WIRE:
        data = wire({"error": "execution"})
    path.write_bytes(data)


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _read(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_WIRE + 1)
    if len(raw) > MAX_WIRE:
        raise ValueError("request limit")
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)


def main(input_path, output_path):
    try:
        request = _read(input_path)
        if type(request) is not dict or set(request) != {
            "schema", "digest", "runtime", "source", "model", "population", "selection"
        } or type(request["schema"]) is not int or request["schema"] != 1:
            raise ValueError
        digest = request.pop("digest")
        if type(digest) is not str or hashlib.sha256(wire(request)).hexdigest() != digest:
            raise ValueError
        if request["runtime"] != RUNTIME:
            raise ValueError
        try:
            compatible = all(version(package) == required
                             for package, required in RUNTIME.items())
        except PackageNotFoundError:
            compatible = False
        if not compatible:
            write(output_path, {"error": "runtime"})
            return
        source = Path(request["source"])
        if not source.is_absolute() or source.name != "pyrel_runtime.py" or not source.is_file():
            raise ValueError
        spec = importlib.util.spec_from_file_location("_gnd_selected_oracle", source)
        if spec is None or spec.loader is None:
            raise ValueError
        runtime = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(runtime)
        model = request["model"]
        population = request["population"]
        index = runtime.admit_model(model)
        runtime.admit_population(population, index)
        runtime._profile_admit(index, population)
        entries = {ref: (constraint, parent)
                   for ref, constraint, parent in runtime._constraint_entries(index)}
        selection = request["selection"]
        if type(selection) is not list or len(selection) != len(entries):
            raise ValueError
        seen_refs, seen_native = set(), set()
        for row in selection:
            if type(row) is not dict or set(row) != {
                "ref", "native_ref", "family", "modality"
            } or any(type(row[key]) is not str or not row[key] for key in row):
                raise ValueError
            if (row["ref"] in seen_refs or row["native_ref"] in seen_native
                    or row["native_ref"] not in entries):
                raise ValueError
            seen_refs.add(row["ref"])
            seen_native.add(row["native_ref"])
            constraint, _ = entries[row["native_ref"]]
            if (row["family"] != constraint["type"]
                    or row["modality"] != constraint["modality"]):
                raise ValueError
        if seen_native != set(entries):
            raise ValueError
        config = {
            "connections": {"local": {"type": "duckdb", "path": ":memory:"}},
            "default_connection": "local",
            "deployment": {
                "identity": {"internal_schema": "gnd_internal"},
                "public_schema": "gnd_projection",
                "auto_deploy": True,
            },
        }
        oracle = runtime.ApplicationOracle(index, population, config=config)
        computed = {name: rows_digest(rows) for name, rows in oracle.computed.items()}
        outcomes = []
        for row in selection:
            constraint, parent = entries[row["native_ref"]]
            status, _payload = oracle.profile_evaluate(constraint, parent)
            outcomes.append({**row, "status": status})
        write(output_path, {"schema": 1, "digest": digest, "runtime": RUNTIME,
                            "selection": outcomes, "computed": computed})
    except Exception as error:  # noqa: BLE001 -- closed, value-free worker protocol
        profile_error = ("runtime" in locals()
                         and hasattr(runtime, "ProfileRefusal")
                         and hasattr(runtime, "ExportInputError")
                         and isinstance(error, (runtime.ProfileRefusal,
                                                runtime.ExportInputError)))
        write(output_path, {"error": "unsupported" if profile_error else "execution"})


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit(2)
    main(Path(sys.argv[1]), Path(sys.argv[2]))
