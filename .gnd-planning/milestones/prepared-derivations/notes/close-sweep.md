# Prepared derivations close sweep · 2026-12-15

The [integrated ledger](../evidence/close/verification.json) retains the original question text and each record’s commit and SHA-256. The five records bind 144 evidence entries at their own revisions. Later versions of a shared file do not overwrite an earlier observation.

## Open-questions sweep

| Raised by | Question | Disposition |
|---|---|---|
| 001 and plan §9 | Which workloads fit one validated model and what speed did they achieve? | Closed by 005. The models share asserted types, stable identifiers and compatible coverage. The fixed batch took 0.0570 and 3.1160 seconds at the two scales, respectively, compared with 0.5922 and 51.7966 seconds for repeated loading. |
| 002 | Does preparation preserve the per-call allowance and bind the marker to the loaded model? | Closed by 003. Marker validation and the typed base run once per open. The replacement files affect only a fresh open. The explicit population limit leaves the model cap in place. |
| 003 · C3-opaque | Does an opaque claimed row affect its dependents? | Closed by 004. Capture sources before removing claims. The active result is withheld and the eligible sibling is complete. |
| 003 · cost-fixtures | Can a future change reuse the inventory work? | Closed here. The counted AST inventory needed 65 fixture lines against a 20-line estimate. Reuse the phase 2 delta computation and schema, estimate by changed expressions, and retain exact counts without copying the baseline or adding query exemptions. |
| 004 | Are all 200 answers compared independently of timing? | Closed by 005. Five paths agree at each scale. The timed cohort has the frozen 20 questions. |
| 005 | What explains the timing and what does it establish? | Closed here. The comparison combines setup reuse with input selection. The full batch needs all 22 derived heads in its model and skips 63 unused asserted tables. Phase 3 tests rule pruning separately. Prepared singles took 2.7683 seconds on that input. The comparison gives no estimate for incompatible schemas, the original reporter’s workload or a different engine. |

## Refuted premises and plan repairs

Retire the following assumptions with the evidence from the raising records. The approved plan remains at revision 2. No acceptance criterion changed.

- 002 found that population.label is an enum. The UTF-8 boundary control uses the opaque model header. Isolate the decoder test from the bundled schema read.
- 003 and 004 show why filtering claimed rows before inspecting opaque cells loses information. Use the original population for source detection.
- 004 documents the admission refusal for a derived aggregate domain. An asserted catalogue retains counts zero and two. Derived dependencies are exercised through the diamond, negation and recursion.
- 005 found extra recursive work in a pilot individual model. The final generator includes only required prerequisites. The pilot contributes no observations to the comparison.

## Refactoring review

002 shared bounded reading and limit resolution. 003 shared opaque propagation and separated snapshot projection from checker observation. 004 reused the existing strata and completed the selective path requested in 003. 005 reused the dependency walk and kept the comparison oracle separate. No deferred refactoring remains.

## Independent review and residuals

The owner expressly allowed three valid responses for this close only and required clarification of process memory. The second full panel produced two complete approvals from Codex and Qwen and a partial revision request from Kimi. GND retained one hardening concern and dropped one malformed concern line. The memory clarification at 0ec3efcb reports one cumulative process peak per scale, 86.6 and 1926.8 MiB. The large run reached its peak by the first sample. No method-specific memory comparison is supported. The project’s four-reviewer rule remains unchanged for other work.

See the [close findings](reviews/close-r2/FINDINGS.md) and [comparison](../evidence/phase-4/comparison.md). The milestone maintainer retains the existing 116 lint findings under the explicit byte-for-byte exception. The exception ends here. Future changes need their own checks. Work on other engines, broader workloads and publication requires a separate selection.
