# Phase 4 repair review — duckdb-derivations

**Scope reviewed:** the supplied diff, post-diff sources (`derivation_backend_duckdb.py`, `derivation_backend_duckdb_numeric.py`, `derivation_backend_process.py`), the test module, the phase-4 spec/gate, the RF6 successor fixture, `results.md` and `verification.json` against close-r5 FINDINGS.

**Method note:** I executed nothing. Everything marked *executed* is evidence recorded in `verification.json` on candidate `ebe457f…`; everything marked *predicted* is my reading of the supplied source. The benchmark ledgers (`small.json`, `large.json`) are **not in the packet**; per the question, raw-ledger review belongs to the close panel.

---

## What I verified

**F1 — selective loading.** `src/gnd/derivation_backend_duckdb.py:186–217` (post-diff): the `MAX_INTERMEDIATE_ROWS` check on ingest is gone; rows flush in 10,000-row chunks via `_insert_chunk` (JSON `json_each` + CAST). Ingest is now bounded only by upstream population byte bounds, and work limits apply at query count time. `tests/test_duckdb_derivations.py::test_large_selective_base_is_loaded_without_spending_query_work` asserts 100,001 loaded rows, `intermediate_rows == 1`, one load batch, and reuse after reset. *Executed* green (green3 oracle, final verification). I traced the chunk loader for round-trip fidelity: ints beyond 2⁵³ (JSON ints, no float), −2⁶³, booleans (`true`→CAST BOOLEAN), backslash/Unicode strings, canonical Decimal/Rational text; the boundary test `test_f4_chunk_ingest_preserves_exact_cells_across_batches` covers the 10,000/10,001 seam. No breaking input found.

**F2 — mixed refusals.** `supports_plan` (`derivation_backend_duckdb.py:82–116`) compiles every selected clause before any SQL, catching `(BackendRefused, KeyError, TypeError, ValueError)`; `run()` calls it before execution (`:554`). The mixed test refuses `unsupported-feature` in both component orders with `_derived_tables == []`. The old negative tests (`test_negative_bindings_and_unsupported_terms`, `test_c3_typed_string_filters_and_integer_control`) are intact and *executed* green — no admission widening leaked.

**F3 — intermediate exact arithmetic.** `_fits` (`derivation_backend_duckdb_numeric.py:30–32`) is boundary-identical to the old string-length check (10³⁸−1 passes, 10³⁸ fails) — pure speedup, no regression. `_bounded_term` (`:180–211`) checks raw numerator/denominator products for `mul` and cross products for `add`/`sub` before evaluating, so `x*x − x*x` at x=10¹⁹ refuses before cancellation; `project` applies it to filters and heads (`:215–239`) plus a comparison cross-product bound. Native end-to-end refusal test *executed* green for Decimal and Rational; safe control at (10¹⁹−1)² succeeds.

**F5 — session reuse and cleanup.** `derivation_backend_process.py:174–200`: recoverable refusals (`unsupported-feature`, `unsupported-precision`, `resource-limit`) now `session.reset()` and continue; other failures still terminate the worker. Parent (`:240–281`) keeps the session only for those three reasons with `is_alive()`, still invalidating on timeout/malformed/execution-failure — the two timeout tests remain and pass. Derived tables are registered at CREATE (`derivation_backend_duckdb.py:640–658`), so a refusal between CREATE and INSERT is now cleanable. The persistent-worker test proves same-PID reuse after a partial-table precision refusal and after a `resource-limit` refusal, with a guard session asserting no leftover `d%` tables. *Executed* green.

**F4/F8 — boundaries and memory.** Wire equality/overflow (`_send_payload` exact-limit vs limit−1), validator work/cell equality vs overflow, engine memory pressure under a disclosed test-only 1 MB cap, and the connect-config assertion are all present and *executed*. Caller-overflow semantics (worker returns one extra row; public layer reports `output-limit`) are now differentially tested against Python at limits 2 and 1.

**F7/F9/F10.** `driver_invocation` records real executable/script/output paths into the ledger; docs label the smoke test as smoke-only. The reference doc now ties the 19 historical String-join refusals to the binary-collation repair and the named regression test. Ruff: 116 findings, `ruff_sha256 a228167e…` identical across `verification.json`, gate, and results; the exception is byte-pinned in the gate. Cross-file hashes are internally consistent (generator `76619981…` in three places; spec hash in gate matches the packet file). Intermediate red/green failures are disclosed, and `results.md` speedup arithmetic (0.8168/0.0686 ≈ 11.9×) matches its table.

**RF6 inventory.** The successor's added/removed rows and counts match the post-diff source I can see (`plan.roles[component.heads[0]]` ×1 removed; `plan.roles[head]`, `comparison[side]`, `rule['head'][name]`, `_TYPES[primitive]` each +1). Distinct/occurrence totals (10025/12415) require the full predecessor chain — not recomputable here.

---

## Findings

