# Phase 6 · repair delta

Changes to source, benchmark, tests and reference since 7c7de0e904fcc38c69c61fbe5099311ab2a4305e. The full independent patch digest is 677b12bf2c732ae34672376078af68bb97febf72763858fbd9a07f5d834a0e90. The phase review requested changes. Its sole required finding was refuted against the complete component facts. Its follow-up ledger is [here](reviews/phase-6-r1/FINDINGS.md). Integrated registration and parity remain under #443.

# Independent phase 6 review dispositions

The GLM review requested changes on the reviewed bytes. Its sole required finding was investigated and refuted. The original verdict remains in review.md.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Component graph dropped a live import edge | no | completeness | rejected | — | The installed component generator's graph_text lists edges[name, callee][:3]. The fourth and fifth imports are omitted from the Markdown display by design. Its full facts --modules output records the alleged missing projection-to-export import, the component relation, and all five imports. See reviews/phase-6-r1/component-edge.txt. Strict index verification passed on the reviewed revision. No generated file is stale. |
| 2 | KeyError for a forged role map at the private helper | no | hardening | deferred | — | The private preparation probe changed a base value role name. Source projection rejected it as malformed-result; the normal validated model succeeded. A direct caller bypassing projection could invoke the helper with an incomplete role map. The integration maintainer owns defensive private helper validation under #443 before exposing any such caller. See reviews/phase-6-r1/role-controls.txt. |
| 3 | Compile-budget versus support boundary not exercised | yes | completeness | deferred | — | The supervisor built valid models with 1,024 and 1,025 clauses using distinct Integer thresholds. The over-budget supported case refused resource-limit through both preparation and the public prepared route. Substituting a permitted String filter outside the Soufflé fragment in the last clause produced unsupported-feature through both routes. No rows or native execution followed either refusal. See reviews/phase-6-r1/compile-budget-controls.txt. Keep this control in the integration suite under #443, including further forged kind-tag variants. |

The review preceded completion of the benchmark. Both scales now preserve all 200 outcomes, and all 12 timed supported heads match. The separate close panel will receive the benchmark summary and verdict with these dispositions. Validated YAML Integer endpoints, Boolean refusal and out-of-range controls passed. Source validation remains part of the private adapter's contract.

## Application changes

