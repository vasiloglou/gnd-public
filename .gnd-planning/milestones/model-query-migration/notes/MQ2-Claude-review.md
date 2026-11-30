I approve this change. I found nothing blocking, only two style notes. All 53 files match the SHA-256s in the brief, so I reviewed the bytes it names.

## 1. Findings

- **F1 (style): some retained reads are mislabeled.** `src/gnd/extensions.py:1938` (`fact_types[head_id].get("roles") or []`) uses the same fallback as `ordered_declared_roles`, and so do `src/gnd/transition.py:1587` and `src/gnd/evolve/service.py:1010`/`1064` (`_find_fact(...)`). The only difference is that the thing being read from is a subscript or a call result, not a plain name. Python evaluates that expression once either way, so routing these would not change behavior. Their reason text, "Receiver or fallback differs…", is therefore half wrong. `src/gnd/anchors.py:251` is the same pattern. Its reason, "upward dependency", holds only as a component-layer rule: `gnd.model_queries` imports nothing from `gnd`, so routing it would create no import cycle. Retaining these keeps behavior unchanged, so nothing observable goes wrong.
- **F2 (style): leftover parentheses** from the mechanical replacement, `for role in (ordered_declared_roles(fact_type))`, in `src/gnd/codegen/emit.py`, `src/gnd/conformance/structural.py` and `src/gnd/extract/projection.py`. They have no effect.

## 2. What I checked and found true

- **The four helpers repeat the old code exactly.**
  - `ordered_declared_roles` is `fact.get("roles") or []`.
  - `reference_fact_ids` is `declaration["fact_types"]`.
  - `fact_types_by_id` is `{f.id: f for f in snapshot.fact_types}`.
  - `ModelIndex.ordered_fact_declarations` is the same `sorted(..., key=str(row.get("id")))` that it replaces in `model_verbalization.py:691`.

  I diffed every changed line in `src/`. Each one only swaps the old expression for the helper call, with the same argument, and the code around it is unchanged.
- **Behavior on malformed input (probe 2), comparing each helper with the old expression:**
  - **Roles:** the inputs were `{}`, `None`, `[]`, `''`, `0`, a list, `'xy'`, a dict, and receivers `None`, `[]` and `'str'`. The results matched every time: same value, the same object for a non-empty input, a new `[]` on each call for an empty one, and the same exception type (`AttributeError`).
  - **Reference IDs:** a missing key still raises `KeyError`, and `None` is passed through.
  - **IR map:** declaration order is kept and the last row wins on duplicate IDs.
- **Cold imports (probe 2):** all 34 touched modules import cleanly, each in its own fresh interpreter. `model_queries` imports nothing from `gnd`, so the new import edges cannot create a cycle.
- **C1 counts (probe 1):** I rebuilt the policy from the full successor chain.
  - It has 227 rows and 287 occurrences, identical to the live `reads()` scanner, with no differences in either direction.
  - The `removed` list is 63 rows and 67 occurrences, exactly the TSV's `routed` rows.
  - `added` holds the 3 owner reads (2 in `model_queries`, 1 in `semantic_ir`). The new read in `ModelIndex` isn't counted because the scanner skips `model_index.py`, which `MQ2-routing.md` says.
- **Disposition sample:** I read the retained rows containing `get('roles') or []`. The constraint-role reads (`constraint.get('roles')`) and the `(x or {})` reads, which have a different fallback, are correctly kept. `state.py:325/332` is retained because it deliberately mirrors the vacuity scope, which is reasonable. Retained `model.fact_types` traversals in `applicability.py` and `admission.py` stay live reads, so their freshness is preserved.
- **Code fitted to examples:** this change adds no regex, string split or literal-name branch to `src/`. The test's `caller_bindings` and `expected_binding` match on the AST, not on text. I tried the roles helper on inputs the tests don't cover (`''`, `'xy'`, a dict, non-dict receivers) and it behaved the same as the old code on all of them.

## 3. What I could not check

- I did not rerun the test suites, as the brief instructed. My first attempt at probe 1 failed before running anything because the system Python has no `pytest`; I reran it with `.venv`.
- I sampled the 284 retained rows (the roles-fallback subset plus some `fact_types` traversals) rather than reviewing every one.
- I did not trace each caller's full surrounding function beyond confirming the context lines were unchanged.

VERDICT: APPROVE
