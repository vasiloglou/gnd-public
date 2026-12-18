# Soufflé · repair of the round seven findings

The prior two individual findings warranted work even though the round did not reach four valid opinions. The complete versus incomplete source probes now distinguish the obligations before computing bounds. Typed comparisons retain wrapper equivalence and Boolean distinctions. The controller reaps the leader and waits for the supervised group until the one-second cleanup limit. A surviving group causes failure on a successful computation. Older refusal precedence is preserved. A retained PID is evidence of presence, not proof of execution. The change applies to the private backend. Testing against the other two unpublished branches requires later integration.

The reference sample below includes the full projection and worker cleanup definitions and selected control cases. The results and review record give the rest of the evidence. No public registration, performance superiority or cross-backend parity is asserted.

## Numbered records

Each record and evidence reference was checked at its recording commit. Later revisions supersede some evidence.

- 001-plan-gate.md at c8e0650d9ed4 with 8 references and 0 later changes.
- 002-phase-1.md at 7ea059b44240 with 36 references and 10 later changes.
- 003-phase-2.md at d4e0225de166 with 44 references and 13 later changes.
- 004-phase-3.md at e0decaa974ef with 51 references and 8 later changes.
- 005-phase-4.md at 16c25a2bbf26 with 39 references and 7 later changes.
- 006-phase-5.md at e99e6d21586e with 35 references and 0 later changes.

## Phase 5 · independent GLM-5.4 review

VERDICT: APPROVE

# Independent review of phase 5

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Forged private clause kind tags | yes | hardening | deferred | — | On beast-3 removing the reverse branch kind left the complete four-row result and bound of four unchanged. The capability loop uses tags but _work_bound reads actual atoms and aggregates. The normal builder assigns tags. Track private tag consistency under #443 integration. |
| 2 | YAML date normalization | no | hardening | rejected | — | A bare 2024-01-01 was a date in both readers, the quoted equivalent a string in both. Integer zero and Boolean true also compared equal across readers. No differing payload reproduced. |
| 3 | Numeric group identifier reuse | no | hardening | deferred | — | The supervisor stops signaling after observed disappearance. No reuse reproduced. The process integration owner under #443 retains the scheduler risk between a probe and signal. |
| 4 | Earlier refusal wins over temporary cleanup failure | yes | hardening | deferred | — | Required refusal precedence is covered by test_cleanup_failure_preserves_refusal_precedence. A failed removal can leave a directory. Retain cleanup diagnostics as follow-up under #443 without exposing paths in the API. |

## src/gnd/derivation_backend_souffle_projection.py

SHA-256 8c12362843f14019aab471bf5bac56af1acfebdedfbbd968341d22e390a45243. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 33–38

```python
def _semantic_type(value):
    """Treat YAML scalar subclasses as their Python value type."""
    for kind in (dict, list, bool, int, float, str):
        if isinstance(value, kind):
            return kind
    return type(value)
```

Lines 41–54

```python
def _same_payload(left, right) -> bool:
    """Compare normalized clauses, retaining Boolean, Integer and Float identity."""
    kind = _semantic_type(left)
    if kind is not _semantic_type(right):
        return False
    if kind is dict:
        return left.keys() == right.keys() and all(
            _same_payload(left[key], right[key]) for key in left
        )
    if kind is list:
        return len(left) == len(right) and all(
            _same_payload(a, b) for a, b in zip(left, right, strict=True)
        )
    return left == right
```

Lines 111–265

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
        # The renderer visits every source clause. Bind the plan used for work
        # accounting to the same normalized clauses before computing that bound.
        groups = tuple(
            tuple(members) for members in derivation_strata(model)
            if set(members) & set(plan.heads)
        )
        if (plan.heads != tuple(head for group in groups for head in group)
                or tuple(component.heads for component in plan.components) != groups):
            raise ValueError("changed source components")
        for component in plan.components:
            expected = {
                (head, index): normalized
                for head in component.heads
                for index, normalized in enumerate(iter_derivation_clauses(
                    by_id[head].get("derivation_rule")
                ))
            }
            seen = set()
            for clause in component.clauses:
                key = (clause.head, clause.index)
                if (clause.head not in component.heads or type(clause.index) is not int
                        or key not in expected or key in seen
                        or not _same_payload(
                            clause.source_rule, by_id[clause.head].get("derivation_rule")
                        )
                        or not _same_payload(clause.rule, expected[key])):
                    raise ValueError("changed source clause")
                seen.add(key)
                for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ())):
                    if atom["fact_type"] not in selected:
                        raise ValueError("missing dependency")
                aggregate = clause.rule.get("aggregate")
                if aggregate and aggregate.get("domain") and aggregate["domain"]["fact_type"] not in selected:
                    raise ValueError("missing aggregate domain")
            if seen != expected.keys():
                raise ValueError("missing source clause")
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

