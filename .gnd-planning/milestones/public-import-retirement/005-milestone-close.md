---
milestone: public-import-retirement
scope: milestone-close
date: 2026-11-29
---

# Public import retirement · Development close for 0.7.0

Delegated approval (auto=true) for RI1 and RI2 development, under the owner's instruction to retire 17 checker re-exports for 0.7.0, retain the other live spellings, open a PR and keep #297 open. The notice release is **0.6.0**, tag 4fa91552. The target is **0.7.0**, measured development candidate 332b3d0cd84f88db4b04869da4b3ee80c07e9614. Release engineering will bind its published revision when that release occurs. The owner controls the issue, integration and release decisions.

## Phase and question sweep

- [RI1](002-phase-RI1.md) reconciled the historical inventory and identified patch owners. Its pending release condition was discharged by the published wheel and tagged notice. The owner selected the later release and named dispositions at the [RI2 gate](003-RI2-spec-gate.md). The effective plan already described this decision; no plan repair is required.
- [RI2](004-phase-RI2.md) implemented all selected removals and kept every other live name. The [exact 17 names and targets](evidence/RI2/checker-exports.json), [consumer migration guide](../../../docs/refactoring-import-migration.md#checker-imports-in-070), [per-row dispositions](../../../docs/assets/refactoring-import-migration-0.7.0.tsv) and [Unreleased notes](../../../docs/release-notes.md) name the policy and public replacements. The 0.6 table remains frozen. No test patches need moving. The first-party scan cannot observe all dynamically constructed paths or third-party imports.
- Across 1,252 distinct spellings, 1,232 are retained, 17 are RI2 retirements and three were previously removed under FU5. The separate RF6 predecessor suite covers 230 historical checker entries only. It now expects 210 live after those 20 removals. This checker-specific count is a subset of the milestone-wide inventory.
- The [independent Claude Code opinion](notes/RI2-Claude-review.md) approved 2323c518. Its scope included runtime, tests, the TSV and public guidance. The phase record contains the refactoring review and the [ledger](notes/reviews/phase-RI2-r1/FINDINGS.md) resolves the two low notes. A whole-repository Ruff claim in that opinion was contradicted by direct measurement and limited to the affected code. The failed managed invocation provided no opinion.

## Close panel and evidence follow-up

The [light close panel](notes/RI2-close-panel.md) reviewed the plan, measured results and delta at 332b3d0c. Six of six seats returned valid opinions (quorum three). Codex and Kimi approved; four requested stronger evidence attribution. Five grouped and five divergent concerns are accounted for in the [validated synthesis](notes/close-synthesis-ri2.json). This record addresses all 15 individual concerns. The review is advisory, with capability checks and before/after artifact digests; the reviewer CLIs are not contained by a GND sandbox.

1. **Candidate, focused result and interpreter scope.** At 332b3d0c the exact 285-test command in [the phase record](004-phase-RI2.md#gates) passed on Python 3.14. The independent second interpreter was Python 3.11: `python -m pytest -q tests/test_ri2_checker_exports.py tests/test_rf6_packages.py::test_retained_checker_exports_match_predecessor_metadata --tb=short` passed all 19 cases with candidate src on PYTHONPATH. These include all 17 absent-from-façade checks and replacement identities. The phase candidate regenerated the public TSV byte-for-byte. The site built with `uv run --group docs zensical build --strict`, the rendered TSV compared byte-identical, and the release note's anchor exists.
2. **Guide, selected names and additional edit.** The links above lead to the actual release-specific edits. The sole ancillary site repair was correcting an existing link from [evolution policy](../../../docs/reference/evolve-policy.md) to the source-owned contract. It cleared the strict build warning.
3. **Baseline failures.** The [base/candidate comparison](evidence/RI2/close-verification.json) records both guard failure lists. The growth-row dynamic-inventory and duplicate-control failures occurred on both trees. Candidate: 2 failed, 871 passed, 2 deselected. The first base-clone run also had a console-script PATH failure; it passed when rerun with the environment's bin on PATH. The base policy module independently reproduced exactly the two inventory failures. The full RF6 package selection reproduced the exact 16 historical failing nodes. Whole-tree Ruff reproduced the exact six diagnostics on the untouched base. They remain outside the current-byte passing evidence.
4. **Authority and remaining work.** The owner explicitly said to keep #297 open even after selecting the 0.7.0 dispositions. Development is complete on [PR #364](https://github.com/vasiloglou/gnd-public/pull/364). Release preparation owns installed-distribution acceptance, and the owner decides whether to merge or close the issue. No shipped 0.7.0 artifact is claimed.

## Artifact digests

- .gnd-planning/milestones/public-import-retirement/notes/public-import-retirement-plan.md — 7ccd9b8bde0fbd2e7de16fffd7b98509f4d547f8403d36bc3f6c854b149f51ec
- .gnd-planning/milestones/public-import-retirement/002-phase-RI1.md — 289f7cc661eea905b997979147524fe29dd35ccc44e1054943ef51b09800d28b
- .gnd-planning/milestones/public-import-retirement/004-phase-RI2.md — 6e4969b483e370d1bc9aa7c9c8d392716a5298a62dc7afc726d39a31a3b0d677
- .gnd-planning/milestones/public-import-retirement/notes/RI2-results.md — a1b34c8cd60a1a4559cde2e7f59687df950fee076e01d99129e7f6ae42f70a9c
- .gnd-planning/milestones/public-import-retirement/notes/RI2-close-delta.md — ef33cc9a312f9021c0325ac232efc3ae32b0c416c7b6aa9ddc12467fe2f0c789
- .gnd-planning/milestones/public-import-retirement/evidence/RI2/close-verification.json — 08859d29145f1c52a589d53c3e2b19c6bf39222d7e4e046f1b91a82594aac971
- .gnd-planning/milestones/public-import-retirement/notes/RI2-close-panel.md — 77b2d321450f71c59a27b22e49fe071b40febddffc8323a169d59101e68b3d52
