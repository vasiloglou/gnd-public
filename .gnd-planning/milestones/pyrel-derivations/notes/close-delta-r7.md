# Phase 6 · repair delta

Changes to source, benchmark, tests and reference since 01fbebf1ba797419d70ecb37183062af57f7ced2. The full independent patch digest is 043076d19062eb323a41171851ecd3c39a9869e7b829c978aff8b3c779a70d6c. The separate phase review approved. Its follow-up ledger is [here](reviews/phase-6-r1/FINDINGS.md). Integrated registration and parity remain under #443.

# Independent review of phase 6

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Conservative refusal of a disjoint plain join | yes | hardening | deferred | — | On beast-3 plain Integer inputs 5 and 7 for group g refused unsupported-feature. Inputs (5, 7) and (7, 8) compiled. The approved phase permits conservative refusal. The #443 integration maintainer owns wider empty-join support. |
| 2 | Asserted sibling control missing | yes | completeness | deferred | — | The supervisor added an independent check on beast-3 with a four-edge asserted chain and a separate asserted arc of the same shape. PyRel and Python returned the same ten pairs. Retain a permanent case in the #443 integration suite. |
| 3 | Missing edge metadata in benchmark | no | hardening | rejected | — | The selected edge and its fact metadata originate in the same index. The sibling control found the edge and the 200-case driver checked the timing omissions. No legal model with absent metadata was shown. |

## Application changes

