# Changes since round six

The approved plan is unchanged. [Phase 4](phase-4-spec.md) supplements the original criteria. Use the current results and checks for every assertion about execution. Earlier measurements, acceptance decisions and reviews describe earlier revisions only. The phase repair remains distinct from a joint backend release. The earlier round is [recorded here](reviews/close-r6/FINDINGS.md).

## Independent review of the repair

GLM-5.4 reviewed the code diff and tests, with the benchmark summary and verification. One reviewer is one reviewer. The owner authorized this review separately from the original repair decision. The pending labels in the immutable verification record describe the point before this review. The raw ledgers are linked from the current results. The first attempt lacked a terminal verdict and is excluded. The new independent review used the identical diff. The following disposition is the supervisor's assessment.

# Phase 4 independent review

The first attempt produced no terminal verdict. The owner authorized one fresh GLM-5.4 review via Z.AI over the identical diff. It approved the repair by inspection. Only the second review counts for this phase. Neither attempt counts toward the close panel.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Reuse of a process group identifier after the leader is reaped | no | hardening | deferred | — | The reviewer predicted a narrow race without a reproducer. The unrelated child and surviving-descendant tests passed. The process maintainer should revisit identity reuse before broadening group supervision. |
| 2 | No group disappearance check before directory cleanup | yes | hardening | deferred | — | The parent sends SIGKILL and joins the direct child without polling the whole group. Neither surviving descendants nor directory conflicts were observed in the controlled runs. Revisit concurrent descendant file activity before expanding the supervision guarantee. |
| 3 | No transcript for the ten early exits in verification.json | yes | completeness | deferred | — | The supervisor reran the ten trials. The output below provides direct evidence. Attach logs to future measurement records before review. |
| 4 | The large negation input was a separate probe | yes | completeness | deferred | — | The verification record has the input size and result. The committed tests cover equality and overflow. The supervisor ran the full-size control below. Consider a separate large native fixture if the contract changes. |
| 5 | Version grammar | yes | completeness | rejected | — | The shared matcher on beast-3 accepted 2.5 with trailing space or a leading tab and rejected 2.50, lowercase version and a build suffix. The reviewer found no example-specific rule. |

## Phase 3 corrections

The phase 3 ledger describes earlier bytes. Findings 1 and 2 were repaired at 021163c3df34064e1154a94daad7d8f96ca4e8b1. The phase 4 review covers the new worker cleanup, shared version matcher and tests. The old rejection of a response arriving before a deadline without time to validate it still stands.

## Follow-up controls on beast-3

The supervisor ran the early-exit adapter ten times on Darwin. The adapter called os._exit(7) during configure_worker before sending a frame. The last two version lines compare the driver and the bridge on a synthetic version string with trailing whitespace. These probes apply to the reviewed implementation only.

    darwin Counter({'execution-failure': 10})
    driver 2.5
    bridge 2.5
    unreaped direct children after probe 0

The full-size projection controls used a single 400-row atom with long strings, a negation over 100,001 blocked identifiers, and 80,001 rows of five one-digit fields respectively. Columns below give population bytes, rows, encoded cells, refusal and renderer calls.

    bytes 12024141 400 800 resource-limit 0
    rows 3989858 100017 100017 resource-limit 0
    cells 8480357 80001 400005 resource-limit 0

## What the measurements cover

The private Soufflé 2.5 bridge projects the selected closure and checks the retained source and constraint boundary. Projected inputs retain limits of 10 MiB per document, 100,000 rows and 400,000 cells. The admitted original population may be larger. It checks a conservative 100,000 intermediate row limit across joins, counts and recursion, a limit of 100,000 returned cells and 8 MiB of encoded output. The default prepared API row cap is 1,000. A five-second request budget includes startup and decoding with a separate second for cleanup. The exporter's own 30-second ceiling cannot extend that budget.

