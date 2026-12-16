"""Private, local PyRel projection of validated derivation plans.

Registration remains an explicit test/owner act; importing this module does not
change the reserved public pyrel backend.
"""
from __future__ import annotations

import ast
import asyncio
import hashlib
import json
import os
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gnd.derivation_backends import (
    DEADLINE_SECONDS,
    MAX_CLAUSES,
    MAX_HEADS,
    MAX_INTERMEDIATE_ROWS,
    MAX_OUTPUT_BYTES,
    MAX_RETURNED_CELLS,
    BackendRefused,
    Plan,
    validate_output,
)
from gnd.export import pyrel_rules
from gnd.export.pyrel_runtime import ExportInputError, _parse_document
from gnd.input_policy import loads
from gnd.process import ProcessLimits, run_bounded_process
from gnd.terms import MEMBERSHIP_OPERATORS

BACKEND = "pyrel"
RUNTIME = {"relationalai": "1.30.1", "duckdb": "1.5.5"}
MAX_PROGRAM_BYTES = 1024 * 1024
SIGNED_MIN = -(2**63)
SIGNED_MAX = 2**63 - 1
WORKER = Path(__file__).with_name("derivation_backend_pyrel_worker.py")


def _refuse(reason: str) -> None:
    raise BackendRefused(BACKEND, reason)


def _json_bytes(value: Any) -> bytes:
    return json.dumps(
        value, ensure_ascii=False, allow_nan=False, sort_keys=True,
        separators=(",", ":"),
    ).encode("utf-8")


@dataclass(frozen=True)
class Projection:
    source: str
    base: dict[str, list[list[Any]]]
    heads: list[dict[str, Any]]
    work_bound: int


def _work_bound(plan: Plan) -> tuple[int, dict[str, int]]:
    """Conservatively charge every raw positive binding before engine work."""
    sizes = {name: len(relation.rows) for name, relation in plan.base.items()}
    total = 0
    for component in plan.components:
        if len(component.heads) != 1 or any(
            "recursive" in clause.kinds for clause in component.clauses
        ):
            _refuse("unsupported-feature")
        head_bound = 0
        for clause in component.clauses:
            product = 1
            for atom in clause.rule.get("body", ()):
                name = atom["fact_type"]
                if name not in sizes:
                    _refuse("unsupported-feature")
                product *= sizes[name]
                if product > MAX_INTERMEDIATE_ROWS:
                    _refuse("resource-limit")
            total += product
            head_bound += product
            if total > MAX_INTERMEDIATE_ROWS:
                _refuse("resource-limit")
        sizes[component.heads[0]] = head_bound
    return total, sizes


def _admit_rule_values(value: Any) -> None:
    """Refuse literals that the exact local Integer fragment cannot preserve."""
    if type(value) is int and not SIGNED_MIN <= value <= SIGNED_MAX:
        _refuse("unsupported-feature")
    if type(value) is float:
        _refuse("unsupported-feature")
    if isinstance(value, dict):
        for child in value.values():
            _admit_rule_values(child)
    elif isinstance(value, list):
        for child in value:
            _admit_rule_values(child)


