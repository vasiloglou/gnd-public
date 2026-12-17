# Phase 3 review — private DuckDB derivations adapter (recursive SQL + performance qualification)

Method: static review of the supplied packet only. No execution was possible here (no repo checkout, no DuckDB runtime, no corpus module), so behavioral claims below are either (a) traced by hand against the supplied source, or (b) explicitly listed as unchecked. Where execution was unavailable I state the discriminating legal input and the predicted outcome.

## What I verified (by reading/tracing the supplied files)

**C3.1 recursive closure**
- Semi-naive fixpoint traced by hand (`src/gnd/derivation_backend_duckdb_recursive.py:113-150`): diamond a→b,a→c,b→d,c→d with duplicated edges gives seed count 8, iteration-1 candidate count 4, `DISTINCT ... EXCEPT` inserts `(a,d)` once, iteration-2 count 0 → 5 pairs, work=12. Two-node cycle yields 4 pairs including both self pairs. Empty edge relation exits the loop immediately with an empty, published table. All match the hand answers in `tests/test_duckdb_derivations.py:1336-1341`.
- Duplicate elimination: `INSERT ... SELECT DISTINCT * FROM (query) EXCEPT SELECT * FROM {table}` (recursive.py:139-143) removes repeated proofs within and across iterations; `validate_output` (`src/gnd/derivation_backends.py`) independently rejects duplicate identity tokens.
- Shape gate (`qualified_shape`, recursive.py:26-91) accepts exactly seed+step, either atom order, three distinct variables with one shared middle variable, String pair head, covered asserted String-pair edge. Non-composition joins are refused (see discriminating inputs below). Mutual recursion, 3-clause double-step TC, filters/negation inside the closure, and constant bindings refuse `unsupported-feature`, matching the documented scope (`docs/reference/duckdb-derivations.md`).
- Budget: candidate counts are charged pre-DISTINCT at every stage (recursive.py:114-120, 131-136); `MAX_RECURSIVE_ITERATIONS` refuses before publishing, so no prefix is returned. `finally` (recursive.py:153-157) drops both delta tables and removes the delta binding from `session.roles` on failure; on success `roles[head]` points at the completed table (recursive.py:151). Test asserts `"reach" not in session.roles` after both refusal kinds (tests:1373-1397).
- `_collect_head` extraction (`src/gnd/derivation_backend_duckdb.py:467-486`) is byte-equivalent to the removed inline block (old lines 553-569); no behavior change for the nonrecursive path.
- `check_support` plan-level gate (`src/gnd/derivation_backends.py:144-150`) keeps refusals value-free and re-checks inside `execute_recursive` (recursive.py:99) so the direct `_Session` path cannot bypass the shape gate.

**C3.3 contract**
- `runtime_available` pins 1.5.5 (duckdb.py:79); wrong version → `missing-runtime`; unregistered name → `unqualified-backend`; both tested (tests:1419-1437). Default registry untouched; the benchmark uses a scoped `registered()` that restores the prior entry (tools/measure_duckdb_derivations.py:28-37).
- `_snapshot_base` filtering (src/gnd/prepared_derivations.py:64-72) uses the same `derivation_dependencies` map that `_selection` already relies on for the Python path, so negation and aggregate-domain relations stay loaded (the C2 public domain test would otherwise regress — it passes only if dependencies include domains, which it must already for the Python arm).

**Housekeeping cross-checks**
- `GENERATOR_SHA256` in the tool (line 24) equals the gate's pinned hash for `tools/measure_prepared_derivations.py` — consistent.
- `tools/gnd_layers.json` adds the new module to `checking` with `allow_list` unchanged — zero new layer allowances.
- Component index line numbers spot-checked against sources: `supports_plan` 81, `qualified_shape` 26, `execute_recursive` 94, `registered` 28, `run` 243 — all match.
- Dynamic-query successor counts verified against source occurrences: `delta[active]` ×2 (recursive.py:128-129), `delta[other]` ×4 (138, 140, 144, 148), the six ×1 entries all present once. Successor is correctly chained after the phase-2 duckdb file in `tests/support/pyrel_application_successors.py`.

## Findings

**C3-R1 — low — orphaned accumulation table after an in-loop refusal on direct session reuse.**
`derivation_backend_duckdb_recursive.py:110-112` creates `d{position}` before the `try`; the `finally` (153-157) drops only the delta tables and deletes `roles[head]`. Discriminating input: on one direct `_Session`, run a closure that trips the work limit (e.g., the tested 3-edge chain with a patched `MAX_INTERMEDIATE_ROWS`), then run any closure again without `close()`. Predicted outcome: `position = len(session.roles)` recurs (roles entry was deleted), so `CREATE TEMP TABLE d{n}` collides and a raw DuckDB catalog error escapes instead of a `BackendRefused`. Not reachable through `SnapshotSession` (refusal invalidates and closes the worker; tests use fresh sessions), so the qualified public path is safe; this is a new latent hazard specific to the recursive path (the nonrecursive path never leaves a table with the roles entry removed).

