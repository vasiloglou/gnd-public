# GF3 round 1 dispositions

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Seeded Python call without a proposal raised AttributeError | yes | hardening | fixed | 6f337f37 | The non-CLI caller now gets a deliberate missing-candidate-snapshot error. |
| F2 | Mixed include/root pair was leave-only | yes | blocking | fixed | 6f337f37 | The mixed pair offers merge and requires the pinned survivor. Two pinned members remain leave-only. |
| F3 | Acceptance coverage gaps | yes | hardening | fixed | 6f337f37 | Added support ties, stale decisions, include ownership, seed repurposing, dereferenced citation fields, text and cross-model assertions. Existing duplicate-template and work-limit tests supply the repetition controls. |
| F4 | Text omitted the reference part of the matching basis | yes | completeness | fixed | 6f337f37 | Text displays the reference mode and type. The new test failed before the repair. |

The reviewer approved the original CLI behavior and measured 471 named-suite passes plus 916 affected passes. We addressed the four findings before closure.