## src/gnd/derivation_backend_process.py

SHA-256 2eee339375eb3c0f0b45a27ade1837a35488d7a043e095a9d00aeb46dd4a6f52. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 27–63

```python
def _worker(connection, adapter, plan, documents, root, deadline, group_ready):
    if root is not None:
        os.setsid()
        group_ready.set()
        adapter.configure_worker(root, deadline)
    failure = None
    answer = None
    try:
        compiled = adapter.compile(plan, documents)
        answer = adapter.execute(compiled, plan.base)
    except BackendRefused as error:
        failure = error.reason if error.reason in _WORKER_REFUSALS else "execution-failure"
    except BaseException:  # noqa: BLE001 -- worker output is deliberately value-free
        failure = "execution-failure"
    finally:
        try:
            adapter.close()
        except BaseException:  # noqa: BLE001 -- never publish a result after failed cleanup
            failure = "close-failure"
    try:
        payload = {"error": failure} if failure else {"result": answer}
        parts = []
        total = 0
        for segment in json.JSONEncoder(
            ensure_ascii=False, allow_nan=False, separators=(",", ":")
        ).iterencode(payload):
            chunk = segment.encode("utf-8")
            total += len(chunk)
            if total > MAX_OUTPUT_BYTES:
                parts = [b'{"error":"resource-limit"}']
                break
            parts.append(chunk)
        connection.send_bytes(b"".join(parts))
    except BaseException:  # noqa: BLE001 -- parent maps absent output to a safe code
        return
    finally:
        connection.close()
```

Lines 87–95

```python
def _group_exists(group: int) -> bool:
    """A transient Darwin EPERM does not prove group disappearance."""
    try:
        os.killpg(group, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True
```

Lines 98–157

```python
def _cleanup_worker(process, group_ready, private) -> bool:
    """Reap the leader and wait for the supervised group before deleting its root."""
    cleanup_end = time.monotonic() + CLEANUP_SECONDS
    failed = False
    group = (
        process.pid if group_ready is not None and group_ready.is_set()
        else None
    )
    try:
        if process.pid is not None:
            # Darwin may report EPERM while the leader is still a zombie.
            process.join(0)
        if group is not None and _group_exists(group):
            try:
                os.killpg(group, signal.SIGTERM)
            except ProcessLookupError:
                group = None
            except PermissionError:
                pass
        else:
            group = None
        if process.is_alive():
            process.terminate()
            process.join(max(0.0, min(CLEANUP_SECONDS / 2, cleanup_end - time.monotonic())))
        # The reaped leader does not prove its descendants have exited.
        if group is not None:
            if _group_exists(group):
                try:
                    os.killpg(group, signal.SIGKILL)
                except ProcessLookupError:
                    group = None
                except PermissionError:
                    pass
            else:
                group = None
        if process.is_alive():
            process.kill()
        if process.pid is not None:
            process.join(max(0.0, cleanup_end - time.monotonic()))
        if process.is_alive():
            failed = True
    except Exception:  # noqa: BLE001 -- cleanup must preserve an earlier refusal
        failed = True
    finally:
        if group is not None:
            try:
                while _group_exists(group):
                    remaining = cleanup_end - time.monotonic()
                    if remaining <= 0:
                        failed = True
                        break
                    time.sleep(min(0.01, remaining))
            except Exception:  # noqa: BLE001 -- unknown group state is cleanup failure
                failed = True
        if private is not None:
            try:
                private.cleanup()
            except Exception:  # noqa: BLE001 -- report private cleanup failure
                failed = True
    return failed
```

Lines 160–214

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
    completed = False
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
        completed = True
        return result
    finally:
        try:
            reader.close()
            close_failed = False
        except Exception:  # noqa: BLE001 -- close failure stays value-free
            close_failed = True
        cleanup_failed = _cleanup_worker(process, group_ready, private)
        if (close_failed or cleanup_failed) and completed:
            raise BackendRefused(backend, "close-failure")
