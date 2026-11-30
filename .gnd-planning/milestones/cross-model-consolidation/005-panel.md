---
milestone: cross-model-consolidation
station: plan-panel
skill: gnd-review-panel
scope: panel
date: '2026-11-30'
gates:
- command: uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r4.json --out .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r4
  exit: 0
  output: 3 of 6 valid responses. Reviewed plan digests unchanged.
- command: .venv/bin/gnd review finalize .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r4 .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r4.json --out .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r4.md
  exit: 0
  output: 0 agreed concerns, 15 divergent concerns, 15 prioritized fixes.
- command: .venv/bin/python -m pytest -q tests/test_source_to_theory_examples.py tests/test_consolidation_candidates.py tests/test_consolidation_loop.py
  exit: 0
  output: 75 passed
evidence:
- path: .gnd-planning/milestones/cross-model-consolidation/notes/cross-model-consolidation-plan.md
  sha256: db6c3df96f9e055f96e577647de83cda19ceca97de3fa4d76297c19179d43766
- path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC1-spec.md
  sha256: a5f931bce7736b524f7b729e31c1bc11c406c239e69394a8666bbda58430007d
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-request-r4.json
  sha256: 869a6a67813331d3e071c9614967a9c80e0aafe8ff8b09f4b9673bc94ab55505
- path: .gnd-planning/milestones/cross-model-consolidation/evidence/plan-review-r4/run.json
  sha256: 4c8feb812316ebbc5ee6c843896108fc2ec552d8c7d308175195a4cc27cba4c4
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-synthesis-r4.json
  sha256: c32e67841c34f20f5c74b25ba504a9f30f8727cbca90dcc92226868dabbcf489
- path: .gnd-planning/milestones/cross-model-consolidation/notes/plan-review-r4.md
  sha256: a6eab4d379d219eaaf3e9c1d833c6470cd213b70d3132569dd0f16ffbd7bc53c
---

# Fourth panel on the consolidation plan

The owner requested a revision and rerun for #365 and #372. The six-seat full GND panel ran on the committed [plan](notes/cross-model-consolidation-plan.md) at `87bf3925`, with the linked [CC1 spec](notes/phase-CC1-spec.md) as context. The runner verified the named plan digest throughout. The spec digest identifies the accompanying revision.

Codex approved with no concerns. Qwen and GLM requested revision. Claude timed out, Gemini exited 0 with no JSON object, and Kimi exited 1. The three valid responses satisfy the GND advisory quorum. The repository requires four for plan review, so this run leaves the plan gate open. The [finalized report](notes/plan-review-r4.md) records all 15 concerns individually with their proposed fixes and evidence. All responses were complete and all concern quotations anchored. No two successful reviewers raised the same concern.

## Interpretation of the findings

Qwen marked one concern as blocking. It asks for an explicit fixture in which both inputs use the same individual key under the same pinned Method declaration. Section 9 already applies the origin-qualified identity rule to individuals of a shared seed type and requires explicit approval before their keys are coalesced. Its description calls the two Methods local, which leaves the fixture’s declaration origin open to misreading. Use a fixture with the type declared only in the seed, and one Alpha occurrence in each root. Require refusal with both witnesses before approval, then one individual with both attributable occurrences after approval.

GLM identified a case where filtering the merged output on document and offsets would include another model’s occurrence of the identical excerpt. Use the occurrence’s source-root identity to construct each rendered view. GLM also located a CC3 destination-publication test in the CC2 acceptance row. Qwen identified additional cases around a source fact left unmapped, output names for declarations kept separate, and the compatibility baseline containing #371. The report retains the other review requests and their citations.

The source-to-theory and single-model consolidation baseline suites passed on the reviewed revision. The repository reference checker resolved the local links in both documents. These measurements cover the existing implementation. The phase acceptance scenarios remain specifications.
