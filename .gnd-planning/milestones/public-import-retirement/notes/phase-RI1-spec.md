# RI1 · Audit import usage and release eligibility

Governed by the November 28 delegated plan and spec gate.

## Provenance

Draft of 2026-11-28 against main `28ff001d`, from [the plan, §§0–10](public-import-retirement-plan.md). The [F7 decision](../../refactoring-followups/009-phase-F7.md) and [public notice](../../../../docs/refactoring-import-migration.md) define eligible release timing. No independent review has run on this spec.

## Obligations

| Source | Requirement | Discharge |
|---|---|---|
| Plan §§4,9 and RF-D5 | Reconcile each historical spelling and target | Recount the TSV and reproduce the F7 identity, wrapper and retirement controls. |
| F7 consumer/patch inventory | Account for actual consumer lookup and unknown external use | Audit first-party references and exercise a representative patch. |
| Plan §§0,5–7,10 | Bind eligibility to public release evidence | D1–D2. Pending evidence keeps RI2 blocked. |

## Standing rules

Parse tabular input with a TSV reader and reject missing or conflicting targets. This offline audit has a finite tracked-tree input and adds no runtime processing. Verify release eligibility before classifying removal candidates. Reuse one inventory walk and the public guide as the notice’s home. Measure consumer reachability with a patch at the real lookup.

## Goal

Account for the 1,373 historical rows and 1,252 spellings against the live tree, report any drift, and identify the release carrying the notice or record that the trigger is pending. The audit and focused controls exit 0.

## Design and reuse

| Capability | Index search terms and source checked | Decision |
|---|---|---|
| Import compatibility | migration / import compatibility. See extract.reference_schemes and other compatibility façades | Inspect actual bindings through the F7 audit. |
| Migration and patch inventory | Source search for migration table and patch_targets | Reuse F7 audit.py, its tests and docs/assets/refactoring-import-migration.tsv. |

Run the F7 generator in a clean audit checkout because it writes the docs asset. Compare to the tracked TSV using `csv.DictReader` with a tab delimiter. Retain distinct move rows, canonical target and live binding per spelling. Separate the two bound-rule wrappers, three earlier FU5 removals and defining homes. Recheck dynamic lookup manually at each proposed patch site. Record tag, release record and the guide/notice content in that revision. The current release notes place the notice under Unreleased.

## Owner decisions

1. **D1 (open).** Use the first public release shown to contain this notice and a subsequent API release review as the RF-D5 timing evidence. A post-RF6 version number alone cannot establish eligibility.
2. **D2 (open).** Treat unknown third-party use as unknown in the release packet. Absence of first-party references alone cannot justify removal.

## Tests

Run `uv run pytest -q .gnd-planning/milestones/refactoring-followups/evidence/F7/test_audit.py tests/test_rf6_packages.py tests/test_fu5_retired_helpers.py --tb=short` expecting exit 0. Check retained identity, both wrapper rule IDs, already-absent helpers and one effective versus ineffective patch. A conflicting canonical target must fail reconciliation. Without release evidence, the packet must mark retirement pending.

## Outside this phase

Removing aliases, publishing a release and editing historical F7 evidence.

## Size estimate

0 runtime lines, roughly 20–50 test lines plus an audit and release-decision table.

## Approval instrument

The owner gates this prose and its listed controls before execution. Record the decision against the spec digest.

## November 28 spec amendment

Use the complete F7 generator in an isolated checkout of 1600d522. Compare every historical move and reject a missing or conflicting canonical target. Recheck the changed schema-loader home against its source revision and object identity. Keep the 16 inherited RF6 package failures visible and compare their node IDs with the predecessor on the full requested suite; require the independent live identity, wrapper, retirement, patch and conflicting-target controls to pass. The current release packet covers GitHub tags and published releases and the PyPI ledger. D1 and D2 select the timing and unknown-use rules in the effective plan.
