"""Standalone isolated PyRel worker. No GND import or hosted connection."""
from __future__ import annotations

import hashlib
import importlib.metadata
import json
import sys
from pathlib import Path

MAX_BYTES = 8 * 1024 * 1024
MAX_CELLS = 100_000
RUNTIME = {"relationalai": "1.30.1", "duckdb": "1.5.5"}


class ResourceLimit(Exception):
    """The bounded worker cannot emit the requested complete result."""


class MalformedResult(Exception):
    """The computed relation does not match its declared typed shape."""


class MissingRuntime(Exception):
    """The pinned local runtime pair is absent."""


def _pairs(items):
    result = {}
    for key, value in items:
        if key in result:
            raise ValueError("duplicate key")
        result[key] = value
    return result


def _read(path):
    with path.open("rb") as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ResourceLimit
    return json.loads(raw.decode("utf-8"), object_pairs_hook=_pairs)


def _encoded(value):
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


def _cell(value, primitive):
    if hasattr(value, "item") and not isinstance(value, (str, bytes)):
        value = value.item()
    if primitive == "Integer":
        if type(value) is not int or not -(2**63) <= value <= 2**63 - 1:
            raise MalformedResult("inexact integer")
    elif primitive == "Boolean":
        if type(value) is not bool:
            raise MalformedResult("invalid boolean")
    elif primitive == "String":
        if type(value) is not str:
            raise MalformedResult("invalid string")
    else:
        raise MalformedResult("unsupported type")
    return value


def run(request):
    if not isinstance(request, dict) or set(request) != {
        "schema", "runtime", "source", "base", "heads", "work_bound", "digest"
    } or request["schema"] != 1:
        raise ValueError("invalid request")
    digest = request["digest"]
    unsigned = {key: value for key, value in request.items() if key != "digest"}
    if not isinstance(digest, str) or hashlib.sha256(_encoded(unsigned)).hexdigest() != digest:
        raise ValueError("request digest")
    if request["runtime"] != RUNTIME:
        raise ValueError("runtime request")
    try:
        installed = {name: importlib.metadata.version(name) for name in RUNTIME}
    except importlib.metadata.PackageNotFoundError:
        raise MissingRuntime from None
    if installed != RUNTIME:
        raise MissingRuntime
    source = request["source"]
    if not isinstance(source, str) or len(source.encode("utf-8")) > 1024 * 1024:
        raise ValueError("program bound")
    namespace = {}
    exec(compile(source, "<gnd-pyrel-projection>", "exec"), namespace)  # noqa: S102 -- private generated program
    result = namespace["build"](request)
    if not isinstance(result, dict) or set(result) != {
        head["id"] for head in request["heads"]
    }:
        raise MalformedResult("head set")
    heads = []
    cells = 0
    for head in request["heads"]:
        head_id = head["id"]
        roles = head["roles"]
        rows = []
        seen = set()
        if not isinstance(result[head_id], (list, tuple)):
            raise MalformedResult("row container")
        for row in result[head_id]:
            if not isinstance(row, (list, tuple)) or len(row) != len(roles):
                raise MalformedResult("row arity")
            normalized = tuple(
                _cell(value, primitive)
                for value, (_role, primitive) in zip(row, roles, strict=True)
            )
            if normalized in seen:
                continue
            seen.add(normalized)
            cells += len(normalized)
            if cells > MAX_CELLS:
                raise ResourceLimit
            rows.append(normalized)
        rows.sort()
        heads.append({"id": head_id, "roles": roles, "rows": [list(row) for row in rows]})
    return {
        "schema": 1, "digest": digest, "runtime": RUNTIME,
        "heads": heads, "intermediate_rows": request["work_bound"],
    }


def main():
    if len(sys.argv) != 3:
        return 2
    try:
        result = run(_read(Path(sys.argv[1])))
        encoded = _encoded(result)
        if len(encoded) > MAX_BYTES:
            raise ResourceLimit
        Path(sys.argv[2]).write_bytes(encoded)
    except ResourceLimit:
        Path(sys.argv[2]).write_bytes(_encoded({"error": "resource-limit"}))
        return 0
    except MalformedResult:
        Path(sys.argv[2]).write_bytes(_encoded({"error": "malformed-result"}))
        return 0
    except MissingRuntime:
        Path(sys.argv[2]).write_bytes(_encoded({"error": "missing-runtime"}))
        return 0
    except Exception:  # noqa: BLE001 -- child exposes only a safe exit status
        return 4
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