def compile_projection(plan: Plan, documents: dict[str, bytes], *, limits=None) -> Projection:
    """Lower only selected, closed heads through the established rule builders."""
    del limits
    if len(plan.heads) > MAX_HEADS or sum(
        len(component.clauses) for component in plan.components
    ) > MAX_CLAUSES:
        _refuse("resource-limit")
    try:
        document = _parse_document(documents["model"].decode("utf-8"))
        model = pyrel_rules._Model(document)
        names = pyrel_rules._Names(model)
        bound, size_bounds = _work_bound(plan)
        if sum(size_bounds[head] * len(plan.roles[head]) for head in plan.heads) > MAX_RETURNED_CELLS:
            _refuse("resource-limit")
        required = set(plan.base) | set(plan.heads)
        if any(f"{head}_derived" in model.facts for head in plan.heads):
            _refuse("unsupported-feature")
        if not required.issubset(model.facts):
            _refuse("unsupported-feature")
        for name in required:
            expected = plan.base[name].roles if name in plan.base else plan.roles[name]
            declared = tuple(
                (role["role_name"], model.raw_role_type(name, role["role_name"]))
                for role in model.roles(name)
            )
            if tuple(expected) != declared:
                _refuse("unsupported-feature")
        if any(primitive not in {"String", "Integer", "Boolean"}
               for relation in plan.base.values()
               for _, primitive in relation.roles):
            _refuse("unsupported-feature")
        if any(primitive not in {"String", "Integer", "Boolean"}
               for roles in plan.roles.values() for _, primitive in roles):
            _refuse("unsupported-feature")
        internal = {
            "__gnd_model", "__gnd_result", "__gnd_vars", "__gnd_frame",
            "__gnd_config", "payload",
        }
        if internal.intersection(names.relations.values()):
            _refuse("unsupported-feature")
        names.taken.update(internal)
        lines = [
            "def build(payload):",
            "    from relationalai.config import Config",
            "    from relationalai.semantics import Boolean, Field, Integer, Model, String, not_",
            "    from relationalai.semantics.std import aggregates",
            "    from relationalai.semantics.std import math as std_math",
            "    __gnd_config = Config(connections={'local': {'type': 'duckdb', 'path': ':memory:'}},",
            "        default_connection='local', deployment={'schema': 'gnd_projection', 'auto_deploy': True})",
            "    __gnd_model = Model('gnd_projection', config=__gnd_config)",
            "    m = __gnd_model",
        ]
        for name in sorted(required):
            fields = ", ".join(
                f"Field({role!r}, {model.role_type(name, role)})"
                for role, _ in (plan.base[name].roles if name in plan.base else plan.roles[name])
            )
            lines.append(
                f"    {names.relation(name)} = m.Relationship(fields=[{fields}], short_name={names.relation(name)!r})"
            )
        for head in plan.heads:
            fields = ", ".join(
                f"Field({role!r}, {model.role_type(head, role)})"
                for role, _ in plan.roles[head]
            )
            lines.append(
                f"    {names.relation(head + '_derived')} = m.Relationship("
                f"fields=[{fields}], short_name={names.relation(head + '_derived')!r})"
            )
        for name, relation in plan.base.items():
            roles = tuple(role for role, _ in relation.roles)
            lines.append(f"    if payload['base'][{name!r}]:")
            lines.append(
                f"        m.define(*[{names.relation(name)}(*row) for row in payload['base'][{name!r}]])"
            )
            if len(roles) != len(set(roles)):
                _refuse("unsupported-feature")
        for component in plan.components:
            for clause in component.clauses:
                normalized = pyrel_rules.normalize_derivation_clauses(clause.source_rule)
                selected = normalized[clause.index]
                _admit_rule_values(selected)
                if selected.get("aggregate") and selected["aggregate"].get("fn") != "count":
                    _refuse("unsupported-feature")
                if any(comparison["operator"] in MEMBERSHIP_OPERATORS
                       for comparison in selected.get("where", ())):
                    _refuse("unsupported-feature")
                lines.extend(pyrel_rules._clause_lines(
                    model, names, clause.head, normalized[clause.index],
                    position=clause.index,
                ))
        lines.append("    __gnd_result = {}")
        for head in plan.heads:
            refs = ", ".join(
                f"{model.role_type(head, role)}.ref()" for role, _ in plan.roles[head]
            )
            lines.extend([
                f"    __gnd_vars = [{refs}]",
                f"    __gnd_frame = m.where({names.relation(head + '_derived')}(*__gnd_vars)).select(*__gnd_vars).to_df()",
                f"    __gnd_result[{head!r}] = list(__gnd_frame.itertuples(index=False, name=None))",
            ])
        lines.append("    return __gnd_result")
        if any("\n" in line or "\r" in line for line in lines):
            _refuse("unsupported-feature")
        source = "\n".join(lines) + "\n"
        if len(source.encode("utf-8")) > MAX_PROGRAM_BYTES:
            _refuse("resource-limit")
        try:
            ast.parse(source)
        except SyntaxError:
            _refuse("unsupported-feature")
        base = {}
        for name, relation in plan.base.items():
            rows = [list(row) for row in relation.rows]
            for row in rows:
                for value, (_role, primitive) in zip(row, relation.roles, strict=True):
                    if primitive == "Integer" and (
                        type(value) is not int or not SIGNED_MIN <= value <= SIGNED_MAX
                    ):
                        _refuse("unsupported-feature")
            base[name] = rows
        heads = [
            {"id": head, "roles": [list(role) for role in plan.roles[head]]}
            for head in plan.heads
        ]
        return Projection(source, base, heads, bound)
    except BackendRefused:
        raise
    except (ExportInputError, KeyError, TypeError, ValueError, IndexError):
        _refuse("unsupported-feature")


def _exact_object(value: Any) -> Any:
    if not isinstance(value, dict) or set(value) != {
        "schema", "digest", "runtime", "heads", "intermediate_rows"
    } or type(value["schema"]) is not int or value["schema"] != 1:
        _refuse("malformed-result")
    return value


def _run_worker(argv: tuple[str, ...], directory: str, env: dict[str, str], timeout: float):
    """Run and reap the whole isolated worker process group."""
    return asyncio.run(run_bounded_process(
        argv, cwd=directory, env=env,
        limits=ProcessLimits(
            timeout_seconds=timeout, terminate_grace_seconds=1,
            stdin_limit_bytes=0, stdout_limit_bytes=0, stderr_limit_bytes=0,
            total_output_limit_bytes=0,
        ),
    ))


