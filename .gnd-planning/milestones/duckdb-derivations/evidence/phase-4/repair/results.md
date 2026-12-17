# DuckDB repair candidate

Both scales matched the Python evaluator on all 200 questions. Every fixed timing question ran. Warm evaluation on 620,000 rows was about 11.9 times as fast as Python on the same 20 questions. Loading the snapshot narrowed that difference substantially. At 6,200 rows Python was faster on both comparisons.

| Asserted rows | Paired repetitions | Warm DuckDB | Warm Python | Fresh DuckDB | Prepared Python total |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0618 | 0.0242 | 0.9121 | 0.3854 |
| 620,000 | 3 | 0.0686 | 0.8168 | 3.8352 | 4.0935 |

Times are medians in seconds. Warm columns use evaluation only. Fresh totals include setup. See the ledgers for other arms and per-group setup. Memory fields are cumulative high-water observations or point samples in bytes. Adding samples from separate processes does not establish a simultaneous peak. A count at sampling time can miss short-lived processes.

## Changes against the fifth review

- F1 and F2. The selective 100,001-row case initially refused. Chunked loading keeps input size separate from the candidate work limit. Both orders of the mixed failure now refuse the unsupported selection before execution.
- F3 and F6. Intermediate bounds apply before cancellation. The new Decimal, Rational and Boolean comparisons uncovered a second problem with incompatible operand types. The negative binding and type controls pass after preflight validation.
- F4 and F5. The first caller-overflow test expected a worker refusal. The worker returns one extra row so the public API can report output-limit. The revised tests check both layers. Other cases cover work, cells, wire bytes, actual engine memory pressure under a smaller test cap, aggregate unavailability, independent answers, session reuse and cleanup after a partial table. Ordinary recoverable refusals reset the worker. Interruption or cleanup failure still invalidates it.
- F7 through F10. The full ledgers below are separate from the smoke check. The [adapter reference](../../../../../../docs/reference/duckdb-derivations.md) traces the historical String join refusals. Both earlier 19-refusal results remain historical. The current benchmark used the final worker changes. The first component check required a description of session reuse and the query checks required the new counted inventory. Both passed on rerun.

Only the persistent snapshot protocol changed in the shared worker module. Integration with the one-shot worker changes on the Soufflé branch remains pending.

## Verification and remaining decisions

The [verification record](verification.json) binds the candidate `ebe457f91b888dff46723c6e97527afc862e9969`, the focused tests before and after each edit, and the final checks. The labels red and green identify test stages. The actual outcomes include intermediate failures. The owner approved three measured work turns and one qualification. All four completed. The supervisor regenerated the component and RF6 inventories, including exact occurrence counts. The prior inventory and query ceilings remain in force.

The [small](small.json) and [large](large.json) ledgers use the fixed 200-question generator on beast-3. Other jobs ran concurrently, so timing comparisons apply to these runs only. The launcher checked all tracked src and tools files before the runs and after each scale and compared them with the local source. The ledgers use $RUN and $RUNTIME for private directory prefixes when present. The verification record retains the raw and normalized digests. The scale commands use the isolated project interpreter with the candidate source first on the import path.

The [repair gate](../../../notes/phase-4-gate.md) permits the byte-identical pre-existing Ruff output only. The 116 findings reproduced with SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The strict component checks passed. The optional project rules check exited 2 because dev/components/rules.json is absent. It did not run. Manual staged checks passed for the candidate.

The [fifth panel](../../../notes/reviews/close-r5/FINDINGS.md) reviewed earlier code. Independent review of this diff and four valid reviews of the updated close evidence remain pending. This note records a local candidate only. Backend admission, integration and closure of #443 remain outside this decision.
