# Phase 7 · repair delta

Changes to source, benchmark, tests and reference since d30e348ec4de445abbb2d5791dbed2165d3ab731. The full independent patch digest is 460d44fcd1dbe25a1223d3f7944793da14d8c7cf39471e01d7e2d67a400d101c. The separate phase review approved. Its follow-up ledger is [here](reviews/phase-7-r1/FINDINGS.md). Integrated registration and parity remain under #443.

# Independent phase 7 review dispositions

The [static review](reviews/phase-7-r1/review.md) approved the measured repair. The phase checks exercised the reviewed code on beast-3. The remaining finding concerns a direct internal helper call outside prepared model intake.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Uncaught KeyError if an internal preflight caller supplies a forged clause role or missing fact | no | hardening | deferred | — | The reviewer traces a direct preflight call bypassing the source validator. In prepare_bundle, project verifies component/head roster, normalized source clause identity, dependency membership and every selected role tuple before filter admission. The prepared API constructs the plan from its validated snapshot. The final private forged-role tests and normal empty controls passed. No incorrect result through the admitted route is shown. The integration maintainer owns defensive validation of any new direct preflight consumer under #443. |

The reviewer raised a verification limit for primitive resolution. The actual plan base uses extensions._relation_roles, ordered_declared_roles and universe.resolve_primitive. The latter calls primitive_for with variant="strict" on the model's object declarations. The projection calls the same ordered roles and strict primitive resolver. Ambiguous inherited reference types resolve to None under the same policy. The common support check refuses an unresolved primitive. Existing inherited reference, renamed role and signed endpoint controls passed. These are source and gate observations; the reviewer did not execute code. The independent review preceded the final process-tree measurements, which the close panel will receive.

## Application changes

