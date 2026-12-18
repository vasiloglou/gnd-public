"""Private, local PyRel projection of validated derivation plans.

Registration remains an explicit test/owner act; importing this module does not
change the reserved public pyrel backend.
"""
from __future__ import annotations

import ast
import hashlib
import json
import os
import signal
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from gnd.derivation_backends import (
    CLEANUP_SECONDS,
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
from gnd.terms import MEMBERSHIP_OPERATORS

BACKEND = "pyrel"
RUNTIME = {"relationalai": "2.5.0", "duckdb": "1.5.6"}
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


def _record_event(path: str | None, event: str) -> None:
    """Append a fixed lifecycle event only during an explicit measurement."""
    if path is not None:
        with Path(path).open("a", encoding="ascii") as stream:
            stream.write(event + "\n")


def _record_timing(path: str | None, stage: str) -> None:
    """Share the host monotonic clock with the isolated worker's trace."""
    if path is not None:
        record = {"stage": stage, "monotonic_ns": time.monotonic_ns()}
        with Path(path).open("a", encoding="ascii") as stream:
            stream.write("timing:" + json.dumps(record, separators=(",", ":")) + "\n")


@dataclass(frozen=True)
class Projection:
    source: str
    base: dict[str, list[list[Any]]]
    heads: list[dict[str, Any]]
    work_bound: int


def _recursive_shape(source_rule, head, *, head_roles=None, edge_roles=None) -> str:
    """Check the two-clause path shape using each clause's own bindings."""
    selected = pyrel_rules.normalize_derivation_clauses(source_rule)
    if len(selected) != 2 or any(
        part.get("where") or part.get("negate") or part.get("aggregate")
        for part in selected
    ):
        _refuse("unsupported-feature")
    direct = [part for part in selected if len(part["body"]) == 1]
    extension = [part for part in selected if len(part["body"]) == 2]
    if len(direct) != 1 or len(extension) != 1:
        _refuse("unsupported-feature")
    edge_atom = direct[0]["body"][0]
    edge = edge_atom["fact_type"]
    if edge == head:
        _refuse("unsupported-feature")
    head_roles = tuple(head_roles or direct[0]["head"])
    edge_roles = tuple(edge_roles or edge_atom["bind"])
    if (len(head_roles) != 2 or len(edge_roles) != 2
            or set(direct[0]["head"]) != set(head_roles)
            or set(extension[0]["head"]) != set(head_roles)
            or set(edge_atom["bind"]) != set(edge_roles)):
        _refuse("unsupported-feature")

    def arguments(atom, roles):
        if set(atom["bind"]) != set(roles):
            _refuse("unsupported-feature")
        return tuple(atom["bind"][role] for role in roles)

    def output(part):
        return tuple(part["head"][role] for role in head_roles)

    first, last = output(direct[0])
    if (not all(isinstance(value, str) and value.startswith("$")
                for value in (first, last))
            or first == last or arguments(edge_atom, edge_roles) != (first, last)):
        _refuse("unsupported-feature")
    atoms = extension[0]["body"]
    if sorted(atom["fact_type"] for atom in atoms) != sorted((edge, head)):
        _refuse("unsupported-feature")
    extension_first, extension_last = output(extension[0])
    if (not all(isinstance(value, str) and value.startswith("$")
                for value in (extension_first, extension_last))
            or extension_first == extension_last):
        _refuse("unsupported-feature")
    edge_args = arguments(next(atom for atom in atoms if atom["fact_type"] == edge), edge_roles)
    reach_args = arguments(next(atom for atom in atoms if atom["fact_type"] == head), head_roles)
    middle = edge_args[1] if edge_args[0] == extension_first else reach_args[1]
    if middle in (extension_first, extension_last) or not (
        (edge_args == (extension_first, middle) and reach_args == (middle, extension_last))
        or (reach_args == (extension_first, middle) and edge_args == (middle, extension_last))
    ):
        _refuse("unsupported-feature")
    return edge


def _recursive_edge(
    component, plan: Plan, facts: dict[str, dict[str, Any]],
) -> str:
    """Admit a single binary transitive closure over a proven asserted edge."""
    if len(component.heads) != 1 or len(component.clauses) != 2:
        _refuse("unsupported-feature")
    head = component.heads[0]
    if head not in plan.roles or len(plan.roles[head]) != 2:
        _refuse("unsupported-feature")
    if any(clause.head != head or clause.source_rule != component.clauses[0].source_rule
           for clause in component.clauses):
        _refuse("unsupported-feature")
    head_roles = plan.roles[head]
    source = component.clauses[0].source_rule
    selected = pyrel_rules.normalize_derivation_clauses(source)
    direct = next((part for part in selected if len(part["body"]) == 1), None)
    if direct is None:
        _refuse("unsupported-feature")
    edge = direct["body"][0]["fact_type"]
    if (edge not in plan.base or edge in plan.roles
            or any(edge in selected.heads for selected in plan.components)
            or edge not in facts
            or facts[edge].get("derivation") not in (None, "asserted")
            or "derivation_rule" in facts[edge]):
        _refuse("unsupported-feature")
    edge_roles = plan.base[edge].roles
    if (len(edge_roles) != 2
            or tuple(kind for _, kind in edge_roles) != tuple(kind for _, kind in head_roles)
            or head_roles[0][1] != head_roles[1][1]):
        _refuse("unsupported-feature")
    return _recursive_shape(
        source, head,
        head_roles=tuple(role for role, _ in head_roles),
        edge_roles=tuple(role for role, _ in edge_roles),
    )


def _work_bound(
    plan: Plan, facts: dict[str, dict[str, Any]],
) -> tuple[int, dict[str, int]]:
    """Charge raw acyclic bindings and a finite-domain recursive closure."""
    sizes = {name: len(relation.rows) for name, relation in plan.base.items()}
    total = 0
    for component in plan.components:
        if len(component.heads) != 1:
            _refuse("unsupported-feature")
        if any("recursive" in clause.kinds for clause in component.clauses):
            edge = _recursive_edge(component, plan, facts)
            domain = {value for row in plan.base[edge].rows for value in row}
            head_bound = len(domain) ** 2
            charge = head_bound * max(1, len(plan.base[edge].rows))
        else:
            head_bound = 0
            charge = 0
            for clause in component.clauses:
                product = 1
                for atom in clause.rule.get("body", ()):
                    name = atom["fact_type"]
                    if name not in sizes:
                        _refuse("unsupported-feature")
                    product *= sizes[name]
                    if product > MAX_INTERMEDIATE_ROWS:
                        _refuse("resource-limit")
                charge += product
                head_bound += product
        total += charge
        if total > MAX_INTERMEDIATE_ROWS:
            _refuse("resource-limit")
        sizes[component.heads[0]] = head_bound
    return total, sizes


def _term_interval(term, variables):
    """An interval proof for every evaluated Integer expression."""
    if type(term) is int:
        low = high = term
    elif isinstance(term, str) and term.startswith("$"):
        if term not in variables:
            _refuse("unsupported-feature")
        low, high = variables[term]
    elif isinstance(term, dict):
        args = [_term_interval(arg, variables) for arg in term.get("args", ())]
        fn = term.get("fn")
        if fn == "add" and len(args) >= 2:
            low, high = sum(pair[0] for pair in args), sum(pair[1] for pair in args)
        elif fn == "sub" and len(args) == 2:
            low, high = args[0][0] - args[1][1], args[0][1] - args[1][0]
        elif fn == "mul" and len(args) == 2:
            products = [left * right for left in args[0] for right in args[1]]
            low, high = min(products), max(products)
        elif fn == "neg" and len(args) == 1:
            low, high = -args[0][1], -args[0][0]
        elif fn == "abs" and len(args) == 1:
            low, high = (0 if args[0][0] <= 0 <= args[0][1] else
                         min(abs(args[0][0]), abs(args[0][1]))), max(map(abs, args[0]))
        else:
            _refuse("unsupported-feature")
    else:
        _refuse("unsupported-feature")
    if low < SIGNED_MIN or high > SIGNED_MAX:
        _refuse("unsupported-feature")
    return low, high


def _prove_clause(clause, rule, plan, ranges, sizes):
    """Prove arithmetic before PyRel or a dataframe can narrow an Integer."""
    variables = {}
    product = 1
    for atom in rule["body"]:
        name = atom["fact_type"]
        roles = plan.base[name].roles if name in plan.base else plan.roles[name]
        product *= sizes[name]
        for role, primitive in roles:
            value = atom["bind"][role]
            if primitive == "Integer" and isinstance(value, str) and value.startswith("$"):
                interval = ranges[name][role]
                previous = variables.get(value)
                variables[value] = (
                    max(previous[0], interval[0]), min(previous[1], interval[1])
                ) if previous else interval
                if variables[value][0] > variables[value][1]:
                    _refuse("unsupported-feature")
    aggregate = rule.get("aggregate")
    if aggregate:
        if aggregate.get("domain") or not isinstance(aggregate.get("of"), str):
            _refuse("unsupported-feature")
        operand = aggregate["of"]
        if operand not in variables and aggregate.get("fn") != "count":
            _refuse("unsupported-feature")
        fn = aggregate.get("fn")
        if fn == "count":
            result = (0, product)
        elif fn == "sum":
            low, high = variables[operand]
            result = (min(0, low * product), max(0, high * product))
        elif fn in {"min", "max"}:
            result = variables[operand]
        else:
            _refuse("unsupported-feature")
        _term_interval(result[0], {})
        _term_interval(result[1], {})
        variables[aggregate["as"]] = result
    for comparison in rule["where"]:
        for side in ("left", "right"):
            term = comparison[side]
            if isinstance(term, dict) or type(term) is int:
                _term_interval(term, variables)
    result = {}
    for role, primitive in plan.roles[clause.head]:
        if primitive != "Integer":
            continue
        term = rule["head"][role]
        result[role] = _term_interval(term, variables)
    return result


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


def _parse_json_document(raw: bytes) -> dict[str, Any]:
    """Apply strict GND JSON intake and the exporter's expanded-value limits."""
    document = loads(raw.decode("utf-8"))
    if not isinstance(document, dict):
        raise ExportInputError("document must be a mapping")
    stack = [(document, 0)]
    visited = 0
    while stack:
        value, depth = stack.pop()
        visited += 1
        if visited > 1_000_000 or depth > 128:
            raise ExportInputError("document nesting or expanded size exceeds limit")
        if isinstance(value, dict):
            stack.extend((child, depth + 1) for child in value.values())
        elif isinstance(value, list):
            stack.extend((child, depth + 1) for child in value)
        elif isinstance(value, int) and value.bit_length() > 4096:
            raise ExportInputError("integer exceeds supported size")
    return document


def compile_projection(plan: Plan, documents: dict[str, bytes], *, limits=None) -> Projection:
    """Lower only selected, closed heads through the established rule builders."""
    del limits
    if len(plan.heads) > MAX_HEADS or sum(
        len(component.clauses) for component in plan.components
    ) > MAX_CLAUSES:
        _refuse("resource-limit")
    try:
        document = (
            _parse_json_document(documents["model"])
            if documents.get("model_format") == ".json"
            else _parse_document(documents["model"].decode("utf-8"))
        )
        model = pyrel_rules._Model(document)
        names = pyrel_rules._Names(model)
        bound, size_bounds = _work_bound(plan, model.facts)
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
        ranges = {}
        for name, relation in plan.base.items():
            ranges[name] = {
                role: (min(values), max(values)) if values else (0, 0)
                for position, (role, primitive) in enumerate(relation.roles)
                if primitive == "Integer"
                for values in ([row[position] for row in relation.rows],)
            }
        internal = {
            "__gnd_model", "__gnd_result", "__gnd_vars", "__gnd_frame",
            "__gnd_config", "__gnd_trace", "__gnd_row", "payload",
        }
        if internal.intersection(names.relations.values()):
            _refuse("unsupported-feature")
        names.taken.update(internal)
        for head in plan.heads:
            names.relation(head + "_derived")
        by_signature: dict[tuple[str, ...], list[str]] = {}
        for head in plan.heads:
            signature = tuple(primitive for _, primitive in plan.roles[head])
            by_signature.setdefault(signature, []).append(head)
        groups = [
            (signature, heads) for signature, heads in by_signature.items()
            if len(heads) > 1
        ]
        group_names = {}
        for index, (signature, _heads) in enumerate(groups):
            group_id = f"__gnd_selection_{index}"
            while group_id in names.relations:
                group_id += "_"
            group_names[signature] = names.relation(group_id)
        lines = [
            "def build(payload):",
            "    from relationalai.config import Config",
            "    from relationalai.semantics import Boolean, Field, Integer, Model, String, not_",
            "    from relationalai.semantics.std import aggregates",
            "    from relationalai.semantics.std import math as std_math",
            "    __gnd_config = Config(connections={'local': {'type': 'duckdb', 'path': ':memory:'}},",
            "        default_connection='local', deployment={'identity': {'internal_schema': 'gnd_internal'},",
            "            'public_schema': 'gnd_projection', 'auto_deploy': True})",
            "    __gnd_model = Model('gnd_projection', config=__gnd_config)",
            "    m = __gnd_model",
            "    __gnd_trace('model_created')",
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
        for signature, _heads in groups:
            name = group_names[signature]
            fields = ", ".join([
                "Field('head_id', String)",
                *(f"Field('value_{index}', {primitive})"
                  for index, primitive in enumerate(signature)),
            ])
            lines.append(
                f"    {name} = m.Relationship(fields=[{fields}], short_name={name!r})"
            )
        lines.append("    __gnd_trace('relations_declared')")
        for name, relation in plan.base.items():
            roles = tuple(role for role, _ in relation.roles)
            lines.append(f"    if payload['base'][{name!r}]:")
            lines.append(
                f"        m.define(*[{names.relation(name)}(*row) for row in payload['base'][{name!r}]])"
            )
            if len(roles) != len(set(roles)):
                _refuse("unsupported-feature")
        lines.append("    __gnd_trace('base_staged')")
        for component in plan.components:
            recursive = any("recursive" in clause.kinds for clause in component.clauses)
            edge = _recursive_edge(component, plan, model.facts) if recursive else None
            head_ranges = {}
            for clause in component.clauses:
                normalized = pyrel_rules.normalize_derivation_clauses(clause.source_rule)
                selected = normalized[clause.index]
                _admit_rule_values(selected)
                if any(comparison["operator"] in MEMBERSHIP_OPERATORS
                       for comparison in selected.get("where", ())):
                    _refuse("unsupported-feature")
                if not recursive:
                    proved = _prove_clause(clause, selected, plan, ranges, size_bounds)
                    for role, (low, high) in proved.items():
                        previous = head_ranges.get(role)
                        head_ranges[role] = (
                            min(previous[0], low), max(previous[1], high)
                        ) if previous else (low, high)
                lines.extend(pyrel_rules._clause_lines(
                    model, names, clause.head, selected, position=clause.index,
                ))
            if recursive:
                ranges[component.heads[0]] = {
                    head_role: ranges[edge][edge_role]
                    for (head_role, primitive), (edge_role, _) in zip(
                        plan.roles[component.heads[0]], plan.base[edge].roles, strict=True
                    ) if primitive == "Integer"
                }
            else:
                ranges[component.heads[0]] = head_ranges
        grouped_heads = {head for _signature, heads in groups for head in heads}
        for signature, heads in groups:
            name = group_names[signature]
            for head in heads:
                refs = ", ".join(
                    f"{model.role_type(head, role)}.ref()" for role, _ in plan.roles[head]
                )
                derived = names.relation(head + "_derived")
                lines.extend([
                    f"    __gnd_vars = [{refs}]",
                    (f"    m.where({derived}(*__gnd_vars)).define("
                    f"{name}({head!r}, *__gnd_vars))"),
                ])
        lines.extend([
            "    __gnd_trace('rules_defined')",
            "    __gnd_result = {}",
            "    __gnd_trace('selection_started')",
        ])
        for head in plan.heads:
            if head in grouped_heads:
                lines.append(f"    __gnd_result[{head!r}] = []")
                continue
            refs = ", ".join(
                f"{model.role_type(head, role)}.ref()" for role, _ in plan.roles[head]
            )
            lines.extend([
                f"    __gnd_vars = [{refs}]",
                f"    __gnd_frame = m.where({names.relation(head + '_derived')}(*__gnd_vars)).select(*__gnd_vars).to_df()",
                f"    __gnd_result[{head!r}] = list(__gnd_frame.itertuples(index=False, name=None))",
            ])
        for signature, heads in groups:
            name = group_names[signature]
            refs = ", ".join(["String.ref()", *(f"{primitive}.ref()" for primitive in signature)])
            lines.extend([
                f"    __gnd_vars = [{refs}]",
                f"    __gnd_frame = m.where({name}(*__gnd_vars)).select(*__gnd_vars).to_df()",
                "    for __gnd_row in __gnd_frame.itertuples(index=False, name=None):",
                f"        if __gnd_row[0] not in {tuple(heads)!r}:",
                "            raise ValueError('unknown result tag')",
                "        __gnd_result[__gnd_row[0]].append(__gnd_row[1:])",
            ])
        lines.extend([
            "    __gnd_trace('selection_completed')",
            "    return __gnd_result",
        ])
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


def _group_exists(pgid: int) -> bool:
    try:
        os.killpg(pgid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        # Darwin can report EPERM while an exited group leader awaits reaping.
        # Treat an uncertain group as live so cleanup does not abandon children.
        return True
    return True


def _stop_group(process: subprocess.Popen[bytes]) -> bool:
    """Stop only the private session, within the separate cleanup allowance."""
    end = time.monotonic() + CLEANUP_SECONDS
    pgid = process.pid
    process.poll()  # Reap an exited leader before probing or signalling its group.
    if _group_exists(pgid):
        try:
            os.killpg(pgid, signal.SIGTERM)
        except ProcessLookupError:
            pass
        except PermissionError:
            return False  # Never claim cleanup when live descendants may remain.
        grace = min(end, time.monotonic() + CLEANUP_SECONDS / 2)
        while time.monotonic() < grace:
            process.poll()
            if not _group_exists(pgid):
                break
            time.sleep(min(0.01, max(0.0, grace - time.monotonic())))
        process.poll()
        if _group_exists(pgid):
            try:
                os.killpg(pgid, signal.SIGKILL)
            except ProcessLookupError:
                pass
            except PermissionError:
                return False
    try:
        process.wait(timeout=max(0.0, end - time.monotonic()))
    except subprocess.TimeoutExpired:
        return False
    return not _group_exists(pgid)


@dataclass(frozen=True)
class _WorkerRun:
    status: str
    spawned: bool
    process_group_cleaned: bool


def _run_worker(argv: tuple[str, ...], directory: str, env: dict[str, str], timeout: float):
    """Supervise the sole native interpreter directly from the request owner."""
    if timeout <= 0:
        return _WorkerRun("timed-out", False, True)
    end = time.monotonic() + timeout
    try:
        process = subprocess.Popen(
            argv, cwd=directory, env=env, stdin=subprocess.DEVNULL,
            stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
            start_new_session=True,
        )
    except OSError:
        return _WorkerRun("spawn-failed", False, True)
    timed_out = False
    try:
        process.wait(timeout=max(0.0, end - time.monotonic()))
    except subprocess.TimeoutExpired:
        timed_out = True
    finally:
        process.poll()  # Reap a completed leader before checking its session.
        group_alive = _group_exists(process.pid)
        if group_alive and process.returncode == 0:
            # An EPERM probe can outlive the leader briefly on Darwin. A live
            # descendant still keeps the second probe true and is stopped.
            group_alive = _group_exists(process.pid)
        cleaned = _stop_group(process) if group_alive else True
    if not cleaned:
        return _WorkerRun("cleanup-failed", True, False)
    if timed_out or time.monotonic() >= end:
        return _WorkerRun("timed-out", True, True)
    if group_alive or process.returncode != 0:
        return _WorkerRun("failed", True, True)
    return _WorkerRun("succeeded", True, True)


def execute_projection(
    program: Projection, snapshot: Plan, *, interpreter: str | os.PathLike[str],
    limits=None, event_path: str | None = None, deadline: float | None = None,
) -> dict[str, Any]:
    """Run one isolated interpreter; validate the complete bounded wire result."""
    del limits
    end = deadline if deadline is not None else time.monotonic() + DEADLINE_SECONDS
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
    if time.monotonic() >= end:
        _refuse("timeout")
    with tempfile.TemporaryDirectory(prefix="gnd-pyrel-") as directory:
        root = Path(directory)
        input_path, output_path = root / "input.json", root / "output.json"
        input_path.write_bytes(wire)
        _record_event(event_path, "worker_request_written")
        env = {
            "PATH": os.defpath,
            "HOME": directory,
            "TMPDIR": directory,
            "RAI_BUILD_DIR": str(root / "build"),
        }
        remaining = end - time.monotonic()
        if remaining <= 0:
            _refuse("timeout")
        worker_argv = (str(path), "-I", str(WORKER), str(input_path), str(output_path))
        if event_path is not None:
            worker_argv += (event_path,)
        _record_event(event_path, "worker_launch_attempt")
        _record_timing(event_path, "controller_launch")
        run = _run_worker(worker_argv, directory, env, remaining)
        _record_timing(event_path, "controller_return")
        _record_event(event_path, "worker_returned_" + run.status)
        if time.monotonic() >= end or run.status == "timed-out":
            _refuse("timeout")
        if run.status == "spawn-failed":
            _refuse("missing-runtime")
        if run.status != "succeeded" or not run.process_group_cleaned:
            _refuse("execution-failure")
        try:
            with output_path.open("rb") as stream:
                raw = stream.read(MAX_OUTPUT_BYTES + 1)
            _record_event(event_path, "worker_output_read")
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
        if time.monotonic() >= end:
            _refuse("timeout")
        return result


def _supported_term(term) -> bool:
    """Match the exact expression forms accepted by the projection emitter."""
    if isinstance(term, dict):
        fn = term.get("fn")
        args = term.get("args")
        arity = {"add": (2, None), "sub": (2, 2), "mul": (2, 2),
                 "neg": (1, 1), "abs": (1, 1)}.get(fn)
        return (arity is not None and isinstance(args, list)
                and len(args) >= arity[0]
                and (arity[1] is None or len(args) == arity[1])
                and all(_supported_term(arg) for arg in args))
    return isinstance(term, str) or type(term) in {int, bool}


def _preflight_clause(selected) -> None:
    """Reject unsupported source syntax before controller startup."""
    _admit_rule_values(selected)
    bound = {
        value for atom in selected["body"] for value in atom["bind"].values()
        if isinstance(value, str) and value.startswith("$")
    }
    aggregate = selected.get("aggregate")
    if aggregate:
        operand = aggregate.get("of")
        over = aggregate.get("over")
        if (aggregate.get("fn") not in {"count", "sum", "min", "max"}
                or "domain" in aggregate
                or not isinstance(operand, str) or operand not in bound
                or not isinstance(over, list) or any(value not in bound for value in over)
                or not isinstance(aggregate.get("as"), str)
                or not aggregate["as"].startswith("$")):
            _refuse("unsupported-feature")
    if not all(_supported_term(term) for term in selected["head"].values()):
        _refuse("unsupported-feature")
    for comparison in selected["where"]:
        if (comparison["operator"] not in pyrel_rules._PYOP
                or not _supported_term(comparison["left"])
                or not _supported_term(comparison["right"])):
            _refuse("unsupported-feature")


class PyRelAdapter:
    """Opt-in adapter for the existing private registry."""

    def __init__(
        self, interpreter: str | os.PathLike[str], *, event_path: str | None = None,
    ):
        self.interpreter = str(interpreter)
        self.event_path = event_path
        self._plan: Plan | None = None

    def runtime_available(self) -> bool:
        return Path(self.interpreter).is_absolute() and Path(self.interpreter).is_file()

    def supports(self, kind: str, clause) -> bool:
        if kind not in {"positive", "negation", "filter", "aggregate", "recursive"}:
            return False
        try:
            normalized = pyrel_rules.normalize_derivation_clauses(clause.source_rule)
            selected = normalized[clause.index]
            _preflight_clause(selected)
            if kind == "recursive":
                _recursive_shape(clause.source_rule, clause.head)
        except (BackendRefused, ExportInputError, KeyError, TypeError, ValueError, IndexError):
            return False
        return True

    def compile(self, plan: Plan, documents: dict[str, bytes]) -> Projection:
        self._plan = plan
        return compile_projection(plan, documents)

    def execute_compiled_projection(
        self, fields: Projection | dict[str, Any], plan: Plan, *, deadline: float,
    ) -> dict[str, Any]:
        """Restore the private compiler value and run it under the shared deadline."""
        if isinstance(fields, Projection):
            program = fields
        elif isinstance(fields, dict) and set(fields) == {
            "source", "base", "heads", "work_bound"
        }:
            program = Projection(**fields)
        else:
            _refuse("malformed-result")
        return execute_projection(
            program, plan, interpreter=self.interpreter,
            event_path=self.event_path, deadline=deadline,
        )

    def execute(
        self, program: Projection, base: dict[str, Any], *, deadline: float | None = None,
    ) -> dict[str, Any]:
        del base
        if self._plan is None:
            _refuse("execution-failure")
        return execute_projection(
            program, self._plan, interpreter=self.interpreter,
            event_path=self.event_path, deadline=deadline,
        )

    def close(self) -> None:
        self._plan = None
