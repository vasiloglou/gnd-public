# Close round 2 · review dispositions

The owner authorized a second full panel on the same three files after the [inconclusive first attempt](../close-r1/FINDINGS.md). The artifact SHA-256 values match across both requests. The second rubric added only a response-format reminder. Six seats ran through the maintained instrument. Claude could not start, GLM failed the capability check and Gemini reported an unsupported client.

The [finalized report](PANEL-REVIEW.md) records three validated responses. Codex and Qwen approved. Kimi requested a revision. Its response is incomplete. The validator retained one concern and dropped the second declared concern at line 3, which failed JSON parsing. The invalid line contributes no panel finding, support or vote. The owner explicitly allowed three valid responses for this close only and required the memory clarification. The standing four-reviewer bar remains unchanged elsewhere.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| PD-CLOSE-01 | Cumulative RSS appears against individual timing arms | yes | hardening | fixed | 0ec3efcb | [Memory clarification](../../../evidence/close/memory.md) reports the process maximum once per corpus. | kimi | add | C4 | — | Clarify interpretation before the close decision | none |

All 12 large samples show 2,020,442,112 bytes, starting with repeated loading. The 20 small samples rise from 89,030,656 to 90,767,360 bytes. No method-specific comparison follows from these data. The companion table preserves the exact reviewed comparison and reports the first observation of each maximum. This clarification received a local data check and no external re-review.

## Independent timing scope check

The driver regenerated the inputs and checked both population hashes, oracle hashes and the common timed model hash against the [small](../../../evidence/phase-4/small.json) and [large](../../../evidence/phase-4/large.json) files. All checks matched. The small snapshot’s selection includes all 22 derived heads in that model, the timed 20 plus eligible and reach. It excludes 63 unused archive tables containing 5,892 and 600,806 rows at the respective scales. Nine expected answers are empty at each scale. All lie outside the timed cohort.

The timing comparison therefore cannot establish a speedup from skipping unrelated derived rules in the full batch. [Phase 3](../../../004-phase-3.md) measures skipped rule visits separately. No experiment isolated the contribution of any particular optimization.
