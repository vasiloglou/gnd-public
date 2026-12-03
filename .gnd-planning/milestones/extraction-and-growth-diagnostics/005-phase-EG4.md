---
milestone: extraction-and-growth-diagnostics
station: phase-EG4
scope: phase-EG4
skill: n/a -- repository development, not a gnd-solve station over a domain 
  model
date: '2026-12-01'
gates:
- command: uv run --no-sync pytest -q tests/test_evolve_substitutions.py 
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
  summary: 1505 passed, 2 deselected in 182.93s (0:03:02)
- command: uv run ruff check
  exit: 1
  summary: 14 accepted baseline findings, zero added
- command: python3 scripts/components_index.py changed --base e9a8488d --strict
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
evidence:
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG4-spec.md
  sha256: 001895d9676c95d7c1d0b916ef74d60d9c3b8a259e06ff4014fe7b2c2294633b
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG4-r1/run.json
  sha256: 16bb042352b081eef1ff9ab7017df630755d075ee8ba8564487528a0c35ce25a
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG4-r1/review.md
  sha256: 2d10cb3b9c1a2ce8cef9bd3bbb06eb37b3afe93cad4fcd5b57decdf4cc5223bd
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG4-r1/FINDINGS.md
  sha256: 091c1a402abe7a62dcec36d3c50ea1725353d625f4899689e4271290ec4943fc
---

# EG4 — reading witnesses after kind substitution

Version 2 of the opt-in kind report names the added and existing facts, the existing reading, and a consistent substitution for each replaced entity. The scanner groups preimage fact signatures by arity and multiset, follows surviving object identities and compares the fixed players before searching. A depth-first iterator keeps one choice per distinct new player. Separate new entities can map to the same entity, and repeated roles retain their multiplicities. Candidate sets and fact IDs use deterministic traversal. Exhaustion preserves previously reported witnesses and marks the report partial.

The normal CLI preview and apply were exercised with two newly proposed entity players and a base fact with a different reading. Current and historical kind-report previews both applied. A separate Cartesian-product oracle checks repeats, incompatible fixed roles, ambiguous and many-to-one mappings, empty candidate sets and incompatible arities. The budget sweep compares every partial result to the full prefix.

## Refactoring review

The evolution lane has a single witness enumerator and uses the shared role-player signature. Selection and evidence grades remain with the kind collector. The version 1 wire retains its original fields and accounting. Version 2 extends the closed schema and uses immutable mapping witnesses.

## Substitution work units

Version 2 charges one unit per operation during the object-lineage scan and one per operation during the fact-lineage scan, plus one for each consumed kind alternative. A signature visit pays one plus arity before traversing the roles. This includes the base target, its extant candidate counterpart when the reading agrees, and each relevant added fact. A target multiset comparison costs one plus arity. Each attempted assignment costs one, including a branch rejected for insufficient multiplicity. Each emitted row costs one plus the number of mapping entries plus the ceiling of the number of output text characters divided by eight. The character count includes the added ID, base ID, current ID if any, original reading, and every key and value in the mapping. All counters share the configured limit. The count bounds admitted operations and payload expansion, and is not a wall-clock measurement.

## Independent review and repairs

Claude Code Opus compared the search to 3,000 randomized Cartesian-product cases and found zero mismatches. Its changes-requested verdict identified a real ambiguity when a target fact changes or disappears. The repaired witness names the base ID and reading, the surviving candidate ID or null, and whether that reading and role multiset still hold. Four regressions cover rename, modification, deletion, and deletion followed by reuse. The role signature uses the repository's ordered declaration reader and shared multiset helper. Bulk signature collection would traverse unadmitted input. One reviewer is one reviewer. The repaired bytes carry subsequent tests.

A separate long-reading probe produced 252 matches and 16,562,460 JSON bytes under the previous accounting. Charging repeated text before emission now yields explicit partial evidence. The 65,536-character regression keeps the emitted JSON below 4 MiB at the ordinary 100000-unit limit.

Delegated approval (auto=true), December 1, for the phase scope recorded above. The owner delegated the milestone rulings and selected Opus as independent phase reviewer. The final spec digest and review digests are listed in the evidence. The repaired bytes are covered by their measured regression tests.

Attribution gate: coders check --base e9a8488d --pending MESSAGE_FILE returned 0.
