# Round five findings

Four complete responses requested revision. GND validated the [report](PANEL-REVIEW.md) and [synthesis](synthesis.json) against [the manifest](run-manifest.json). All 12 concerns had anchored evidence. This establishes citation matches. The checks below distinguish reproduced behavior from open allegations.

**Close pending.** The independent review threshold is satisfied. Required repairs remain. No delegated close ruling, public admission, release or merge follows. The milestone owner retains responsibility for authorizing a repair phase. Keep #443 open.

| Fix | Reviewer | Concern | Class | Evidence and disposition |
|---|---|---|---|---|
| F2 | codex | mixed-failure-precedence | blocking | Open. The recorded answer defers mixed failure precedence. Exercise simultaneous faults against the shared refusal ordering before close. |
| F7 | qwen | measurement-requirement-runs-smoke-only | hardening | Clarify. The frozen smoke and full drivers are separate. Results link both source hashes and ledgers. Preserve complete CLI invocations in the next record. |
| F1 | gemini | base-ingest-row-cap-and-large-scale-claim | blocking | Reproduced. Direct session construction with one covered Integer column and 100,001 distinct rows returned resource-limit before filtering. The large corpus size alone cannot establish selective eligibility. |
| F3 | gemini | unbounded-exact-term-and-filter-intermediates | blocking | Reproduced at projection. With Decimal x equal to 10^19, project accepted (x times x) minus (x times x) and returned zero despite a 39-digit intermediate. The shared bit limit is distinct from the claimed decimal width. No incorrect final numeric value was observed. |
| F4 | gemini | missing-c2-c3-exhaustion-and-differential-evidence | blocking | Open. Existing unavailability and wire tests do not establish every required exact boundary, native memory pressure and Python differential result. |
| F5 | gemini | session-invalidation-and-partial-table-leak-on-refusal | hardening | Investigate. Separate normal refusals from interruptions and test reuse and table cleanup across components. |
| F6 | gemini | dict-check-rejects-variable-exact-numeric-comparisons | hardening | Investigate. Check the nonaggregate filter path with each claimed type and a legal comparison before extending the supported subset. |
| F2 | gemini | deferred-capability-checks-invert-mixed-refusal-precedence | hardening | Open with F2. Test compile-time checks against earlier execution failures and verify precedence. |
| F8 | gemini | post-reset-rss-sample-misses-worker-peak-memory | hardening | Clarify. Memory observations are samples. Do not infer a peak at execution or a launch census. |
| F2 | glm | gnd-mixed-failure-ordering-unverified | hardening | Open with F2. Keep the mixed-failure exclusion explicit until verified. |
| F10 | glm | gnd-lint-baseline-waiver-narrow | hardening | Accepted exception only for these bytes. The approved intake, baseline and rerun digest are recorded in the results. Any changed finding requires a new ruling. |
| F9 | glm | gnd-string-join-refusal-no-regression-link | hardening | Open. Tie the 19 earlier refusals to the string join change and a regression case. |

## Independent checks

The following observations use the exact candidate on which the panel ran. They are diagnostic checks outside the frozen packet.

```text
100001 unique Integer inputs resource-limit at session construction, before any filter
```

To reproduce, pass one covered Integer relation with IDs 0 through 100000 to _Session before evaluating a filter. For the separate width case, call derivation_backend_duckdb_numeric.project with a Decimal result and two identical products as subtraction operands.
