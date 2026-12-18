# PyRel · repairs since round five

The owner suggested 2.5.0. The phase 5 experiment changes the dedicated adapter pair to relationalai 2.5.0 and DuckDB 1.5.6. The original 1.30.1 and 1.5.5 pin remains in the plan as a historical requirement. Its runs missed the timing target. Treat the change as a scope difference in judging the evidence. The tutorial environment remains separate. No public registration or broad speedup is claimed.

F1 and F2 concern qualification. The first comparable cold request now precedes coverage. Its end-to-end total includes preparation. The request timer begins after snapshot preparation. Prior missed deadlines remain failures, including the pre-optimization 5.068-second result on the newer pair. No local host exemption or claim of a definitive cause for earlier timeouts is made. The final focused measurements are on beast-3. F3 now has a distinct-over test that distinguishes two keys from one value and three proofs. This is separate from the 30 domain aggregate refusals per scale. F4 counts actual observed launch events and reports estimates separately. F5 covers shape checks and execution for recursive edges. F6 remains limited to the exact historical Ruff exception. Integrated parity, eligibility and shared process reconciliation remain under #443.

## Numbered records

Each record and evidence reference was checked at its recording commit. Later revisions supersede some evidence.

- 001-plan-gate.md at 314f949759e7 with 8 references and 0 later changes.
- 002-phase-1.md at 4298fe42a75c with 37 references and 8 later changes.
- 003-phase-2.md at d975034a5ea2 with 40 references and 10 later changes.
- 004-phase-3.md at ae3bd4104f15 with 36 references and 0 later changes.
- 005-phase-4.md at 759d4bd60761 with 36 references and 0 later changes.
- 006-phase-5.md at 90d42920c526 with 35 references and 0 later changes.

## Phase 3 · independent GLM-5.4 review

VERDICT: APPROVE

# Independent review of phase 3

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | String sum accepted by clause preflight | yes | hardening | deferred | — | Track typed preflight in #443 integration. Private supports sees the clause alone. On beast-3 the manual String plan returned true for both positive and aggregate. Compilation with role information refused unsupported-feature before native evaluation. No value escaped. |
| 2 | Torn final event stops diagnostic decoding | yes | hardening | deferred | — | Track trace durability with #443 measurement tooling. On beast-3 a partial worker_launch_att raised AssertionError and an incomplete timing object raised JSONDecodeError. Complete events in an interrupted attempt are handled. No captured attempt here had a torn line. Preserve strict decoding for corrupt interior events. |

## Phase 4 · independent GLM-5.4 review

VERDICT: APPROVE

# Independent review of phase 4

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Persistent group probe permission errors | yes | hardening | deferred | — | Track nuisance refusals with #443 process integration. After a clean exit on beast-3 one forced EPERM yielded succeeded, two yielded failed, persistent errors yielded cleanup-failed. No success claimed under ambiguous cleanup. |
| 2 | Abrupt loss of compiler owner | yes | hardening | deferred | — | Track orphan recovery under #443. Killing only a controlled request parent after the compiler signaled readiness allowed the serial compiler to finish and leave one program file in the private test tree. The test removed the tree. Native execution had not started. Spawn itself is synchronous. Late results are discarded. |
| 3 | Nonfinite JSON metadata | no | hardening | rejected | — | The shared input_policy loader refused 1e400, -1e450 and NaN on beast-3 before the additional size walk. Finite 1.1 survived. |
| 4 | Uppercase JSON suffix selects general parser | yes | completeness | deferred | — | The branch inspects the exact captured suffix. Retain bounded general parsing for other formats. Revisit case normalization during #443 integration if justified by profiling. |

## Phase 5 · independent GLM-5.4 review

VERDICT: APPROVE

# Independent review of phase 5

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Mixed-case suffix skips optimized JSON path | yes | hardening | deferred | — | Track mixed-case performance in #443. On beast-3 .JSON and .Json used the general reader once and .json never used it. All produced the same enabled row. Upstream intake and both internal readers refused duplicate keys and 1e400. No timing claim for uppercase extensions. |
| 2 | Parser depth and integer bounds | no | completeness | rejected | — | The earlier intake guard can refuse before the expanded-value walk. Tests assert refusal, independent of which check detected the violation. No accepted overflow was shown. |
| 3 | Worker version refusal order | no | completeness | rejected | — | Positive verification by reviewer. Tests check the historical runtime and distinguish request errors from an absent installation. No change requested. |
| 4 | Work counts and timing | no | completeness | rejected | — | Positive verification. Retain 206 and 204 calls including refusal paths and the prior 5.0682 s miss. |
| 5 | Dynamic inventory successor | no | completeness | rejected | — | Positive verification. Phase 5 policy test checked the predecessor chain and the single added annotation. |

## src/gnd/derivation_backend_pyrel.py

SHA-256 8c2314539ff0c9aaaac57bfb99f525f6c88c94dd1170590923e8ef65a6c70a95. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 135–163

```python
def _recursive_edge(component, plan: Plan) -> str:
    """Admit a single binary transitive closure over one asserted edge."""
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
    if edge not in plan.base:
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
```

