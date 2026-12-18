# Phase 7 · repair delta

Changes to source, benchmark, tests and reference since b42fb5cc917f1205854240b3d856713e67b839ec. The full independent patch digest is dabc74cee3189f6d0b2a490cb18011940544f793fe19b3e512cd677b4211db9e. The separate phase review approved. Its follow-up ledger is [here](reviews/phase-7-r1/FINDINGS.md). Integrated registration and parity remain under #443.

# Independent review of phase 7

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Tighter typed filters | yes | hardening | deferred | — | The [prepared controls](reviews/phase-7-r1/comparison-probes.txt) on beast-3 show Python returns False for a False row filtered by flag less than true. DuckDB refuses unsupported-feature. Boolean equality returned True through both. Ordered Boolean filters are outside the admitted Integer comparison and Boolean equality subset. Accept this explicit restriction under F2. The integration maintainer owns any expansion before public registration under #443. The predicted Decimal versus Rational case failed original model validation in both routes. Same-type Decimal equality returned 0.5 through both. |
| 2 | Repeated requested-head checks | yes | hardening | deferred | — | Review of the three sites shows request construction and validation on both sides of a process boundary. Preserve independent checks. The integration maintainer should consider a shared predicate when reconciling writers under #443. The malformed payload tests passed. |
| 3 | Mismatched projection types | yes | hardening | rejected | — | [Independent private probes](../evidence/phase-7/repair/probes.txt) refused malformed projections on both empty and populated inputs. This is the required F2 behavior. No valid supported counterexample was reported. |

The reviewer approved by static inspection. Probes followed review and used only temporary test registration. The measurement ledgers are summarized in the reviewed results. The patch contains implementation, tests, inventory and written evidence. Raw logs and samples remain separately bound.

## Application changes

