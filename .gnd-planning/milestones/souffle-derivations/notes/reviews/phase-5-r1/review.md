## Findings

1. **Low (style/robustness)** — `src/gnd/derivation_backend_souffle_projection.py:149–161`: the coverage check binds head, index, `rule` and `source_rule` but never `clause.kinds`. Input: forged plan `replace(first, kinds=())` on the reverse clause. Predicted: `project` accepts it (rule payloads still match); `check_support` then skips capability checks for that clause. Expected per spec F1 ("complete … semantics"): refuse or recompute kinds. I could not show a wrong bound because `_work_bound`'s source is absent; if it trusts `kinds` for recursion/aggregate accounting this re-opens the under-bound class. Label: suspicion with unproven break, evidence-limited.

2. **Low (fail-closed)** — same file, `~34–56` and `~118`: two readers feed `_same_payload` (validated loader for the plan, `YAML(typ="safe")` for the document). Input tried mentally: rule literal `right: 2024-01-01` — ruamel safe yields `datetime.date`; if the validated loader yields a string, `_semantic_type` mismatch → spurious `malformed-result`. Refuses rather than admits; loader not in packet, so unverifiable.

3. **Info** — `src/gnd/derivation_backend_process.py:107–125`: after the leader is reaped, `killpg` targets pgid == dead pid; recycling could signal an unrelated group. Identical to pre-change behavior; results.md disclaims scheduler coverage.

4. **Info** — `derivation_backend_process.py:150–154`: a `private.cleanup()` failure during an earlier refusal now leaks the directory silently (previously the OSError masked the refusal). This is the spec-mandated precedence; behavior change worth noting.

## Verified statically

- `_same_payload`/`_semantic_type`: `ScalarInt(0)` vs `0` → int/int, equal (tested); `True` vs `1` → bool/int, refused; `1` vs `1.0` → int/float, refused; `None` vs `None` equal; `-0.0 == 0.0` accepted (numerically equivalent; no semantic loss found).
- Coverage: per-component `seen == expected.keys()`; omitted, duplicated, index-`0`, index-`True`, foreign head, rule and source-rule typed-literal mutations all raise → `malformed-result` (`tests/test_souffle_derivations.py:~274–330`). Component heads bound to `derivation_strata` of the source document; multi-head recursion accepted (`~296–353`).
- Cleanup: the disappearance wait loop sits in `finally` **before** `private.cleanup()`, bounded by the original monotonic allowance; EPERM counts as present; surviving group → `failed=True` and removal still attempted at the deadline (`test_group_cleanup_waits_within_one_allowance`; the exact-equality clock assertions hold via exact IEEE subtraction near the deadline).
- Precedence: `completed` gates the new `close-failure`, so timeout/execution-failure/resource refusals propagate untouched (`test_cleanup_failure_preserves_refusal_precedence`, both arms); absent group gets no second signal; ungrouped backends (`private is None`) unchanged.

## Could not check

`src/gnd/derivation_backend_souffle.py` (so the "coverage check before `_work_bound` inside `prepare_bundle`" ordering is asserted by tests only, not read), `gnd.model` (`derivation_strata`, `iter_derivation_clauses`, YAML loader normalization symmetry), verification.json, measurement/census artifacts, and the close-r7 inputs; all counts and timings are historical claims. Fixture `phase-5/dynamic-query-successor.json` delta rows match the new subscripts, but the predecessor hash is unverifiable here.

VERDICT: APPROVE