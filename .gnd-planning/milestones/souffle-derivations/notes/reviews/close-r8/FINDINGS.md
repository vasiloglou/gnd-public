# Round eight findings

**Keep #30 open.** Codex, Qwen and GLM returned complete reviews requesting revision. Claude and Kimi exited unsuccessfully and Gemini via agy timed out. The launcher reached its internal threshold of three. The owner requires four distinct valid reviews in one run. No synthesis or finalization was performed. These are follow-up investigations by the maintainer. See the [scope](scope.md) and [manifest](run-manifest.json).

## How much of the workload fits the verified limits and what happens beyond them?

At each scale 129 of 200 questions (64.5%) matched both Python and the hand answers, 69 were unsupported and two archive joins refused for resource limits. The [phase 5 results](../../../evidence/phase-5/repair/results.md) retain the denominators and raw samples. A refusal supplies no partial answer. Only 12 of the 20 preselected questions qualified for timing.

GLM raised a valid question about the equality of these partitions, with an unanchored citation. We checked every fit entry in the [small](../../../evidence/phase-5/repair/small.json) and [large](../../../evidence/phase-5/repair/large.json) ledgers. The [per-head table](fit.csv) extracts the recorded projected rows, encoded cells, proved intermediate work and bundle bytes. All 129 matched across scales on all four fields. All used projection.

| Heads per scale | Input rows | Encoded cells | Proved work |
|---:|---:|---:|---:|
| 40 | 24 | 48 | 24 |
| 30 | 15 | 15 | 24 |
| 20 | 64 | 112 | 2,304 |
| 19 | 72 | 120 | 6,924 |
| 10 | 19 | 19 | 60 |
| 9 | 9 | 14 | 26,933 |
| 1 | 5 | 10 | 26,717 |

The generator holds 120 rows in the eight core tables fixed and varies only the 65 archive tables. The two archive joins q_join_00 and q_join_01 read 94 rows in each of archive_00 and archive_01 at small scale and 9,537 in each at large scale. The conservative cardinality product at small scale reaches 94 × 94 × 12 = 106,032 after category. The first two factors alone exceed 100,000 at large scale. Both refuse before emitting a result. These bounds do not measure actual join fanout. The large run exercises original document handling (31,761,809 population bytes) and projection, with at most 72 input rows and 26,933 proved work units per successful question. It gives no evidence of native execution near the 100,000-row ceiling.

Qwen flagged the lower Python median. Recomputing pooled medians over 60 small and 36 large successful samples gives 0.005848 and 0.004834 seconds for Python, 0.546401 and 1.090773 for Soufflé. Prepared Python timed the same small selected relations after loading. The native path also processes the original snapshot for projection. Concurrent checks and differing repetition counts prevent causal attribution of this timing change. No scaling or speedup claim follows.

## Private controls and cleanup

- Codex raised the private clause kind and directory cleanup findings from the [independent review](../phase-5-r1/FINDINGS.md). Both remain open hardening items. Changing a kind tag did not change the measured four-row bound or result. Validate tags against normalized source at integration. If directory deletion fails during another refusal, preserve the earlier public reason and record cleanup diagnostics privately.
- Qwen identified the empty assertion case. In a beast-3 probe selecting q_join_02, the prepared reader admitted both an absent q_join_03 and an empty list for it. The projected bytes had identical lengths and hashes. There was no asserted tuple to lose. A one-row assertion failed population validation and direct projection refused unsupported-closure. Clarify this distinction in the projection comment at integration.
- Qwen also identified a distinct worker double fault. A synthetic compile refusal of unsupported-feature reached the worker pipe unchanged with successful close. When close also raised, the worker sent close-failure. This reproduces a difference from parent cleanup precedence. Retain as a shared supervisor hardening item under #443. The probe did not expose result rows. See the [probe output](controls.txt).

No replacement panel, production changes or public registration are included in this round. Keep #443 open.
