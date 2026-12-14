# Findings ledger for phase 1, round 2

The author reproduced all four observations against `8084ced6`. The
[review](review.md) requested changes. The repair addresses the shared
reader boundary and the two operator-facing diagnostic details.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | The executable can appear to confirm a version prefix. | yes | blocking | fixed | bd38793b | Claude banner `1.2.3.4` falsely confirmed `1.2.3` with exit 0. Gemini banner `2.0.0+b5_dirty` incorrectly skipped a repair. The CLI regressions now require mismatch and installation. |
| F2 | Conflicting explicit local builds have only a generic mismatch message. | yes | hardening | fixed | bd38793b | Case-sensitive inventory `1.2.3+B` versus executable `1.2.3+b` after an ineffective install now identifies both evidence sources. |
| F3 | A keyboard interrupt during an installation escapes JSON reporting. | yes | hardening | deferred | n/a | The repeated interruption probe confirmed R1 F2. Preserve operator cancellation for now. The updater maintainer owns a separate CLI signal-handling decision. |
| F4 | An error ending with a period receives another period before the warning. | yes | completeness | fixed | bd38793b | The failed npm stub ended in a period. Repair alongside F2 because the same diagnostic path needs to preserve the original cause separately from the warning. |

## Convergence

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| 1 | Claude Code | 3 | 0/3 | 1/3 | low | APPROVE |
| 2 | Claude Code | 4 | 1/4 | 1/4 | correctness, no numeric severity assigned | CHANGES_REQUESTED |

F1 targets the continuation check added in the first repair. The prefix
behavior was also present before that repair. F2–F4 concern code that
preceded it. The self-inflicted share is one quarter. The second opinion
raised a blocking correctness problem, so the severity did not fall.
The two original review slots are exhausted.

**Budget amendment before round 3.** The owner explicitly authorized one
additional Claude Code review of the repaired phase diff with the same
600-second limit. The [intake](../../auto-intake.md) records that narrow
change. The existing stop rule still applies. No fourth round is authorized.