**C3-R2 — medium (verification gap) — C3.2 workload/performance evidence is not in the packet.**
The generator exists (`tools/measure_duckdb_derivations.py:243-388`: all-200 outcomes, per-question refusal records, four arms, ingest/compile/execute/decode probes, group-setup samples, cumulative RSS, crossover, acceleration only on lower median warm evaluate), but no report artifacts at 6,200 or 620,000 rows, no five/three-repeat samples, and no crossover/acceleration results are supplied. `test_benchmark` (tests:1439-1453) only checks the generator hash, inventories (200/20/73) and the setup probe; it never calls `run()`. I could not confirm the required measurements were produced at either scale.

**C3-R3 — low — report completeness/exit policy is stricter than the docs.**
`run()` marks every non-complete outcome (including designed aggregate-limit `unavailable` heads) as unexpected → `complete=false` → exit 1 (tools:352-356, 387-389), while `docs/reference/duckdb-derivations.md` frames refusals/omissions as visible measurement results. If the frozen corpus contains limit-triggering questions, the CLI can never exit 0. Depends on corpus composition, which I could not inspect.

**C3-R4 — low — decode timing is partially conflated with execute.**
`decode_seconds` times only `validate_output` (tools:186-190); the row fetch and cell decode in `_collect_head` happen inside `session.run` and are counted in `execute_seconds`. Spec C3.2 asks for separate ingest/compile/execute/decode recordings.

**C3-R5 — info (suspicion, unconfirmed) — strict key sets may refuse an equivalent legal closure.**
recursive.py:37 requires rule keys exactly `{"body","head"}` and :14 atom keys exactly `{"fact_type","bind"}`, while `supports()` tolerates empty `negate`/`where` lists (duckdb.py:97-99). If `iter_derivation_clauses` can emit explicit empty lists on an otherwise identical closure, the adapter returns a safe but false `unsupported-feature`. I could not check the clause reader (not in packet); no breaking input confirmed.

**C3-R6 — info — untested branches, each verified by reading with predicted outcome:**
(a) uncovered or non-String edge relation → `unsupported-feature` (recursive.py:64-67); (b) step clause listed before the seed → works, selection is content-based (recursive.py:101-103); (c) two closures in one plan → no table-name collision, positions strictly increase (recursive.py:104-106); (d) seed-stage work-limit refusal (recursive.py:119-120) — only the in-loop branch is tested; (e) protected recursive head through the public API — policy path is head-agnostic (`prepared_derivations._head_status`); (f) `_evaluate`/`_arm`/`_crossover` tool logic is exercised by no test.

## Standing check: matchers tried and inputs used

- No regex/split/index over structured text was added. SQL is assembled from generated identifiers (`t*/d*/r*a|b`, `c*`); values are bound parameters.
- Variable-name independence: I substituted `$x/$mid/$y` for the fixtures' `$a/$m/$b` in both atom orders — the positional comparison at recursive.py:83-91 is name-agnostic; predicted accept both ways.
- Non-composition joins: `reach($a,$m) ∧ edge($b,$m)` and `reach($a,$a) ∧ edge($a,$b)` → refused (union-size / ordering checks at :86-91); correct, these are not path compositions.
- Swapped seed projection `{left:$b, right:$a}` → refused (seed_pair ≠ output, :69); consistent with the documented "seed projects each edge" contract.
- Version literal `"1.5.5"` (duckdb.py:79) is the spec'd contract, not example fitting; discriminating input `1.5.4` is tested (tests:1424-1428).
- `f"n{start:02d}"` appears only in a test hand answer and mirrors the frozen generator (hash-pinned).

## What I could not check

- Neither verification command was run; no pytest/Ruff/staged-check logs are in the packet. The manual staged checks (missing hook, 116-finding Ruff exception), strict component index against main/base, and the GLM diff review are asserted by the gate only.
- `tools/measure_prepared_derivations.py` (SCALES values, 200/20/73 inventories, expected answers), `derivation_backend_process` (deadline kill, 8 MiB wire bound, invalidation, reset-between-requests), `extension_request` (64-head ValueError), disclosure internals, and `iter_derivation_clauses` normalization.
- DuckDB 1.5.5 semantics (EXCEPT distinctness, binary-collation DISTINCT) — assumed per the C1/C2 precedent in the same file.
- Benchmark reports, crossover and acceleration outcomes at either scale (finding C3-R2).
- Successor predecessor-hash chain and occurrence arithmetic (predecessor fixture bytes not supplied); the other seven test files in verification command #1.

None of the findings demonstrate a spec-case failure on a legal input in the qualified public path; the substantive open item is the absent performance evidence (C3-R2), which the packet's verification ledger does not require me to see executed.

VERDICT: APPROVE