```diff
diff --git a/docs/reference/souffle-derivations.md b/docs/reference/souffle-derivations.md
index e491e0b1..cfc0958a 100644
--- a/docs/reference/souffle-derivations.md
+++ b/docs/reference/souffle-derivations.md
@@ -33,7 +33,11 @@ document, 100,000 input rows, 400,000 cells, and a 30 second native ceiling.
 The bridge classifies a projected document, row or cell overage as a resource
 limit before rendering. An admitted original population can be larger than the
 native document cap when its selected closure fits. A required oversized
-relation is refused. The bridge also refuses work whose conservative join,
+relation is refused. Selected clauses, including their recursion and kind tags, are checked against
+the normalized source before rendering. Filter operand, type and operator
+eligibility is checked before projected input and join work limits, so an
+unsupported filter retains its unsupported-feature refusal at either scale.
+The bridge also refuses work whose conservative join,
 count helper scan and recursive round bound exceeds 100,000 intermediate rows.
 Aggregate results can enter a positive recursive component; the bound accounts
 for the count values that can circulate there. It checks 100,000 returned cells and 8 MiB encoded output before returning
diff --git a/src/gnd/derivation_backend_souffle.py b/src/gnd/derivation_backend_souffle.py
index 47349f1f..6795f299 100644
--- a/src/gnd/derivation_backend_souffle.py
+++ b/src/gnd/derivation_backend_souffle.py
@@ -23,7 +23,8 @@ from gnd.derivation_backends import (
     Plan,
     check_compile_budget,
 )
-from gnd.export.souffle import parse, render_souffle
+from gnd.export.souffle import Unsupported, count_filter_supported, parse, render_souffle, token
+from gnd.export.souffle_integer import filter_shape_supported
 from gnd.export.souffle_io import verify_souffle_bundle, write_souffle_bundle
 from gnd.export.souffle_runtime import run_souffle
 from gnd.export.souffle_types import DEFAULT_LIMITS, SouffleLimits, checked_limits
@@ -75,26 +76,31 @@ def _format(suffix: str) -> str:
     raise BackendRefused(_BACKEND, "unsupported-feature")


-def _clause_supported(kind: str, clause) -> bool:
-    """Preflight known unsupported operations before work accounting."""
+def _clause_supported(kind: str, clause, roles=None) -> bool:
+    """Preflight the selected clause using the exporter's accepted forms."""
     if kind not in {"positive", "negation", "aggregate", "filter", "recursive"}:
         return False
     rule = clause.rule
-    aggregate = rule.get("aggregate")
-    if where_uses_membership(rule.get("where")):
+    if where_uses_membership(rule.get("where")) or not count_filter_supported(rule):
         return False
-    if aggregate and (
-        "domain" in aggregate or aggregate.get("fn") != "count" or rule.get("negate")
-    ):
+    if rule.get("where") and not rule.get("aggregate") and not filter_shape_supported(rule, roles):
         return False
-    return not any(
-        isinstance(term, (dict, list))
-        for terms in (
-            rule["head"],
-            *(atom["bind"] for atom in (*rule.get("body", ()), *rule.get("negate", ()))),
-        )
-        for term in terms.values()
-    )
+    sites = [(clause.head, rule["head"])]
+    sites.extend((atom["fact_type"], atom["bind"])
+                 for atom in (*rule.get("body", ()), *rule.get("negate", ())))
+    for name, terms in sites:
+        for role, value in terms.items():
+            if isinstance(value, (dict, list)):
+                return False
+            if roles is not None and not (type(value) is str and value.startswith("$")):
+                try:
+                    primitive = dict(roles[name])[role]
+                    if isinstance(value, int) and not isinstance(value, bool):
+                        value = int(value)
+                    token(value, primitive)
+                except (Unsupported, ValueError, TypeError):
+                    return False
+    return True


 def _work_bound(plan: Plan) -> int:
@@ -233,7 +239,6 @@ def prepare_bundle(
 ) -> PreparedBundle:
     """Render and verify a source-bound selected closure from retained bytes."""
     checked_limits(limits)
-    check_compile_budget(plan, _BACKEND)
     if not isinstance(snapshot, dict) or set(snapshot) != {
         "model", "population", "model_format", "population_format"
     }:
@@ -249,12 +254,15 @@ def prepare_bundle(
     for roles in (*plan.roles.values(), *(relation.roles for relation in plan.base.values())):
         if any(primitive not in _SUPPORTED for _role, primitive in roles):
             raise BackendRefused(_BACKEND, "unsupported-feature")
+    relation_roles = {name: relation.roles for name, relation in plan.base.items()}
+    relation_roles.update(plan.roles)
     if any(
-        not _clause_supported(kind, clause)
+        not _clause_supported(kind, clause, relation_roles)
         for component in plan.components for clause in component.clauses
         for kind in clause.kinds
     ):
         raise BackendRefused(_BACKEND, "unsupported-feature")
+    check_compile_budget(plan, _BACKEND)
     if (
         len(projection.model) > limits.document_bytes
         or len(projection.population) > limits.document_bytes
diff --git a/src/gnd/derivation_backend_souffle_projection.py b/src/gnd/derivation_backend_souffle_projection.py
index 4644e25e..7de3b7c9 100644
--- a/src/gnd/derivation_backend_souffle_projection.py
+++ b/src/gnd/derivation_backend_souffle_projection.py
@@ -9,7 +9,7 @@ from jsonschema import Draft202012Validator
 from ruamel.yaml import YAML

 from gnd import input_policy
-from gnd.derivation_backends import BackendRefused, Plan
+from gnd.derivation_backends import BackendRefused, Plan, _kinds
 from gnd.export.souffle import INPUT_ERRORS, wire
 from gnd.export.souffle_types import SouffleLimits
 from gnd.extensions import _rows_from_facts
@@ -139,6 +139,12 @@ def project(snapshot: dict, plan: Plan, limits: SouffleLimits) -> Projection:
                 or tuple(component.heads for component in plan.components) != groups):
             raise ValueError("changed source components")
         for component in plan.components:
+            members = set(component.heads)
+            recursive = len(members) > 1 or any(
+                atom["fact_type"] in members
+                for clause in component.clauses
+                for atom in clause.rule.get("body", ())
+            )
             expected = {
                 (head, index): normalized
                 for head in component.heads
@@ -154,7 +160,8 @@ def project(snapshot: dict, plan: Plan, limits: SouffleLimits) -> Projection:
                         or not _same_payload(
                             clause.source_rule, by_id[clause.head].get("derivation_rule")
                         )
-                        or not _same_payload(clause.rule, expected[key])):
+                        or not _same_payload(clause.rule, expected[key])
+                        or clause.kinds != _kinds(expected[key], recursive=recursive)):
                     raise ValueError("changed source clause")
                 seen.add(key)
                 for atom in (*clause.rule.get("body", ()), *clause.rule.get("negate", ())):
diff --git a/src/gnd/export/souffle.py b/src/gnd/export/souffle.py
index 00e567ad..80ba03bf 100644
--- a/src/gnd/export/souffle.py
+++ b/src/gnd/export/souffle.py
@@ -22,7 +22,7 @@ from gnd.terms import guard_uses_membership, where_uses_membership
 from gnd.witness import io as witness_io
 from gnd.witness.types import DEFAULT_LIMITS as WITNESS_LIMITS

-from .souffle_integer import IntegerFilters, UnsupportedInteger, WorkLimit
+from .souffle_integer import MAX_INTEGER, MIN_INTEGER, IntegerFilters, UnsupportedInteger, WorkLimit
 from .souffle_types import DEFAULT_LIMITS, ExportResult, checked_limits, refused

 INPUT_ERRORS = (
@@ -89,6 +89,24 @@ def token(value, primitive):
     raise Unsupported("scalar outside fragment")


+def count_filter_supported(clause):
+    """The count renderer accepts only comparisons of its result to integers."""
+    aggregate = clause.get("aggregate")
+    return not aggregate or (
+        "domain" not in aggregate
+        and aggregate.get("fn") == "count"
+        and not clause.get("negate")
+        and all(
+            comparison.get("left") == aggregate["as"]
+            and isinstance(comparison.get("right"), int)
+            and not isinstance(comparison.get("right"), bool)
+            and MIN_INTEGER <= comparison["right"] <= MAX_INTEGER
+            and comparison.get("operator") in {"=", "!=", "<", "<=", ">", ">="}
+            for comparison in clause.get("where", ())
+        )
+    )
+
+
 def admit(model_bytes, candidate_bytes, model_format, candidate_format, reference_inputs, limits):
     md, pd = (
         parse(model_bytes, model_format, limits),
@@ -189,20 +207,9 @@ def admit(model_bytes, candidate_bytes, model_format, candidate_format, referenc
         ):
             raise Unsupported("opaque derivation")
         for c in cs:
-            a = c.get("aggregate")
             if where_uses_membership(c.get("where")):
                 raise Unsupported("membership-unsupported")
-            if a and (
-                "domain" in a
-                or a.get("fn") != "count"
-                or c.get("negate")
-                or any(
-                    w.get("left") != a["as"]
-                    or type(w.get("right")) is not int
-                    or w.get("operator") not in {"=", "!=", "<", "<=", ">", ">="}
-                    for w in c.get("where", [])
-                )
-            ):
+            if not count_filter_supported(c):
                 raise Unsupported("count fragment")
             for fid, terms in [(f["id"], c["head"])] + [
                 (a["fact_type"], a["bind"]) for a in c.get("body", []) + c.get("negate", [])
diff --git a/src/gnd/export/souffle_integer.py b/src/gnd/export/souffle_integer.py
index aad92af2..0462a1aa 100644
--- a/src/gnd/export/souffle_integer.py
+++ b/src/gnd/export/souffle_integer.py
@@ -18,6 +18,47 @@ class WorkLimit(ValueError):
     """Integer-filter compilation exhausted the existing emission budget."""


+def filter_shape_supported(clause, roles=None):
+    """Check operand and operator forms before input or join work is charged.
+
+    With roles, also check the body's actual primitive bindings. Native range
+    propagation remains in IntegerFilters.compile and retains its work budget.
+    """
+    types = {}
+    if roles is not None:
+        bindings = defaultdict(set)
+        for atom in clause.get("body", ()):
+            for role, value in atom["bind"].items():
+                name = variable_name(value)
+                if name:
+                    bindings[name].add(dict(roles[atom["fact_type"]])[role])
+        types = {name: next(iter(kinds)) for name, kinds in bindings.items()
+                 if len(kinds) == 1}
+
+    def operand_supported(value):
+        if variable_name(value):
+            return roles is None or types.get(variable_name(value)) == "Integer"
+        if isinstance(value, int) and not isinstance(value, bool):
+            return MIN_INTEGER <= value <= MAX_INTEGER
+        if not is_function_term(value) or value["fn"] not in {"add", "sub", "abs", "neg"}:
+            return False
+        expected = 2 if value["fn"] in {"add", "sub"} else 1
+        return (type(value["args"]) is list and len(value["args"]) == expected
+                and all(operand_supported(arg) for arg in value["args"]))
+
+    for comparison in clause.get("where", ()):
+        if comparison["operator"] not in {"=", "!=", "<", "<=", ">", ">="}:
+            return False
+        for value in (comparison["left"], comparison["right"]):
+            if not operand_supported(value):
+                return False
+            if roles is not None:
+                analysis = analyze_term(value, types)
+                if analysis.issue or analysis.primitive != "Integer":
+                    return False
+    return True
+
+
 class IntegerFilters:
     """Propagate closed column ranges, then emit linear-size numeric expressions."""

diff --git a/tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json b/tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json
new file mode 100644
index 00000000..5f5fa523
--- /dev/null
+++ b/tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json
@@ -0,0 +1,53 @@
+{
+ "schema_version": 1,
+ "reason": "Count exact typed filter and clause-kind proof lookups in Souffl\u00e9 preflight.",
+ "predecessor": "tests/fixtures/derivation_backends/souffle/phase-5/dynamic-query-successor.json",
+ "predecessor_sha256": "20c9fd4515ddbf319390d62e3c53340ad2b9056a475c96383f816bf5a0ce89b7",
+ "removed": [],
+ "added": [
+  [
+   "src/gnd/derivation_backend_souffle.py",
+   "_clause_supported",
+   "dict(roles[name])[role]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_souffle.py",
+   "_clause_supported",
+   "roles[name]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_souffle_projection.py",
+   "project",
+   "expected[key]",
+   1
+  ],
+  [
+   "src/gnd/export/souffle_integer.py",
+   "filter_shape_supported",
+   "bindings[name]",
+   1
+  ],
+  [
+   "src/gnd/export/souffle_integer.py",
+   "filter_shape_supported",
+   "dict(roles[atom['fact_type']])[role]",
+   1
+  ],
+  [
+   "src/gnd/export/souffle_integer.py",
+   "filter_shape_supported",
+   "roles[atom['fact_type']]",
+   1
+  ],
+  [
+   "src/gnd/export/souffle_integer.py",
+   "operand_supported",
+   "types.get(variable_name(value))",
+   1
+  ]
+ ],
+ "result_distinct_rows": 10021,
+ "result_occurrences": 12405
+}
diff --git a/tests/support/pyrel_application_successors.py b/tests/support/pyrel_application_successors.py
index 6ff431a8..1923de26 100644
--- a/tests/support/pyrel_application_successors.py
+++ b/tests/support/pyrel_application_successors.py
@@ -249,6 +249,7 @@ DYNAMIC_SUCCESSORS = [
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-3/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-4/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/souffle/phase-5/dynamic-query-successor.json',
+    ROOT / 'tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json',
 ]


diff --git a/tests/test_souffle_derivations.py b/tests/test_souffle_derivations.py
index 2c0f2aba..dd76ad35 100644
--- a/tests/test_souffle_derivations.py
+++ b/tests/test_souffle_derivations.py
@@ -192,6 +192,41 @@ def test_yaml_zero_clause_matches_validated_plan(tmp_path, monkeypatch):
     assert not _same_payload(literal, {"where": [{"right": 0.0}]})


+def test_yaml_integer_filter_shape_matches_validated_terms():
+    from ruamel.yaml.scalarint import ScalarInt
+
+    from gnd.export.souffle import count_filter_supported
+    from gnd.export.souffle_integer import filter_shape_supported
+
+    roles = {"number": (("value", "Integer"),)}
+    clause = {
+        "body": [{"fact_type": "number", "bind": {"value": "$v"}}],
+        "where": [{
+            "left": {"fn": "add", "args": ["$v", ScalarInt(1)]},
+            "operator": ">=", "right": ScalarInt(0),
+        }],
+    }
+    assert filter_shape_supported(clause, roles)
+    clause["where"][0]["left"]["args"][1] = True
+    assert not filter_shape_supported(clause, roles)
+    clause["where"][0]["left"]["args"][1] = ScalarInt(2**63)
+    assert not filter_shape_supported(clause, roles)
+    clause["where"][0]["left"]["args"][1] = ScalarInt(1)
+    clause["where"][0]["right"] = False
+    assert not filter_shape_supported(clause, roles)
+    clause["where"][0]["right"] = ScalarInt(2**63)
+    assert not filter_shape_supported(clause, roles)
+    count = {
+        "aggregate": {"fn": "count", "as": "$n"},
+        "where": [{"left": "$n", "operator": ">=", "right": ScalarInt(0)}],
+    }
+    assert count_filter_supported(count)
+    count["where"][0]["right"] = False
+    assert not count_filter_supported(count)
+    count["where"][0]["right"] = ScalarInt(2**63)
+    assert not count_filter_supported(count)
+
+
 @pytest.mark.parametrize("projected", [False, True])
 def test_source_clauses_bound_private_work(projected, tmp_path, monkeypatch):
     from gnd.derivation_backend_souffle import _work_bound
@@ -1774,6 +1809,86 @@ def test_original_model_byte_overage_is_resource_limit(tmp_path, monkeypatch):
     assert caught.value.reason == "resource-limit"


+@pytest.mark.parametrize("head", ["q_aggregate_00", "q_filter_00"])
+@pytest.mark.parametrize("size", [1, 9000])
+def test_filter_shape_precedes_join_work(tmp_path, monkeypatch, head, size):
+    from tools import measure_prepared_derivations as corpus
+
+    model = corpus.model_document([head])
+    clause = next(fact for fact in model["fact_types"] if fact["id"] == head)["derivation_rule"]
+    if head == "q_aggregate_00":
+        clause["aggregate"].pop("domain")
+    clause["body"].append(corpus.atom("archive_01", id="$i"))
+    clause["where"] = [{"left": "$i", "operator": "=", "right": "n01"}]
+    document = corpus.population_document(6200)
+    document["facts"]["archive_01"] = [
+        {"id": f"foo-{index:05d}"} for index in range(size)
+    ]
+    model_path = tmp_path / "model.orm.json"
+    population_path = tmp_path / "base.pop.json"
+    model_path.write_bytes(corpus.encoded(model))
+    population_path.write_bytes(corpus.encoded(document))
+    tool = _stub(tmp_path)
+    monkeypatch.setitem(derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=tool))
+    with api.prepare_derivations(model_path, population_path, backend="souffle") as snapshot:
+        heads, base = snapshot._selection((head,))
+        plan = derivation_backends.build_plan(
+            snapshot._model, snapshot._index, snapshot._dependencies, heads, base, "souffle"
+        )
+        with pytest.raises(derivation_backends.BackendRefused) as caught:
+            prepare_bundle(dict(snapshot._documents), plan)
+        assert caught.value.reason == "unsupported-feature"
+        assert snapshot.evaluate_result(fact_types=[head])["reason"] == "unsupported-feature"
+        # Supported filters on the same join still reach the work bound.
+        if head == "q_aggregate_00":
+            clause["where"] = [{"left": "$n", "operator": ">=", "right": 0}]
+        else:
+            clause["where"] = [{
+                "left": {"fn": "add", "args": ["$v", 1]},
+                "operator": ">=", "right": 1,
+            }]
+        model_path.write_bytes(corpus.encoded(model))
+        with api.prepare_derivations(model_path, population_path, backend="souffle") as valid:
+            heads, base = valid._selection((head,))
+            supported = derivation_backends.build_plan(
+                valid._model, valid._index, valid._dependencies, heads, base, "souffle"
+            )
+            if size == 1:
+                bundle = prepare_bundle(dict(valid._documents), supported)
+                bundle.close()
+            else:
+                with pytest.raises(derivation_backends.BackendRefused) as limit:
+                    prepare_bundle(dict(valid._documents), supported)
+                assert limit.value.reason == "resource-limit"
+
+
+def test_selected_clause_kinds_are_source_bound(tmp_path, monkeypatch):
+    from tools import measure_prepared_derivations as corpus
+
+    model = tmp_path / "model.orm.json"
+    population = tmp_path / "base.pop.json"
+    model.write_bytes(corpus.encoded(corpus.model_document(["q_filter_00", "q_recursive_00"])))
+    population.write_bytes(corpus.encoded(corpus.population_document(200)))
+    monkeypatch.setitem(
+        derivation_backends._REGISTERED, "souffle", SouffleAdapter(executable=_stub(tmp_path))
+    )
+    with api.prepare_derivations(model, population, backend="souffle") as snapshot:
+        for head in ("q_filter_00", "q_recursive_00"):
+            heads, base = snapshot._selection((head,))
+            plan = derivation_backends.build_plan(
+                snapshot._model, snapshot._index, snapshot._dependencies, heads, base, "souffle"
+            )
+            component = plan.components[0]
+            clause = component.clauses[0]
+            forged = replace(clause, kinds=("positive",))
+            changed = replace(plan, components=(
+                replace(component, clauses=(forged, *component.clauses[1:])),
+            ))
+            with pytest.raises(derivation_backends.BackendRefused) as caught:
+                prepare_bundle(dict(snapshot._documents), changed)
+            assert caught.value.reason == "malformed-result"
+
+
 def test_unsupported_operation_precedes_excessive_work(tmp_path, monkeypatch):
     from tools import measure_prepared_derivations as corpus
```