Coverage includes supported joins, disjunction, stratified negation, positive recursion, grouped count without an explicit domain and bounded integer comparisons. It excludes general Decimal and Rational arithmetic, explicit count domains and membership. Two 500-group clauses with swapped count positions can supply 1,000 rows to a cross product with 500 codes, requiring refusal before execution. Numeric controls exercise signed endpoints, overflow and distinct proof counting. Projection tests include edited source and a crossing constraint. The earlier owner-approved test fixture edit eliminated YAML aliases. Parser restrictions remained unchanged.

Each completed ledger covers 200 questions. Timing summarizes only supported questions in the fixed timing subset. These are separate calls. The medians cannot support a speedup. Direct-child RSS excludes native grandchildren. The engine identity was checked on both sides of each run. There is no claim about process tree peaks, total process counts or admission to the default registry. The one-shot supervisor still needs integrated tests alongside changes on the other two branches.

## Phase 3 follow-up

Before the phase 4 repair, an adapter exiting with code 7 before a response frame raised PermissionError on Darwin. The new probe returned execution-failure in ten of ten trials and left no unreaped direct children. The driver and bridge now agree on version spacing. These checks address the two independently reported phase 3 failures. The owner approved an unmeasured test setup correction to register the adapter temporarily in the oversized source regression. Public availability remains unchanged.

## Source and test evidence

- docs/reference/souffle-derivations.md at d13e53fb52a1deab2514880247daef9101d9a75d91426f9e845296c1906553a0
- src/gnd/derivation_backend_process.py at edff5a38d3dd6f4ec1f5b049a0a2b8c200783318ff1ad4891ef6470d2e8bff26
- src/gnd/derivation_backend_souffle.py at 1b80f47a45fa9f9b94570341be62dca3dd4a94a3aef34c05259145da685952e2
- src/gnd/derivation_backend_souffle_projection.py at d3e14847004b458d94f5e44a89ce71c80a142654ccdd28a92d4968e02468cefc
- src/gnd/export/souffle_runtime.py at a78d93e01c111030c5073664079837384a5d5e63565ca83aa15a6cf56364ed8f
- tests/fixtures/derivation_backends/souffle/phase-4/dynamic-query-successor.json at f2d51c0260f567c340ffe1b9f7772e30428413faaa74186aa28bb4b9d3c478b7
- tests/support/pyrel_application_successors.py at 5af1d7827403dd43fd88143b9a4edd8472b6a30f60080801e546872a1edfb7a4
- tests/test_souffle_derivations.py at 1b142d55bf6a40c2b1d502bad129acf541f4f92c001ce4dc318c2ff731da3632
- tools/measure_souffle_derivations.py at 295819d9fcd86f2bedeeaaef4cdf662662e60b38bb15d1cac577fb12c3bf7fab

## Historical audit

Each record was checked against its introducing commit and each bound file against the blob at that commit. Later changes do not alter earlier findings. The manual staged checks and identical Ruff exception apply to this phase. The ontology scope and exclusions are missing, so ontology admission remains advisory. Keep #443 open. Four valid responses in this round are required.

- 001-plan-gate.md introduced by c8e0650d9ed4fb6c69d663594d62b9ecaec0ac7a. Record SHA-256 c43724e04dabe9d7fb23ee50e28612a052113dfcf13121dea64e2e12aacd2382.
- 002-phase-1.md introduced by 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9. Record SHA-256 0f79302c12aff8b75debfece84dbeb488d69e4f84bad2bbd26647fb69baf86ce.
- 003-phase-2.md introduced by d4e0225de16630fcc25098349477650d508db121. Record SHA-256 f8f5a95a6f6ffc47f81c032976a2aa3bd030db8bf8c28a3a85411c7c180bff1c.
- 004-phase-3.md introduced by e0decaa974ef81fd7391e9c40e0ebd5208cb8c02. Record SHA-256 fb6561996ce01e8db2c886f2287c42a59957dbbc37a23075854e5e137ffa2d03.
- 005-phase-4.md introduced by 16c25a2bbf26e2b5c1a6c8a67586127ab17cd6df. Record SHA-256 8a2533ae68b656a01de4549313ee497e8fc7b32f15e81f74bcd65a383a799f04.

