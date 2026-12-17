# Soufflé phase 4 repair results

The candidate addresses the two [independent phase 3 findings](../../../notes/reviews/phase-3-r1/FINDINGS.md). Review of the repairs is pending. Phase 3, phase 4 and milestone closure remain open. The public registry still treats Soufflé as unqualified.

## Round six findings

**F1 and F5. Worker cleanup and executable identity.** On Darwin, exit 7 before the first frame raised PermissionError in ten of ten original trials. After the change the same probe returned execution-failure in ten of ten trials. The worker signals creation of its process group. The parent attempts a nonblocking reap before signaling that group, including when descendants outlive the leader. Tests exercise an unrelated process, a surviving descendant, a stalled worker, a partial frame and cleanup of the parent-owned directory. The five-second request deadline and separate one-second cleanup allowance remain in force. The tests observe these scenarios only. They cannot guarantee termination of a group that the OS denies permission to signal.

The bridge and driver now use the same version and word-size checks. A trailing space after 2.5 used to pass only in the bridge. Both accept it now. Wrong versions, wrong widths and executable changes are covered. Both measurement runs used the pinned 64-bit Soufflé 2.5 executable with SHA-256 `0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`.

**F2. Aggregate work.** The stratification check rejects an aggregate dependency inside its own recursive component. It permits a count sourced outside a positive cycle to circulate within that cycle. A plan regression exercises the latter shape with two count values and a downstream join against 6,000 rows. The work estimate now includes those possible values. It also budgets a conservative worst case of n² + 2n for an anchored count helper. A single group of 315 passes and 316 exceeds 100,000. These checks bound potential work. They do not demonstrate that the native optimizer performs a quadratic scan or establish the reviewer's exact 200,000-pair estimate.

**F3. Resource classification.** Using reduced row, cell and byte limits previously produced malformed-result. Equality and one-over tests now exercise each boundary. The additional probes below used the default caps on beast-3. Each returned resource-limit with zero renderer calls.

| Selected input | Population bytes | Input rows | Encoded cells |
|---|---:|---:|---:|
| One body atom with 400 long string values | 12,024,141 | 400 | 800 |
| Negation over 100,001 blocked identifiers | 3,989,858 | 100,017 | 100,017 |
| Five roles with the digits of each zero-padded number from 00000 to 80000 | 8,480,357 | 80,001 | 400,005 |

**F4 and F6. Selection and refusal order.** With more than 12 MB of unrelated instances, the native test produced the expected two-column answer from the selected data. Inheritance and reference dependencies survive projection. The tests cover rejection of a missing objectifying fact, an excluded guard and a crossing constraint, as well as preservation of a selected guard. Unsupported exact expressions and explicit-domain counts take precedence over excessive work in the valid mixed model. Stale model bytes still fail validation. External reference populations remain outside the standalone API.

## Changes during verification

The second measured turn produced a disconnected variable in the precedence test. The requalified turn connected the added atom to the existing binding. In that turn two default regressions failed before the projection repair and passed afterward. A new native test stopped at unqualified-backend both times. The owner authorized an unmeasured change limited to temporary test registration of the private adapter. The before and after test digests are in the verification record. All 43 default and 15 native tests passed after that correction. The source used for the benchmarks was unchanged by the test correction.

The component suggestions were considered individually. Recovery verification checks a different bundle format. Semantic snapshot rows cannot select a source-bound fact and object closure. Artifact removal would mutate the file whose identity the runtime needs to preserve. None provides the operation required here. The bridge reuses the existing Soufflé renderer, bundle verifier and declared reference vocabulary. The inventory adds eight dynamic occurrences. Direct query reads remain at 304 with the same ceiling of 365.

## F7 and F10. Workload and timing

Both scales matched Python and the expected answers for 129 of 200 questions. The other 71 comprised 69 unsupported features, including all 30 explicit-domain aggregate questions, and two resource refusals. There were no mismatches, omitted cases or timed refusals. Each fitting projection used 5 to 72 input rows. No single program processed the entire large snapshot.

| Asserted rows | Repetitions | Timed heads per arm | Soufflé seconds | Python seconds |
|---:|---:|---:|---:|---:|
| 6,200 | 5 | 12 | 7.0828 | 0.0838 |
| 620,000 | 3 | 12 | 16.2515 | 0.0733 |

Each number is the median of the per-repetition sums over the 12 supported queries in the fixed set of 20. Eight were excluded before timing, including both resource refusals. The driver alternated arm order on prepared snapshots and measured each call to evaluate_result. The driver recorded 120 small and 72 large observations across the two arms. Python was faster in both runs. Elapsed time includes projection, worker launch and engine initialization. In the separate coverage pass, each of 129 fitting cases per scale recorded two private child launches. Median combined launch durations were 4.98 ms on small and 9.77 ms on large. Public startup is unknown. Driver and direct-child RSS values are cumulative high-water marks. They exclude engine grandchildren of the public worker and cannot establish a per-query or simultaneous process-tree peak. There was no OS process census.

## F8 and F9. Review status and checks

The final focused run on beast-3 passed 15 native tests, the measurement smoke test, 104 direct tests, 78 consumer tests, 592 affected tests, 940 issue 171 guard tests and 238 additional layer, inventory and export checks. These selections overlap. The first verification wrapper looked for a missing alias of the lint baseline after the checks ran. A direct byte comparison passed. The complete rerun with the corrected baseline filename produced the recorded results. No full-suite pass is claimed.

## Evidence and remaining decisions

The [verification record](verification.json) binds the candidate `021163c3df34064e1154a94daad7d8f96ca4e8b1`, the focused tests at each measured stage and after the test setup correction, and the final checks. The labels red and green identify test stages. The actual outcomes include intermediate failures. The owner approved the initial qualification and three work reservations. Two work turns completed. The supervisor charged the third reservation but refused dispatch after a configuration fingerprint change. The owner approved a fresh qualification and one turn on a separate ledger. Both completed. The three completed implementation turns passed usage checks. The test registration correction was separately authorized and unmeasured. The supervisor regenerated the component and RF6 inventories, including exact occurrence counts. The prior inventory and query ceilings remain in force.

The [small](small.json) and [large](large.json) ledgers use the fixed 200-question generator on beast-3. Other jobs ran concurrently, so timing comparisons apply to these runs only. The launcher checked all tracked src and tools files before the runs and after each scale and compared them with the local source. The ledgers use $RUN and $RUNTIME for private directory prefixes when present. The verification record retains the raw and normalized digests. The scale commands use the isolated project interpreter with the candidate source first on the import path.

The [repair gate](../../../notes/phase-4-gate.md) permits the byte-identical pre-existing Ruff output only. The 116 findings reproduced with SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The strict component checks passed. The optional project rules check exited 2 because dev/components/rules.json is absent. It did not run. Manual staged checks passed for the candidate.

The [sixth round](../../../notes/reviews/close-r6/FINDINGS.md) reviewed earlier code. Independent review of this diff and four valid reviews of the updated close evidence remain pending. This note records a local candidate only. Backend admission, integration and closure of #443 remain outside this decision.
