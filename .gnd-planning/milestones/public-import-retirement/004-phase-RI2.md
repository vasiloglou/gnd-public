---
milestone: public-import-retirement
scope: phase-RI2
date: 2026-11-29
---

# RI2 · Retire the selected checker façade bindings

Delegated approval (auto=true) under the owner's named 0.7.0 request. The [spec gate](003-RI2-spec-gate.md) approved the 17 names. The runtime and public table were committed in 100c9841; the independent phase opinion approved the implementation as of 2323c518. The [results](notes/RI2-results.md) and [review dispositions](notes/reviews/phase-RI2-r1/FINDINGS.md) separate measured results, known failures and wording corrections.

## Gates

- `uv run pytest -q tests/test_ri2_checker_exports.py -k only_the_facade --tb=line` against the predecessor: 17 failed, 1 deselected. Every old binding was still present.
- `uv run --no-sync pytest -q tests/test_ri2_checker_exports.py tests/test_checker_families.py tests/test_snapshot_explanations.py tests/test_why_not_kernel.py tests/test_rf6_packages.py::test_retained_checker_exports_match_predecessor_metadata tests/test_rf6_packages.py::test_actual_predecessor_validation_and_checker_patches_have_effect tests/test_fu5_retired_helpers.py .gnd-planning/milestones/public-import-retirement/evidence/RI1/test_packet.py .gnd-planning/milestones/refactoring-followups/evidence/F7/test_audit.py --tb=short` returned 285 passed, exit 0. The 3.11 import and metadata selection returned 19 passed.
- `uv run --no-sync pytest -q tests/test_rf6_packages.py --tb=short` returned 16 failed, 232 passed, exit 1. The base had 16 failed, 231 passed; the failure node sets match.
- The 16-file guard command in the project hook returned 2 failed, 871 passed, 2 deselected, exit 1. Both failures reproduce on the base. An additional baseline-clone console-script test passed on retry with the same executable PATH.
- `uv run --no-sync ruff check` returned 1 with the same six growth-test diagnostics as the base. Ruff on all changed runtime and test files returned 0.
- `uv run --group docs zensical build --strict` and `cmp docs/assets/refactoring-import-migration-0.7.0.tsv site/assets/refactoring-import-migration-0.7.0.tsv` returned 0. The historical F7 generator at 6f27c39a reproduced the notice table hash 0c6f06f1a76a2e52f1ba145f684d6a153dbc09e114801112c0ff68c02652879e.
- `uv run --no-sync python scripts/components_index.py changed --base 97b4d429 --strict` returned 0 after rereading checker.evaluate and subsystem.check. Release text check returned 0.

## Refactoring review

None needed. Removing façade aliases preserves the core imports. The release audit reuses the F7 parser, lookup and bound-rule checks and the frozen RI1 roster. The FU5 two-home absence rule still applies only to its three historical removals.

## Boundaries and questions

First-party scanning cannot establish third-party or computed usage. There are zero old-name patch sites among the selected spellings. Known growth-inventory, growth-lint and RF6 metadata/structure failures stay attributable to their pre-RI2 revisions. Release engineering owns publication and installed-candidate acceptance for 0.7.0. The owner keeps #297 open and retains merge authority.

## Evidence SHA-256

- .gnd-planning/milestones/public-import-retirement/003-RI2-spec-gate.md — f4176b681eaddd12abd8c93e63a9d501f9ad16c7d9169d632a4d4a557a127289
- .gnd-planning/milestones/public-import-retirement/notes/phase-RI2-spec.md — 8c36b8f6e7e4ee23aaf283e67196e2e1fddf15c25bcb6fe0c0536f9e6bccd640
- .gnd-planning/milestones/public-import-retirement/evidence/RI2/checker-exports.json — 170b256b0a68c79a963ac530b7f367d2a142f5b4890eef19a723eee9f8e84f52
- .gnd-planning/milestones/public-import-retirement/evidence/RI2/verification.json — 564f79f48f82820dbd2ecd5aede5df136fde82e2f9d9eeb9ac62794ed396adbc
- docs/assets/refactoring-import-migration-0.7.0.tsv — 486f4e340eff57751679497a9c65cd309a8f705f403a3a220b78e83fdc500928
- .gnd-planning/milestones/public-import-retirement/notes/RI2-Claude-review.md — 02261b5edecacce0c2d4f0298a43f10e33d5fdbfc94b7fd44dad6d63d95c6407
