# SV1 phase completion

Delegated approval (auto=true), 2026-12-10. The owner separately accepted the inherited lint residual. This record discharges C1–C4 under gate 001 for the topic branch. Code edfc85be, final tests 5cf642ef. See notes/reviews/phase-SV1-r3/brief.json for the exact reviewed SHA-256 values and notes/reviews/phase-SV1-r3/review.md for the independent APPROVE verdict.

## Results

The direct red baseline at the original parser was 7 failed and 26 passed. The repaired suite passed 33 checks. Two more cases for a banner with an unadvertised build brought the direct suite to 35. Whole-value endpoint refusals, vendor banners, each suffix combination and exact snapshot identity on both native and npm paths are covered. Installer and transport logic did not change.

    uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    35 passed in 11.44s
    uv run python scripts/test_affected.py
    188 passed in 0.99s
    uv run ruff check tests/test_update_review_harnesses.py src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py
    All checks passed!

Each command above exited 0. The sixteen-file project guard selection also exited 0:
937 passed, 2 deselected in 154.61s (0:02:34)

Repository-wide Ruff exited 1 with 116 diagnostics. The final concise output matched the base output byte-for-byte. The owner accepted recording this pre-existing residual in this milestone. The two guard deselections were not run.

## Review and boundaries

Claude Code round 1 failed authentication. Round 2 returned CHANGES_REQUESTED. Testing actual npm readers refuted the blanket stripping claim, and the coverage gap was addressed. Round 3 returned APPROVE and status verified all four reviewed artifacts. All five findings and dispositions remain in the two round ledgers. There is no persisted comparison baseline to migrate. Existing permissive treatment of malformed tokens and banner punctuation remains outside scope. No live reviewer update was run.

## Refactoring review

The duplicate matcher is now one compiled expression used in fullmatch and search contexts. No additional refactoring is needed. D1 retains case-sensitive exact equality and the existing inventory-versus-latest check. With npm 11.12.1 the readers can preserve full versions. Publishing to a loopback registry showed npm can also strip metadata at publication while retaining it in the installed tarball. The differing strings cannot establish exact identity, so current remains false. The updater cannot promise that reinstalling resolves that upstream discrepancy.
