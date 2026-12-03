---
milestone: extraction-growth-feedback
station: phase-GF2
scope: phase-GF2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-01
gates:
  - command: "uv run --no-sync pytest -q tests/test_extraction_feedback.py tests/test_extraction_feedback_growth.py"
    exit: 0
    output: "44 passed in 5.79s"
  - command: "uv run --no-sync python scripts/test_affected.py tests/test_extract_manifest.py tests/test_verify_cli.py tests/test_fidelity_stub_gate.py tests/test_extract_value_lists.py tests/test_public_redaction_reports.py tests/test_evolve_additive_policy.py tests/test_packaged_skills.py tests/test_lr1_verify_failure_listing.py tests/test_skill_prose_sync.py tests/test_public_extraction_prose_policy.py tests/test_report_json.py tests/test_rf6_query_policy.py"
    exit: 0
    output: "1465 passed in 193.97s (0:03:13)"
  - command: "uv run --no-sync pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "886 passed, 2 deselected in 223.34s (0:03:43)"
  - command: "python3 scripts/components_index.py changed --base bc767685 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "uv run --no-sync ruff check"
    exit: 1
    output: "Found 14 errors."
  - command: ".venv/bin/ruff check src/gnd/extract/feedback.py src/gnd/extract/manifest.py src/gnd/export/verification_service.py src/gnd/output.py tests/test_extraction_feedback*.py tests/test_rf5_commands.py tests/support/pyrel_application_successors.py"
    exit: 0
    output: "All checks passed!"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
  reason: the phase exercises the public verifier and additive growth workflow on frozen cases
evidence:
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF2-spec.md
    sha256: 9e2b95c6d81cd66805b6c6bdb2790caf3840f1c12452d361a94f578f30eae871
  - path: tests/fixtures/extraction-feedback/document.txt
    sha256: f4640cf83c9dc4fa6b37c93bdf004ff0520040c86b597a9e4fb814251ece5544
  - path: tests/fixtures/extraction-feedback/expected.json
    sha256: 8aa45b1ccb077327ec756041205671515bd99d3bfcb13adb3333c6223c8e2325
  - path: tests/fixtures/extraction-feedback/extracted.population.extraction.json
    sha256: c3c4bef3e5d93a49ba90c1833f2667eded557f0334b313d1199d70c0555ffd8d
  - path: tests/fixtures/extraction-feedback/extracted.population.json
    sha256: b9fde280ea278a7b2f498921d620f65ca384f8fb6a529c00bf0b3d8a88df2afa
  - path: tests/fixtures/extraction-feedback/host-decisions.json
    sha256: 19950b51f1e683112132b2b491ad58940004608828be52d6723e7cc7dfa8e0b6
  - path: tests/fixtures/extraction-feedback/model.orm.yaml
    sha256: fbe603624bf50b7c713792da7a5d96066adee1ded1b5f73550844f89c47449e3
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/cli-successors.json
    sha256: 4be3564df494703d1d67e0006003ec085c498746257a2ec0bbcd87a10008f86d
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/dynamic-query-successor.json
    sha256: 7aaa346cef7fc92194293e278749a0c3cd471b16f1680b231ce648b8b44d85fe
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/proposal.json
    sha256: 8b983407922092016a196d64e2a184d9e265233a0e451b975f54e5c5f05f7583
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF2/trace.json
    sha256: fabf5e7f6a81a0142894b9bb66dd67cd9b8cfa79b33b102b4bad2645c3567a86
  - path: tests/test_extraction_feedback.py
    sha256: 4566aa4892df860f90116bfa744d9a6686f39fd219e6fd54debfb752ac0a1029
  - path: tests/test_extraction_feedback_growth.py
    sha256: aa674368348cf368fbf3d35453204ce292b1bd7a4457c342b36ea3d666421b2e
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/brief.json
    sha256: 74561d549d5157b1e2c1b25b15727483e9a6c9ead35ca54765bb0c2f3efc0b9f
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/run.json
    sha256: 953022dd018994aed83610ab9f2a26e5a4163774fc91c1d57484bf7ecddb390f
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/review.md
    sha256: cb7253ed9f9da2ac57e81e2496d83670dcd750fcec6ddd9ba269634b81e1c492
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r1/FINDINGS.md
    sha256: 0f420838db4cb7b09023ea6170fe31d1b67d502aa38fb31e12f490c1ac447882
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r2/brief.json
    sha256: f31b3c61f20696c66ce3e634321bd1d1097ba38d6979560066fcabdd63c37ab9
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r2/run.json
    sha256: 5690f59e480d659ac0fb8a796c3e698e3017d5bde86bc3ddf10eda022791597f
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r2/review.md
    sha256: a445d95a86fc77d0799ab1efb9f00ee932f4e680ef7c0badff884fbb8b886681
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF2-r2/FINDINGS.md
    sha256: 8b5cf0a1a4ac10295c7d351bb2dde6c4a57cbe5d1a96fa9cc7de6b0d104b3a63
