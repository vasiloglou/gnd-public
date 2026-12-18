# DuckDB round seven

**Revision required.** Codex, Qwen, Gemini via agy and GLM returned four valid reviews on bd90b2fe. All four requested changes. Claude hit its weekly limit and Kimi failed to run the prompt. Both exited nonzero. The [manifest](run-manifest.json), [synthesis](synthesis.json) and [report](PANEL-REVIEW.md) preserve the individual citations and dispositions. No pooling or retries. No close, registration or publication. Keep #443 open.

The pinned launcher ran the following command, which exited 0. Finalization also exited 0. The harness minimum of three was superseded by the owner's four-review rule.

    "$P" tools/run_gnd_review_panel.py "$R/request.json" --out "$X/close-r7-run" --reviewer-timeout 600 --overall-timeout 900

Here P is dvtm 0.2.45's dvt-python, R is this directory and X is the private milestone state directory. See [scope](scope.md) and [checks](../../../evidence/close/verification-r7.json).

## Findings and next steps

1. **F1, Gemini, confirmed blocker.** On beast-3 use the two Decimal columns in the [boundary experiment](../../close-delta-r7.md), both set to 1, and a distinct Integer proof from 0 through n−1. Filter the equal pair and project just those two columns into selected. Query a self-join selected(a,b), selected(b,c) projecting (a,c), then in a separate call group selected by a and sum b over b. The Python answer is (1,1) each time. Both engines agree at 1 and 315. At 316 DuckDB refuses the join. It charges 316 + 316² = 100,172 instead of 316 + 1. At 10,001 the sum becomes unavailable with aggregate:contribution-limit and the join still fails. See [all public outcomes](strata.txt). The temp table insert in _Session.run retains repeated term projections. DISTINCT in _collect_head applies only to the returned rows. The aggregate insert shares this risk, though the example proves the term case. Charge proofs at their own stage and store unique output tuples for downstream use.
2. **F2, all four, confirmed blocker.** Three public timeouts at exactly 100,000 qualifying proofs. An unbounded private diagnostic took 15.843 seconds. Preserve the 100,001 refusal and the five-second deadline. Batch the insert and avoid repeated pure projections while preserving failure order. Retain both public boundary controls.
3. **F3, Gemini, partial confirmation.** A private plan rounds avg(1,2) to 2.0. A second clause joining that head to itself on the Float and reading the two source IDs is admitted and returns both IDs. A direct Float equality filter is refused. This demonstrates an admission gap for downstream joins, with no numerical error established. Limit rounded results to final use and test dependencies.
4. **F4, Gemini and GLM, hardening.** Single equality evidence does not qualify six-figure mixed predicates or reordered filters. Measure those separately. Only push comparisons proven to preserve exact failure order.
5. **F5, Qwen and Gemini, and F6, GLM, answered below.** The timing summaries are separate measurements.
6. **F7, GLM, owner exception.** The [retained Ruff baseline](../../../evidence/ruff-baseline.txt) matches the close output byte for byte. The [phase decision](../../phase-5-gate.md) records the exception. Ruff still exits 1. No other nonzero check is covered.

## Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

The tested 38-digit intermediate policy, short canonical equality pruning and longer checked operands passed the [focused cases](../../../evidence/close/results-r7.md). The evidence includes signed Integer controls, Decimal, Rational, cycle, diamond and empty closure tests and negation above positive binary reachability. It does not qualify unrestricted Float intermediates, arbitrary recursion, duplicate-heavy workloads or all downstream consumers.

The [small](../../../evidence/phase-5/repair/small.json) and [large](../../../evidence/phase-5/repair/large.json) ledgers report the first faster tested warm prefix at **one head** for both populations. Three samples per prefix show a DuckDB median win at 1, 2, 4 and 8 on small, and additionally 16 and 20 on large. This is not a monotone threshold. No population crossover was located between 6,200 and 620,000 rows. At the full 20-head batch the warm evaluation medians favor Python on small and DuckDB on large.

| Seconds by scale | Small | Large |
|---|---:|---:|
| Fresh DuckDB total | 0.8281 | 3.4472 |
| Python fresh preparation and one batch | 0.3618 | 3.6525 |
| Python fresh preparation and 20 individual evaluations | 0.4297 | 3.4531 |
| DuckDB warm evaluation only | 0.0492 | 0.0522 |
| Python batch evaluation only | 0.0214 | 0.7096 |
| Native probe ingest | 0.007231 | 0.017070 |
| Compile 27 clauses | 0.000511 | 0.000342 |
| Execute | 0.049404 | 0.039709 |
| Collect and decode | 0.003511 | 0.002271 |
| Validate | 0.000697 | 0.000679 |
| Setup probe for 1, 10, 100 groups | 0.00188, 0.00953, 0.07944 | 0.00158, 0.00667, 0.05121 |

Each fresh Python arm uses a single snapshot. The native probes are separate from batch totals. The RSS samples saw two processes for DuckDB and one for Python in both workloads. These are sample counts only. The 200-question parity results stand for their exact inputs. F1 and F2 prevent broader qualification.
