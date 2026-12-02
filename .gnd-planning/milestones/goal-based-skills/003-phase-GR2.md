---
milestone: goal-based-skills
station: phase-GR2
scope: phase-GR2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-01
gates:
  - command: uv run pytest -q tests/test_goal_knowledge_workflows.py tests/test_merge_sanity.py tests/test_unattended_growth_guidance.py tests/test_packaged_skills.py tests/test_skill_migration.py
    exit: 0
  - command: uv run python scripts/test_affected.py tests/test_goal_knowledge_workflows.py tests/test_unattended_model_growth_acceptance.py tests/test_consolidation_publication.py tests/test_cross_model_consolidation.py tests/test_merge_sanity.py tests/test_skill_migration.py tests/test_packaged_skills.py tests/test_install.py tests/test_source_to_theory_examples.py tests/test_skill_prose_sync.py tests/test_marketplace_plugins.py
    exit: 1
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
---

# GR2 · Knowledge skills and discovery

The owner approved the [GR2 specification](notes/phase-GR2-spec.md) and authorized both host evaluations and the separate Claude diff review. Implementation commit 6ebeebce adds the router and four knowledge entries. Both project installation roots reported 27 current skills after installer-managed placement. The old entry paths still work. The new instructions delegate to the existing extraction, authoring, rendering, consolidation and receipt contracts. Corpus checkpoints and host replay examples live under gnd-ontology.

## Evidence

- [Description-only evaluation](evidence/GR2-discovery/README.md). Both hosts selected the expected skill in all 18 cases on the final catalog. The record includes the first-round misses, original inputs, returned actions and scoring boundary.
- [Independent review](notes/reviews/phase-GR2-r1/review.md) and [findings ledger](notes/reviews/phase-GR2-r1/FINDINGS.md). All four findings were repaired. The initial opinion covers the staged bytes identified by the reviewer.
- Focused regression output was “133 passed in 6.20s”. The held-out extraction passed the actual verifier; receipt tracing preserved destination bytes. The final replay also tested the end-of-corpus review and persistence of reviewed early signals.
- Expanded affected output was “1 failed, 551 passed in 62.44s (0:01:02)”. The sole failing node was test_source_to_theory_examples.py::test_fixture_and_prompt_manifest. The same node failed against the unmodified baseline with the same expected representation-format digest (39d642fe…) and actual digest (9fdf6eef…). Carry this historical receipt discrepancy into GR5's full-suite gate. It does not identify a GR2 behavioral regression.

## Refactoring review and boundary

The new entries reuse existing authority and validation contracts, and the tests run the shipped checkpoint examples. The installer remains data-driven. Discovery trials measure proposed routes and actions separately from the local CLI execution checks. Wheel upgrades, synchronized public documentation and release readiness belong to the remaining phases.