```diff
diff --git a/docs/reference/pyrel-derivations.md b/docs/reference/pyrel-derivations.md
index 7a3295bd..15491732 100644
--- a/docs/reference/pyrel-derivations.md
+++ b/docs/reference/pyrel-derivations.md
@@ -27,10 +27,18 @@ a complete answer is exposed.
 | Decimal, Rational, Float, Number, Binary and computed aggregate operands | Refused by the private projection |
 | Domain counts, rounding and unproved arithmetic | Refused |

+When several body atoms bind one Integer variable, their intervals must
+intersect before arithmetic or aggregate proof. A disjoint intersection is
+conservatively refused as `unsupported-feature`, even if the join would be
+empty. Touching intervals remain eligible.
+
 The recursion clause must preserve the endpoint types and use the two declared
 role orders. Its variable names can differ from role names. A cycle terminates
-under relation set semantics. The work bound charges a finite-domain closure
-before launching an engine. Intermediate rows and returned cells each have a
+under relation set semantics. The edge must have an asserted model declaration,
+no derivation rule, and no computed head in the plan. A derived or semiderived
+copy is refused before native execution even when its base entry is empty or
+contains claimed rows. The work bound charges a finite-domain closure over the
+asserted edge before launching an engine. Intermediate rows and returned cells each have a
 100,000 limit. Encoded messages have an 8 MiB limit. Generated code has a
 separate 1 MiB limit. The total request deadline is five seconds, including
 compilation, transfer, startup, decoding and validation. Cleanup has a separate
diff --git a/src/gnd/derivation_backend_pyrel.py b/src/gnd/derivation_backend_pyrel.py
index e1ee1c8a..448f727c 100644
--- a/src/gnd/derivation_backend_pyrel.py
+++ b/src/gnd/derivation_backend_pyrel.py
@@ -132,8 +132,10 @@ def _recursive_shape(source_rule, head, *, head_roles=None, edge_roles=None) ->
     return edge


-def _recursive_edge(component, plan: Plan) -> str:
-    """Admit a single binary transitive closure over one asserted edge."""
+def _recursive_edge(
+    component, plan: Plan, facts: dict[str, dict[str, Any]],
+) -> str:
+    """Admit a single binary transitive closure over a proven asserted edge."""
     if len(component.heads) != 1 or len(component.clauses) != 2:
         _refuse("unsupported-feature")
     head = component.heads[0]
@@ -149,7 +151,11 @@ def _recursive_edge(component, plan: Plan) -> str:
     if direct is None:
         _refuse("unsupported-feature")
     edge = direct["body"][0]["fact_type"]
-    if edge not in plan.base:
+    if (edge not in plan.base or edge in plan.roles
+            or any(edge in selected.heads for selected in plan.components)
+            or edge not in facts
+            or facts[edge].get("derivation") not in (None, "asserted")
+            or "derivation_rule" in facts[edge]):
         _refuse("unsupported-feature")
     edge_roles = plan.base[edge].roles
     if (len(edge_roles) != 2
@@ -163,7 +169,9 @@ def _recursive_edge(component, plan: Plan) -> str:
     )


-def _work_bound(plan: Plan) -> tuple[int, dict[str, int]]:
+def _work_bound(
+    plan: Plan, facts: dict[str, dict[str, Any]],
+) -> tuple[int, dict[str, int]]:
     """Charge raw acyclic bindings and a finite-domain recursive closure."""
     sizes = {name: len(relation.rows) for name, relation in plan.base.items()}
     total = 0
@@ -171,7 +179,7 @@ def _work_bound(plan: Plan) -> tuple[int, dict[str, int]]:
         if len(component.heads) != 1:
             _refuse("unsupported-feature")
         if any("recursive" in clause.kinds for clause in component.clauses):
-            edge = _recursive_edge(component, plan)
+            edge = _recursive_edge(component, plan, facts)
             domain = {value for row in plan.base[edge].rows for value in row}
             head_bound = len(domain) ** 2
             charge = head_bound * max(1, len(plan.base[edge].rows))
@@ -244,6 +252,8 @@ def _prove_clause(clause, rule, plan, ranges, sizes):
                 variables[value] = (
                     max(previous[0], interval[0]), min(previous[1], interval[1])
                 ) if previous else interval
+                if variables[value][0] > variables[value][1]:
+                    _refuse("unsupported-feature")
     aggregate = rule.get("aggregate")
     if aggregate:
         if aggregate.get("domain") or not isinstance(aggregate.get("of"), str):
@@ -328,7 +338,7 @@ def compile_projection(plan: Plan, documents: dict[str, bytes], *, limits=None)
         )
         model = pyrel_rules._Model(document)
         names = pyrel_rules._Names(model)
-        bound, size_bounds = _work_bound(plan)
+        bound, size_bounds = _work_bound(plan, model.facts)
         if sum(size_bounds[head] * len(plan.roles[head]) for head in plan.heads) > MAX_RETURNED_CELLS:
             _refuse("resource-limit")
         required = set(plan.base) | set(plan.heads)
@@ -434,7 +444,7 @@ def compile_projection(plan: Plan, documents: dict[str, bytes], *, limits=None)
         lines.append("    __gnd_trace('base_staged')")
         for component in plan.components:
             recursive = any("recursive" in clause.kinds for clause in component.clauses)
-            edge = _recursive_edge(component, plan) if recursive else None
+            edge = _recursive_edge(component, plan, model.facts) if recursive else None
             head_ranges = {}
             for clause in component.clauses:
                 normalized = pyrel_rules.normalize_derivation_clauses(clause.source_rule)
diff --git a/tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json b/tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json
new file mode 100644
index 00000000..a5217984
--- /dev/null
+++ b/tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json
@@ -0,0 +1,47 @@
+{
+ "schema_version": 1,
+ "reason": "Check asserted edge provenance and signed interval intersections in the private PyRel adapter.",
+ "predecessor": "tests/fixtures/derivation_backends/pyrel/phase-5/dynamic-query-successor.json",
+ "predecessor_sha256": "49bdf86ec7fe6f50464bd0b55cbf689a2a94f2a6518ac4c4d5e98e9c0c08b2f4",
+ "removed": [],
+ "added": [
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_prove_clause",
+   "variables[value]",
+   2
+  ],
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_recursive_edge",
+   "dict[str, Any]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_recursive_edge",
+   "dict[str, dict[str, Any]]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_recursive_edge",
+   "facts[edge]",
+   2
+  ],
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_work_bound",
+   "dict[str, Any]",
+   1
+  ],
+  [
+   "src/gnd/derivation_backend_pyrel.py",
+   "_work_bound",
+   "dict[str, dict[str, Any]]",
+   1
+  ]
+ ],
+ "result_distinct_rows": 10040,
+ "result_occurrences": 12433
+}
diff --git a/tests/support/pyrel_application_successors.py b/tests/support/pyrel_application_successors.py
index a0a55e1f..57d0b0f3 100644
--- a/tests/support/pyrel_application_successors.py
+++ b/tests/support/pyrel_application_successors.py
@@ -247,6 +247,7 @@ DYNAMIC_SUCCESSORS = [
     ROOT / 'tests/fixtures/derivation_backends/pyrel/phase-3/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/pyrel/phase-4/dynamic-query-successor.json',
     ROOT / 'tests/fixtures/derivation_backends/pyrel/phase-5/dynamic-query-successor.json',
+    ROOT / 'tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json',
 ]


diff --git a/tests/test_pyrel_derivations.py b/tests/test_pyrel_derivations.py
index 84b5c8a7..b2297290 100644
--- a/tests/test_pyrel_derivations.py
+++ b/tests/test_pyrel_derivations.py
@@ -1147,6 +1147,79 @@ def _fragment_pair(tmp_path, *, empty=False, edges=None):
     return model, population


+def _copied_edge_pair(tmp_path, *, derivation, edges, alternate=False):
+    model, population = _fragment_pair(tmp_path, edges=edges)
+    document = json.loads(model.read_text())
+    edge = next(fact for fact in document["fact_types"] if fact["id"] == "edge")
+    arc = {**edge, "id": "arc", "reading": edge["reading"].replace("edge", "arc")}
+    edge["derivation"] = derivation
+    edge["derivation_rule"] = {
+        "body": [{"fact_type": "arc", "bind": {"start": "$a", "end": "$z"}}],
+        "head": {"start": "$a", "end": "$z"},
+    }
+    document["fact_types"].append(arc)
+    if alternate:
+        reach = next(fact for fact in document["fact_types"] if fact["id"] == "reach")
+        reach["derivation_rule"]["clauses"] = [
+            {
+                "body": [{"fact_type": "edge", "bind": {"start": "$x", "end": "$z"}}],
+                "head": {"origin": "$x", "destination": "$z"},
+            },
+            {
+                "body": [
+                    {"fact_type": "reach",
+                     "bind": {"origin": "$x", "destination": "$m"}},
+                    {"fact_type": "edge",
+                     "bind": {"start": "$m", "end": "$z"}},
+                ],
+                "head": {"origin": "$x", "destination": "$z"},
+            },
+        ]
+    model.write_text(json.dumps(document))
+
+    data = json.loads(population.read_text())
+    data["facts"]["arc"] = data["facts"]["edge"]
+    data["population"]["covers"].append("arc")
+    if derivation == "derived":
+        del data["facts"]["edge"]
+        data["population"]["covers"].remove("edge")
+    elif edges:
+        # The claim overlaps the copy, but does not prove its asserted origin.
+        data["facts"]["edge"] = [data["facts"]["arc"][0]]
+    population.write_text(json.dumps(data))
+    return model, population
+
+
+def _recursive_plan(model, population, *, include_copy=False):
+    document = json.loads(model.read_text())
+    source = next(fact["derivation_rule"] for fact in document["fact_types"]
+                  if fact["id"] == "reach")
+    clauses = tuple(
+        Clause("reach", index, ("positive", "recursive"), part, source)
+        for index, part in enumerate(source["clauses"])
+    )
+    edge_roles = (("start", "String"), ("end", "String"))
+    reach_roles = (("origin", "String"), ("destination", "String"))
+    data = json.loads(population.read_text())["facts"]
+    base = {
+        "edge": _TypedRelation(
+            "edge", edge_roles,
+            tuple((row["start"], row["end"]) for row in data.get("edge", ())),
+        ),
+    }
+    if "arc" in data:
+        base["arc"] = _TypedRelation(
+            "arc", edge_roles,
+            tuple((row["start"], row["end"]) for row in data["arc"]),
+        )
+    roles = {"reach": reach_roles}
+    if include_copy:
+        roles["edge"] = edge_roles
+    return Plan(
+        ("reach",), (Component(("reach",), clauses),), roles, base,
+    )
+
+
 def _native_and_python(model, population, heads, monkeypatch):
     assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
     monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
@@ -1339,6 +1412,87 @@ def test_native_empty_recursive_relation(tmp_path, monkeypatch):
     ]


+@pytest.mark.derivation_oracle
+@pytest.mark.parametrize("edges,expected", [
+    ([("a", "b")], {("a", "b")}),
+    ([("a", "b"), ("a", "c"), ("b", "d"), ("c", "d")],
+     {("a", "b"), ("a", "c"), ("a", "d"), ("b", "d"), ("c", "d")}),
+], ids=["singleton", "overlapping-paths"])
+def test_native_asserted_edge_closure(tmp_path, monkeypatch, edges, expected):
+    model, population = _fragment_pair(tmp_path, edges=edges)
+    actual = _native_and_python(model, population, ["reach"], monkeypatch)
+    assert actual[0]["status"] == "complete"
+    rows = actual[0]["rows"]
+    assert len(rows) == len(expected)
+    assert {(row["origin"], row["destination"]) for row in rows} == expected
+
+
+@pytest.mark.parametrize("derivation", ["derived", "semiderived"])
+@pytest.mark.parametrize("edges,alternate", [
+    ([], False),
+    ([("a", "b")], False),
+    ([("a", "b"), ("b", "a")], False),
+    ([("a", "b"), ("b", "c")], True),
+    ([(str(index), str(index + 1)) for index in range(50)], False),
+], ids=["empty", "singleton", "cycle", "renamed-alternate-order", "over-limit-chain"])
+def test_recursive_copy_refused_before_native(
+    tmp_path, monkeypatch, derivation, edges, alternate,
+):
+    model, population = _copied_edge_pair(
+        tmp_path, derivation=derivation, edges=edges, alternate=alternate,
+    )
+    if len(edges) == 50:
+        assert 51**2 * 50 > 100_000
+    plan = _recursive_plan(model, population)
+    with pytest.raises(BackendRefused) as caught:
+        compile_projection(plan, {"model": model.read_bytes()})
+    assert caught.value.reason == "unsupported-feature"
+
+    monkeypatch.setitem(backends._REGISTERED, "pyrel", PyRelAdapter(NATIVE))
+
+    def unexpected_native(_adapter, _fields, _plan, **_kwargs):
+        pytest.fail("native worker launch reached")
+
+    monkeypatch.setattr(PyRelAdapter, "execute_compiled_projection", unexpected_native)
+    with api.prepare_derivations(model, population, backend="pyrel") as snapshot:
+        assert snapshot.evaluate_result(fact_types=["reach"]) == {
+            "backend": "pyrel", "status": "refused",
+            "reason": "unsupported-feature", "extensions": [],
+        }
+
+
+@pytest.mark.parametrize("derivation", ["derived", "semiderived"])
+def test_recursive_edge_model_proof_survives_inconsistent_plan(
+    tmp_path, derivation,
+):
+    model, population = _copied_edge_pair(
+        tmp_path, derivation=derivation, edges=[("a", "b")],
+    )
+    plan = _recursive_plan(model, population)
+    assert "edge" not in plan.roles
+    assert "edge" in plan.base
+    with pytest.raises(BackendRefused) as caught:
+        compile_projection(plan, {"model": model.read_bytes()})
+    assert caught.value.reason == "unsupported-feature"
+
+
+def test_recursive_plan_head_cannot_masquerade_as_asserted_edge(tmp_path):
+    model, population = _fragment_pair(tmp_path, edges=[("a", "b")])
+    plan = _recursive_plan(model, population, include_copy=True)
+    with pytest.raises(BackendRefused) as caught:
+        compile_projection(plan, {"model": model.read_bytes()})
+    assert caught.value.reason == "unsupported-feature"
+
+
+def test_asserted_recursive_work_bound_refuses_long_chain(tmp_path):
+    edges = [(str(index), str(index + 1)) for index in range(50)]
+    model, population = _fragment_pair(tmp_path, edges=edges)
+    plan = _recursive_plan(model, population)
+    with pytest.raises(BackendRefused) as caught:
+        compile_projection(plan, {"model": model.read_bytes()})
+    assert caught.value.reason == "resource-limit"
+
+
 def test_recursive_admission_refuses_nonlinear_and_negative():
     plan, documents = _manual_plan()
     direct = {"body": [{"fact_type": "enabled", "bind": {"id": "$x"}}],
@@ -1515,6 +1669,122 @@ def test_sum_overflow_refuses_before_launch():
         compile_projection(sum_plan, {"model": json.dumps(document).encode()})


+def _integer_join_plan(
+    left, right, *, term="$n", where=None, aggregate=None, repeated=False,
+):
+    roles = (("group", "String"), ("n", "Integer"))
+    names = ("left", "right", "left") if repeated else ("left", "right")
+    rule = {
+        "body": [
+            {"fact_type": name, "bind": {"group": "$g", "n": "$n"}}
+            for name in names
+        ],
+        "head": {"group": "$g", "n": term},
+    }
+    if where is not None:
+        rule["where"] = [where]
+    if aggregate is not None:
+        rule["aggregate"] = aggregate
+    kinds = ("positive", "aggregate") if aggregate is not None else ("positive",)
+    left_rows = tuple(("g", value) for value in left)
+    right_rows = tuple(("g", value) for value in right)
+    plan = Plan(
+        ("joined",),
+        (Component(("joined",), (Clause("joined", 0, kinds, rule, rule),)),),
+        {"joined": roles},
+        {
+            "left": _TypedRelation("left", roles, left_rows),
+            "right": _TypedRelation("right", roles, right_rows),
+        },
+    )
+    document = {
+        "version": 1, "model_id": "pyrel-integer-join",
+        "object_types": [
+            {"id": "group", "name": "Group", "kind": "value",
+             "primitive": "String"},
+            {"id": "integer", "name": "Integer", "kind": "value",
+             "primitive": "Integer"},
+        ],
+        "fact_types": [
+            {
+                "id": name, "reading": name,
+                "roles": [
+                    {"role_name": "group", "object_type": "group"},
+                    {"role_name": "n", "object_type": "integer"},
+                ],
+                **({"derivation": "derived", "derivation_rule": rule}
+                   if name == "joined" else {}),
+            }
+            for name in ("left", "right", "joined")
+        ],
+    }
+    return plan, {"model": json.dumps(document).encode()}
+
+
+@pytest.mark.parametrize(
+    "left,right,term,where,aggregate,repeated",
+    [
+        (
+            (2**63 - 1,), (1,), {"fn": "add", "args": ["$n", 1]},
+            None, None, False,
+        ),
+        (
+            (1,), (-(2**63),), {"fn": "sub", "args": ["$n", 1]},
+            None, None, False,
+        ),
+        (
+            (2**63 - 1,), (1,), "$n",
+            {"left": {"fn": "add", "args": ["$n", 1]},
+             "operator": ">", "right": 0},
+            None, True,
+        ),
+        (
+            (2**63 - 1,), (1,), "$total", None,
+            {"fn": "sum", "of": "$n", "over": [], "as": "$total"}, False,
+        ),
+        (
+            (2**63 - 1,), (2**63 - 1,), {"fn": "add", "args": ["$n", 1]},
+            None, None, False,
+        ),
+    ],
+    ids=[
+        "disjoint-add-high", "disjoint-sub-low", "repeated-filter",
+        "disjoint-grouped-sum", "real-overflow",
+    ],
+)
+def test_integer_join_refuses_unproved_arithmetic(
+    left, right, term, where, aggregate, repeated,
+):
+    plan, documents = _integer_join_plan(
+        left, right, term=term, where=where, aggregate=aggregate,
+        repeated=repeated,
+    )
+    with pytest.raises(BackendRefused) as caught:
+        compile_projection(plan, documents)
+    assert caught.value.reason == "unsupported-feature"
+
+
+def test_integer_join_touching_intervals_compile():
+    plan, documents = _integer_join_plan(
+        (0, 1), (1, 2), term={"fn": "add", "args": ["$n", 1]},
+    )
+    projection = compile_projection(plan, documents)
+    assert projection.base["left"] == [["g", 0], ["g", 1]]
+    assert projection.base["right"] == [["g", 1], ["g", 2]]
+
+
+@pytest.mark.derivation_oracle
+def test_native_integer_join_touching_intervals():
+    assert NATIVE.is_file(), "pinned PyRel interpreter is required in native lane"
+    plan, documents = _integer_join_plan(
+        (0, 1), (1, 2), term={"fn": "add", "args": ["$n", 1]},
+    )
+    projection = compile_projection(plan, documents)
+    assert execute_projection(projection, plan, interpreter=NATIVE)["relations"] == {
+        "joined": [["g", 2]],
+    }
+
+
 def test_integer_interval_operations_and_overflow():
     from gnd.derivation_backend_pyrel import SIGNED_MIN, _term_interval

@@ -1585,14 +1855,18 @@ def test_recursive_atom_order_and_preflight():
                                part, source) for index, part in enumerate(source["clauses"]))
         plan = Plan(("reach",), (Component(("reach",), clauses),), roles, base)
         assert PyRelAdapter(sys.executable).supports("recursive", clauses[1])
-        assert backend._recursive_edge(plan.components[0], plan) == "edge"
+        assert backend._recursive_edge(
+            plan.components[0], plan, {"edge": {"derivation": "asserted"}},
+        ) == "edge"
     nonlinear = {"clauses": [direct, {"body": [reach, reach], "head": direct["head"]}]}
     clause = Clause("reach", 1, ("positive", "recursive"), nonlinear["clauses"][1], nonlinear)
     assert not PyRelAdapter(sys.executable).supports("recursive", clause)
     reversed_roles = {"reach": tuple(reversed(roles["reach"]))}
     plan = Plan(("reach",), (Component(("reach",), clauses),), reversed_roles, base)
     with pytest.raises(BackendRefused, match="unsupported-feature"):
-        backend._recursive_edge(plan.components[0], plan)
+        backend._recursive_edge(
+            plan.components[0], plan, {"edge": {"derivation": "asserted"}},
+        )


 def test_worker_resource_refusal_transport(tmp_path, monkeypatch):
diff --git a/tools/measure_pyrel_derivations.py b/tools/measure_pyrel_derivations.py
index 430bc671..c1d82129 100644
--- a/tools/measure_pyrel_derivations.py
+++ b/tools/measure_pyrel_derivations.py
@@ -130,7 +130,10 @@ def _admitted_timed(snapshot, timed):
             )
             check_support(snapshot._adapter, plan, "pyrel")
             check_compile_budget(plan, "pyrel")
-            _, sizes = _work_bound(plan)
+            facts = {
+                name: snapshot._index.fact_type(name) for name in plan.base
+            }
+            _, sizes = _work_bound(plan, facts)
             if sum(sizes[name] * len(plan.roles[name]) for name in plan.heads) > MAX_RETURNED_CELLS:
                 raise BackendRefused("pyrel", "resource-limit")
         except BackendRefused as error:
```