## Prior questions and next decision

- 001-plan-gate.md · Record measured capabilities and omissions at close. Preserve the series open questions and the shared writer constraint.
- 002-phase-1.md · C2 owns the full capability matrix and benchmark. Four valid reviews remain mandatory at close.
- 003-phase-2.md · Retain the existing resource limits and guarded-constraint refusals. No acceleration claim. Four valid close reviews remain mandatory.
- 004-phase-3.md · Retain the process-group identity and cleanup timing limitations for the independent close assessment. Integrated verification stays with the owner under #443.
- 005-phase-4.md · Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.

The current results give the scoped capability, timing and resource evidence. The approved limits and refusal checks remain. Integrated parity, common dispatch order and registration stay with the repository owner under #443. Review the current findings before deciding eligibility. There is no release or certification request. Earlier phase reviews mark changed files as superseded. Do not count them toward this decision.

## Implementation excerpts

These are verbatim extracts from the candidate. The independent reviewer had the larger diff. Assess the stated scope against these controls and the run evidence.

### src/gnd/derivation_backend_process.py lines 87–163

```python
def execute(adapter, plan, documents, backend: str, *, deadline: float | None = None):
    """Run compile, execute and close within one deadline; always reap the worker."""
    if deadline is None:
        deadline = DEADLINE_SECONDS
    deadline = min(deadline, DEADLINE_SECONDS)
    context = multiprocessing.get_context("spawn")
    reader, writer = context.Pipe(duplex=False)
    end = time.monotonic() + deadline
    private = (
        tempfile.TemporaryDirectory(prefix="gnd-derivation-souffle-")
        if getattr(adapter, "supervise_group", False) else None
    )
    root = private.name if private is not None else None
    group_ready = context.Event() if private is not None else None
    process = context.Process(
        target=_worker, args=(writer, adapter, plan, documents, root, end, group_ready)
    )
    try:
        try:
            process.start()
        except Exception:  # noqa: BLE001 -- process startup diagnostics stay private
            raise BackendRefused(backend, "execution-failure") from None
        finally:
            writer.close()
        encoded = _receive(reader, end, backend)
        process.join(max(0.0, end - time.monotonic()))
        if process.is_alive() or time.monotonic() >= end:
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
        if time.monotonic() >= end:
            raise BackendRefused(backend, "timeout")
        return result
    finally:
        reader.close()
        cleanup_end = time.monotonic() + CLEANUP_SECONDS
        try:
            if process.pid is not None:
                # Reap a worker that exited before its first response. Darwin
                # can report EPERM for killpg while that leader is a zombie.
                process.join(0)
            group = (
                process.pid if group_ready is not None and group_ready.is_set()
                else None
            )
            if group is not None:
                try:
                    os.killpg(group, signal.SIGTERM)
                except (ProcessLookupError, PermissionError):
                    pass
            if process.is_alive():
                process.terminate()
                process.join(max(0.0, min(CLEANUP_SECONDS / 2, cleanup_end - time.monotonic())))
            # The leader may already be reaped while descendants remain in its group.
            if group is not None:
                try:
                    os.killpg(group, signal.SIGKILL)
                except (ProcessLookupError, PermissionError):
                    pass
            if process.is_alive():
                process.kill()
            if process.pid is not None:
                process.join(max(0.0, cleanup_end - time.monotonic()))
        finally:
            if private is not None:
                private.cleanup()
```

### src/gnd/derivation_backend_souffle_projection.py lines 45–61

