---
milestone: cross-model-consolidation
station: plan-panel
skill: gnd-review-panel
scope: panel
date: '2026-11-30'
gates:
- command: uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r3.json --out .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r3
  exit: 0
  output: 4 of 6 valid responses. Reviewed plan digests unchanged.
- command: .venv/bin/gnd review finalize .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r3 .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r3.json --out .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r3.md
  exit: 0
  output: 1 agreed concerns, 13 divergent concerns, 14 prioritized fixes.
- command: .venv/bin/python -m pytest -q tests/test_source_to_theory_examples.py tests/test_consolidation_candidates.py tests/test_consolidation_loop.py
  exit: 0
  output: 75 passed in 13.78s
evidence:
- path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
  sha256: c7e85f2b9fb9f16b21a2ac08ced2665bbbaab6571e64af3f9920da7e28b8e27c
- path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC1-spec.md
  sha256: fa4f1a301944e88391f1adedd8c9dd881fb8296be79c3d09586e56a021b8de1f
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r3.json
  sha256: 6017ae7ea7f7c3b433797e3d3985cc8acb4f2bee553d614ccb7382a02b0c8c83
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r3/run.json
  sha256: c52b0b705b888c357866c3daabb26c3ae17f20b22f11010704e22bd7000ad81e
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r3.json
  sha256: c104e13f3e75d3a0d6384505ba1ea967c0df67483049bce2cff6fdfffbf33f53
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r3.md
  sha256: 32d5835dd169fdbcdf9768e640ce476d20946cbf22437f21318a14b9d15c59ae
---

# Third panel on the consolidation plan

The owner requested a revision and another full panel for #365 and #372. The review ran from a disposable checkout of `90fa2f92`. The [request](notes/plan-request-r3.json) names the revised governing plan and points reviewers to the [CC1 spec](notes/phase-CC1-spec.md) for context. The runner verified the plan stayed unchanged throughout the review. The spec digest above identifies the available revision.

Four of six reviewers returned complete responses, meeting the project threshold. Codex approved with zero concerns. Claude, Gemini and GLM recommended revision. Qwen exceeded its deadline and Kimi exited 1. All nine Claude concerns and four GLM concerns had matching quotations. The panel could not match a quotation for either Gemini concern. The [finalized report](notes/plan-review-r3.md) records the independent dispositions, shared and individual concerns, supporters and the full fix list with citations. The [run](evidence/plan-review-r3/run.json) retains the six attempt records.

## Remaining decisions

Claude identified a publication case where two source-local individuals have the same shared seed type and reference value. The plan scopes them in the intermediate union. The output must also keep them distinct or refuse with witnesses unless a reviewer approves their identification. GLM requested an explicit restart test across A+B, B+A and the combined envelope for an unchanged leave. Gemini requested fact-mapping instructions for the agent and a multi-document attribution protocol for the reader. These four concerns were classified as blocking by their respective reviewers.

Claude and GLM independently found that the common nominations reader rejects an included seed entity even when only a local declaration would change. Specify the admissible read-only participation of the seed in subtype and merge proposals and test both callers. An additional finding concerns the aggregate preparation budget. The input policy defines a per-input limit. The design must choose and test a bound for a whole bundle, including the inline encoding.

The existing source-to-theory, consolidation finder and decision-loop suites passed on the reviewed revision. The repository reference checker resolved the local links in both revised documents. The new phase-specific cases still require implementation and execution. This record contains advisory review evidence. The earlier delegated ruling applies to the bytes recorded there. Plan revision remains open after this round.