def execute_projection(
    program: Projection, snapshot: Plan, *, interpreter: str | os.PathLike[str],
    limits=None,
) -> dict[str, Any]:
    """Run one isolated interpreter; validate the complete bounded wire result."""
    del limits
    path = Path(interpreter)
    if not path.is_absolute() or not path.is_file():
        _refuse("missing-runtime")
    request = {
        "schema": 1, "runtime": RUNTIME, "source": program.source,
        "base": program.base, "heads": program.heads,
        "work_bound": program.work_bound,
    }
    try:
        encoded = _json_bytes(request)
    except (TypeError, ValueError):
        _refuse("unsupported-feature")
    digest = hashlib.sha256(encoded).hexdigest()
    request["digest"] = digest
    wire = _json_bytes(request)
    if len(wire) > MAX_OUTPUT_BYTES:
        _refuse("resource-limit")
    start = time.monotonic()
    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-") as directory:
        root = Path(directory)
        input_path, output_path = root / "input.json", root / "output.json"
        input_path.write_bytes(wire)
        env = {
            "PATH": os.defpath,
            "HOME": directory,
            "TMPDIR": directory,
            "RAI_BUILD_DIR": str(root / "build"),
        }
        remaining = DEADLINE_SECONDS - (time.monotonic() - start)
        if remaining <= 0:
            _refuse("timeout")
        run = _run_worker(
            (str(path), "-I", str(WORKER), str(input_path), str(output_path)),
            directory, env, remaining,
        )
        if run.status == "timed-out":
            _refuse("timeout")
        if run.status == "spawn-failed":
            _refuse("missing-runtime")
        if run.status != "succeeded" or not run.process_group_cleaned:
            _refuse("execution-failure")
        try:
            with output_path.open("rb") as stream:
                raw = stream.read(MAX_OUTPUT_BYTES + 1)
        except OSError:
            _refuse("malformed-result")
        if len(raw) > MAX_OUTPUT_BYTES:
            _refuse("resource-limit")
        try:
            response = loads(raw, max_bytes=MAX_OUTPUT_BYTES)
        except (TypeError, ValueError):
            _refuse("malformed-result")
        if response == {"error": "missing-runtime"}:
            _refuse("missing-runtime")
        if response == {"error": "resource-limit"}:
            _refuse("resource-limit")
        if response == {"error": "malformed-result"}:
            _refuse("malformed-result")
        response = _exact_object(response)
        if response["digest"] != digest or response["runtime"] != RUNTIME:
            _refuse("malformed-result")
        heads = response["heads"]
        if not isinstance(heads, list) or len(heads) != len(program.heads):
            _refuse("malformed-result")
        relations = {}
        for expected, actual in zip(program.heads, heads, strict=True):
            if not isinstance(actual, dict) or set(actual) != {"id", "roles", "rows"}:
                _refuse("malformed-result")
            if actual["id"] != expected["id"] or actual["roles"] != expected["roles"]:
                _refuse("malformed-result")
            relations[actual["id"]] = actual["rows"]
            if isinstance(actual["rows"], list):
                for row in actual["rows"]:
                    if isinstance(row, list):
                        for value, (_role, primitive) in zip(row, snapshot.roles[actual["id"]]):
                            if primitive == "Integer" and (
                                type(value) is not int or not SIGNED_MIN <= value <= SIGNED_MAX
                            ):
                                _refuse("malformed-result")
        if response["intermediate_rows"] != program.work_bound:
            _refuse("malformed-result")
        result = {
            "relations": relations,
            "intermediate_rows": response["intermediate_rows"],
        }
        validate_output(result, snapshot, BACKEND)
        if time.monotonic() - start > DEADLINE_SECONDS:
            _refuse("timeout")
        return result


class PyRelAdapter:
    """Opt-in adapter for the existing private registry."""

    def __init__(self, interpreter: str | os.PathLike[str]):
        self.interpreter = str(interpreter)
        self._plan: Plan | None = None

    def runtime_available(self) -> bool:
        return Path(self.interpreter).is_absolute() and Path(self.interpreter).is_file()

    def supports(self, kind: str, clause) -> bool:
        if kind not in {"positive", "negation", "filter", "aggregate"}:
            return False
        selected = pyrel_rules.normalize_derivation_clauses(clause.source_rule)[clause.index]
        aggregate = selected.get("aggregate")
        return not aggregate or aggregate.get("fn") == "count"

    def compile(self, plan: Plan, documents: dict[str, bytes]) -> Projection:
        self._plan = plan
        return compile_projection(plan, documents)

    def execute(self, program: Projection, base: dict[str, Any]) -> dict[str, Any]:
        del base
        if self._plan is None:
            _refuse("execution-failure")
        return execute_projection(program, self._plan, interpreter=self.interpreter)

    def close(self) -> None:
        self._plan = None
