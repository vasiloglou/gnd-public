# Phase 2 decision

December 23, 2026. Authority: `auto=true` ([intake](auto-intake.md)). Rulings D1 to D6 are adopted.

**Labels.** The first labels were committed in 8477e9f7, before any evaluator was in the repository. A second reader, a separate Claude session part that saw only the contract, the cases and the model, labelled the 79 cases by hand. 78 agree in every field. `check-result-missing` differs in the order of `missing`; contract r5 now states the order. The second reader is the same model as the first, so a shared misreading stays possible. The exhaustive comparison (T3) covers that.

**Draft.** A first draft of the evaluator was written outside the repository after the labels were committed, while the phase 1 review ran. It has not been run against the labels. It was written before the capture check for phase 2, so its tokens count for phase 1.

**Open before implementation.** The capture entry check for phase 2 must exit 0. On December 23 it asked for a fresh prompt.

Delegated (auto=true) approved the spec and estimates on these bytes.

## Bound inputs (SHA-256)

    2674aff0c2cc13f6b3431ca55d2ebf2c89efcda6e81d5f3dad91ec791b34c510  trace-audit-plan.md
    8696c66e76381de7c2f4b2942c4f965cf6c55a256542d2c245e1e98c67bb6d32  trace-interface.md (r6)
    0f48dfc1f853a466d99d0470cf1027e3bf881a4af0d87a43b33dc176a154a0f7  phase-2-spec.md
    5470a747552b902f0fde73cfa7cf30684749f794d6f5482f8add5fc01fb4a371  rule-cases.json
    1c1cdf031e15fd7273f4787400d6d4baf4b497446bdbce6a6f50c925c12265a1  rule-labels.json
    38ee0c196c5c9dd4064d74a383d1e1b2873d8fdd0bbeaa9fe0e34277c6966ab4  second-labels.json

## Amendment, December 23, 2026

Delegated (auto=true) approved contract r7, sha256 3b71ac13aab9cd25796c3fb6f49d1bdf69d93d31d487d07a9b248850aa68a5bd, as an input of this phase. Every `pending` entry also has the rule's `type`. The labels compare rule, call and reason, so they do not change.