```

## src/gnd/derivation_backend_souffle.py

SHA-256 1b80f47a45fa9f9b94570341be62dca3dd4a94a3aef34c05259145da685952e2. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 100–228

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

## tests/test_souffle_derivations.py

SHA-256 bb06b8d8697c4023960cf4a3c99c7f9f0368ab873149bd3e12934a2ca1d149c0. These excerpts are independent definitions. Line numbers refer to the application revision.

Lines 196–299

```python
def test_source_clauses_bound_private_work(projected, tmp_path, monkeypatch):
    from gnd.derivation_backend_souffle import _work_bound

    role = lambda name, kind: {"role_name": name, "object_type": kind}
    atom = lambda name, **bind: {"fact_type": name, "bind": bind}
    pair = [role("source", "node"), role("target", "node")]
    forward = {
        "body": [atom("edge", source="$x", target="$y")],
        "head": {"source": "$x", "target": "$y", "enabled": True},
    }
    reverse = {
        "body": [atom("edge", source="$x", target="$y")],
        "head": {"source": "$y", "target": "$x", "enabled": True},
    }
    facts = [
        {"id": "edge", "reading": "{Node} links to {Node}", "roles": pair},
        {"id": "both", "reading": "{Node} links to {Node} with {Flag}",
         "roles": [*pair, role("enabled", "flag")], "derivation": "derived",
         "derivation_rule": {"clauses": [forward, reverse]}},
    ]
    if projected:
        facts.append({"id": "spare", "reading": "{Node} is spare",
                      "roles": [role("source", "node")]})
    model = {
        "version": 1, "model_id": "clause-coverage",
        "object_types": [
            {"id": "node", "name": "Node", "kind": "value", "primitive": "String"},
            {"id": "flag", "name": "Flag", "kind": "value", "primitive": "Boolean"},
        ],
        "fact_types": facts,
    }
    population = {
        "format_version": 2,
        "population": {"model": "model.orm.json", "model_id": "clause-coverage",
                       "source": "synthetic", "covers": ["edge"]},
        "facts": {"edge": [
            {"source": "aa", "target": "bb"},
            {"source": "xx", "target": "yy"},
        ]},
    }
    model_path = tmp_path / "model.orm.json"
    population_path = tmp_path / "base.pop.json"
    model_path.write_text(json.dumps(model))
    population_path.write_text(json.dumps(population))
    csv = "".join(
        f"s:{a.encode().hex()}\ts:{b.encode().hex()}\tb:1\n"
        for a, b in (("aa", "bb"), ("bb", "aa"), ("xx", "yy"), ("yy", "xx"))
    )
    tool = _stub(tmp_path, csv=csv)
    monkeypatch.setitem(
        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool)
    )
    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
        public = snapshot.evaluate_result(fact_types=["both"])
        assert public["status"] == "ok", public
        assert public["extensions"] == [{
            "fact_type": "both", "status": "complete",
            "rows": [{"source": a, "target": b, "enabled": True}
                     for a, b in (("aa", "bb"), ("bb", "aa"),
                                  ("xx", "yy"), ("yy", "xx"))],
        }]
        heads, base = snapshot._selection(("both",))
        plan = derivation_backends.build_plan(
            snapshot._model, snapshot._index, snapshot._dependencies,
            heads, base, "souffle",
        )
        documents = dict(snapshot._documents)
    bundle = prepare_bundle(documents, plan)
    try:
        assert bundle.projection.selected is projected
        assert bundle.intermediate_rows == bundle.fit["intermediate_rows"] == 4
        assert len(bundle.plan.components[0].clauses) == 2
    finally:
        bundle.close()

    component = plan.components[0]
    first, second = component.clauses
    def with_clauses(*clauses):
        return replace(plan, components=(replace(component, clauses=clauses),))

    omitted = with_clauses(first)
    assert _work_bound(omitted) == 2
    changed_rule = json.loads(json.dumps(second.rule))
    changed_rule["head"]["target"] = "$y"
    typed_rule = json.loads(json.dumps(first.rule))
    typed_rule["head"]["enabled"] = 1
    typed_source = json.loads(json.dumps(first.source_rule))
    typed_source["clauses"][0]["head"]["enabled"] = 1
    mutations = (
        omitted,
        with_clauses(first, first, second),
        with_clauses(first, replace(second, index=0)),
        with_clauses(first, replace(second, index=True)),
        with_clauses(first, replace(second, head="edge")),
        with_clauses(first, replace(second, rule=first.rule)),
        with_clauses(first, replace(second, rule=changed_rule)),
        with_clauses(replace(first, rule=typed_rule), second),
        with_clauses(replace(first, source_rule=typed_source), second),
        replace(plan, components=(replace(component, heads=("edge",)),)),
    )
    for altered in mutations:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            prepare_bundle(documents, altered)
        assert caught.value.reason == "malformed-result"
