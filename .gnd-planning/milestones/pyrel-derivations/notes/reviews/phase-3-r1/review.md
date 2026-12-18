## Findings

1. **LOW — admission/compile divergence, and a test fitted around it.** `src/gnd/derivation_backend_pyrel.py:752–775` (`_preflight_clause`) with `tests/test_pyrel_derivations.py:707`. Input: clause aggregate `{"fn":"sum","of":"$x","over":[],"as":"$n"}` where `$x` binds a **String** role. Expected: `supports("aggregate", …)` returns False, matching `_prove_clause`'s compile-time refusal (operand must be an Integer interval variable). Actual: preflight only checks `$x` is body-bound, so `supports`→True; refusal happens later, after a compiler process spawn. No wrong answer, but the phase‑3 "audit admission against actual compilation" is masked — the test skips its `supports` assertion for exactly this case (`if change != "aggregate"`).

2. **LOW–MED — event-log parser rejects its own documented partial traces.** `tools/measure_pyrel_derivations.py:75–93, 96–119`. Input: log with a torn final line from a SIGKILLed worker, e.g. `worker_launch_att` or `timing:{"stage":"cont`. Expected: tolerate, since docs promise incomplete traces are retained. Actual: `AssertionError("unknown worker lifecycle event")` or uncaught `JSONDecodeError` inside `save()` aborts the run, potentially losing post-kill coverage/timed data and the retained-miss ledger. Limit: each event is one short append; tearing is possible but unproven.

3. **STYLE — literal-suffix fast path.** `src/gnd/derivation_backend_pyrel.py:324–327`. Input: `model.orm.JSON`. Result identical via the YAML reader; only the strict-JSON path is skipped. Exporter-reader limit parity could not be checked (source not in packet).

## Verified statically (matchers tried)

- `_recursive_shape` (pyrel.py:79–140): right-linear renamed `reach(p,q),edge(q,r)`; left-linear atom-reordered; `edge(a,m)∧reach(m,z)`; correctly refused `edge(a,z)∧reach(a,m)`, backwards `reach(z,m)`, middle∈endpoints, `first==last`. No false accept/refusal found; refusal precedes worker launch (`test_static_refusal_precedes_controller_start`).
- Typed count (tests ~1163): `(g,i1),(g,i2),(h,i1)`, paths `i1→p1,p2`, `i2→p3`, worth all 7 → `[["g",2]]` (not 1 or 3); `n=2` filter drops `h`; empty typed → `[]`; both private and public APIs.
- Tagged grouping (pyrel.py:361–381, 495–507): same-signature heads share one selection, per-head rows independently validated, unknown tag raises, empty heads preserved; worker re-dedups/sorts per head.
- Deadline/reporting: single `end` spans compile→validation (`derivation_backend_process.py:151–196`); `>= end` → timeout; separate cleanup allowance; first-fresh batch before coverage; `complete` requires zero misses, all first/timed attempts ok, full 200-head coverage; observed counts vs structural estimates separated; every miss retained in `native_attempts`/`deadline_misses`.
- Earlier failures (phase 3/4 deadline misses, module-import and Darwin group errors) were repaired in later phases; the final phase 5 run met 5 s with prior misses preserved and disclosed. No unresolved phase‑3 defect found on the final revision beyond items 1–2.

## Could not check

`pyrel_rules`/`_Names` collision internals; `_parse_document` limit parity; actual PyRel 2.5.0 tagged-union semantics (native tests reported green, not executed); ledger/verification JSON contents; real torn-append likelihood.

VERDICT: APPROVE