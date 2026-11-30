---
milestone: cross-model-consolidation
station: phase-CC1
scope: phase-CC1
date: 2026-11-30
skill: "n/a -- repository development"
gates:
  - command: "pytest -q tests/test_unattended_growth_guidance.py tests/test_consolidation_nominations.py tests/test_consolidation_candidates.py tests/test_consolidation_loop.py tests/test_source_to_theory_examples.py tests/test_growth_view.py --tb=short"
    exit: 0
  - command: "pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_consolidation_nominations.py tests/test_consolidation_loop.py tests/test_consolidation_candidates.py tests/test_source_to_theory_examples.py tests/test_unattended_mode.py tests/test_rf1_cli_pins.py tests/test_growth_view.py tests/test_model_verbalization.py tests/test_anchor_sidecar_v2.py --tb=short"
    exit: 1
  - command: "pytest -q tests/test_rf1_layering.py --tb=short"
    exit: 1
  - command: "ruff check --no-cache --output-format json"
    exit: 1
  - command: "python scripts/components_index.py --no-cache changed --base d5ba4bb0 --strict"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC1/verification.json
    sha256: 8718b504c60832b00b74794180fcaae1de6edc851e8b333ae9c56c469e8ef499
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC1/architecture-comparison.json
    sha256: a6c80ddc2452f74bfaa14091f41c2ffc9f617b605d353a3de0dbd5eb528a8d46
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC1/blind-runs.json
    sha256: 1509b78847bcf3f444ffa30a44c3c1b36df783845a33389d6281f6fef91e893d
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC1/fable-review/disposition.md
    sha256: 30040f1a38ed1a8789a590d512234a63b750e5afcd04960cc9bc8da12404b55c
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC1/compatibility.json
    sha256: 82fe237923ecbc7613e97a0fc0b14e6666ad10266e7f1d2e2a7e70bdac726fdf
---

# CC1 phase close

**Delegated approval (auto=true).** The owner accepted the recommendation to record the existing import cycle for this milestone and require zero new cycles. This exception covers exactly the five modules in the [baseline comparison](evidence/CC1/architecture-comparison.json). Both complete cycle inventories are identical. The existing Ruff and historical link exceptions are recorded in the [plan gate](007-plan-gate.md).

## Gate output (verbatim)

    152 passed in 26.88s
    1 failed, 1244 passed, 2 deselected in 158.25s (0:02:38)
    1 failed, 30 passed in 2.98s

All nine final blind trials passed. Each of four positive runs recovered three of three labelled pairs. The five controls had zero false equivalences. The [trial ledger](evidence/CC1/blind-runs.json) retains unsuccessful earlier versions. One reviewer is one reviewer. Fable 5.2 high requested changes. The [disposition](evidence/CC1/fable-review/disposition.md) records the corrected behavior, supporting tests and findings rejected after reproduction.

## Boundary

The public behavior demonstrated here covers one root and its pinned includes. CC2 owns equivalence across input forms. CC3 owns result migration and publication.

## Refuted premises

Unguided transcription did not reliably produce admissible nominations. The final host used the inventory-derived schema and the official reader.

## Refactoring review

Refactors executed. Both host workflows share ordered declarations and their schema fields. The finder and decision driver share citation admission and source verification. The ordinary growth text, finder results and decision identities match the frozen controls.

## Open questions

The architectural cycle remains a project maintenance item outside this milestone. Any additional cycle requires investigation.