```diff
diff --git a/docs/reference/duckdb-derivations.md b/docs/reference/duckdb-derivations.md
index a88d1677..588d2842 100644
--- a/docs/reference/duckdb-derivations.md
+++ b/docs/reference/duckdb-derivations.md
@@ -18,6 +18,9 @@ The reference 10,000-row domain and extended numeric contribution limits
 produce typed unavailable results. Both limits count joined bindings before
 deduplication, including distinct proof paths. The aggregate runs before its
 where filter. A post-aggregate filter may use only group and result variables.
+Projection, aggregate operand and comparison types are checked against bound
+roles before SQL runs, including when the source is empty. A malformed private
+role map receives an unsupported-feature refusal.
 Candidate joins are counted before SQL DISTINCT, so repeated proofs consume
 work even when they collapse. For nonaggregate typed terms, ordered filters run
 before the candidate count. The worker reads candidates in bounded batches and
@@ -64,8 +67,13 @@ SQL uses generated identifiers and bound constants. The worker has one thread,
 a 256 MB DuckDB memory limit, zero spill, and disabled external access and
 automatic extensions. Requests have a five-second deadline, a separate one-second
 cleanup allowance, bounded intermediate work and bounded result transfer. The
-caller’s row limit reaches the worker, which reads one extra row per head to
-detect overflow. The private session never binds or writes a caller database.
+caller’s row limit reaches the worker. For prepared DuckDB requests, it
+collects requested heads in caller order after all dependency work, reads at
+most one extra row against the remaining batch limit, and sends no rows for
+unrequested or overflowing heads. A validated overflow marker preserves the
+output-limit status; intermediate proofs still count toward the work limit.
+Direct private Plans without a requested order retain their legacy bounded
+row prefixes. The private session never binds or writes a caller database.
 The separate read-only check.duckdb constraint path is unchanged.

 C3 admits one binary linear transitive closure over a covered, asserted
diff --git a/src/gnd/derivation_backend_duckdb.py b/src/gnd/derivation_backend_duckdb.py
index 4253169b..efb10855 100644
--- a/src/gnd/derivation_backend_duckdb.py
+++ b/src/gnd/derivation_backend_duckdb.py
@@ -120,23 +120,49 @@ class DuckDBAdapter:
         """Validate every selected clause before any candidate SQL executes."""
         from gnd.derivation_backend_duckdb_recursive import qualified_shape

-        candidate = object.__new__(_Session)
-        candidate.roles = {
-            name: (f"b{index}", relation.roles)
-            for index, (name, relation) in enumerate(plan.base.items())
-            if name not in plan.heads and relation.covered
-            and isinstance(relation.roles, tuple) and relation.roles
-            and all(primitive in STORED_TYPES for _, primitive in relation.roles)
-        }
-        float_heads = {
-            name for name in plan.heads
-            if any(primitive == "Float" for _role, primitive in plan.roles[name])
-        }
         try:
+            if plan.requested is not None:
+                component_heads = tuple(
+                    head for component in plan.components for head in component.heads
+                )
+                if (len(set(plan.heads)) != len(plan.heads)
+                        or len(component_heads) != len(plan.heads)
+                        or set(component_heads) != set(plan.heads)):
+                    return False
+            if not isinstance(plan.roles, dict) or any(
+                name not in plan.roles
+                or not isinstance(plan.roles[name], tuple)
+                or not plan.roles[name]
+                or any(
+                    not isinstance(role, tuple) or len(role) != 2
+                    or type(role[0]) is not str or type(role[1]) is not str
+                    or role[1] not in _TYPES
+                    for role in plan.roles[name]
+                )
+                or len({role[0] for role in plan.roles[name]}) != len(plan.roles[name])
+                for name in plan.heads
+            ):
+                return False
+            candidate = object.__new__(_Session)
+            candidate.roles = {
+                name: (f"b{index}", relation.roles)
+                for index, (name, relation) in enumerate(plan.base.items())
+                if name not in plan.heads and relation.covered
+                and isinstance(relation.roles, tuple) and relation.roles
+                and all(primitive in STORED_TYPES for _, primitive in relation.roles)
+            }
+            float_heads = {
+                name for name in plan.heads
+                if any(primitive == "Float" for _role, primitive in plan.roles[name])
+            }
             for component in plan.components:
                 if len(component.heads) != 1 or not component.clauses:
                     return False
                 head = component.heads[0]
+                if plan.requested is not None and any(
+                    clause.head != head for clause in component.clauses
+                ):
+                    return False
                 roles = plan.roles[head]
                 if not roles or any(primitive not in _TYPES for _, primitive in roles):
                     return False
@@ -332,7 +358,9 @@ class _Session:
                 rule, head_roles, variables, variable_types, predicates,
                 parameters, sources,
             )
-        if (any(isinstance(term, dict) for term in rule.get("head", {}).values())
+        if not isinstance(rule.get("head"), dict):
+            _refuse("unsupported-feature")
+        if (any(isinstance(term, dict) for term in rule["head"].values())
                 or any(isinstance(item.get(side), dict)
                        or type(item.get(side)) is bool
                        or variable_types.get(_variable(item.get(side)))
@@ -405,6 +433,38 @@ class _Session:
         count_parameters = tuple(parameters[:-projection_count]) if projection_count else tuple(parameters)
         return _Query(raw, query_parameters, count, count_parameters)

+    @staticmethod
+    def _check_typed_projection(rule, head_roles, variable_types,
+                                *, average_integer_result=None):
+        for role, primitive in head_roles:
+            term = rule["head"][role]
+            analysis = analyze_term(term, variable_types)
+            legacy_average = (
+                average_integer_result is not None
+                and term == "$" + average_integer_result
+                and primitive in {"Integer", "Rational"}
+            )
+            if analysis.issue is not None or (
+                analysis.primitive != primitive and not legacy_average
+            ):
+                _refuse("unsupported-feature")
+
+    @staticmethod
+    def _check_typed_comparisons(rule, variable_types):
+        for comparison in rule.get("where", ()):
+            primitives = []
+            for side in ("left", "right"):
+                analysis = analyze_term(comparison[side], variable_types)
+                if analysis.issue is not None or analysis.primitive is None:
+                    _refuse("unsupported-feature")
+                primitives.append(analysis.primitive)
+            pair = set(primitives)
+            if ("Float" in pair
+                    or len(pair) > 1 and not pair <= {"Integer", "Number"}
+                    or pair & {"Boolean", "String"}
+                    and comparison["operator"] not in {"=", "!="}):
+                _refuse("unsupported-feature")
+
     def _compile_terms(self, rule, head_roles, variables, variable_types,
                        predicates, parameters, sources):
         if not allowed_projection(rule, head_roles):
@@ -419,20 +479,8 @@ class _Session:
         )
         if not used <= set(variables):
             _refuse("unsupported-feature")
-        for comparison in rule.get("where", ()):
-            primitives = []
-            for side in ("left", "right"):
-                analysis = analyze_term(comparison[side], variable_types)
-                if analysis.issue is not None or analysis.primitive is None:
-                    _refuse("unsupported-feature")
-                primitives.append(analysis.primitive)
-            if ("Float" in primitives
-                    or "Boolean" in primitives and primitives != ["Boolean", "Boolean"]
-                    or "String" in primitives and (
-                        primitives != ["String", "String"]
-                        or comparison["operator"] not in {"=", "!="}
-                    )):
-                _refuse("unsupported-feature")
+        self._check_typed_projection(rule, head_roles, variable_types)
+        self._check_typed_comparisons(rule, variable_types)
         # Only direct, typed comparisons enter this SQL prefix. Integer,
         # Boolean and binary String comparisons are total here. Canonical
         # exact equality is total for short operands: each cross product has
@@ -580,6 +628,23 @@ class _Session:
                for side in ("left", "right")
                for name in term_variables(comparison[side])):
             _refuse("unsupported-feature")
+        function = aggregate["fn"]
+        value_type = variable_types[value]
+        if function != "count" and value_type not in {"Integer", "Decimal", "Rational"}:
+            _refuse("unsupported-feature")
+        result_type = (
+            "Integer" if function == "count" else
+            "Number" if function == "avg" and value_type == "Integer" else
+            "Rational" if function == "avg" else value_type
+        )
+        post_types = {**{name: variable_types[name] for name in group},
+                      result: result_type}
+        self._check_typed_projection(
+            rule, head_roles, post_types,
+            average_integer_result=result if function == "avg"
+            and value_type == "Integer" else None,
+        )
+        self._check_typed_comparisons(rule, post_types)
         names = tuple(dict.fromkeys((*group, *over, value)))
         select = ", ".join(f"{variables[name]} AS {_column(index)}"
                            for index, name in enumerate(names))
@@ -683,9 +748,30 @@ class _Session:
                 _refuse("malformed-result")
         return [list(row) for row in rows]

+    def _collect_requested(self, table, roles, remaining):
+        rows = self.connection.execute(
+            f"SELECT DISTINCT * FROM {table} LIMIT {remaining + 1}"
+        ).fetchmany(remaining + 1)
+        if len(rows) > remaining:
+            return [], True
+        for row in rows:
+            if len(row) != len(roles) or any(
+                not _cell(value, primitive)
+                for value, (_role, primitive) in zip(row, roles, strict=True)
+            ):
+                _refuse("malformed-result")
+        return [list(row) for row in rows], False
+
     def run(self, plan, max_rows):
         if type(max_rows) is not int or max_rows < 0 or max_rows > 10_000:
             _refuse("resource-limit")
+        requested = plan.requested
+        if requested is not None and (
+            type(requested) is not tuple or not requested
+            or any(type(head) is not str or head not in plan.heads for head in requested)
+            or len(set(requested)) != len(requested)
+        ):
+            _refuse("unsupported-feature")
         if not DuckDBAdapter().supports_plan(plan):
             _refuse("unsupported-feature")
         produced = {}
@@ -720,7 +806,8 @@ class _Session:
             failed_dependency = next((name for name in dependencies if name in unavailable), None)
             if failed_dependency is not None:
                 unavailable[head] = unavailable[failed_dependency]
-                produced[head] = []
+                if requested is None:
+                    produced[head] = []
                 continue
             if any("recursive" in clause.kinds for clause in component.clauses):
                 from gnd.derivation_backend_duckdb_recursive import execute_recursive
@@ -729,7 +816,8 @@ class _Session:
                     self, component, roles, work, _TYPES, _column
                 )
                 self._derived_tables.append((head, table))
-                produced[head] = self._collect_head(table, roles, max_rows, produced)
+                if requested is None:
+                    produced[head] = self._collect_head(table, roles, max_rows, produced)
                 continue
             queries = [self._compile_clause(clause, roles) for clause in component.clauses]
             if any(isinstance(query, (_AggregateQuery, _TermQuery)) for query in queries) and (
@@ -766,7 +854,8 @@ class _Session:
                     work += count
                 if failure is not None:
                     unavailable[head] = failure
-                    produced[head] = []
+                    if requested is None:
+                        produced[head] = []
                     continue
                 self.connection.execute(f"CREATE TEMP TABLE {table} ({fields})")
                 self.roles[head] = (table, roles)
@@ -788,6 +877,28 @@ class _Session:
                 self.connection.execute(
                     f"INSERT INTO {table} SELECT DISTINCT * FROM ({union})", params
                 )
-            produced[head] = self._collect_head(table, roles, max_rows, produced)
+            if requested is None:
+                produced[head] = self._collect_head(table, roles, max_rows, produced)
+        if requested is not None:
+            remaining = max_rows
+            used_cells = 0
+            overflow = []
+            for head in requested:
+                if head in unavailable:
+                    produced[head] = []
+                    continue
+                table, roles = self.roles[head]
+                rows, exceeded = self._collect_requested(table, roles, remaining)
+                if exceeded:
+                    overflow.append(head)
+                else:
+                    used_cells += len(rows) * len(roles)
+                    if used_cells > MAX_RETURNED_CELLS:
+                        _refuse("resource-limit")
+                    remaining -= len(rows)
+                produced[head] = rows
+            return {"relations": produced, "intermediate_rows": work,
+                    "unavailable": {head: unavailable[head] for head in requested
+                                    if head in unavailable}, "overflow": overflow}
         return {"relations": produced, "intermediate_rows": work,
                 "unavailable": unavailable}
diff --git a/src/gnd/derivation_backends.py b/src/gnd/derivation_backends.py
index e5002186..f531defe 100644
--- a/src/gnd/derivation_backends.py
+++ b/src/gnd/derivation_backends.py
@@ -55,6 +55,7 @@ class Plan:
     components: tuple[Component, ...]
     roles: dict[str, tuple[tuple[str, str | None], ...]]
     base: dict[str, _TypedRelation]
+    requested: tuple[str, ...] | None = None


 class PythonAdapter:
@@ -175,12 +176,25 @@ def validate_output(payload: Any, plan: Plan, backend: str) -> dict[str, _TypedR

     if not isinstance(payload, dict):
         malformed()
+    requested = plan.requested if backend == "duckdb" else None
+    if requested is not None and (
+        type(requested) is not tuple or not requested
+        or any(type(head) is not str or head not in plan.heads for head in requested)
+        or len(set(requested)) != len(requested)
+    ):
+        malformed()
+    heads = requested if requested is not None else plan.heads
     extended = backend == "duckdb" and "unavailable" in payload
+    expected_keys = {"relations", "intermediate_rows"}
+    if extended:
+        expected_keys.add("unavailable")
+    if requested is not None:
+        expected_keys.update(("unavailable", "overflow"))
+    if set(payload) != expected_keys:
+        malformed()
     if extended:
-        if set(payload) != {"relations", "intermediate_rows", "unavailable"}:
-            malformed()
         unavailable = payload["unavailable"]
-        if not isinstance(unavailable, dict) or not set(unavailable) <= set(plan.heads):
+        if not isinstance(unavailable, dict) or not set(unavailable) <= set(heads):
             malformed()
         from gnd.extensions import RelationUnavailable, _ExactExtensions

@@ -193,7 +207,11 @@ def validate_output(payload: Any, plan: Plan, backend: str) -> dict[str, _TypedR
         if any(type(reason) is not str or reason not in valid_reasons
                for reason in unavailable.values()):
             malformed()
-    elif set(payload) != {"relations", "intermediate_rows"}:
+    overflow = payload["overflow"] if requested is not None else []
+    if (type(overflow) is not list
+            or any(type(head) is not str for head in overflow)
+            or tuple(overflow) != tuple(head for head in heads if head in overflow)
+            or (extended and set(overflow) & set(unavailable))):
         malformed()
     work = payload["intermediate_rows"]
     if type(work) is not int or work < 0:
@@ -201,11 +219,11 @@ def validate_output(payload: Any, plan: Plan, backend: str) -> dict[str, _TypedR
     if work > MAX_INTERMEDIATE_ROWS:
         raise BackendRefused(backend, "resource-limit")
     supplied = payload["relations"]
-    if not isinstance(supplied, dict) or set(supplied) != set(plan.heads):
+    if not isinstance(supplied, dict) or set(supplied) != set(heads):
         malformed()
     result = {}
     cells = 0
-    for head in plan.heads:
+    for head in heads:
         rows = supplied[head]
         if not isinstance(rows, list):
             malformed()
@@ -237,12 +255,15 @@ def validate_output(payload: Any, plan: Plan, backend: str) -> dict[str, _TypedR
                 malformed()
             seen.add(token)
             accepted.append(tuple(row))
-        if extended and head in unavailable and accepted:
+        if (extended and head in unavailable and accepted) or (head in overflow and accepted):
             malformed()
         result[head] = _TypedRelation(head, expected, tuple(accepted))
     if extended:
-        return _ExactExtensions(result, unavailable={
+        output = _ExactExtensions(result, unavailable={
             head: RelationUnavailable(head, reason, {})
             for head, reason in unavailable.items()
         })
+        if requested is not None:
+            output.overflow = frozenset(overflow)
+        return output
     return result
diff --git a/src/gnd/prepared_derivations.py b/src/gnd/prepared_derivations.py
index 74216b71..056dab57 100644
--- a/src/gnd/prepared_derivations.py
+++ b/src/gnd/prepared_derivations.py
@@ -4,6 +4,7 @@ from __future__ import annotations

 import copy
 import os
+from dataclasses import replace
 from pathlib import Path
 from threading import Lock

@@ -27,11 +28,13 @@ from gnd.redaction import RedactionPolicy

 def run_backend(adapter, model, index, dependencies, heads, base, documents,
                 backend: str, calculator, *, session=None, snapshot_base=None,
-                max_rows=1000):
+                max_rows=1000, requested=None):
     """Execute the selected adapter after its applicable preflight checks."""
     if isinstance(adapter, PythonAdapter):
         return adapter.execute(model, base, heads, calculator)
     plan = build_plan(model, index, dependencies, heads, base, backend)
+    if session is not None and backend == "duckdb" and requested is not None:
+        plan = replace(plan, requested=tuple(requested))
     check_support(adapter, plan, backend)
     check_compile_budget(plan, backend)
     if session is not None:
@@ -175,11 +178,13 @@ class PreparedDerivations:
                 heads, base, self._documents, self._backend,
                 _calculate_prepared_relations, session=self._session,
                 snapshot_base=self._snapshot_base, max_rows=max_rows,
+                requested=selection,
             )
             unavailable = {head: failure
                            for head, failure in getattr(relations, "unavailable", {}).items()
                            if head not in self._affected}
             possible = getattr(relations, "possible", {})
+        overflow = getattr(relations, "overflow", frozenset())
         remaining = max_rows
         results = []
         for key in requested:
@@ -192,7 +197,7 @@ class PreparedDerivations:
                     item["reason"] = "opaque-value"
                 elif (relation := relations.get(key)) is None:
                     item["reason"] = "missing-relation"
-                elif len(relation.rows) > remaining:
+                elif key in overflow or len(relation.rows) > remaining:
                     item["status"] = "output-limit"
                 else:
                     roles = tuple(role for role, _primitive in relation.roles)
diff --git a/tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json b/tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json
new file mode 100644
index 00000000..5580c44b
--- /dev/null
+++ b/tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json
@@ -0,0 +1,66 @@
+{
+ "schema_version": 1,
+ "reason": "Check typed operands, verify requested component coverage and validate DuckDB output metadata in request order.",
+ "predecessor": "tests/fixtures/derivation_backends/duckdb/phase-6/dynamic-query-successor.json",
+ "predecessor_sha256": "527a8fd574269a9225fddb859b4247dc31fae884615b8ff99e48e0b549318ebd",
+ "removed": [
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "_compile_terms",
+   "comparison[side]",
+   1
+  ]
+ ],
+ "added": [
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "_check_typed_comparisons",
+   "comparison[side]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "_check_typed_projection",
+   "rule['head'][role]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "_compile_aggregate",
+   "variable_types[name]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "_compile_aggregate",
+   "variable_types[value]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "run",
+   "self.roles[head]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "run",
+   "unavailable[head]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_duckdb.py",
+   "supports_plan",
+   "plan.roles[name]",
+   5
+  ],
+  [
+   "src/gnd/derivation_backends.py",
+   "Plan",
+   "tuple[str, ...]",
+   1
+  ]
+ ],
+ "result_distinct_rows": 10038,
+ "result_occurrences": 12438
+}
diff --git a/tests/support/pyrel_application_successors.py b/tests/support/pyrel_application_successors.py
index 50229ef3..7a6a845f 100644
--- a/tests/support/pyrel_application_successors.py
+++ b/tests/support/pyrel_application_successors.py
@@ -247,6 +247,7 @@ DYNAMIC_SUCCESSORS = [
     ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-4/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-5/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-6/dynamic-query-successor.json',
+    ROOT / 'tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json',
 ]


diff --git a/tests/test_duckdb_derivations.py b/tests/test_duckdb_derivations.py
index 82f2c717..be3838b5 100644
--- a/tests/test_duckdb_derivations.py
+++ b/tests/test_duckdb_derivations.py
@@ -2306,6 +2306,31 @@ def test_c2_native_terms_unavailability_and_wire():
     )


+@pytest.mark.derivation_oracle
+def test_f3_requested_component_coverage():
+    base = {"pair": _relation("pair", (("a", "b"),))}
+    clause = _clause("h", 0, (_atom("pair", left="$x", right="$y"),))
+    component = _component("h", clause)
+    valid = Plan(("h",), (component,), {"h": ROLES}, base, requested=("h",))
+    missing = replace(valid, components=())
+    duplicate = replace(valid, components=(component, component))
+    wrong_clause = replace(valid, components=(
+        _component("h", replace(clause, head="other")),
+    ))
+    adapter = DuckDBAdapter()
+    session = adapter.prepare(base, {"h"})
+    try:
+        for plan in (missing, duplicate, wrong_clause):
+            assert not adapter.supports_plan(plan)
+            with pytest.raises(BackendRefused) as error:
+                session.run(plan, 1000)
+            assert error.value.reason == "unsupported-feature"
+        assert adapter.supports_plan(valid)
+        assert session.run(valid, 1000)["relations"] == {"h": [["a", "b"]]}
+    finally:
+        session.close()
+
+
 def test_exact_primitive_preflight_requires_adapter_opt_in():
     from tests.support.derivation_backend_spy import SpyAdapter

@@ -3086,6 +3111,370 @@ def test_f4_validator_work_and_cell_boundaries(monkeypatch):
         assert error.value.reason == "resource-limit"


+@pytest.mark.derivation_oracle
+@pytest.mark.parametrize("aggregate", [False, True])
+@pytest.mark.parametrize("limit", [1000, 10000])
+def test_f1_unrequested_six_column_dependencies_do_not_consume_return_budget(
+    tmp_path, monkeypatch, aggregate, limit
+):
+    """Both round-nine one-row public reproductions retain their work charge."""
+    model, population = _proof_documents(tmp_path, 0)
+    document = json.loads(model.read_text())
+    document["object_types"] = [
+        {"id": "integer", "name": "Integer", "kind": "value", "primitive": "Integer"}
+    ]
+    columns = "abcdef"
+
+    def roles(names):
+        return [{"object_type": "integer", "role_name": name} for name in names]
+
+    def fact(name, names, rule=None):
+        result = {
+            "id": name,
+            "reading": " ".join("{Integer}" for _ in names) + f" is {name}",
+            "roles": roles(names),
+        }
+        if rule is not None:
+            result.update(derivation="derived", derivation_rule=rule)
+        return result
+
+    def copy(source):
+        return {
+            "body": [_atom(source, **{name: f"${name}" for name in columns})],
+            "head": {name: f"${name}" for name in columns},
+        }
+
+    if aggregate:
+        answer_rule = {
+            "body": [_atom("second", **{name: f"${name}" for name in columns})],
+            "aggregate": {
+                "fn": "count", "of": "$a", "over": ["$a"], "as": "$count",
+            },
+            "head": {"b": "$b", "a": "$count"},
+        }
+        expected_rows = [{"b": 1, "a": 20000}]
+    else:
+        answer_rule = {
+            "body": [_atom("second", **{name: f"${name}" for name in columns})],
+            "where": [{"left": "$a", "operator": "=", "right": 1}],
+            "head": {"a": "$a"},
+        }
+        expected_rows = [{"a": 1}]
+    document["fact_types"] = [
+        fact("source", columns),
+        fact("first", columns, copy("source")),
+        fact("second", columns, copy("first")),
+        fact("single", "ba" if aggregate else "a", answer_rule),
+    ]
+    model.write_text(json.dumps(document))
+    rows = [
+        {name: (1 if aggregate and name == "b" else index) for name in columns}
+        for index in range(20000)
+    ]
+    population.write_text(json.dumps({
+        "population": {"model": model.name, "source": "fixture", "covers": ["source"]},
+        "facts": {"source": rows},
+    }))
+    expected = [{"fact_type": "single", "status": "complete", "rows": expected_rows}]
+    with api.prepare_derivations(model, population) as reference:
+        assert reference.evaluate(fact_types=["single"], max_rows=limit) == expected
+    monkeypatch.setitem(_REGISTERED, "duckdb", DuckDBAdapter())
+    with api.prepare_derivations(model, population, backend="duckdb") as native:
+        assert native.evaluate(fact_types=["single"], max_rows=limit) == expected
+        for order in (["first", "single"], ["single", "first"]):
+            batch = native.evaluate(fact_types=order, max_rows=limit)
+            by_name = {item["fact_type"]: item for item in batch}
+            assert [item["fact_type"] for item in batch] == order
+            assert by_name["first"] == {"fact_type": "first", "status": "output-limit"}
+            assert by_name["single"] == expected[0]
+
+
+@pytest.mark.derivation_oracle
+def test_f1_requested_order_cumulative_limit_and_legacy_private_prefix(monkeypatch):
+    roles = (("n", "Integer"),)
+    base = {"number": _TypedRelation("number", roles, ((0,), (1,), (2,)))}
+    wide_rule = {"body": [_atom("number", n="$n")], "head": {"n": "$n"}}
+    narrow_rule = {
+        "body": [_atom("wide", n="$n")],
+        "where": [{"left": "$n", "operator": "<", "right": 2}],
+        "head": {"n": "$n"},
+    }
+    components = (
+        Component(("wide",), (Clause("wide", 0, ("positive",), wide_rule, wide_rule),)),
+        Component(("narrow",), (Clause(
+            "narrow", 0, ("positive", "filter"), narrow_rule, narrow_rule
+        ),)),
+    )
+    plan = Plan(("wide", "narrow"), components, {"wide": roles, "narrow": roles}, base)
+    session = DuckDBAdapter().prepare(base, {"wide", "narrow"})
+    try:
+        legacy = session.run(plan, 2)
+        assert {tuple(row) for row in legacy["relations"]["wide"]} == {
+            (0,), (1,), (2,),
+        }
+        assert {tuple(row) for row in legacy["relations"]["narrow"]} == {
+            (0,), (1,),
+        }
+        assert "overflow" not in legacy
+        session.reset()
+        for requested, limit, rows, overflow in (
+            (("narrow", "wide"), 2, {"narrow": [[0], [1]], "wide": []}, ["wide"]),
+            (("wide", "narrow"), 2, {"wide": [], "narrow": [[0], [1]]}, ["wide"]),
+            (("narrow",), 2, {"narrow": [[0], [1]]}, []),
+            (("wide",), 0, {"wide": []}, ["wide"]),
+            (("wide",), 3, {"wide": [[0], [1], [2]]}, []),
+            (("wide",), 2, {"wide": []}, ["wide"]),
+        ):
+            selected = replace(plan, requested=requested)
+            payload = session.run(selected, limit)
+            assert payload["intermediate_rows"] == 5
+            assert {
+                head: {tuple(row) for row in group}
+                for head, group in payload["relations"].items()
+            } == {
+                head: {tuple(row) for row in group} for head, group in rows.items()
+            }
+            assert payload["overflow"] == overflow
+            decoded = validate_output(payload, selected, "duckdb")
+            assert decoded.overflow == frozenset(overflow)
+            session.reset()
+        import gnd.derivation_backend_duckdb as engine
+
+        monkeypatch.setattr(engine, "MAX_RETURNED_CELLS", 1)
+        with pytest.raises(BackendRefused) as error:
+            session.run(replace(plan, requested=("narrow",)), 2)
+        assert error.value.reason == "resource-limit"
+    finally:
+        session.close()
+
+
+@pytest.mark.derivation_oracle
+def test_f1_recursive_dependency_is_not_collected_and_overflow_has_no_prefix():
+    base = {
+        "edge": _relation("edge", (("a", "b"), ("b", "c"))),
+        "blocked": _relation("blocked", ()),
+    }
+    plan = replace(_closure_plan(base, higher=True), requested=("visible",))
+    session = DuckDBAdapter().prepare(base, {"reach", "visible"})
+    try:
+        for limit, rows, overflow in (
+            (0, [], ["visible"]),
+            (2, [], ["visible"]),
+            (3, [["a", "b"], ["b", "c"], ["a", "c"]], []),
+        ):
+            payload = session.run(plan, limit)
+            assert set(payload["relations"]) == {"visible"}
+            assert payload["overflow"] == overflow
+            assert {tuple(row) for row in payload["relations"]["visible"]} == {
+                tuple(row) for row in rows
+            }
+            assert validate_output(payload, plan, "duckdb").overflow == frozenset(overflow)
+            session.reset()
+    finally:
+        session.close()
+
+@pytest.mark.derivation_oracle
+def test_f1_empty_requested_head_at_zero_limit_is_complete():
+    roles = (("n", "Integer"),)
+    base = {"number": _TypedRelation("number", roles, ())}
+    rule = {"body": [_atom("number", n="$n")], "head": {"n": "$n"}}
+    plan = replace(_numeric_case(base, "answer", roles, rule,
+                                 kind=("positive",)), requested=("answer",))
+    session = DuckDBAdapter().prepare(base, {"answer"})
+    try:
+        payload = session.run(plan, 0)
+        assert payload["relations"] == {"answer": []}
+        assert payload["overflow"] == []
+        assert payload["unavailable"] == {}
+        decoded = validate_output(payload, plan, "duckdb")
+        assert decoded["answer"].rows == ()
+        assert decoded.overflow == frozenset()
+    finally:
+        session.close()
+
+
+def test_f1_requested_wire_rejects_forged_rows_and_metadata():
+    roles = (("n", "Integer"),)
+    plan = Plan(("wide", "narrow"), (), {"wide": roles, "narrow": roles}, {},
+                requested=("narrow", "wide"))
+    valid = {
+        "relations": {"narrow": [[0]], "wide": []},
+        "intermediate_rows": 1,
+        "unavailable": {},
+        "overflow": ["wide"],
+    }
+    decoded = validate_output(valid, plan, "duckdb")
+    assert decoded["narrow"].rows == ((0,),)
+    assert decoded.overflow == frozenset({"wide"})
+    both = {**valid, "relations": {"narrow": [], "wide": []},
+            "overflow": ["narrow", "wide"]}
+    assert validate_output(both, plan, "duckdb").overflow == frozenset(
+        {"narrow", "wide"}
+    )
+    unavailable = {
+        **valid,
+        "relations": {"narrow": [], "wide": []},
+        "unavailable": {"narrow": "term:div-zero"},
+    }
+    decoded = validate_output(unavailable, plan, "duckdb")
+    assert decoded.unavailable["narrow"].reason == "term:div-zero"
+    assert decoded.overflow == frozenset({"wide"})
+    malformed = [
+        {**valid, "relations": {"narrow": [[0]], "wide": [[1]]}},
+        {**valid, "relations": {"narrow": [[0]], "wide": [], "extra": []}},
+        {**valid, "relations": {"narrow": [[0]]}},
+        {**valid, "overflow": ["wide", "wide"]},
+        {**valid, "overflow": ["extra"]},
+        {**valid, "overflow": ["wide", "narrow"]},
+        {**valid, "relations": {"narrow": [], "wide": []},
+         "overflow": ["wide", "narrow"]},
+        {**valid, "overflow": "wide"},
+        {**valid, "unavailable": {"wide": "term:div-zero"}},
+        {**valid, "unavailable": {"extra": "term:div-zero"}},
+        {**valid, "unavailable": {"narrow": "term:div-zero"}},
+        {key: value for key, value in valid.items() if key != "overflow"},
+    ]
+    for payload in malformed:
+        with pytest.raises(BackendRefused) as error:
+            validate_output(payload, plan, "duckdb")
+        assert error.value.reason == "malformed-result"
+    with pytest.raises(BackendRefused) as error:
+        validate_output(valid, replace(plan, requested=None), "duckdb")
+    assert error.value.reason == "malformed-result"
+
+
+@pytest.mark.derivation_oracle
+@pytest.mark.parametrize(("rows", "counts"), [
+    ((), ()),
+    ((("a", "b"),), (("a", 1),)),
+    ((("a", "b"), ("a", "c"), ("d", "c")), (("a", 2), ("d", 1))),
+])
+def test_f2_static_admission_on_empty_and_populated_sources(rows, counts):
+    base = {"src": _relation("src", rows)}
+    adapter = DuckDBAdapter()
+    count = {"fn": "count", "of": "$y", "over": ["$y"], "as": "$z"}
+    cases = (
+        ("sum-string", "sum", {"g": "$x", "n": "$z"}, (), None),
+        ("min-string", "min", {"g": "$x", "n": "$z"}, (), None),
+        ("max-string", "max", {"g": "$x", "n": "$z"}, (), None),
+        ("avg-string", "avg", {"g": "$x", "n": "$z"}, (), None),
+        ("direct-projection", None, {"g": "$x", "n": "$y"}, (), None),
+        ("term-projection", None,
+         {"g": "$x", "n": {"fn": "add", "args": ["$y", 1]}}, (), None),
+        ("group-projection", count, {"g": "$x", "n": "$z"}, (), None),
+        ("result-projection", count, {"g": "$x", "n": "$z"}, (), None),
+        ("post-mixed-equality", count, {"g": "$x", "n": "$z"},
+         ({"left": "$z", "operator": "=", "right": "1"},), None),
+        ("post-string-order", count, {"g": "$x", "n": "$z"},
+         ({"left": "$x", "operator": "<", "right": "z"},), None),
+        ("post-string-equality", count, {"g": "$x", "n": "$z"},
+         ({"left": "$x", "operator": "=", "right": "a"},),
+         [["a", number] for group, number in counts if group == "a"]),
+        ("post-count-order", count, {"g": "$x", "n": "$z"},
+         ({"left": "$z", "operator": "<", "right": 2},),
+         [[group, number] for group, number in counts if number < 2]),
+        ("count-string", count, {"g": "$x", "n": "$z"}, (),
+         [[group, number] for group, number in counts]),
+    )
+    for name, aggregate, head, where, expected in cases:
+        rule = {"body": [_atom("src", left="$x", right="$y")], "head": head}
+        if aggregate is not None:
+            rule["aggregate"] = {**count, "fn": aggregate} if isinstance(
+                aggregate, str
+            ) else aggregate
+        if where:
+            rule["where"] = list(where)
+        roles = (
+            (("g", "Integer"), ("n", "Integer"))
+            if name == "group-projection" else
+            (("g", "String"), ("n", "String"))
+            if name == "result-projection" else
+            (("g", "String"), ("n", "Integer"))
+        )
+        plan = _numeric_case(
+            base, "out", roles, rule,
+            kind=("positive", "aggregate") if aggregate is not None
+            else ("positive",),
+        )
+        assert adapter.supports_plan(plan) is (expected is not None), name
+        session = adapter.prepare(base, {"out"})
+        try:
+            if expected is None:
+                with pytest.raises(BackendRefused) as error:
+                    session.run(plan, 1000)
+                assert error.value.reason == "unsupported-feature", name
+            else:
+                assert session.run(plan, 1000)["relations"]["out"] == expected, name
+        finally:
+            session.close()
+
+
+@pytest.mark.derivation_oracle
+@pytest.mark.parametrize(("primitive", "values", "floor", "expected"), [
+    ("Integer", (1, 2), 1, 3),
+    ("Decimal", ("0.1", "0.2"), {"decimal": "0.1"}, "0.3"),
+    ("Rational", ("1/3", "1/6"), {"rational": "1/6"}, "1/2"),
+])
+@pytest.mark.parametrize("populated", [False, True])
+def test_f2_exact_aggregate_post_comparisons(primitive, values, floor,
+                                              expected, populated):
+    roles = (("group", "String"), ("value", primitive))
+    rows = tuple(("a", value) for value in values) if populated else ()
+    base = {"src": _TypedRelation("src", roles, rows)}
+    rule = {
+        "body": [_atom("src", group="$g", value="$v")],
+        "aggregate": {"fn": "sum", "of": "$v", "over": ["$v"], "as": "$sum"},
+        "where": [{"left": "$sum", "operator": ">=", "right": floor}],
+        "head": {"group": "$g", "total": "$sum"},
+    }
+    plan = _numeric_case(
+        base, "out", (("group", "String"), ("total", primitive)), rule
+    )
+    adapter = DuckDBAdapter()
+    assert adapter.supports_plan(plan)
+    session = adapter.prepare(base, {"out"})
+    try:
+        assert session.run(plan, 1000)["relations"]["out"] == (
+            [["a", expected]] if populated else []
+        )
+    finally:
+        session.close()
+
+
+@pytest.mark.derivation_oracle
+def test_f3_private_role_maps_refuse_before_execution():
+    base = {"src": _relation("src", (("a", "b"),))}
+    rule = {"body": [_atom("src", left="$x", right="$y")],
+            "head": {"left": "$x", "right": "$y"}}
+    valid = _numeric_case(base, "out", ROLES, rule, kind=("positive",))
+    invalid_maps = (
+        {},
+        {"out": []},
+        {"out": "left"},
+        {"out": (("left", "String"), ("right", "Bogus"))},
+        {"out": (("left", "String"), ("left", "String"))},
+        {"out": (("left", "String"), ("right",))},
+    )
+    adapter = DuckDBAdapter()
+    session = adapter.prepare(base, {"out"})
+    try:
+        for roles in invalid_maps:
+            plan = replace(valid, roles=roles)
+            assert not adapter.supports_plan(plan)
+            with pytest.raises(BackendRefused) as error:
+                session.run(plan, 1000)
+            assert error.value.reason == "unsupported-feature"
+            assert session._derived_tables == []
+        missing = Plan(("out",), (), {}, base)
+        assert not adapter.supports_plan(missing)
+        with pytest.raises(BackendRefused) as error:
+            session.run(missing, 1000)
+        assert error.value.reason == "unsupported-feature"
+        assert session.run(valid, 1000)["relations"]["out"] == [["a", "b"]]
+    finally:
+        session.close()
+
+
 @pytest.mark.derivation_oracle
 def test_benchmark():
     """Bounded benchmark smoke; full small and large runs use the separate CLI."""
```