**1. Raw-product bound over-refuses reduced-representable add/sub (hardening; predicted).**
`src/gnd/derivation_backend_duckdb_numeric.py:190–205`. Input: roles `(("a","Decimal"),("b","Decimal"))`, one row `("0.0000000000000000000000000000000000001", "0.0000000000000000000000000000000000001")` (each 1/10³⁷ — legal cells: denominator 10³⁷ < 10³⁸), head `{"fn":"add","args":["$a","$b"]}`. Predicted observed: `left.denominator * right.denominator = 10⁷⁴ ≥ 10³⁸` → `unsupported-precision`, whole request refused. Expected: the reduced sum 2/10³⁷ fits both 38-digit bounds; a gcd-based reference (as CPython `Fraction` implements) completes. The same shape refuses `x − x` at x = 1/10³⁷ where no widening intermediate truly occurs. No wrong value is possible (refusal only), and the spec's letter ("intermediates … 38 decimal digits") arguably blesses the naive model — but this is a potential parity/eligibility divergence the fixtures never probe (the committed denominator test uses (1/10¹⁹)², whose *reduced* denominator is already 10³⁸, so it doesn't discriminate). Evidence limit: `gnd/terms.py` is not in the packet, so reference behavior is unverified.

**2. `mod` escapes the new intermediate checks (hardening, conditional; predicted).**
`derivation_backend_duckdb_numeric.py:188` — the product/cross-product check is fitted to `{add, sub, mul}`; `mod` is in `EXACT_FUNCTIONS` and admitted by `allowed_term`. If the reference admits mod on Decimal/Rational, input: two legal 38-digit-numerator Decimals (`"9999999999999999999.9999999999999999999"` and `…"…98"`), head `{"fn":"mod","args":["$a","$b"]}` — Fraction floor-division forms ~10⁵⁷ cross products; predicted observed: row produced (result fits); expected under the stated invariant: refusal or a documented narrowing. If reference mod is Integer-only (suggested by the plan's "Implement Integer mod…"), the gap is unreachable — Integer cross products max at ~8.5×10³⁷ < 10³⁸. Cannot decide without `terms.py`; no test exercises exact mod at width. This is the standing-check class: the repair matches the mul/sub fixture and skips a sibling operation in the same grammar.

**3. Term-path filters count pre-filter candidates (low/coverage; predicted).**
`derivation_backend_duckdb.py:379–386` (`_compile_terms` count SQL uses binding predicates only; rule `where` is applied per row in Python). Input: 100,001-row Decimal pair relation, `where $a = $b` matching one row → predicted `resource-limit` at count, while the Integer equivalent (F1's fixture) is eligible with `intermediate_rows == 1`. Safe refusal; the newly legalized Decimal/Rational/Boolean comparisons are ineligible above 100,000 bindings. Not spec-required; record as a coverage limit.

**4. Mixed `max_rows` × plan refusal precedence differs by layer (low; predicted).**
`derivation_backend_duckdb.py:551–555` checks `max_rows` before `supports_plan`; the public path runs `check_support` first. Input: String-`<` plan with `max_rows=10_001` → direct `_Session.run`: `resource-limit`; public `evaluate`: `unsupported-feature`. Both safe; the F2 contract test covers only plan-internal cause pairs.

**5. Duplicated recoverable-reason set (style).**
`derivation_backend_process.py:180` and `:266–270` repeat the three-reason literal set in worker and parent; drift would silently desynchronize reuse semantics. No breaking input; style only.

---

## Standing check — matchers tried

| Matcher | Input tried | Result |
|---|---|---|
| `_insert_chunk` JSON/`json_extract_string`/CAST | 2⁵³+1, −2⁶³, `True`, `""`, `é\\n`, `quote'`, embedded `"`/newline, canonical Decimal/Rational | no breaking input found (reasoned; boundary seam executed green) |
| `type(item.get(side)) is bool` routing (`:287–296`) | `{"left": True, "operator":"=", "right":"$flag"}`; `True = 1` | first becomes legal Boolean equality; second still refuses via `_compile_terms` type check (predicted; the refuse case is an executed existing test) |
| `variable_types.get(...) in {Boolean, Decimal, Rational}` | Float variable comparison `$f > 0.5` | Float never loadable (STORED_TYPES) → safe refusal either path (predicted) |
| `{add,sub,mul}` set in `_bounded_term` | findings 1 and 2 inputs | findings 1, 2 |
| String `{=,!=}` operator gate (`_compile_terms`) | String `<=` | refuses, consistent with SQL path (predicted) |
| `d%`-table and `p{}`/`b{}`/`t{}` generated names | name collision attempt | engine-owned; caller text never interpolated (reasoned) |
| recoverable-reason literal sets | `malformed-result` mid-run; wire-overflow of a result | both handled conservatively / recoverable-with-clean-state (reasoned) |

---

## Could not check

- Contents of `small.json`/`large.json` (absent); the 200/200 outcomes and timing medians rest on `verification.json` digests only.
- `gnd/terms.py`, `gnd/extensions.py` reference semantics (width bounding in `evaluate_term`/`compare_terms`, mod admission, `_clause_bindings` work accounting) — findings 1–3 are therefore predictions.
- `derivation_backend_duckdb_recursive.py` internals (unchanged in diff; sha pinned only).
- Phase-3 predecessor hash for the RF6 successor chain; distinct/occurrence census totals.
- Ruff rerun, component-index line numbers, and any test execution — all accepted from the recorded verification on the named candidate.

---

## Assessment

All five blocking/hardening repairs from close-r5 are present, mapped to spec clauses, and covered by focused tests with disclosed red→green history and a fully green frozen-command set on the pinned candidate. The two worker-protocol changes are conservative: reuse is granted only for three enumerated refusals with a live worker, and cleanup failure or interruption still invalidates. My findings are over-refusal/parity predictions and unprobed edges, not demonstrated defects — no path to a wrong value, a leaked table, or a silently widened admission was found.

VERDICT: APPROVE