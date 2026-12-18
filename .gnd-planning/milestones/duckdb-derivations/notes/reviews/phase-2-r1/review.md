# Review: duckdb-derivations phase 2 (packet-only, static)

Method: I reviewed only the supplied diff and file texts. No code was executed; all "predicted" outcomes below are derived from reading the code and are labeled as such.

## What I verified (file:line)

**Value-free refusal/disclosure.** `src/gnd/derivation_backend_process.py:25-33` (`_worker_reason`, `_accepted_error`): `unsupported-precision` is accepted only from the `duckdb` backend; other backends collapse to `execution-failure`. `BackendRefused` carries only backend + fixed reason token; `RelationUnavailable(head, reason, {})` in `src/gnd/derivation_backends.py:236-240` carries no values. Unavailable reasons are checked against a fixed token set (`derivation_backends.py:176-183`), so a worker cannot leak text through this channel.

**Isolated execution preserved.** `src/gnd/derivation_backend_duckdb.py` `_Session.__init__`: one thread, 256MB, zero spill, external access/autoload disabled — unchanged from C1; still asserted by the committed settings test. `numeric_work` is a temp table in the same private connection.

**Failure cleanup.** `native_fold` drops `numeric_work` in `finally` (`derivation_backend_duckdb_numeric.py:194-252`); derived tables dropped in `reset()`; worker/session close paths unchanged from C1.

**HUGEINT safety proof.** Scale bounded to ≤38 digits (`_fits`), 38-digit values < 2^127, and `sum(abs(scaled)) > (1<<127)-1` refuses before any cast; SUM reorderings are covered by the absolute-total bound. Integer result width checked at `fold` (both signs; tests cover 2^53+1, ±(2^63−1), −2^63, overflow) and Decimal/Rational 38/39-digit bounds are tested on both sides.

**C2.1 semantics.** SQL `DISTINCT` over (group, over, value); count of two samples × three proofs = 2, sum 14, domain zero group, post-aggregate `where` (count ≤ 1 keeps only `("b", 0)`), candidate budget counted pre-DISTINCT (318×318 → `resource-limit`; sparse filter → work 1).

**Typed wire identity.** `validate_output` duckdb branch decodes canonical exact text; `+0.3`, `1e-1`, `0.300`, `2/0`, `2/4` → `malformed-result`; `DecimalScalar`/`RationalScalar` types asserted. Unavailable-with-rows is `malformed-result` (`derivation_backends.py:231-232`).

**Unavailability propagation.** `run()` dependency scan (`derivation_backend_duckdb.py` ~481-497) propagates a failed head's reason to dependents while independent heads complete (tested: `bad`/`dependent` → `term:mod-zero`, `good` → `[[1]]`).

**No silent fallback.** Unsupported `div`, non-`round` Float heads, and non-dict aggregate shapes are refused in `run()`'s pre-execution loop before any table is built or returned.