```python
def _survives(
    value, selected: set[str], objects: set[str], host: str | None = None,
) -> bool:
    refs = _references(value)
    object_refs = set(named_elements(value, "object_types"))
    if host is not None:
        # A fact's ID proves local scope only for a declared inline constraint.
        if not _inline_validator().is_valid(value):
            raise BackendRefused("souffle", "unsupported-closure")
        refs.add(host)
    if not refs and not object_refs:
        raise BackendRefused("souffle", "unsupported-closure")
    inside = bool(refs & selected or object_refs & objects)
    outside = bool(refs - selected or object_refs - objects)
    if inside and outside or value.get("type") == "guarded" and outside:
        raise BackendRefused("souffle", "unsupported-closure")
    return not outside
```

### src/gnd/derivation_backend_souffle_projection.py lines 86–214

```python
def project(snapshot: dict, plan: Plan, limits: SouffleLimits) -> Projection:
    """Project only validated source facts and clauses; retain original identity."""
    try:
        # PreparedDerivations admitted these source bytes. Native ceilings bind
        # the serialized projection below, not the irrelevant original rows.
        model = _original_document(snapshot["model"], snapshot["model_format"], limits)
        population = _original_document(
            snapshot["population"], snapshot["population_format"], limits
        )
        facts = model["fact_types"]
        by_id = {fact["id"]: fact for fact in facts}
        if len(by_id) != len(facts):
            raise ValueError("duplicate fact type")
        original_heads = {name for name, fact in by_id.items() if fact.get("derivation")}
        selected = set(plan.heads) | set(plan.base)
        if not plan.heads or not set(plan.heads) <= original_heads or not selected <= by_id.keys():
            raise ValueError("invalid selection")
        # Prepared derivations admits only standalone models. Direct callers
        # cannot supply the external bytes needed to prove reference ownership.
        if model.get("reference_populations"):
            raise BackendRefused("souffle", "unsupported-closure")
        for component in plan.components:
            for clause in component.clauses:
                if clause.source_rule != by_id[clause.head].get("derivation_rule"):
                    raise ValueError("changed source clause")
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ())):
                    if atom["fact_type"] not in selected:
                        raise ValueError("missing dependency")
                aggregate = clause.rule.get("aggregate")
                if aggregate and aggregate.get("domain") and aggregate["domain"]["fact_type"] not in selected:
                    raise ValueError("missing aggregate domain")
        for head in plan.heads:
            if head not in by_id or not by_id[head].get("derivation"):
                raise ValueError("head mismatch")
        covered = set(population["population"].get("covers", ()))
        for name, relation in plan.base.items():
            if name in original_heads:
                continue
            if relation.covered != (name in covered):
                raise ValueError("changed base coverage")
            rows = _rows_from_facts(relation.roles, population.get("facts", {}).get(name, ()))
            if rows != relation.rows:
                raise ValueError("changed base rows")
        identity = projection_identity(snapshot, selected)
        projected_facts = {
            name: rows for name, rows in population.get("facts", {}).items() if name in selected
        }
        input_rows = sum(map(len, projected_facts.values()))
        encoded_cells = sum(len(row) for rows in projected_facts.values() for row in rows)
        if set(plan.heads) == original_heads and selected == set(by_id):
            return Projection(snapshot["model"], snapshot["population"],
                              "yaml" if snapshot["model_format"] in {".yaml", ".yml"} else "json",
                              "yaml" if snapshot["population_format"] in {".yaml", ".yml"} else "json",
                              identity, False, input_rows, encoded_cells)
        # Object references can carry a selected fact's meaning through a
        # subtype, an identifying value type, or an objectified fact.
        object_types = model.get("object_types", ())
        objects_by_id = {item["id"]: item for item in object_types}
        retained_objects = {
            role["object_type"] for fact in facts if fact["id"] in selected
            for role in fact.get("roles", ())
        } | {
            fact["objectified_as"] for fact in facts if fact["id"] in selected
            and fact.get("objectified_as")
        }
        children = {}
        for item in object_types:
            for parent in item.get("subtype_of") or ():
                children.setdefault(parent, set()).add(item["id"])
        pending = list(retained_objects)
        while pending:
            item = objects_by_id.get(pending.pop())
            if item is None:
                raise BackendRefused("souffle", "unsupported-closure")
            reference = item.get("reference") or {}
            dependencies = set(item.get("subtype_of") or ())
            dependencies.update(
                reference[key] for key in ("value_type", "measure_type")
                if key in reference
            )
            dependencies.update(children.get(item["id"], ()))
            dependencies.update(named_elements(
                item.get("derivation_rule", {}), "object_types"
            ))
            for name in dependencies - retained_objects:
                retained_objects.add(name)
                pending.append(name)
        if any(
            fact.get("objectified_as") in retained_objects
            for fact in facts if fact["id"] not in selected
        ) or any(
            _references(item.get("derivation_rule", {})) - selected
            for item in object_types if item["id"] in retained_objects
        ):
            raise BackendRefused("souffle", "unsupported-closure")
        retained_constraints = [
            constraint for constraint in model.get("constraints", ())
            if _survives(constraint, selected, retained_objects)
        ]
        for fact in facts:
            for constraint in fact.get("constraints", ()):
                _survives(constraint, selected, retained_objects, fact["id"])
        if model.get("operations"):
            raise BackendRefused("souffle", "unsupported-closure")
        projected_model = dict(model)
        projected_model["fact_types"] = [fact for fact in facts if fact["id"] in selected]
        projected_model["object_types"] = [
            item for item in object_types if item["id"] in retained_objects
        ]
        projected_model["constraints"] = retained_constraints
        projected_population = dict(population)
        projected_population["facts"] = projected_facts
        if "instances" in projected_population:
            projected_population["instances"] = {
                name: rows for name, rows in population["instances"].items()
                if name in retained_objects
            }
        header = dict(population["population"])
        header["covers"] = [name for name in header.get("covers", ()) if name in selected]
        projected_population["population"] = header
        # Assertions for excluded derived heads are never silently discarded.
        if any(population.get("facts", {}).get(name) for name in original_heads - selected):
            raise BackendRefused("souffle", "unsupported-closure")
        return Projection(wire(projected_model), wire(projected_population),
                          "json", "json", identity, True, input_rows, encoded_cells)
    except BackendRefused:
        raise
    except (*INPUT_ERRORS, AttributeError, OverflowError) as error:
        raise BackendRefused("souffle", "malformed-result") from error
```

