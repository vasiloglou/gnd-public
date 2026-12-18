# Round ten · private DuckDB dispositions

Five valid reviews met the project requirement on e06d12b0. Codex and Kimi approved. Qwen, Gemini and GLM requested revisions. Claude failed and contributed no opinion. All five concerns have anchored evidence in the [report](PANEL-REVIEW.md). The [verification ledger](../../../evidence/close/verification-r10.json) and [review scope](scope.md) identify the candidate. The following calculations and controls followed the review. There was no further code change or new panel.

## DB-C3-timing · Qwen and GLM · resolved

The driver uses the first tested prefix length with a lower median warm DuckDB time than prepared Python. Each prefix has three paired repetitions and equal answer digests. The first such length is one at both scales. The result can reverse at later lengths. This field is independent of the fixed twenty-head comparison. It does not indicate recovery of startup cost or a persistent lead.

| Prefix | Small DuckDB seconds | Small Python seconds | Large DuckDB seconds | Large Python seconds |
|---:|---:|---:|---:|---:|
| 1 | 0.002954 | 0.004576 | 0.009805 | 0.104407 |
| 2 | 0.003475 | 0.006620 | 0.010661 | 0.320677 |
| 4 | 0.005866 | 0.008325 | 0.012705 | 0.340016 |
| 8 | 0.008001 | 0.010250 | 0.014818 | 0.418817 |
| 16 | 0.020725 | 0.014172 | 0.026732 | 0.525543 |
| 20 | 0.031499 | 0.016936 | 0.035386 | 0.616368 |

Recomputed from the [small](../../../evidence/phase-7/repair/small.json) and [large](../../../evidence/phase-7/repair/large.json) ledgers. Small wins at 1, 2, 4 and 8, then loses at 16 and 20. Large wins at each sampled size. The main 20-head experiment uses five small and three large samples. It supports only the large warm acceleration claim. The driver maintainer should use a descriptive label on any future presentation.

## DB-C1-roster · Gemini · reproduced and bounded

[Private controls](private-controls.txt) on beast-3 confirm that supports_plan alone accepts a malformed request roster. Empty, duplicate and unknown requests all refused before returning rows. Missing components and a foreign clause head with an explicit request refused preflight. Legacy plans without a request field can pass that check. In the direct controls a missing component produced malformed-result and the foreign clause produced unsupported-feature. Keep source validation, the builder, execution and the output validator together. The integration maintainer owns unified private roster preflight under #443 before exposing any new caller.

## DB-C2-average · Gemini · reproduced outside validated inputs

A hand-built unrounded Integer average projected into Rational passed preflight. Empty input gave an empty relation. Inputs 1 and 2 gave term:head-non-integral with no rows. Both the Python and DuckDB prepared routes rejected this model before evaluation because the aggregate requires rounding. The supported Rational-input mean remains separate. Preserve the legacy private observation and require an explicit average projection proof before expanding private callers under #443.

## DB-C2-literals · Gemini · reproduced outside validated inputs

A hand-built direct projection accepted the strings 1.5 and 3/2 as exact wire values. The model validator rejects those String constants for Decimal and Rational at either size, before either engine receives them. The Integer copy control agreed on both empty and populated data. Direct manual plans cannot establish source typing. The integration maintainer owns eliminating this ambiguity at the private boundary under #443.

## Decision boundary

The private qualification uses validated models and the normal builder. Do not use manual plans to work around a failed translation or treat supports_plan as a correctness guarantee. The [failure procedure](../../translation-refusals.md) requires stopping on an unproved translation and asking the running coding assistant for a verifiable alternative. These controls do not authorize registration. Reopen on any admitted counterexample, changed source validation or new consumer that bypasses the builder.
