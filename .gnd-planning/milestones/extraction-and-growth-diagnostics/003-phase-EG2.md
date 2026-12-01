---
milestone: extraction-and-growth-diagnostics
station: phase-EG2
scope: phase-EG2
skill: n/a -- repository development, not a gnd-solve station over a domain 
  model
date: '2026-12-01'
gates:
- command: uv run --no-sync pytest -q tests/test_identical_readings.py 
    tests/test_consolidation_candidates.py tests/test_evolve_shape_matches.py 
    tests/test_model_evolution.py tests/test_public_legacy_evolution.py 
    tests/test_public_evolution_legacy_readers.py 
    tests/test_evolve_additive_policy.py tests/test_rf5_commands.py 
    tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py 
    tests/test_rf7_structure.py tests/test_rf8_structure.py 
    tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py 
    tests/test_disclosure_mode.py tests/test_disclosure_docs.py 
    tests/test_packaged_skills.py tests/test_conformance_payload.py 
    tests/test_development_scaffold.py tests/test_install.py 
    tests/test_doctor_uninstall.py tests/test_verification_fixes.py 
    tests/test_inventory_pin_home.py tests/test_consolidation_loop.py --tb=short
  exit: 0
  summary: 1143 passed, 2 deselected in 162.00s (0:02:42)
- command: uv run ruff check
  exit: 1
  summary: 14 accepted baseline findings, zero added
- command: python3 scripts/components_index.py changed --base d862427e --strict
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
evidence:
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG2-spec.md
  sha256: 4772df0c1fa4d5be264c396cee3c733bc5c2f127ad0863b592e1439af0e42b4e
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG2-r1/run.json
  sha256: 9fa35acf2f48642033fcac3d8e672aefb952ec317ee4878cd278d7220873104b
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG2-r1/review.md
  sha256: 9ed365193330c8f3054aca401187f09fa18b86e4c488c9d1e066ac381e7b21f9
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG2-r1/FINDINGS.md
  sha256: 5deccc24b47a0ebb66d2410217902d37ab0834c58ce06ed78cec90fcdc41dfb3
---

# EG2 — exact collisions

Validate now names groups of distinct fact IDs with the same rendered forward reading and the same ordered role-player sequence. Preview shows compact prior partitions for newly colliding members, preserving role multiplicity and preventing expansion into a quadratic pair list. Consolidation ranks the identical signal at 100 and loose fact groups at 90. A partial scan keeps its existing work counters, outcome and disclosure.

The four-type reproduction is in tests/fixtures/models/identical_readings.orm.yaml. CLI tests exercise JSON and text validation, candidate ranking, refusal to claim completeness under exhausted admission, new and edited members, a large prior group, reordering and repeats, merging earlier classes, and replay of a legacy stored preview. Preview advice never joins rows, changes the blast radius or repairs a model. The checked phase retains prior group IDs and independent addressing of each fact type.

## Refactoring review

The shared comparison lives beside the public forward-reading renderer in gnd.vocabulary. Validate and preview use the same grouping, and consolidation reuses its key inside the existing bounded evidence scan. Existing identity, evidence and digest calculations keep their owners.

## Boundary

A shared rendered reading and ordered signature is structural evidence. The host decides whether to retain two separate relations. Exhausted consolidation discovery can miss exact groups outside the admitted scan. The optional verbalization marker remains deferred. One reviewer is one reviewer.

## Independent review

Claude Code Opus reviewed 32e2e564 and requested changes. It also ran 949 tests across 21 validation and consolidation test files. The reviewer found one failing score-threshold test, two overly permissive legacy readers, a rename that generated an advisory, an interpretation caveat about converse roles, and two missing CLI assertions. Commit 7d358fe2 resolves those findings. The 37-test consolidation-loop and reading regression suite passed after repair. The DVT status report identifies the repaired files as changed since the review. The approved round budget was one. The RF2 standalone PyRel output byte discrepancy remains the separately reproduced historical finding recorded in EG1.

Delegated approval (auto=true), December 1, for the phase scope recorded above. The owner delegated the milestone rulings and selected Opus as independent phase reviewer. The final spec digest and review digests are listed in the evidence. The repaired bytes are covered by their measured regression tests.

Attribution gate: coders check --base d862427e --pending MESSAGE_FILE returned 0.
