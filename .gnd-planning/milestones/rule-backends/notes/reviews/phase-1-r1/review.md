# Review: C1 prepared constraints adapter (rule_backends / duckdb_check / prepared_derivations)

## Scope and method

I traced every changed runtime path in the packet against the committed tests and the pre-existing code it reuses. The packet contains a diff plus full post-change files; there is no runnable checkout in the packet, so verification is by code tracing cross-checked against the committed tests' asserted outcomes, not by execution. I say so explicitly below where it matters.

## What I verified

**Reuse, not duplication.** `src/gnd/duckdb_check.py:141–147` adds only a `selected` filter to the existing `_evaluate` (default `None`), and `_evaluate_population` (166–258) feeds the same `_relations`/`_queries` SQL. No second SQL implementation exists. Legacy `run()` (line 260) calls `_evaluate` positionally with the old five arguments, so `api.check_duckdb` behavior is unchanged. `src/gnd/rule_backends.py:261+` delegates Python verdicts to `gnd.checker.check` and only projects its rows.

**Request validation.** `src/gnd/prepared_derivations.py:174–208`: list/tuple of 1–64 distinct nonempty `str`, `type(max_examples) is int` (excludes `bool`), `TypeError` for non-bool `unredacted`, `ValueError` for bad refs — matches the spec's approved signature and `tests/test_rule_backends.py::test_selection_and_python_incomplete_are_distinct`. Lock is released on all paths (`finally`), and the refusal envelope keeps `verdicts: []` because the assignment is skipped when `BackendRefused` is raised.

**Physical rows, coverage, rosters.** Duplicates survive to DuckDB (`insert_rows` appends every physical row; uniqueness `QUALIFY` keeps all rows in violating groups — `test_all_native_families_and_raw_prefix` asserts count 3 with two identical rows). Coverage is checked as `facts <= set(population.covers)` (`rule_backends.py` `_native_scope`) before reference evaluation, so a covered-but-empty relation binds as an empty table (vacuous) while missing coverage refuses `incomplete-coverage` even when Python would say vacuous — exactly the tested distinction. Missing `instances` key → empty roster (`population.instances.get(obj, ())` in both `_native_scope` and `_evaluate_population`).

**Refusal ordering and native/reference comparison.** Unsupported shapes, model-wide subtype/derived checks, primitive gates and coverage all refuse before `check_population` runs (verified order in `check_selected_constraints`; `test_unsupported_native_datatype_refuses_before_reference` and `test_mixed_selection_refuses_before_native_execution` pin it). Native rows are validated against a closed envelope (`_NATIVE_BASE`, exact key sets per verdict, count/truncated/example-length invariants) and then compared on type, modality, verdict, exact count and the exact ordered example prefix against reference witnesses (`_native_rows:195–258`). Any divergence refuses whole-batch; no partial verdict path exists.

**Disclosure and bounded examples.** Evidence fields are emitted only when `raw and not RedactionPolicy.from_model(model).active` and native rows exist (`rule_backends.py` end of `check_selected_constraints`); `values_allowed` refuses `unredacted=True` under `customer` per call; `internal` grants without the flag; truncation is recomputed against the caller's `max_examples` from the native 100-row prefix (tests at caps 0/1/100). Refusal envelopes carry only stable, value-free reason codes.

**Standing check — matchers tried with legal inputs differing from fixtures** (traced, not executed):

- `_NATIVE_UNCHECKED` / BindingError forwarding set in `check_selected_constraints`: I enumerated every `BindingError` raise site in `_queries` (5 codes) and `_evaluate_population` (7 codes); both literal sets are complete. A `Decimal`/`Date` object type hits the same `unsupported-shape` branch as the tested `Float` (`_PRIMITIVES` gate), not a crash.
- `constraint.get("scope") == "external"` on uniqueness: external scope refuses `unsupported-constraint` before native; internal/absent proceeds — matches `_queries`' own gate, so the scope check and the SQL agree.
- `sorted(fact_names)` / positional table names, and `ORDER BY ALL` (binary collation) vs Python `sorted` on tuples: UTF-8 byte order equals code-point order, and Boolean/Integer ordering matches; I could not construct a legal typed input where the example-prefix comparison mis-orders.
- Dedup branches (`set(projected)` for mandatory/subset only): SQL `EXCEPT`/`UNION` dedupe; uniqueness keeps multiplicity on both sides — consistent with the count==witnesses check in both directions.
- More than 100 witnesses: `len(examples) != min(count, 100)` plus `witnesses[:100]` compare the same deterministic prefix; a 150-violation legal input passes or refuses, never truncates silently.

## Findings (no verified blockers)

1. **Hardening (traced):** `src/gnd/rule_backends.py` `check_selected_constraints` applies the 5-second deadline to the **python** backend too: a legal large/complex model (e.g., expensive guarded rules at the 100k-cell cap) whose reference check exceeds 5s returns `refused/deadline-exceeded` rather than the checker's verdict. `docs/reference/python-api.md` frames the deadline around "native execution". This is a conservative refusal with a stable reason, not a wrong result; clarify the doc or scope the check.
2. **Boundary inherited from legacy code (conservative):** in `duckdb_check._evaluate`, the vacuous check tests only the constrained fact's table (`sources=[bound]` for mandatory). A legal input with an empty constrained fact but a non-empty roster yields native `vacuous`; if the reference checker instead reports `fail`, `_native_rows` refuses `native-disagreement` — a documented-supported shape refuses rather than mis-verdicting. The vacuous block is pre-existing (unchanged context in the diff); flagging as a qualification boundary to confirm, since I could not execute it.
3. **Could not check:** the docs say refs may be "a named top-level constraint ID or a positional fact constraint reference". Whether `all_rules` (built solely from `ModelIndex.iter_constraints_shared`) contains declared-id spellings depends on `ModelIndex` source not in the packet; note that `test_mixed_selection_refuses_before_native_execution` gives its appended textual constraint `"id": "unavailable"` yet selects it positionally, which is only consistent with positional refs being yielded. Verify the named-ID claim against `iter_constraints` or soften the doc sentence.
4. **Could not check:** `check_selected_constraints` rejects any reference row with a `reason_code` on a non-`unchecked` verdict (`reference-error`). Committed tests show vacuous/decisive rows carry `None`, but I cannot confirm all 16 families do; if any family attaches a reason to a decisive/vacuous verdict, selecting it would spuriously refuse (safe, but a supported-shape gap). Also unverifiable from the packet: `cell_reason`'s Integer range enforcement (an out-of-64-bit value would in any case surface as `native-error`/`unsupported-value`, not a wrong verdict).

None of these produces a wrong verdict on a legal input; the architecture routes every divergence to a stable whole-request refusal, and I could not construct a counterexample.

## Verdict

The change reuses the existing SQL and checker without duplication, preserves typed physical rows, coverage, rosters, request validation, stable refs, modality, bounded deterministic examples, per-call disclosure, the native/refusal distinction, and the legacy direct API, with focused tests pinning each claimed behavior.

VERDICT: APPROVE