**Standing check (example-fitted code).** Matchers tried with inputs absent from fixtures: (a) canonical round-trip `str(parse(kind,v)) != str(v)` with `"-0"` (Decimal) and `"0"` vs `"0/1"` (Rational) — behaves as a grammar check, not fixture-shaped; (b) `_variable` `$`-slicing with `"$"` (→ None, refused) and `"$a b"` (admitted as a name; legality is the model layer's job); (c) `_worker_reason` literal-backend branch with `BackendRefused("souffle","unsupported-precision")` → `execution-failure` (intended policy, pyrel variant tested); (d) domain `"$"+name` bijection with a partial bind (refused via set/length equality). No example-fitted matcher survived to a finding; the backend-name literals are declared policy gates, documented in the spec.

## Findings

**DDB-P2-1 — HIGH (regression, breaks a committed C1 control).** `src/gnd/derivation_backend_duckdb.py:143-152` (`_Session.__init__`, hunk `@@ -111,7 +143,12 @@`). The new refusal computes the reason with `next((cell_reason(...) for ... in zip(row, roles, strict=True) if ...), "unsupported-feature")`. For a **wrong-length tuple whose present cells are all valid**, no cell fails, the generator resumes, and `zip(..., strict=True)` raises `ValueError` out of `next()` — `_refuse` is never called. Legal discriminating input (already in the suite): `tests/test_duckdb_derivations.py::test_unsupported_and_malformed_cells` row `("only-one-column",)` with roles `(String, String)`. Old code: `BackendRefused("unsupported-feature")`. New code (predicted): raw `ValueError` from `prepare()`; via the session worker it becomes `execution-failure`. A `None` row similarly raises `TypeError`. Both mandated verification commands include this oracle test, so "no disagreement / zero failures" cannot hold. Fix: validate length before the generator, or zip with `strict=False` in the reason lookup.

**DDB-P2-2 — MEDIUM (untested branch, suspect reason and reference divergence).** `src/gnd/derivation_backend_duckdb.py` `_aggregate_rows`, first branch: with a declared `domain`, `candidate_count > DOMAIN_ROW_LIMIT` returns `"aggregate:domain-row-limit"`. Legal input not in the suite: catalogue 1 row `("a",)`, observation 1 row `(a, one, 7)`, proof 10,001 rows for sample `one`; count with domain over `[$sample]` of `$v`. Predicted adapter: unavailable `aggregate:domain-row-limit`. Predicted reference: complete `{("a", 1)}` (one distinct (sample, value)). The same count **without** a domain is unrestricted to the 100k work budget — adding a domain makes the query strictly less complete, and the reason token misattributes a candidate overflow to the domain. Needs a discriminating control or a correction.

**DDB-P2-3 — MEDIUM (limit semantics untested against the reference on reachable inputs).** `_aggregate_rows` `elif` branch: the Decimal/Rational contribution limit uses the **pre-DISTINCT candidate count**. The committed test reaches it with 10,001 duplicate *base* rows — a shape real populations cannot produce (typed relations are sets). Legal reachable input: 1 Decimal observation `(one, "0.1")` joined with 10,001 proofs; `sum`. Predicted adapter: unavailable `aggregate:contribution-limit`. Predicted reference: complete `"0.1"` (one distinct contribution) if the reference counts post-dedup contributions. The parity test only covers small data, so this discriminator is missing either way.

**DDB-P2-4 — LOW (robustness regression).** `run()` pre-loop (~line 489): `_variable(clause.rule["aggregate"].get("of"))` assumes `rule["aggregate"]` is a dict; a plan with `"aggregate": "count"` raises `AttributeError` → worker `execution-failure`. Phase 1 refused via `supports()` with `unsupported-feature`. Only reachable with hand-built plans (validated models emit dicts), but it is a safe-refusal degradation.

**DDB-P2-5 — LOW (untested, behavior depends on unseen module).** `_compile_aggregate` validates head variables but not `where` variables; a post-aggregate `where` referencing a body-only variable (e.g. `$proof`) reaches `project()` with a binding missing the name. Outcome depends on `gnd.terms.compare_terms` (packet lacks it): either a typed unavailability (which reason? not in `valid_reasons` would then be `malformed-result` downstream) or a `KeyError` → `execution-failure`. Should be refused at compile.

**DDB-P2-6 — LOW (untested avg kind paths).** (a) avg over **Integer** values into a **Rational** head is untested: `fold`/`native_fold` return a raw `Fraction` (`return result, None`); whether `materialize_scalar`/`cell_reason` accept it is unverifiable here (cell_reason catches only `ValueError` around `parse`). Predicted correct answer: `"1/3"`. (b) avg is always encoded as `Rational` (`kind = "Rational" if function == "avg" else primitive`, numeric module ~159/~245), so a terminating mean into a **Decimal** head (0.1, 0.2 → 0.15) is refused `unsupported-feature`; if the reference admits Decimal avg heads, that is a completeness divergence.

**DDB-P2-7 — INFO (performance).** One `CREATE/DROP TEMP TABLE numeric_work` per group; up to work-budget many groups → O(groups) DDL inside the 5s deadline. Legal inputs with ~10^4–10^5 groups may time out where the reference completes. Bounded, not incorrect.

**DDB-P2-8 — INFO (nondeterminism).** In `_term_rows`/`_aggregate_rows`, when different rows fail with different reasons, the reported reason is that of the first failing row in SQL order; the token may vary where the reference is deterministic. Value-free either way.

## Special branches exercised with another legal input (predictions)

| Branch | Input | Predicted outcome |
|---|---|---|
| malformed row, all-valid cells (DDB-P2-1) | `("only-one-column",)` | `ValueError` leak (should be `unsupported-feature`) |
| domain candidate overflow (DDB-P2-2) | 1-row domain + 10,001-proof fanout count | unavailable `domain-row-limit` (ref: complete `("a",1)`) |
| Decimal fanout (DDB-P2-3) | 1 value × 10,001 proofs, `sum` | unavailable `contribution-limit` (ref: `"0.1"`) |
| `mod` divisor 7 | head `mod($n,7)`, n=−5 | `2` (floor semantics; mechanism shared with tested ±3) |
| round tie 2.5 | avg of (2,3) → round 0 | `2.0` ties-to-even (same path as tested 0.5/1.5) |
| min over Rational | single `"1/2"`, `min` | `"1/2"` via shared encode path |
| non-dict aggregate (DDB-P2-4) | `"aggregate": "count"` | `AttributeError` → `execution-failure` |

## What I could not check

- Execution: no runs of the two mandated pytest commands, Ruff baseline (116-finding exception), strict component index vs main/base, issue-171 guards, staged hook checks — the gate ledger items are unevidenced in the packet.
- `gnd/extensions.py` (`DOMAIN_ROW_LIMIT` value, reference aggregate limit semantics, `_aggregate_identity_token`), `gnd/terms.py` (`compare_terms`/`evaluate_term`/`materialize_scalar`, unbound-variable handling), `gnd/exact_numbers.py` (`parse`/`encode`/`literal`/`KINDS`, canonical grammars) — DDB-P2-2/3/5/6 predictions are conditional on these.
- `src/gnd/prepared_derivations.py` (disclosure/admission ordering before execution) is referenced by the spec but absent from the diff.
- The successor fixture's `result_occurrences`/`result_distinct_rows` counts and `tests/fixtures/v62-phase4/models/aggregates.orm.yaml` contents.
- The component graph now records a `check.derivation_duckdb ↔ check.prepared_derivations` cycle (lazy import in `validate_output`); whether the index tool accepts it is unverifiable.

VERDICT: CHANGES_REQUESTED