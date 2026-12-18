## What I verified (static only)

**F1 provenance** — `src/gnd/derivation_backend_pyrel.py:154-158`: edge must be in `plan.base`, absent from `plan.roles` and every component head, present in `model.facts`, with `derivation in (None, "asserted")` and no `derivation_rule`. I attempted bypasses: extension clause using the copy `arc` instead of `edge` (refused by `_recursive_shape` atom-set equality); edge computed in an earlier component (caught by the all-components head scan); edge simultaneously head and base (refused via `plan.roles`); semiderived with empty claim or overlapping claimed row (refused on `derivation`); renamed/alternate linear order (same edge required). No bypass found. Work bound 51²×50=130,050 >100,000 for the chain; refusals precede charging, so copies get `unsupported-feature`, matching tests. `_work_bound` and the lowering loop both pass `model.facts` consistently.

**F4** — `:256-257`: the intersection check runs inside the body-binding loop, before the aggregate block and `where`/head `_term_interval` calls. Since `ranges` seeds are `(min,max)` or `(0,0)`, and every subsequent variable update is checked, inverted intervals can no longer reach arithmetic or sum proofs. Recursive clauses skip `_prove_clause` but bar `where`/aggregate via `_recursive_shape`, and copied head ranges are never inverted.

**Claims/instrumentation** — 168+30+2=200 ✓; public calls 1+200+repeats = 206/204 ✓; 206−30 static refusals = 176 compiler launches, −2 compile-stage resource limits = 174 batches (large 174/172) ✓. Driver `tools/measure_pyrel_derivations.py:133-136` supplies facts to `_work_bound` and retains the preflight/omission equality assertion. Inventory line shifts (+10/+3) match the diff.

## Findings

1. **Info** — `_prove_clause` (`:256`): input left rows `("g",5)`, right `("g",7)`, head `{"group":"$g","n":"$n"}` (no arithmetic/aggregate). Phase 5 compiled and returned empty; now refused `unsupported-feature`. Spec permits conservative refusal and docs/results disclose it, but it narrows a previously supported non-arithmetic join.
2. **Low (test gap)** — `tests/test_pyrel_derivations.py:1432-1495`: no positive control where the edge is genuinely asserted while a same-shape asserted sibling exists (spec: "asserted and derived copies"). Code admits it (no `derivation`, no rule), but an over-tight future check would pass the suite.
3. **Info** — driver builds facts from `snapshot._index.fact_type` while the compiler uses `pyrel_rules._Model.facts`; divergence is only caught post-run by the omitted-heads equality. If `fact_type` returned `None`, `facts[edge].get` would raise uncaught `AttributeError` in `_work_bound`; no legal input shown (base names originate from the same index).

## Standing check — matchers tried

No new regex/split/slice. Literal branch `(None, "asserted")`: tried `{"derivation":"asserted"}` (admitted, correct), `"derived"` + empty rule `{}` (refused), `"asserted"` + rule (refused), dict-valued `derivation` (refused). No breaking input; nothing fitted to fixtures found.

## Evidence limits

`verification.json`, `small.json`, `large.json`, close-r6 findings, phase-5 results, ruff baseline, `pyrel_rules._Model/_Names`, `ModelIndex`, worker source, and component-check outputs are not in the packet: digests, turn counts, intermediate failures, measured times, status/digest parity with phase 5, and `_Model.facts` key fidelity are unverifiable. Native behavior was not executed.

VERDICT: APPROVE