Lines 166–196

```python
def _work_bound(plan: Plan) -> tuple[int, dict[str, int]]:
    """Charge raw acyclic bindings and a finite-domain recursive closure."""
    sizes = {name: len(relation.rows) for name, relation in plan.base.items()}
    total = 0
    for component in plan.components:
        if len(component.heads) != 1:
            _refuse("unsupported-feature")
        if any("recursive" in clause.kinds for clause in component.clauses):
            edge = _recursive_edge(component, plan)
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
```

Lines 295–313

```python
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
```

Lines 316–537

```python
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
            edge = _recursive_edge(component, plan) if recursive else None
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
```

Lines 560–590

```python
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
```

Lines 600–632

```python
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
```

Lines 754–778

```python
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
```

## tests/test_pyrel_derivations.py

SHA-256 8add58b8a20db0a7f4174864583a1d30d226faebe8891f7d0c2fb7c8893ba325. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 156–191

```python
def test_native_old_tutorial_pin_refuses_without_fallback(tmp_path, monkeypatch):
    assert OLD_NATIVE.is_file(), "historical tutorial interpreter is required in native lane"
    actual = subprocess.run(
        [str(OLD_NATIVE), "-I", "-c",
         ("import importlib.metadata as m, json; "
          "print(json.dumps({p: m.version(p) for p in ('relationalai', 'duckdb')}))")],
        cwd=ROOT, capture_output=True, text=True, check=True,
    )
    assert json.loads(actual.stdout) == {
        "relationalai": "1.30.1", "duckdb": "1.5.5",
    }
    plan, documents = _manual_plan()
    projection = compile_projection(plan, documents)
    request = {
        "schema": 1, "runtime": worker.RUNTIME, "source": projection.source,
        "base": projection.base, "heads": projection.heads,
        "work_bound": projection.work_bound,
    }
    request["digest"] = hashlib.sha256(worker._encoded(request)).hexdigest()
    input_path = tmp_path / "old-pair-input.json"
    output_path = tmp_path / "old-pair-output.json"
    input_path.write_bytes(worker._encoded(request))
    subprocess.run(
        [str(OLD_NATIVE), "-I", str(backend.WORKER), str(input_path), str(output_path)],
        cwd=tmp_path, capture_output=True, check=True, timeout=5,
    )
    assert json.loads(output_path.read_text()) == {"error": "missing-runtime"}

    model, population = _pair(tmp_path, rows=("a",), claim="wrong")
    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(OLD_NATIVE))
    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
        answer = snapshot.evaluate_result(fact_types=["active"])
    assert answer == {
        "backend": "pyrel", "status": "refused",
        "reason": "execution-failure", "extensions": [],
    }
```

Lines 286–299

```python
def test_tagged_json_refuses_malformed_and_nonfinite_model():
    plan, documents = _manual_plan()
    raw = documents["model"]
    invalid = (
        raw[:-1] + b', "model_id": "duplicate"}',
        raw[:-1] + b', "unused_metadata": NaN}',
        raw + b" trailing",
        b"[]",
    )
    for candidate in invalid:
        with pytest.raises(BackendRefused, match="unsupported-feature"):
            compile_projection(
                plan, {**documents, "model": candidate, "model_format": ".json"}
            )
```

Lines 1212–1236

```python
def test_native_tagged_selection_keeps_renamed_joins_and_independent_empty_heads(
    tmp_path, monkeypatch, case,
):
    model, population = _fragment_pair(tmp_path, empty=case == "empty-typed")
    if case == "one-empty":
        document = json.loads(population.read_text())
        document["facts"]["link"] = []
        population.write_text(json.dumps(document))
    heads = ["selected", "either", "allowed", "large"]
    actual = _native_and_python(model, population, heads, monkeypatch)
    assert [item["fact_type"] for item in actual] == heads
    expected = {
        "selected": [{"dest": "x"}],
        "either": [{"id": "a"}, {"id": "b"}],
        "allowed": [{"id": "a"}],
        "large": [{"id": "i1"}, {"id": "i2"}, {"id": "i3"}],
    }
    for item in actual:
        assert item["status"] == "complete"
        rows = expected[item["fact_type"]]
        if case == "empty-typed" or (case == "one-empty" and item["fact_type"] == "selected"):
            rows = []
        assert sorted(item["rows"], key=lambda row: json.dumps(row, sort_keys=True)) == (
            sorted(rows, key=lambda row: json.dumps(row, sort_keys=True))
        )
```

Lines 1677–1702

