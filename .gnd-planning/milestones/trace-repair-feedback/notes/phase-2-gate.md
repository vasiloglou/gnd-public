# Phase 2 decision

December 23, 2026. Authority: the owner's `auto=true` for this milestone ([intake](auto-intake.md)). No spec review was selected.

The implementability sweep changed three things in r2: the prompt bound, the end state for a transfer, and the cost formula. No requirement was left that cannot be met without a model call. No spend is approved, so the phase ends with a dry run.

Component admission exited 2 (`ambiguous_scope`) and was not passed. The token-capture check for phase 2 exited 1 on December 23, because the coordinating session has not armed it. **No phase 2 code may be written until that check exits 0.**

Delegated (auto=true) approved the spec on these bytes.

## Bound inputs (SHA-256)

    67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386  trace-repair-feedback-plan.md
    b40693dfbb8c874e8f51149e2382cff894637fc8de195aaebf7f9100c57c8ec7  phase-2-spec.md

## Amendment, December 23, 2026

r3 adds one obligation from the owner, relayed by the coordinating session: credit Soteria in the guide and the release note entry. Nothing else changed. Delegated (auto=true) approved these bytes; the ruling on r2 above is kept.

    041f1a0071be60f79a16fd51476dedc1cbfdaf880f7aeb05accf55c4beaa8fdb  phase-2-spec.md

The completed-run capture check for phase 1, left open by [002-phase-1.md](../002-phase-1.md), exited 0. Output and reasoning tokens are unknown on all 81 rows. The entry check for phase 2 still exits 1.

## Amendment after the first phase 2 review, December 23, 2026

r4 changes the design where [the review](reviews/phase-2-r1/FINDINGS.md) showed it to be wrong: what a transfer needs, what the digest covers, the adapter's input limit, the stop after a broken limit, and the cost ceiling, which had left out retries. Goal, arms, sizes, budgets and the approved spend of 0 are unchanged. Delegated (auto=true) approved these bytes.

    02c9ebdbd7304dcc832604565d9a72f46726fb4ec113473a667173b7863fece4  phase-2-spec.md

The entry check for phase 2 exited 0 before the implementation and before these repairs.

## Amendment after the second phase 2 review, December 23, 2026

r5 tightens the same points where [the second review](reviews/phase-2-r2/FINDINGS.md) broke them. Goal, arms, sizes, budgets and the approved spend of 0 are unchanged. Delegated (auto=true) approved these bytes. No third review is authorized, so no reviewer has read these repairs.

    56ed02232ed5824dac4320cda4733accfbd91ba2ddb15e50a7b135cae3f51c32  phase-2-spec.md

## Amendment after the readiness panel, December 23, 2026

r6 fixes decisions that [the panel](reviews/readiness-r1/FINDINGS.md) found open: one run per approval, the call settings (effort medium, no system prompt), a first prompt that states the attempts, and the measures of the secondary outcomes. Goal, arms, sizes, budgets and the approved spend of 0 are unchanged. Delegated (auto=true) approved these bytes. No reviewer has read these repairs.

    22b061440c03a2f1a40210b5db95423f428511e3e502f26e496673960f2f15c1  phase-2-spec.md
