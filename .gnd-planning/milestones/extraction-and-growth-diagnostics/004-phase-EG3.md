---
milestone: extraction-and-growth-diagnostics
station: phase-EG3
scope: phase-EG3
skill: n/a -- repository development, not a gnd-solve station over a domain 
  model
date: '2026-12-01'
gates:
- command: uv run --no-sync pytest -q tests/test_evolve_kind_report.py 
    tests/test_identical_readings.py tests/test_evolve_shape_matches.py 
    tests/test_consolidation_candidates.py tests/test_rf1_cli_pins.py 
    tests/test_rf5_commands.py tests/test_rf5_review_regressions.py 
    tests/test_rf6_query_policy.py tests/test_rf7_structure.py 
    tests/test_rf8_structure.py tests/test_rf9_repairs.py 
    tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py 
    tests/test_disclosure_docs.py tests/test_packaged_skills.py 
    tests/test_conformance_payload.py tests/test_development_scaffold.py 
    tests/test_install.py tests/test_doctor_uninstall.py 
    tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
  exit: 0
  summary: 1123 passed, 2 deselected in 146.26s (0:02:26)
- command: uv run ruff check
  exit: 1
  summary: 14 accepted baseline findings, zero added
- command: python3 scripts/components_index.py changed --base 14ac031c --strict
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
evidence:
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG3-spec.md
  sha256: 73484de036711593ba60b7a56bdfacdb3d5ad4f936fe51afc4c7a400d4237452
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG3-r1/run.json
  sha256: f0e4fed766f141705eaa905d85644b73cdc63875625f7330f284e729a7258354
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG3-r1/review.md
  sha256: f69e8bc36221d00a52112e6edd167b68488c0ba4dd00657c31731678eb8ad75a
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG3-r1/FINDINGS.md
  sha256: d76fbda232e2e6e3f431e3d4a9d98437ce5672cf60da74181a2a6c242a284830
---

# EG3 — evidence for new kinds and subtype links

The opt-in kind report compares the preimage and final candidate to identify surviving added entities and direct subtype edges. It records the sample source, distinct reference count, evidence grade, printable singleton and all supported alternatives among pre-existing entities. Scans count admitted declarations, bindings and pair comparisons. Partial sample scans cannot produce a singleton grade. A separate optional shape report can accompany this report and apply replays the reviewed selection and limit.

## Refactoring review

The evolution lane owns the evidence collector. Its wire models use the current versioned preview reader. Consolidation shares the original token boundaries, trigram calculation and counted-noun frame. Ordinary previews omit the optional field. Name and sample comparisons are advisory. No domain corpus or independent extraction outcome is claimed.

Opus reviewed 9e832d38 in another harness and requested four changes. Commit 502e5b0f resolves ambiguous missing evidence, numeric distinctness, rename lineage and digit-modifier tokenization. Extra controls cover the counting of invalid integer bindings, exact distinctions between strings, numeric equivalence, unit/count eligibility, and completeness when only alternative comparisons exhaust the budget. Unresolved unit-based references and external references without a direct typed value have explicit counts. All 18 focused kind tests passed after repair. One phase reviewer was selected. The final edits have regression coverage subsequent to that review.

Delegated approval (auto=true), December 1, for the phase scope recorded above. The owner delegated the milestone rulings and selected Opus as independent phase reviewer. The final spec digest and review digests are listed in the evidence. The repaired bytes are covered by their measured regression tests.

Attribution gate: coders check --base 14ac031c --pending MESSAGE_FILE returned 0.