```python
def test_measurement_timeline_keeps_incomplete_attempts(tmp_path):
    from tools import measure_pyrel_derivations as measurement

    events = tmp_path / "events.log"
    events.write_text(
        'worker_launch_attempt\n'
        'timing:{"stage":"controller_launch","monotonic_ns":100}\n'
        'worker_started\n'
        'timing:{"stage":"module_loaded","monotonic_ns":150}\n'
        'timing:{"stage":"selection_started","monotonic_ns":200}\n'
        'worker_returned_timed-out\n'
        'timing:{"stage":"controller_return","monotonic_ns":300}\n'
    )
    assert measurement._observed_events(events) == {
        "worker_launch_attempt": 1, "worker_started": 1,
        "worker_returned_timed-out": 1,
    }
    assert measurement._observed_timeline(events) == [
        {"stage": "controller_launch", "monotonic_ns": 100},
        {"stage": "module_loaded", "monotonic_ns": 150},
        {"stage": "selection_started", "monotonic_ns": 200},
        {"stage": "controller_return", "monotonic_ns": 300},
    ]
    events.write_text('timing:{"stage":"unknown","monotonic_ns":1}\n')
    with pytest.raises(AssertionError, match="invalid worker timing event"):
        measurement._observed_timeline(events)
```

## src/gnd/derivation_backend_process.py

SHA-256 d31e17c5d7e42d20478a4fd3de485184e3592cd26f1d35c723066c6f33f6eec7. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 188–244

```python
def execute(adapter, plan, documents, backend: str, *, deadline: float | None = None):
    """Run compile, execute and close within one deadline; always reap the worker."""
    if deadline is None:
        deadline = DEADLINE_SECONDS
    if backend == "pyrel" and callable(
        getattr(adapter, "execute_compiled_projection", None)
    ):
        return _execute_pyrel(adapter, plan, documents, backend, deadline)
    context = multiprocessing.get_context("spawn")
    reader, writer = context.Pipe(duplex=False)
    process = context.Process(target=_worker, args=(writer, adapter, plan, documents))
    end = time.monotonic() + deadline
    try:
        try:
            process.start()
        except Exception:  # noqa: BLE001 -- process startup diagnostics stay private
            raise BackendRefused(backend, "execution-failure") from None
        finally:
            writer.close()
        if not reader.poll(max(0.0, end - time.monotonic())):
            raise BackendRefused(backend, "timeout")
        try:
            encoded = reader.recv_bytes(maxlength=MAX_OUTPUT_BYTES)
        except EOFError:
            raise BackendRefused(backend, "execution-failure") from None
        except (OSError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        process.join(max(0.0, end - time.monotonic()))
        if process.is_alive() or time.monotonic() > end:
            raise BackendRefused(backend, "timeout")
        if process.exitcode != 0:
            raise BackendRefused(backend, "execution-failure")
        try:
            payload = input_policy.loads(encoded, max_bytes=MAX_OUTPUT_BYTES)
        except (TypeError, ValueError):
            raise BackendRefused(backend, "malformed-result") from None
        if not isinstance(payload, dict):
            raise BackendRefused(backend, "malformed-result")
        if set(payload) == {"error"} and payload["error"] in _WORKER_REFUSALS:
            raise BackendRefused(backend, payload["error"])
        if set(payload) != {"result"}:
            raise BackendRefused(backend, "malformed-result")
        result = validate_output(payload["result"], plan, backend)
        if time.monotonic() > end:
            raise BackendRefused(backend, "timeout")
        return result
    finally:
        reader.close()
        if process.is_alive():
            cleanup_end = time.monotonic() + CLEANUP_SECONDS
            process.terminate()
            process.join(max(0.0, CLEANUP_SECONDS / 2))
            if process.is_alive():
                process.kill()
                process.join(max(0.0, cleanup_end - time.monotonic()))
        if process.pid is not None:
            process.join(0)
```

## tools/measure_pyrel_derivations.py

SHA-256 27991141254e0fa67800a7e7752a72ad3d9418f6d812d755b49a13341813b347. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 75–92

```python
def _observed_events(path):
    """Count lifecycle events emitted by the private controller process."""
    allowed = {
        "worker_request_written", "worker_launch_attempt",
        "worker_returned_timed-out", "worker_returned_spawn-failed",
        "worker_returned_succeeded", "worker_returned_failed",
        "worker_returned_cleanup-failed", "worker_started",
        "worker_input_read", "worker_response_written", "worker_output_read",
    }
    counts = {}
    if path.exists():
        for event in path.read_text(encoding="ascii").splitlines():
            if event.startswith("timing:"):
                continue
            if event not in allowed:
                raise AssertionError("unknown worker lifecycle event")
            counts[event] = counts.get(event, 0) + 1
    return counts
```

Lines 95–117

```python
def _observed_timeline(path):
    """Retain timestamped milestones, including those before a killed worker."""
    allowed = {
        "controller_launch", "controller_return", "module_loaded",
        "main_started", "input_read", "runtime_checked", "program_compiled",
        "program_build_started",
        "model_created", "relations_declared", "base_staged", "rules_defined",
        "selection_started", "selection_completed", "program_built",
        "response_written",
    }
    timeline = []
    if path.exists():
        for line in path.read_text(encoding="ascii").splitlines():
            if not line.startswith("timing:"):
                continue
            record = json.loads(line.removeprefix("timing:"))
            if (not isinstance(record, dict) or set(record) != {"stage", "monotonic_ns"}
                    or record["stage"] not in allowed
                    or type(record["monotonic_ns"]) is not int
                    or record["monotonic_ns"] < 0):
                raise AssertionError("invalid worker timing event")
            timeline.append(record)
    return timeline
```
