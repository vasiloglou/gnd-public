---
milestone: nested-includes
station: milestone close
scope: NI1–NI4
date: 2026-12-03
gate:
  command: "python scripts/test_affected.py --base d53a80f1"
  exit: 0
  summary: "2283 passed, 4 deselected in 487.32s (0:08:07)"
---
# Nested includes closed under delegated authority

The scoped implementation of issue 416 is complete on PR 418. V6 roots can reuse an authenticated tree of authored vocabularies with deterministic limits, source ownership, and versioned records for the supported consumers. V5 roots retain the prior wire behavior. The four-layer example demonstrates sharing and bottom-up re-pinning across papers. Merge remains an owner decision.

[Plan gate](001-plan-gate.md) · [NI1](002-phase-NI1.md) · [NI2](003-phase-NI2.md) · [NI3](004-phase-NI3.md) · [NI4](005-phase-NI4.md) · [Independent close review](evidence/close-r1/PANEL-REVIEW.md) · [Finding dispositions and route evidence](notes/close-follow-up.md).

## Final verification

| Selection | Observed summary |
|---|---|
| Milestone-wide affected selection against d53a80f1 | 2283 passed, 4 deselected in 487.32s (0:08:07) |
| Project structural guards | 889 passed, 2 deselected in 162.60s (0:02:42) |
| Complete publication module, guard routes and nested resolver tests selected at launch | 153 passed in 29.61s |
| Final resolver module including the two new controls, plus the pinned v5 wire comparison | 25 passed in 1.48s |
| Admission guards in isolation | 69 passed in 1.52s |
| Pinned repository-wide Ruff comparison | 16 findings, 0 outside the milestone baseline |

The two long selections ran against the final runtime and documentation. The second test-only control was added during the affected run and was exercised explicitly in the 25-test selection at ecea87c7. Counts overlap. The baseline gate uses the authorized exact multiset, including multiplicities. A new diagnostic blocks even if one of the original 16 disappears. No Ruff configuration changed.

The full panel reviewed commit 20a2ce0d. The three offered artifacts retained aggregate SHA-256 69cbbedf7a29db3cea761524260ff663d95ae417aeae0b63cd3a4bd3b0d91b8c before and after. The finalized report binds run 6307edd4653c4aec1cf160bac2248872cd8b7986a92fed1779d865ba64c60e80. Five seats passed schema validation, meeting the project bar. The report accounts for 17 retained concerns in five agreed groups and five singletons. The resolutions include measured behavior, regression controls and an explicit delegated disposition of the independent review coverage. No additional independent approval of the final repairs is claimed.

The historical and census lanes and a live PyRel engine were outside these checks. The full default suite remains with the integration workflow. Nothing in this record publishes a release, certifies the feature or merges the PR.
