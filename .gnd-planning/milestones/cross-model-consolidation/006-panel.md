---
milestone: cross-model-consolidation
station: plan-panel
skill: gnd-review-panel
scope: panel
date: '2026-11-30'
gates:
- command: uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r5.json --out .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r5 --reviewer-timeout 900 --overall-timeout 960
  exit: 0
  output: 4 of 6 valid responses. Reviewed plan digests unchanged.
- command: .venv/bin/gnd review finalize .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r5 .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r5.json --out .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r5.md
  exit: 0
  output: 0 agreed concerns, 7 divergent concerns, 7 prioritized fixes.
- command: uv run pytest -q tests/test_source_to_theory_examples.py tests/test_consolidation_candidates.py tests/test_consolidation_loop.py
  exit: 0
  output: 82 passed in 13.86s on integration baseline bee0334e
evidence:
- path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
  sha256: 409ccf7ba509f729b0aa6aa3a0db727a5eb0141848c2108a6f448e6d02f60131
- path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC1-spec.md
  sha256: 8cab630d554ecb17032f156f7fcdd3a4ccfa52b3bb41cc07befdb5b39f7feffd
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r5.json
  sha256: 01d718a03749852efe95a72464e9aeb7ad3264bf25c5737fd27658f865af866b
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r5/run.json
  sha256: 1e21d7bdb8568775d670cddcf0be595fd1066b1b7b82bec01e03b4088ed534f4
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r5.json
  sha256: 7c151f6b4737e92c8192081eeedd2e06bdf094fb1b4c53776d497e8f4c36680c
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r5.md
  sha256: 2a8d6282b0222db0d7002a25c96dcae98edec7b41f26966fb9fbf1f010b4773b
---

# Fifth panel on the consolidation plan

The owner selected one additional full panel for the plan revised after Fable’s final review. The [request](notes/plan-request-r5.json) names the governing plan at `abc6dff3` and cites the CC1 specification as context. Codex, Gemini and GLM approved. Claude requested revision. All four responses are complete and all seven of Claude’s concerns have matching quotations. Qwen exited 55 and Kimi exited 1. This round meets the project’s four-reviewer requirement. The [finalized report](notes/plan-review-r5.md) retains all seven individual findings and fixes with their evidence. The [run](evidence/plan-review-r5/run.json) binds the advisory result to the reviewed bytes.

Claude found that a v5 unattended sample row can carry one sample-span entry. In a disposable checkout of the reviewed commit, the conforming unattended fixture passed `gnd validate --require-documents --document SOURCE` at 0. Copying the second sample’s valid span onto row 0 as another entry made the same command return 3 with `semantic:unattended-u6`. The plan amendment uses one representative span on the published sample row, and verifies every occurrence span from the digest-bound mapping record. The latter is required for complete source answers.

The six other findings concern the residual rows in a restricted mapping, the output source mode, carried declaration names, the scope of projected constraints, source identity for pinned entities and the no-replace publication primitive. The plan gate records the disposition of these phase obligations. The reviewed plan and the amended implementation contract have distinct digests.