---

# GF2 · Extraction feedback for the next growth round

The owner approved D1–D4 and T1–T7 in the [phase spec](notes/phase-GF2-spec.md). Commit 4098036d recorded approval and froze the model, original population, document, v2 observations, host decisions and independent expectations before runtime edits. The v1 baseline passed model validation, extraction and verification. Commit d8e7f38d implemented GF2. Commit c73d335c repaired the independent review finding.

## Demonstrations

| Gate | Result |
|---|---|
| T1 | The frozen inventory names both unplaced claims and the stretched row. Removing either unplaced claim still verifies the remaining evidence and fails the inventory comparison. Population bytes stay identical. |
| T2 | Two different rows can be marked on one fact type. A duplicate mark is refused. Recorded zero and unknown collection differ. Valid feedback preserves checker exits 0 and 1 and their diagnostics. |
| T3 | Digest, locator and row reordering controls refuse stale evidence at exit 3. NFC offsets, exact decimals, malformed UTF-8 and the document byte cap have positive and negative controls. Errors name the field and omit note and row values. |
| T4 | The frozen v1 blind fidelity score, v0.6.6 verifier behavior, GF1 disclosure modes, skipped and redacted paths all passed. A regenerated include-backed bundle resolves the stretched row's fact type. |
| T5 | Each withholding replay consumed a freshly verified sidecar. The GPU passage produced add-run-gpu-count. The packed metric produced add-run-dataset-metric-value. Either survives withdrawal of the other. With both withheld, the optimizer remains deferred and the handoff contains no proposal. Swapping operation links fails the trace audit even after successful preview. |
| T6 | The executing skill and extraction contract describe authoring v2, reopening verified evidence, writing the host trace, validating samples against the source and running additive preview. |
| T7 | The two phase suites, affected tests, structure guards and component index ran. The predecessor lint and diagnostic failures are documented below. |

The [combined proposal](evidence/GF2/proposal.json) and [trace](evidence/GF2/trace.json) retain the sidecar, source, population, marked row and declaration bindings. The credential-free consumer replays frozen host decisions. The counts establish which observations a host recorded. The independent fixture inventory establishes coverage for this case.

## Review and refactoring

One independent reviewer, Claude Opus, evaluated two revisions. [Round 1](notes/reviews/phase-GF2-r1/review.md) verified the actual passage, row, proposal and operation hashes, all four withholding cases and the cross-wired trace refusal. It requested changes because a malformed sidecar's exception had lost the invalid field name. The local affected suite reproduced this with one failure and 1,461 passes.

[Round 2](notes/reviews/phase-GF2-r2/review.md) approved c73d335c. Opus exercised malformed v1 and v2 inputs in both verify and fidelity, confirmed that field names remain visible and rejected values stay private, and verified a stretched row on a fact supplied by an include. Its sole style observation concerned a deliberately unusual unknown key being shown as typed. We reproduced it and retained the approved field-location behavior. The reviewer ran focused tests and its own probes. The expanded local checks are recorded in the gate ledger above. The regenerated component index updates three source line references after the repair.

The shared manifest loader dispatches on sidecar version. Both versions use the existing path and outer digest checks. The typed binder reuses the model index, NFC excerpt checker and canonical JSON encoder. The public output path renders one aggregate line. The review identified no separate refactor requiring another phase.

## Verification boundary

The project-wide Ruff gate found 14 issues in four receipt-managed workflow scripts. All 14 diagnostics reproduced byte-for-byte with the same Ruff executable on the phase base bc767685. Lint passed for every changed Python file. An additional RF1 diagnostic found an existing model initialization cycle involving gnd.model._parsing. The diagnostic group reported 120 passed and one failed, and the same test failed on a clean base archive. These failures belong to the repository baseline. All GF2 must demonstrations ran. The full default suite and historical census are outside this phase's verification selection.
