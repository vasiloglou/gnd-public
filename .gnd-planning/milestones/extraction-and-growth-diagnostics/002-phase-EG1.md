---
milestone: extraction-and-growth-diagnostics
station: phase-EG1
scope: phase-EG1
skill: n/a -- repository development, not a gnd-solve station over a domain 
  model
date: '2026-12-01'
gates:
- command: uv run --no-sync pytest -q tests/test_extract_value_lists.py 
    tests/test_extract_cli.py tests/test_extract_vocabulary.py 
    tests/test_extract_projection.py tests/test_extract_guidelines.py 
    tests/test_public_extract_boundary.py tests/test_public_extract_controls.py 
    tests/test_verify_cli.py tests/test_extract_manifest.py 
    tests/test_lx1_flattening.py tests/test_codegen_manifest.py 
    tests/test_fidelity_stub_gate.py 
    tests/test_public_extraction_prose_policy.py tests/test_rf5_commands.py 
    tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py 
    tests/test_rf7_structure.py tests/test_rf8_structure.py 
    tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py 
    tests/test_disclosure_mode.py tests/test_disclosure_docs.py 
    tests/test_packaged_skills.py tests/test_conformance_payload.py 
    tests/test_development_scaffold.py tests/test_install.py 
    tests/test_doctor_uninstall.py tests/test_verification_fixes.py 
    tests/test_inventory_pin_home.py --tb=short
  exit: 0
  summary: 1074 passed, 2 deselected in 166.04s (0:02:46)
- command: uv run ruff check
  exit: 1
  summary: 14 accepted baseline findings, zero added
- command: python3 scripts/components_index.py changed --base d819a40a --strict
  exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
evidence:
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/phase-EG1-spec.md
  sha256: 5e1aac6a66b6b9c170a55b5638e4c51154a8519717a0420be350db776d8ca2ad
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/run.json
  sha256: b7d8ce231009082f8f0cc6eb6b87f5ec98f0b151f1b89d3feed9f4a9ca88ecd3
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/run.json
  sha256: 270f80d19eee8569e08c4fe1ac08688ba2ad32d13dfafd23e4c7416d82dd437c
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r3/run.json
  sha256: ed02306e4558d57c66f71083710d27fc2b1669abb9ae44f5733cb5b3b8142720
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/review.md
  sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/review.md
  sha256: 5d04bcd6f62043319a4c7c3b93553a2337a8e9788a6e5ab0dd6fb75d2ea1bc02
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r3/review.md
  sha256: fbcad9bc3b6ebec2b27580ee20bc4e09cc9bb8b12300fa7a0db1cb70f83d657f
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r1/FINDINGS.md
  sha256: a94816605711d0e37b896d87a5829d3207a3a1aca0db238a7541b158986c73b1
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r2/FINDINGS.md
  sha256: 0b51074452222c9ac86e4f5c26f5d7f412be9170a0df1b5844e5904e958f2151
- path: 
    .gnd-planning/milestones/extraction-and-growth-diagnostics/notes/reviews/phase-EG1-r3/FINDINGS.md
  sha256: b6fcdef1566e767ef463b57bd816b8aa68b77b68f3aa0023565890fcebfa6144
---

# EG1 — extraction vocabulary

The extraction host can now choose a typed String dictionary. The CLI emits it once per indexed prose surface and binds the disclosed mode into the index. A disclosed host records the mode in its extraction sidecar. Blind fidelity checks both its bundle and the case. Verification continues to preserve document literals. The dictionary uses exact type-wide intersection, includes inline constraints and lets mixed lists narrow an explicitly declared string vocabulary. Type IDs, case, escape sequences and explicitly empty intersections are preserved.

## Verification

The issue 395 baseline yielded no indexed occurrence of negated. On the same model and path, comparing regenerated blind artifacts with the baseline bundle using diff -qr produced no differences. The new public tests cover four flag combinations, digest checks, reruns in a reused directory, include-backed declarations, hostile text, exclusions, independent verification, and the disclosed-sidecar/clean-bundle regression.

1074 passed, 2 deselected in 166.04s (0:02:46). The combined suite includes the full repository guard selection plus direct, handoff, codegen, include and fidelity consumers. The inventory and scaffold guard subsets each ran successfully on Python 3.11 and 3.14 (119 passed, 1 deselected on each). Repository-wide Ruff returned 1 with 14 inherited findings. All four diagnosed files and pyproject.toml were byte-identical to the baseline, with zero new diagnostics. Owner ruling, December 1, accepts that exact residual for each phase. The strict component change check returned 0 with no fixes, warnings or outstanding rereads. The broader historical evidence and census lanes require separate authority.

## Independent review and refactoring

The first Opus invocation failed because Claude Code 2.1.333 parsed the prompt as another --add-dir operand. Its empty output supplies no review. The next invocation used an explicit end-of-options delimiter. The reviewer reproduced inline and mixed-list intersection failures. The driving agent reproduced those and the disclosed-case failure before fixing them in 571c0054. Reviewers operated in another harness. One reviewer is one reviewer.

The selector and dictionary renderer each have one owner. Both prose outputs use the same dictionary. The shared index verifier provides the blind-mode check. A single persisted sidecar field covers provenance across regenerated bundles. The historical inventory repair preserves all prior receipts and verifies the exact added and removed read identities. The scaffold guard digest-binds the two existing close evidence files while resolving links from their original document homes.

## Boundaries

A compliant extraction host declares disclosure in its sidecar. These bindings cannot establish what an external host actually read. A historical sidecar with no disclosure field retains its legacy interpretation. The phase measures deterministic interchange, not extractor accuracy.

The additional Opus review reproduced a subtype whose ancestor rejects one of the advertised codes. The new CLI test failed before 5b359f5c and passed afterwards. Type-wide narrowing uses ModelIndex.descendants, which also handles cycles and multiple supertypes. The reviewer also identified an outstanding inventory edit already repaired by 4723fc22. An optional, unrelated RF2 standalone PyRel byte test failed identically on the untouched c866dbb0 baseline (99138 bytes, expected 98872). This remains with the PyRel export pin owner. Review status records the last subtype fix as tested after the independent review.

Delegated approval (auto=true), December 1, for the phase scope recorded above. The owner delegated the milestone rulings and selected Opus as independent phase reviewer. The final spec digest and review digests are listed in the evidence. The repaired bytes are covered by their measured regression tests.

Attribution gate: coders check --base d819a40a --pending MESSAGE_FILE returned 0.