### src/gnd/derivation_backend_souffle.py lines 100–228

```python
def _work_bound(plan: Plan) -> int:
    """Prove a bound for positive joins, count helpers and recursive rounds."""
    domains: dict[str, set[str]] = {}
    for relation in plan.base.values():
        for row in relation.rows:
            for value, (_role, primitive) in zip(row, relation.roles, strict=True):
                domains.setdefault(str(primitive), set()).add(json.dumps(value, sort_keys=True))
    relation_roles = {name: relation.roles for name, relation in plan.base.items()}
    relation_roles.update(plan.roles)
    head_clauses = {head: [] for head in plan.heads}
    for component in plan.components:
        for clause in component.clauses:
            head_clauses[clause.head].append(clause)
            sites = [(clause.head, clause.rule["head"])]
            sites.extend(
                (atom["fact_type"], atom["bind"])
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ()))
            )
            for name, terms in sites:
                if name not in relation_roles:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                for role, primitive in relation_roles[name]:
                    value = terms[role]
                    if type(value) is str and value.startswith("$"):
                        continue
                    domains.setdefault(str(primitive), set()).add(
                        json.dumps(value, sort_keys=True)
                    )
    widths = {primitive: len(values) for primitive, values in domains.items()}
    counts = {name: len(relation.rows) for name, relation in plan.base.items()}
    count_dependent: set[str] = set()
    count_value_width = 0
    total = 0
    for component in plan.components:
        members = set(component.heads)
        recursive = any(
            atom["fact_type"] in members
            for clause in component.clauses
            for atom in clause.rule.get("body", ())
        )
        own_count_width = 0
        for clause in component.clauses:
            if not clause.rule.get("aggregate"):
                continue
            size = 1
            for atom in clause.rule.get("body", ()):
                name = atom["fact_type"]
                # Validated models cannot have an aggregate edge inside its SCC.
                if name in members:
                    raise BackendRefused(_BACKEND, "resource-limit")
                if name not in counts:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                size *= counts[name]
                if size > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
            own_count_width += size
            if own_count_width > MAX_INTERMEDIATE_ROWS:
                raise BackendRefused(_BACKEND, "resource-limit")
        # Count results in this SCC can circulate through its positive edges.
        dependent = any(
            atom["fact_type"] in count_dependent
            for clause in component.clauses
            for atom in clause.rule.get("body", ())
        ) or (recursive and own_count_width > 0)
        role_bounds = {}
        for head in members:
            roles = plan.roles[head]
            cardinality = 0
            for clause in head_clauses[head]:
                aggregate = clause.rule.get("aggregate")
                count_roles = {
                    role for role, term in clause.rule["head"].items()
                    if aggregate and term == aggregate["as"]
                }
                contribution = 1
                for role, primitive in roles:
                    if role in count_roles:
                        continue
                    width = widths.get(str(primitive), 0)
                    if dependent and primitive in {"Integer", "Number"}:
                        width += count_value_width + own_count_width
                    contribution = min(
                        contribution * max(1, width), MAX_INTERMEDIATE_ROWS + 1
                    )
                cardinality = min(
                    cardinality + contribution, MAX_INTERMEDIATE_ROWS + 1
                )
            role_bounds[head] = max(1, cardinality)
        if recursive:
            for head in members:
                counts[head] = role_bounds[head]
                if counts[head] > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
        sizes = {head: 0 for head in members}
        clause_sizes = []
        for clause in component.clauses:
            size = 1
            for atom in clause.rule.get("body", ()):
                name = atom["fact_type"]
                if name not in counts:
                    raise BackendRefused(_BACKEND, "unsupported-feature")
                size *= counts[name]
                if size > MAX_INTERMEDIATE_ROWS:
                    raise BackendRefused(_BACKEND, "resource-limit")
            sizes[clause.head] += size
            clause_sizes.append((clause, size))
        if not recursive:
            for head in members:
                # A head cannot emit more rows than its supplying joins. This
                # keeps an unrelated aggregate's Integer domain from inflating
                # a copy head while retaining the role-domain ceiling.
                counts[head] = min(role_bounds[head], sizes[head])
        rounds = 1 + sum(counts[head] for head in members) if recursive else 1
        for clause, size in clause_sizes:
            if clause.rule.get("aggregate"):
                # The emitted aggregate anchors on each contribution row and
                # scans the contribution relation again for the same group.
                work = size * size + 2 * size
            else:
                work = size
            total += work * rounds
            if total > MAX_INTERMEDIATE_ROWS:
                raise BackendRefused(_BACKEND, "resource-limit")
        if dependent or own_count_width:
            count_dependent.update(members)
        count_value_width = min(
            count_value_width + own_count_width, MAX_INTERMEDIATE_ROWS + 1
        )
    return total
```

