# Phase 5 · Measure PyRel 2.5.0 under the original deadlines

This supplemental repair follows the [plan](pyrel-derivations-plan.md), the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase), the preceding [repair](phase-4-spec.md) and its [measurements](../evidence/phase-4/repair/results.md). The owner suggested PyRel 2.5.0. Its package requires DuckDB >=1.5.6 and <2. Use 1.5.6 for this candidate only. Preserve all evidence for 1.30.1 on DuckDB 1.5.5 separately. The earlier pair missed the small first launch at 5.334 seconds and the large follow-ups at 5.001, 5.039 and 5.137 seconds. The fifth panel's F1 and F2 remain open. The earlier phases and unresolved qualification are historical inputs. This decision grants no publication or registration.

## Required behavior

1. Enforce a single request budget covering process startup, transfer, compilation, selection, decoding and validation. A result at or beyond the deadline is a timeout. The parent owns cleanup and reaps the entire native group, including when the outer controller exits first. Test stalled startup and execution, late child writes, a subsequent clean call, private directory disposal and the safety of unrelated processes. Preserve the separate one-second cleanup allowance. Keep the other engines unchanged.
2. Reduce real cold startup and per-head execution overhead under PyRel 2.5.0 and DuckDB 1.5.6. Use a dedicated interpreter for derivations and verify both exact versions before any generated query. Keep the pinned tutorial environment and other GND runtime paths unchanged. Test explicit mismatch against the old pair. Preserve the isolated local process per batch, typed results, exact version checks, bounded transfers, failure order and all public restrictions. No prewarming, cache substitution, in-process execution of the generated program, Python fallback, change in timing scope, threshold increase or removal of failures.
3. Test discriminating legal inputs with multiple shapes, renamed roles, empty and shared data, negatives, aggregates and recursion. Preserve per-head semantics, row identity, coverage and absence of unsolicited output.
4. Run the first 15-head fresh batch before coverage, compare all 200 questions at each scale and preserve five and three paired samples. Keep preparation and evaluation timings distinct and report the end-to-end target of five seconds. Retain every miss. Do not claim qualification on incomplete data. Investigate cleanup separately from speed.

## Scope and evidence

Only the private PyRel adapter, isolated worker, tests, measurement and reference, with no change to shared dispatch. Reuse the private adapter and the one-shot worker. The supervisor owns generated inventories and checks. Keep the other two branches independent. No change to the persistent session or to Soufflé. A shared process edit needs integration checks before admission.

Reproduce each failure before repair and retain the outcomes. A frozen selection failure blocks completion except for the authorized identical Ruff baseline. Independent phase review, a new four-review close panel and any merge require separate decisions. Keep #443 open.

## Verification

Run the frozen commands on the candidate. Require zero unexpected skips, mismatches or new findings. Also run affected tests, issue 171 guards, strict component checks against main and the phase base, changed consumer and layer checks. Apply the exact historical Ruff exception only. Preserve prior measurements and report benchmark eligibility and failures. Pending independent diff review prevents phase completion. A later close requires four valid reviews on the then-current evidence.

    uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    uv run ruff check
    uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short

dvt-verification {"driver": "codex", "slow": {"command": "uv run pytest -q -m \"evidence or census\"", "trigger": "Separate owner selection for historical or census claims", "reason": "Focused checks cover the changed runtime and consumers"}}

dvt-estimate {"source": [60, 1000], "tests": [80, 900], "fixtures": [0, 180], "generated": [0, 180]}