```

Lines 1190–1221

```python
def test_ready_resistant_descendant_is_gone_before_root_cleanup(tmp_path):
    from gnd import derivation_backend_process as process

    marker = tmp_path / "resistant-worker.json"
    unrelated = subprocess.Popen(
        [sys.executable, "-B", "-c", "import time; time.sleep(5)"],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    try:
        with pytest.raises(derivation_backends.BackendRefused) as caught:
            process.execute(
                _ResistantExitWorker(marker), None, {}, "souffle", deadline=1.5,
            )
        assert caught.value.reason == "execution-failure"
        record = json.loads(marker.read_text())
        assert not Path(record["root"]).exists()
        assert unrelated.poll() is None
        limit = time.monotonic() + 2
        while time.monotonic() < limit:
            try:
                os.killpg(record["group"], 0)
            except ProcessLookupError:
                break
            except PermissionError:
                pass  # Darwin may briefly report EPERM for a reaped group.
            time.sleep(0.01)
        else:
            pytest.fail("worker group survived cleanup")
    finally:
        if unrelated.poll() is None:
            unrelated.kill()
        unrelated.wait()
```

Lines 1225–1278

```python
def test_group_cleanup_waits_within_one_allowance(monkeypatch, survives):
    from types import SimpleNamespace

    from gnd import derivation_backend_process as process

    clock = [0.0]
    events = []
    probes = [0]

    class ReapedLeader:
        pid = 12345

        def join(self, timeout):
            events.append(("join", timeout))

        def is_alive(self):
            return False

    class Private:
        def cleanup(self):
            events.append(("remove", clock[0]))

    def killpg(group, sig):
        assert group == 12345
        events.append(("signal", sig))
        if sig == 0:
            probes[0] += 1
            if probes[0] == 1:
                raise PermissionError
            if not survives and clock[0] >= 0.04:
                raise ProcessLookupError

    def sleep(seconds):
        assert 0 < seconds <= 0.01
        clock[0] += seconds

    monkeypatch.setattr(process, "os", SimpleNamespace(killpg=killpg))
    monkeypatch.setattr(
        process, "time",
        SimpleNamespace(monotonic=lambda: clock[0], sleep=sleep),
    )
    failed = process._cleanup_worker(
        ReapedLeader(), SimpleNamespace(is_set=lambda: True), Private(),
    )
    assert failed is survives
    removed = [value for kind, value in events if kind == "remove"]
    assert len(removed) == 1
    if survives:
        assert removed[0] == process.CLEANUP_SECONDS
    else:
        assert 0.04 <= removed[0] < process.CLEANUP_SECONDS
    assert [value for kind, value in events if kind == "signal" and value != 0] == [
        signal.SIGTERM, signal.SIGKILL,
    ]
```

Lines 1340–1360

```python
def test_cleanup_failure_preserves_refusal_precedence(tmp_path, monkeypatch, original_failure):
    from gnd import derivation_backend_process as process

    cleanup = process._cleanup_worker

    def failing_cleanup(*args):
        cleanup(*args)
        return True

    monkeypatch.setattr(process, "_cleanup_worker", failing_cleanup)
    if original_failure:
        adapter = _ExitBeforeFrameWorker(tmp_path / "failed-worker.json", False)
        plan = None
    else:
        adapter = _CompletedGroupWorker()
        plan = derivation_backends.Plan((), (), {}, {})
    with pytest.raises(derivation_backends.BackendRefused) as caught:
        process.execute(adapter, plan, {}, "souffle", deadline=1.5)
    assert caught.value.reason == (
        "execution-failure" if original_failure else "close-failure"
    )
```
