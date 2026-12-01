---
milestone: extraction-and-growth-diagnostics
station: milestone-close
scope: milestone-close
skill: dvt-milestone:process-milestone
date: '2026-12-01'
gate:
  command: uv run --no-sync pytest -q tests/test_evolve_substitutions.py
    tests/test_evolve_kind_report.py tests/test_identical_readings.py
    tests/test_evolve_shape_matches.py tests/test_consolidation_candidates.py
    tests/test_rf1_cli_pins.py tests/test_rf5_commands.py
    tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py
    tests/test_rf7_structure.py tests/test_rf8_structure.py
    tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py
    tests/test_disclosure_mode.py tests/test_disclosure_docs.py
    tests/test_packaged_skills.py tests/test_conformance_payload.py
    tests/test_development_scaffold.py tests/test_install.py
    tests/test_doctor_uninstall.py tests/test_verification_fixes.py
    tests/test_inventory_pin_home.py tests/test_model_evolution.py
    tests/test_public_legacy_evolution.py
    tests/test_public_evolution_legacy_readers.py
    tests/test_evolve_additive_policy.py tests/test_consolidation_loop.py
    tests/test_extract_value_lists.py tests/test_extract_cli.py
    tests/test_extract_vocabulary.py tests/test_extract_projection.py
    tests/test_extract_guidelines.py tests/test_public_extract_boundary.py
    tests/test_public_extract_controls.py tests/test_verify_cli.py
    tests/test_extract_manifest.py tests/test_lx1_flattening.py
    tests/test_codegen_manifest.py tests/test_fidelity_stub_gate.py
    tests/test_public_extraction_prose_policy.py --tb=short
  exit: 0
  summary: 1507 passed, 2 deselected in 195.46s (0:03:15)
evidence:
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/001-plan-gate.md
  sha256: 5b5ab0b8a4f066c817d8b7da3eada9f94aa3d27fac02cafb9f85ef3c8de5c75e
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/002-phase-EG1.md
  sha256: ebaf2f294d1497a24524e15607d81867200251c4abe050a3525927cb4156f2dd
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/003-phase-EG2.md
  sha256: 44cee4b10f68ba11b1e2330c187bd0fb8273696da5b7dc3705ee20432b3553fc
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/004-phase-EG3.md
  sha256: 313266e100a7e17e553e6d4c00167a1ed5c0e87da61d9ee05e2758317bc53cb1
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/005-phase-EG4.md
  sha256: 0e737877a342062b708f5cd056614da85df5efb6294e48bc56841a3424919fa9
- path: .gnd-planning/milestones/extraction-and-growth-diagnostics/006-panel.md
  sha256: ca0c4ea876a4cfb4d625acf746854d8d71522ab6122f8c8930d2f2b5a7fc9b13
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/extraction-and-growth-diagnostics-plan.md
  sha256: 62e630fd9826a154974177a763d09293a65f94c7c4426dc2170bb1b184c82f55
- path:
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/close-dispositions.md
  sha256: b8d8a3fc571534793a0f1a1356b11ae850ceaca540cc9dbf00416be482c00b10
---

# Extraction and growth diagnostics closed

Delegated close ruling, December 1. The owner authorized auto=true for this milestone and selected the plan, phase and close review instruments. All four mandatory phases meet their public acceptance criteria. The amendments and limited historical exceptions have the dispositions below. The topic branch is submitted in [PR 399](https://github.com/vasiloglou/gnd-public/pull/399). Merge and release remain owner decisions.

## Acceptance and verification

The [plan gate](001-plan-gate.md) and the four implementation records cover [extraction disclosure](002-phase-EG1.md), [identical readings](003-phase-EG2.md), [kind and subtype evidence](004-phase-EG3.md) and [fact substitutions](005-phase-EG4.md). Each includes its spec, exact focused gate, and Opus review dispositions. The [results submitted to the panel](notes/close-results.md) retain the phase revisions, checks and measured public behavior available at that time. The post-panel combined selection returned **1507 passed, 2 deselected in 195.46s (0:03:15)**. The long-reading equality assertion also passed individually on daa5bd14. An intermediate close run found a temporary navigation link before its target record had been written. The standalone reference guard passed once navigation was staged in dependency order. Whole-repository Ruff exited 1 with precisely the 14 approved inherited findings. The diagnostic JSON matched the EG1 baseline byte for byte. The RF6 dynamic-read inventory and the historical scaffold reference checks both pass.

## Independent close and question sweep

The [panel record](006-panel.md) binds the light-panel run and final report. Four of six seats returned valid opinions. Codex approved, Claude and Qwen requested revisions, and Gemini recommended blocking. Kimi exited nonzero and GLM timed out. Both plan and close used high effort for Claude and Codex. The [dispositions](notes/close-dispositions.md) resolve every close concern with evidence, including two new regression tests, an identity-by-identity test collection comparison and an exact-text check on partial output. The independent opinions bind the pre-repair review inputs. This ruling accepts subsequent local verification under the delegated authority.

The amended plan digest is 62e630fd9826a154974177a763d09293a65f94c7c4426dc2170bb1b184c82f55. EG1 established the intersection and provenance rules. EG2 settled the rename and frozen-reader questions. EG3 separated unresolved bindings from missing samples and retained original type lineage. EG4 made the preimage/current distinction explicit and charged for repeated witness text. The optional EG2 verbalization marker remains deferred to demonstrated demand. The historical standalone PyRel output differed on the untouched baseline and remains with the export owner. Downstream paper-extraction accuracy and private corpus reuse have no measured result in this milestone.
