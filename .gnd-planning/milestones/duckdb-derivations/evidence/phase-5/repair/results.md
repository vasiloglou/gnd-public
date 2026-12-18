# DuckDB phase 5 results

The original Decimal example now returns exactly one pair on 100,001 rows. Both scales of the 200-question workload matched Python. The new code still requires independent review and a separate close panel. The [sixth attempt](../../../notes/reviews/close-r6/FINDINGS.md) yielded two valid reviews and did not meet the four-review gate.

## Work and numeric limits

The private session evaluates the predicates before counting a surviving binding and counts before DISTINCT. It can eliminate false first equality or inequality predicates for same-type, canonical Decimal or Rational columns of at most 18 characters. Each comparison product in that range has at most 36 digits. Longer operands still reach checked arithmetic. The remaining path fetches 1,024 rows at a time, keeps predicate order, enforces the 38-digit proof and charges surviving bindings against the remaining 100,000-row budget. This change does not relax the worker deadline, memory setting, returned-cell limit or disclosure rules.

The first focused run exposed seven native failures on the preceding implementation. All 64 native cases then passed. A separate public comparison with Python returned the same answer twice on each of the original and shifted inputs. The shift added 10^18 to both columns, forcing the longer spelling path. The second measured turn only added or strengthened tests, so there is no separate red stage for it. The 69-case native run on beast-3 covered the public API, 18 and 19 character boundary, overflow, comparison order and distinct input proofs that collapse to the same output. The existing numeric projection is reused through separate predicate and head helpers. The needs round-trip checker evaluates a different kind of binding and provides no equivalent typed predicate execution.

## Measured workload

| Asserted rows | Pairs | Warm DuckDB | Warm Python | Fresh DuckDB | Prepared Python total |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0492 | 0.0214 | 0.8281 | 0.3618 |
| 620,000 | 3 | 0.0522 | 0.7096 | 3.4472 | 3.6525 |

Medians in seconds on the same 20 fixed heads. DuckDB 1.5.5 ran every timing question. Warm evaluation was about 13.6 times as fast as Python at 620,000 rows. Python was faster at 6,200. Including preparation substantially reduces the large-scale advantage. The workload has no general crossover guarantee. The memory observations sum live process samples. They do not establish a simultaneous tree peak.

The earlier close report link correction passed all three overlapping checks on unchanged application code. The new repair received its own focused verification. The initial reviewer reports and phase 4 record describe earlier revisions.

## Verification and remaining decisions

The [verification record](verification.json) binds the candidate `a19dfdb0ff85a3b13e35d7e38dae5ed14a566fff`, the regression history and the verified final source manifest, and the final checks. The labels red and green identify test stages. The actual outcomes include intermediate failures. The owner approved up to three measured turns and a separate qualification. Two turns and the qualification completed. The supervisor regenerated the component and RF6 inventories, including exact occurrence counts. The prior inventory and query ceilings remain in force.

The [small](small.json) and [large](large.json) ledgers use the fixed 200-question generator on beast-3. Other jobs ran concurrently, so timing comparisons apply to these runs only. The launcher checked all tracked src and tools files before the runs and after each scale and compared them with the local source. The ledgers use $RUN and $RUNTIME for private directory prefixes when present. The verification record retains the raw and normalized digests. The scale commands use the isolated project interpreter with the candidate source first on the import path.

The [repair gate](../../../notes/phase-5-gate.md) permits the byte-identical pre-existing Ruff output only. The 116 findings reproduced with SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The final focused verification ran on beast-3 with hashes checked on transfer and after verification. The strict component checks passed. The optional project rules check exited 2 because dev/components/rules.json is absent. It did not run. Manual staged checks passed for the candidate.

The [sixth round](../../../notes/reviews/close-r6/FINDINGS.md) reviewed earlier code. Independent review of this diff and four valid reviews of the updated close evidence remain pending. This note records a local candidate only. Backend admission, integration and closure of #443 remain outside this decision.