```diff
diff --git a/src/gnd/derivation_backend_souffle.py b/src/gnd/derivation_backend_souffle.py
index 6795f299..2e6790bb 100644
--- a/src/gnd/derivation_backend_souffle.py
+++ b/src/gnd/derivation_backend_souffle.py
@@ -98,7 +98,7 @@ def _clause_supported(kind: str, clause, roles=None) -> bool:
                     if isinstance(value, int) and not isinstance(value, bool):
                         value = int(value)
                     token(value, primitive)
-                except (Unsupported, ValueError, TypeError):
+                except (Unsupported, ValueError, TypeError, KeyError):
                     return False
     return True

@@ -270,7 +270,8 @@ def prepare_bundle(
         or projection.encoded_cells > limits.encoded_cells
     ):
         raise BackendRefused(_BACKEND, "resource-limit")
-    work = _work_bound(plan)
+    # The renderer's bounded admission and Integer proof run before a
+    # conflicting join estimate; neither stage executes native code.
     rendered = render_souffle(
         projection.model, projection.population,
         model_format=projection.model_format,
@@ -278,6 +279,7 @@ def prepare_bundle(
     )
     if rendered.exit_code:
         raise _refusal(rendered.exit_code)
+    work = _work_bound(plan)
     files = rendered.files
     if (files.get("inputs/model.json") != projection.model
             or files.get("inputs/candidate.json") != projection.population):
@@ -429,6 +431,18 @@ class SouffleAdapter:
     def supports(self, kind, clause) -> bool:
         return _clause_supported(kind, clause)

+    def preflight_plan(self, plan: Plan) -> None:
+        """Check selected primitive bindings before the common compile budget."""
+        roles = {name: relation.roles for name, relation in plan.base.items()}
+        roles.update(plan.roles)
+        if any(primitive not in _SUPPORTED for columns in roles.values()
+               for _role, primitive in columns):
+            raise BackendRefused(_BACKEND, "unsupported-feature")
+        if any(not _clause_supported(kind, clause, roles)
+               for component in plan.components for clause in component.clauses
+               for kind in clause.kinds):
+            raise BackendRefused(_BACKEND, "unsupported-feature")
+
     def compile(self, plan: Plan, documents: dict) -> PreparedBundle:
         self._prior_handler = signal.getsignal(signal.SIGTERM)
         signal.signal(signal.SIGTERM, _terminate)
diff --git a/src/gnd/derivation_backend_souffle_projection.py b/src/gnd/derivation_backend_souffle_projection.py
index 7de3b7c9..8571869f 100644
--- a/src/gnd/derivation_backend_souffle_projection.py
+++ b/src/gnd/derivation_backend_souffle_projection.py
@@ -15,7 +15,7 @@ from gnd.export.souffle_types import SouffleLimits
 from gnd.extensions import _rows_from_facts
 from gnd.model import derivation_strata, iter_derivation_clauses
 from gnd.model._authoring import load_meta_schema
-from gnd.model_queries import named_elements
+from gnd.model_queries import named_elements, ordered_declared_roles, primitive_for


 @dataclass(frozen=True)
@@ -125,6 +125,19 @@ def project(snapshot: dict, plan: Plan, limits: SouffleLimits) -> Projection:
         selected = set(plan.heads) | set(plan.base)
         if not plan.heads or not set(plan.heads) <= original_heads or not selected <= by_id.keys():
             raise ValueError("invalid selection")
+        # Bind private role tuples to the same validated source declarations
+        # and strict primitive resolver used by common plan construction.
+        objects = {item["id"]: item for item in model.get("object_types", ())}
+        for name in selected:
+            expected_roles = tuple(
+                (role["role_name"], primitive_for(role["object_type"], objects,
+                                                   variant="strict"))
+                for role in ordered_declared_roles(by_id[name])
+            )
+            if name in plan.roles and plan.roles[name] != expected_roles:
+                raise ValueError("changed source roles")
+            if name in plan.base and plan.base[name].roles != expected_roles:
+                raise ValueError("changed source roles")
         # Prepared derivations admits only standalone models. Direct callers
         # cannot supply the external bytes needed to prove reference ownership.
         if model.get("reference_populations"):
diff --git a/src/gnd/export/souffle_integer.py b/src/gnd/export/souffle_integer.py
index 0462a1aa..601e1796 100644
--- a/src/gnd/export/souffle_integer.py
+++ b/src/gnd/export/souffle_integer.py
@@ -46,12 +46,39 @@ def filter_shape_supported(clause, roles=None):
         return (type(value["args"]) is list and len(value["args"]) == expected
                 and all(operand_supported(arg) for arg in value["args"]))

+    def constant_interval(value):
+        if isinstance(value, int) and not isinstance(value, bool):
+            return (int(value), int(value))
+        if not is_function_term(value):
+            return None
+        bounds = [constant_interval(arg) for arg in value["args"]]
+        if any(bound is False for bound in bounds):
+            return False
+        if any(bound is None for bound in bounds):
+            return None
+        left = bounds[0]
+        if value["fn"] == "add":
+            right = bounds[1]
+            result = (left[0] + right[0], left[1] + right[1])
+        elif value["fn"] == "sub":
+            right = bounds[1]
+            result = (left[0] - right[1], left[1] - right[0])
+        elif value["fn"] == "neg":
+            result = (-left[1], -left[0])
+        else:
+            result = (0 if left[0] <= 0 <= left[1] else min(map(abs, left)),
+                      max(map(abs, left)))
+        return result if MIN_INTEGER <= result[0] and result[1] <= MAX_INTEGER else False
+
     for comparison in clause.get("where", ()):
         if comparison["operator"] not in {"=", "!=", "<", "<=", ">", ">="}:
             return False
         for value in (comparison["left"], comparison["right"]):
             if not operand_supported(value):
                 return False
+            interval = constant_interval(value)
+            if interval is False:
+                return False
             if roles is not None:
                 analysis = analyze_term(value, types)
                 if analysis.issue or analysis.primitive != "Integer":
diff --git a/src/gnd/prepared_derivations.py b/src/gnd/prepared_derivations.py
index 44705bc6..5d8ce8df 100644
--- a/src/gnd/prepared_derivations.py
+++ b/src/gnd/prepared_derivations.py
@@ -32,6 +32,9 @@ def run_backend(adapter, model, index, dependencies, heads, base, documents,
         return adapter.execute(model, base, heads, calculator)
     plan = build_plan(model, index, dependencies, heads, base, backend)
     check_support(adapter, plan, backend)
+    preflight = getattr(adapter, "preflight_plan", None)
+    if preflight is not None:
+        preflight(plan)
     check_compile_budget(plan, backend)
     from gnd.derivation_backend_process import execute

diff --git a/tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json b/tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json
new file mode 100644
index 00000000..50bfaa3d
--- /dev/null
+++ b/tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json
@@ -0,0 +1,29 @@
+{
+ "schema_version": 1,
+ "reason": "Record ordered source roles and typed admission lookup proofs.",
+ "predecessor": "tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json",
+ "predecessor_sha256": "6e2aaf0b582f7fa4029f2a3ec1a294c8b7f9f5249801fda52f9cbb61d6a8077e",
+ "removed": [],
+ "added": [
+  [
+   "src/gnd/derivation_backend_souffle_projection.py",
+   "project",
+   "by_id[name]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_souffle_projection.py",
+   "project",
+   "plan.base[name]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_souffle_projection.py",
+   "project",
+   "plan.roles[name]",
+   1
+  ]
+ ],
+ "result_distinct_rows": 10024,
+ "result_occurrences": 12408
+}
diff --git a/tests/support/pyrel_application_successors.py b/tests/support/pyrel_application_successors.py
index 1923de26..8708ce74 100644
--- a/tests/support/pyrel_application_successors.py
+++ b/tests/support/pyrel_application_successors.py
@@ -250,6 +250,7 @@ DYNAMIC_SUCCESSORS = [
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-4/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-5/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json',
+    ROOT / 'tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json',
 ]


diff --git a/tests/test_souffle_derivations.py b/tests/test_souffle_derivations.py
index dd76ad35..64711e0c 100644
--- a/tests/test_souffle_derivations.py
+++ b/tests/test_souffle_derivations.py
@@ -1889,6 +1889,208 @@ def test_selected_clause_kinds_are_source_bound(tmp_path, monkeypatch):
             assert caught.value.reason == "malformed-result"


+def _phase7_case(tmp_path, monkeypatch, *, size, case):
+    """Build the round-ten conflicting-join controls from validated inputs."""
+    from tools import measure_prepared_derivations as corpus
+
+    model = corpus.model_document(["q_filter_00"])
+    head = next(f for f in model["fact_types"] if f["id"] == "q_filter_00")
+    rule = head["derivation_rule"]
+    rule["body"].append(corpus.atom("archive_01", id="$i"))
+    population = corpus.population_document(6200)
+    population["facts"]["archive_01"] = [
+        {"id": f"overflow-{i:05d}"} for i in range(size)
+    ]
+    extreme = (1 << 63) - 1
+    expressions = {
+        "neg-min": {"fn": "neg", "args": [-(1 << 63)]},
+        "abs-min": {"fn": "abs", "args": [-(1 << 63)]},
+        "add-max": {"fn": "add", "args": [extreme, 1]},
+        "sub-min": {"fn": "sub", "args": [-(1 << 63), 1]},
+        "nested": {"fn": "sub", "args": [
+            {"fn": "neg", "args": [-(1 << 63)]}, 1]},
+        "boundary": {"fn": "add", "args": [extreme, 0]},
+        "boundary-neg": {"fn": "neg", "args": [-extreme]},
+        "boundary-abs": {"fn": "abs", "args": [-extreme]},
+        "boundary-sub": {"fn": "sub", "args": [-(1 << 63), 0]},
+        "data-overflow": {"fn": "add", "args": ["$v", 1]},
+    }
+    if case in expressions:
+        rule["where"] = [{"left": "$v", "operator": ">=", "right": expressions[case]}]
+    if case == "data-overflow":
+        population["facts"]["number"][0]["value"] = extreme
+    if case == "fractional":
+        rule.pop("where")
+        next(f for f in model["fact_types"] if f["id"] == "number")["reading"] = (
+            "{Node} has measured value {Integer}"
+        )
+        next(o for o in model["object_types"] if o["id"] == "integer")["primitive"] = "Number"
+        population["facts"]["number"][0]["value"] = 1.5
+    if case == "guarded":
+        model["constraints"].append({
+            "id": "phase7_guard", "type": "guarded", "modality": "alethic",
+            "source": "explicit", "status": "confirmed",
+            "antecedent": [corpus.atom("number", id="$i", value="$v")],
+            "consequent": {"any_of": [
+                {"comparison": {"left": "$v", "operator": ">=", "right": 1}},
+                {"comparison": {"left": "$v", "operator": "<=", "right": 2}},
+            ]},
+            "provenance": {"user_quote": "A value meets either bound."},
+        })
+    model_path = tmp_path / "combined.orm.json"
+    population_path = tmp_path / "combined.pop.json"
+    model_path.write_bytes(corpus.encoded(model))
+    population_path.write_bytes(corpus.encoded(population))
+    adapter = SouffleAdapter(executable=_stub(tmp_path))
+    monkeypatch.setitem(derivation_backends._REGISTERED, "souffle", adapter)
+    return model_path, population_path
+
+
+@pytest.mark.parametrize("size", [1, 9000])
+@pytest.mark.parametrize("case", [
+    "neg-min", "abs-min", "add-max", "sub-min", "nested",
+    "data-overflow", "fractional", "guarded",
+])
+def test_phase7_unsupported_precedes_conflicting_join(tmp_path, monkeypatch, size, case):
+    model, population = _phase7_case(tmp_path, monkeypatch, size=size, case=case)
+    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
+        heads, base = snapshot._selection(("q_filter_00",))
+        plan = derivation_backends.build_plan(
+            snapshot._model, snapshot._index, snapshot._dependencies,
+            heads, base, "souffle",
+        )
+        with pytest.raises(derivation_backends.BackendRefused) as caught:
+            prepare_bundle(dict(snapshot._documents), plan)
+        assert caught.value.reason == "unsupported-feature"
+        result = snapshot.evaluate_result(fact_types=["q_filter_00"])
+        assert result["status"] == "refused"
+        assert result["reason"] == "unsupported-feature"
+
+
+@pytest.mark.parametrize("case", ["boundary", "boundary-neg", "boundary-abs", "boundary-sub"])
+@pytest.mark.parametrize("size,reason", [(1, None), (9000, "resource-limit")])
+def test_phase7_supported_range_preserves_work_limit(tmp_path, monkeypatch, size, reason, case):
+    model, population = _phase7_case(tmp_path, monkeypatch, size=size, case=case)
+    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
+        heads, base = snapshot._selection(("q_filter_00",))
+        plan = derivation_backends.build_plan(
+            snapshot._model, snapshot._index, snapshot._dependencies,
+            heads, base, "souffle",
+        )
+        if reason is None:
+            bundle = prepare_bundle(dict(snapshot._documents), plan)
+            bundle.close()
+        else:
+            with pytest.raises(derivation_backends.BackendRefused) as caught:
+                prepare_bundle(dict(snapshot._documents), plan)
+            assert caught.value.reason == reason
+            assert snapshot.evaluate_result(fact_types=["q_filter_00"])["reason"] == reason
+
+
+def test_phase7_typed_preflight_precedes_compile_budget(tmp_path, monkeypatch):
+    from tools import measure_prepared_derivations as corpus
+
+    model = corpus.model_document(["q_filter_00"])
+    head = next(f for f in model["fact_types"] if f["id"] == "q_filter_00")
+    original = head["derivation_rule"]
+    clauses = [
+        {"body": original["body"],
+         "where": [{"left": "$v", "operator": ">=", "right": index}]}
+        for index in range(1025)
+    ]
+    model_path = tmp_path / "combined.orm.json"
+    population_path = tmp_path / "combined.pop.json"
+    population_path.write_bytes(corpus.encoded(corpus.population_document(6200)))
+    monkeypatch.setitem(
+        derivation_backends._REGISTERED, "souffle",
+        SouffleAdapter(executable=_stub(tmp_path)),
+    )
+    for unsupported in (True, False):
+        last = dict(clauses[-1])
+        last["body"] = [*original["body"], corpus.atom("link", id="$i", target="$t")]
+        last["where"] = [
+            {"left": "$i", "operator": "=", "right": "$t"}
+        ] if unsupported else [{"left": "$v", "operator": ">=", "right": 1024}]
+        head["derivation_rule"] = {"head": original["head"], "clauses": [*clauses[:-1], last]}
+        model_path.write_bytes(corpus.encoded(model))
+        expected = "unsupported-feature" if unsupported else "resource-limit"
+        with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
+            heads, base = snapshot._selection(("q_filter_00",))
+            plan = derivation_backends.build_plan(
+                snapshot._model, snapshot._index, snapshot._dependencies,
+                heads, base, "souffle",
+            )
+            with pytest.raises(derivation_backends.BackendRefused) as caught:
+                prepare_bundle(dict(snapshot._documents), plan)
+            assert caught.value.reason == expected
+            assert snapshot.evaluate_result(fact_types=["q_filter_00"])["reason"] == expected
+
+
+@pytest.mark.parametrize("forgery", ["empty-base-name", "empty-base-primitive",
+                                    "derived-name", "derived-primitive"])
+def test_phase7_private_roles_match_validated_source(tmp_path, monkeypatch, forgery):
+    model, population = _inputs(tmp_path, spans=[])
+    plan, documents = _plan(model, population, monkeypatch, _stub(tmp_path))
+    baseline = prepare_bundle(documents, plan)
+    baseline.close()
+    if forgery.startswith("empty-base"):
+        name = next(name for name, relation in plan.base.items()
+                    if not relation.rows and relation.roles)
+        relation = plan.base[name]
+        role, primitive = relation.roles[0]
+        changed = ("forged", primitive) if forgery.endswith("name") else (role, "Boolean")
+        altered = replace(plan, base={
+            **plan.base, name: replace(relation, roles=(changed, *relation.roles[1:]))
+        })
+    else:
+        name = plan.heads[0]
+        role, primitive = plan.roles[name][0]
+        changed = ("forged", primitive) if forgery.endswith("name") else (role, "Boolean")
+        altered = replace(plan, roles={
+            **plan.roles, name: (changed, *plan.roles[name][1:])
+        })
+    with pytest.raises(derivation_backends.BackendRefused) as caught:
+        prepare_bundle(documents, altered)
+    assert caught.value.reason == "malformed-result"
+
+
+def test_phase7_duplicate_head_base_roles_match_empty_validated_source(tmp_path, monkeypatch):
+    from tools import measure_prepared_derivations as corpus
+
+    model = corpus.model_document(["q_filter_00"])
+    population = corpus.population_document(200)
+    population["facts"]["number"] = []
+    model_path = tmp_path / "combined.orm.json"
+    population_path = tmp_path / "combined.pop.json"
+    model_path.write_bytes(corpus.encoded(model))
+    population_path.write_bytes(corpus.encoded(population))
+    monkeypatch.setitem(
+        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=_stub(tmp_path))
+    )
+    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
+        heads, base = snapshot._selection(("q_filter_00",))
+        plan = derivation_backends.build_plan(
+            snapshot._model, snapshot._index, snapshot._dependencies,
+            heads, base, "souffle",
+        )
+        documents = dict(snapshot._documents)
+
+    head = "q_filter_00"
+    assert head in plan.roles and head in plan.base
+    assert plan.roles[head] == plan.base[head].roles
+    assert not plan.base["number"].rows
+    baseline = prepare_bundle(documents, plan)
+    baseline.close()
+
+    altered = replace(plan, base={
+        **plan.base, head: replace(plan.base[head], roles=(("forged", "String"),))
+    })
+    assert altered.roles[head] == plan.roles[head]
+    with pytest.raises(derivation_backends.BackendRefused) as caught:
+        prepare_bundle(documents, altered)
+    assert caught.value.reason == "malformed-result"
+
+
 def test_unsupported_operation_precedes_excessive_work(tmp_path, monkeypatch):
     from tools import measure_prepared_derivations as corpus
```
