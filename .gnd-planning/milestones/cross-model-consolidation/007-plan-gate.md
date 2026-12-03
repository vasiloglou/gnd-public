---
milestone: cross-model-consolidation
scope: plan-gate
date: 2026-11-30
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
gates:
  - command: "gnd review finalize (exact invocation in 006-panel.md)"
    exit: 0
    output: "4 successful reviewers, 7 findings, 1 classified blocking"
  - command: "uv run pytest -q tests/test_source_to_theory_examples.py tests/test_consolidation_candidates.py tests/test_consolidation_loop.py"
    exit: 0
    output: "82 passed in 13.86s on the #371 integration baseline"
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
    sha256: b1562121c957d7982c0353724f5dff696204ed3dce067fa22c3c2a56a5eb4ce0
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC1-spec.md
    sha256: 6d8d93f6d7c6667b03cdf1b9de133b1e21d7e9af49d16d7468c32a68d9e3bc21
---

# Plan and CC1 spec amendment

**Delegated approval (auto=true), 2026-11-30.** The owner renewed whole-milestone delegation for #365/#372 and selected one additional full plan panel. This ruling covers the exact [amended plan](notes/cross-model-consolidation-plan.md) and [CC1 spec](notes/phase-CC1-spec.md). The [fifth panel](006-panel.md) reviewed the preceding bytes, with four complete responses. The amendment discharges the U6 conflict by keeping one representative in a v5 sample and every source witness in the verified occurrence table. The six hardening cases have phase owners, observable outcomes and implementation homes. The [independent Fable review](notes/fable-final-plan-review.md) informed decisions C1–C5 and S1–S8. Prior approvals and reviews remain bound to their digests.

D1 preserves the owner’s product direction. D2–D6 and the amended CC1-D2–D5 govern this implementation. Unselected facts are carried, selected role mappings are total, and an owner or explicitly delegated reviewer must accept each specific identity pair and drop. Use the frozen [compatibility controls](evidence/CC1/compatibility.json), [freshness corpus](evidence/CC1/freshness/README.md) and [held-out key](evidence/CC1/blind-final/key.json). The new freshness requirements were red before implementation. The scope includes the phase tests and required project guards, the defined blind trials and one independent Fable high-effort diff review per phase, plus the selected full close panel. Finish this plan review cycle here. Exit 0 for the panel establishes usable reviews; this delegated ruling authorizes phase work.

| Phase | Readiness | Remaining evidence |
|---|---|---|
| CC1 | Approved for implementation on the integrated #371 behavior | Complete revised source verification, review semantics, all acceptance tests, blind runs, different-tool diff review and phase record. |
| CC2 | Qualified inputs and fact mapping are specified | Finish CC1, approve the detailed phase spec and exercise the parity gates. |
| CC3 | Semantic choices for carry-through and publication are settled | Finish CC2, approve the detailed phase spec, test output and replay, then run close review. |

The milestone remains open. The owner explicitly accepted the [documented baseline](evidence/guard-baseline.json) for this milestone only. Run both full guards at each phase gate, record their actual exits and require zero additional findings. The allowance covers the 14 listed Ruff findings and the single listed historical link failure.
