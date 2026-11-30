---
milestone: cross-model-consolidation
scope: plan-gate
date: 2026-11-30
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
gates:
  - command: "uv run pytest -q tests/test_consolidation_candidates.py tests/test_consolidation_loop.py --tb=short"
    exit: 0
    output: "40 passed in 2.60s"
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
    sha256: 449590c0fa2115ec062146f047c7e2e419cfba2a64f3a3d4afa075d44d81197b
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC1-spec.md
    sha256: 761cc5a24178f2d6e91fcef9b4252eaec4a0e4b06fb57c791fef4fb8eb23d5be
---

# Consolidation plan and CC1 specification ruling

Delegated approval (auto=true), 2026-11-30, under the owner’s invocation of `/dvt-milestone:process-milestone auto` for #365 and #372. This approves the amended [plan](notes/cross-model-consolidation-plan.md) and [CC1 spec](notes/phase-CC1-spec.md) at the digests above. The owner chose the full GND panel for plan and close, Claude Code for blind exercises and phase reviews, and a dedicated Fable 5.2 review at high effort. Use that profile for independent phase diff reviews.

The [panel record](001-panel.md) and [Fable review](notes/fable-plan-review-r1.md) cover the draft bytes at `f2279e16`. Fable’s [invocation record](evidence/fable-plan-review-r1.json) confirms the actual model. Fable recommended revision. The amended implementation decisions and CC1 clarifications own the resulting corrections. Neither review is an opinion on the amended bytes. Budget one panel per mandatory panel gate, one blind run per specified case and repeat, one independent phase review, and focused rechecks for reproduced defects. Keep existing finite runtime limits. Source inspection confirmed the finder currently builds signal/member identities from model-local IDs, the decision driver binds the authored digest, and ordinary single-file publication mutates the subject in place. These facts require distinct qualified identities, fresh per-route previews and a separate output for the new route.

D1 retains the owner’s direction. Adopt D2–D6 and CC1-D2–D5 as refined in the canonical documents, including source-local instance identity by default and recording rationale separately from semantic leave suppression. The stricter type and provenance controls are represented by executable outcomes in the phase gates. Default CLI and Python entry points retain legacy reports. Private-corpus performance and full-language logical equivalence remain outside these fixture claims.

| Phase | Prerequisite and present evidence | Next action |
|---|---|---|
| CC1 | Plan gate and exact spec above. Legacy baseline passed. | Implement, run blind and deterministic checks, then obtain the independent diff review. |
| CC2 | Reviewed plan, CC1 protocol for the combined case. | Complete CC1, then prepare and rule the detailed CC2 spec. |
| CC3 | CC2 qualified identities, mappings, output contract and fixtures. | Prepare the CC3 spec after CC2. |

The milestone is open. PR merge and release remain owner decisions.
