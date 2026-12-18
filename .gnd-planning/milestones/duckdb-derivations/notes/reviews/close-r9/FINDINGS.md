# Round nine findings

**Keep the milestone open.** Four valid reviewers requested revision. All were complete. Seven of eight concerns had anchored evidence. The unanchored Codex private-plan concern was independently reproduced and also raised by Qwen and GLM. Claude and Kimi exited unsuccessfully. See the [scope](scope.md), [report](PANEL-REVIEW.md) and [synthesis](synthesis.json).

## F1 · Unrequested intermediate rows

**Blocking, reproduced on beast-3.** Gemini identified a return-budget problem. Create 20,000 distinct rows with six Integer roles a through f. Derive first and second as consecutive copies of all six columns. Request only the final single relation using temporary in-process registration. The test used two different final rules.

- [Filter probe](filter.txt) · Set every column to the row index from 0 through 19,999. Select a = 1 and return a.
- [Count probe](count.txt) · Fix b to 1. Group by b and count distinct a over a. Expect the one row (1, 20000).

Both returned exactly one correct row through Python with max_rows of 1,000 and 10,000. DuckDB returned the correct row at 1,000 but refused resource-limit with empty extensions at 10,000. The first intermediate consumes 10,001 × 6 = 60,006 cells. A second such prefix exceeds the 100,000-cell return budget before delivery of the requested head. Keep the real work charge. Exclude unrequested materializations and discard overflowing prefixes before output transfer.

## F2 · Type checks before SQL

Gemini’s concern was partly reproduced. The [private control](private-types.txt) used two String roles as group and value. A String sum passed supports_plan. Empty input returned an empty relation, while one row refused unsupported-feature. A String less-than post-filter on a grouped count also passed preflight and ran on a populated input. A separate direct String projection into an Integer head refused correctly at both sizes. These private controls do not show that the public model validator admits every such shape. Require conservative type admission before execution.

## F3 · Malformed private plans

Codex, Qwen and GLM identified the missing role entry. The [independent review ledger](../phase-6-r1/FINDINGS.md) records the direct KeyError reproduction. Return a controlled refusal before public admission. The public builder normally fills every role entry.

## F4 · Registration

Codex identified the C3 enablement criterion. The unmodified registry returned unqualified-backend, as both public probes show. The tests explicitly inject a private adapter. That evidence does not establish public activation. At the reviewed revision this decision remains open. Preserve #443 for integration.

## F5 · Memory boundary

GLM raised the scope of the cap. The [new measurements](../../../evidence/close/memory-r9/results.md) record the highest observed concurrent group RSS of 372,031,488 and 2,886,729,728 bytes. The large driver alone had a kernel RSS high-water mark of 2,727,772,160 bytes. The largest observed child kernel physical footprint high-water mark on large was 104,530,544 bytes. The 256MB setting controls the DuckDB engine. No bound on total driver or process-group RSS is enforced. Report that distinction in any later integration decision.

## F6 · Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

GLM requested the explicit answer. The [phase 6 controls](../../../evidence/phase-6/repair/results.md) support signed Integer, canonical Decimal and Rational with checked 38-digit intermediate bounds, short exact equality pruning through 18 characters and checked evaluation for longer operands. Rounded Float results are final only. The exercised recursion is positive binary reachability, with cycle, diamond, empty and negative higher-stratum controls. These results do not qualify unrestricted recursive queries or all projection and filter types.

All 200 questions matched at both scales in the new observed and unmonitored runs. At 620,000 rows, median warm evaluation for 20 heads was 0.037195 seconds against 0.538886 for Python, about 14.5 times faster. At 6,200 rows DuckDB took 0.030318 seconds against 0.015869. This is a workload-specific result. The one-row failures above sit outside that corpus and prevent general qualification.