### src/gnd/derivation_backend_souffle.py lines 230–317

```python
def prepare_bundle(
    snapshot: dict, plan: Plan, *, limits: SouffleLimits = DEFAULT_LIMITS,
    private_root: Path | None = None,
) -> PreparedBundle:
    """Render and verify a source-bound selected closure from retained bytes."""
    checked_limits(limits)
    check_compile_budget(plan, _BACKEND)
    if not isinstance(snapshot, dict) or set(snapshot) != {
        "model", "population", "model_format", "population_format"
    }:
        raise BackendRefused(_BACKEND, "malformed-result")
    _format(snapshot["model_format"])
    _format(snapshot["population_format"])
    if not plan.heads:
        raise BackendRefused(_BACKEND, "unsupported-closure")
    projection = project(snapshot, plan, limits)
    derived = set(plan.heads)
    if not derived or set(plan.roles) != derived:
        raise BackendRefused(_BACKEND, "unsupported-closure")
    for roles in (*plan.roles.values(), *(relation.roles for relation in plan.base.values())):
        if any(primitive not in _SUPPORTED for _role, primitive in roles):
            raise BackendRefused(_BACKEND, "unsupported-feature")
    if any(
        not _clause_supported(kind, clause)
        for component in plan.components for clause in component.clauses
        for kind in clause.kinds
    ):
        raise BackendRefused(_BACKEND, "unsupported-feature")
    if (
        len(projection.model) > limits.document_bytes
        or len(projection.population) > limits.document_bytes
        or projection.input_rows > limits.input_rows
        or projection.encoded_cells > limits.encoded_cells
    ):
        raise BackendRefused(_BACKEND, "resource-limit")
    work = _work_bound(plan)
    rendered = render_souffle(
        projection.model, projection.population,
        model_format=projection.model_format,
        candidate_format=projection.population_format, limits=limits,
    )
    if rendered.exit_code:
        raise _refusal(rendered.exit_code)
    files = rendered.files
    if (files.get("inputs/model.json") != projection.model
            or files.get("inputs/candidate.json") != projection.population):
        raise BackendRefused(_BACKEND, "malformed-result")
    symbols = parse(files["symbols.json"], "json", limits)
    relations = symbols.get("relations", ())
    mapped = {relation["fact_type"]: relation for relation in relations}
    expected_roles = {name: relation.roles for name, relation in plan.base.items()}
    expected_roles.update(plan.roles)
    if set(mapped) != set(expected_roles) or len(mapped) != len(expected_roles):
        raise BackendRefused(_BACKEND, "malformed-result")
    for name, expected in expected_roles.items():
        actual_roles = tuple(
            (role["name"], role["primitive"]) for role in mapped[name]["roles"]
        )
        if actual_roles != expected or mapped[name]["derived"] != (name in derived):
            raise BackendRefused(_BACKEND, "malformed-result")
    private = (
        tempfile.TemporaryDirectory(prefix="gnd-derivation-souffle-")
        if private_root is None else None
    )
    path = (Path(private.name) if private is not None else private_root) / "bundle"
    try:
        published = write_souffle_bundle(rendered, path, raw=True)
        if published.exit_code:
            raise _refusal(published.exit_code)
        verified = verify_souffle_bundle(path, limits=limits)
        if verified.exit_code or verified.files != files:
            raise BackendRefused(_BACKEND, "malformed-result")
        fit = {
            "projection_identity": projection.identity,
            "projected": projection.selected,
            "input_bytes": len(projection.population),
            "input_rows": rendered.counts["input_rows"],
            "encoded_cells": rendered.counts["encoded_cells"],
            "emission_visits": rendered.counts["emission_visits"],
            "intermediate_rows": work,
            "bundle_bytes": sum(map(len, files.values())),
        }
        return PreparedBundle(private, path, files, plan.heads, plan.roles, work,
                              projection, dict(snapshot), plan, fit)
    except BaseException:
        if private is not None:
            private.cleanup()
        raise
```

### src/gnd/export/souffle_runtime.py lines 36–44

```python
def supports_runtime_version(output: str) -> bool:
    """Apply the same Soufflé version and word-size policy to both callers."""
    lines = output.splitlines()
    return (
        any(line.startswith("Version:") and line[len("Version:"):].strip() == "2.5"
            for line in lines)
        and any(line.startswith("Word size:") and line[len("Word size:"):].strip() == "64 bits"
                for line in lines)
    )
```
