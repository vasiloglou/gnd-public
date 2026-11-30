---
milestone: amie-functional-variables
station: milestone-close
scope: milestone-close
date: 2026-11-28
---

# AMIE functional variables

AF1 delivered the extended reader and documentation in [PR #356](https://github.com/vasiloglou/gnd-public/pull/356). The [plan ruling](001-plan-gate.md) records the light panel's review and delegated decisions. The [phase record](002-phase-AF1.md) binds the final reader at ebae32f3 to the [replacement Claude Code opinion](notes/AF1-Claude-review-r2.md), which verified all 17 input hashes and approved the phase.

The [public CLI replay](evidence/AF1/public-replay.json) uses the two reported rows and a synthetic 90-fact population. Both rules retain their original functional-variable spellings and independently count 30/30. The importer writes both proposal operations. Changing the second row to refer to an absent head variable exits 3 on line two and leaves the proposal path absent. Restoring the original bytes succeeds. The reporter's population was unavailable. The [upstream probe](evidence/AF1/native-variable-positions.tsv) establishes the 4.0.0 writer's variable-identity semantics. The [four native mining runs](evidence/AF1/threshold-runs.json) cover the documented minimum-support flags on the staffing fixture.

Verification recorded 181 focused passes, 873 ordinary guard passes, clean Ruff and a valid component index. The separate native AMIE 4.0.0 test passed with the verified jar. The final seven-file regression selection across all five milestones passed 243 tests in 98.43 seconds with one live test deselected. The [results](notes/close-results.md) identify the phase suites, tested release digest and compatibility controls.

Five of six seats returned valid opinions for the close request at 6a06e676. GLM returned a malformed response. The [validated synthesis](notes/close-review-r1.md) binds run c4018e28721a5d5a5a3d100ef0e930227001269228f5fcedf50fe2fd97c202e8. The three dispositions follow.

1. The [additional public CLI observations](evidence/AF1/close-controls.json) and their [reproducer](evidence/AF1/close_replay.py) distinguish two second-row refusals. In the exact reported row, ?e appears in both body atoms and the head contains ?a and ?b. Submitting -5 for ?e or -26 for the absent ?z gives a line-two refusal, exit 3 and no proposal. The same outcomes occurred for -27, -02, ?B and a question mark followed by an internal space and b. Each change had a fresh matching receipt. A wrong reported support of 29 gave a support mismatch against the independently counted 30, and an empty file gave a no-rule refusal. Each exited 3 and left the output absent. Restoring the byte-identical rule file returned 0 and wrote two operations. These observations supplement test_bad_functional_figure_refuses_the_rule and test_mixed_functional_ids_at_receipt_bound_import in tests/test_ilp_amie.py. The additional head-membership check applies to the newly admitted numeric forms.
2. The tested parser at ebae32f3, the frozen review subject bebcf8b7 and the close input at 6a06e676 all have Git blob 21391f43f341ea334f2c65720bc332ea452bade0 for src/gnd/export/ilp_amie.py. The intervening commits bebcf8b7, 8e1bf670 and 6a06e676 changed only the milestone's review and evidence files. The replacement phase reviewer checked the public replay and the reader against the 17 declared file hashes. The additional close controls exercised the same reader.
3. The [ILP bridge reference](../../../docs/reference/ilp-bridge.md#amie-style-miner) documents head membership and the legacy forms. The [worked example](../../../docs/how-to/compare-ilp-learners.md) gives the AMIE 4.0.0 command, shows the small-fixture thresholds for both flags and explains when each applies.

Delegated approval (auto=true), November 28, accepts AF1 and closes the implementation milestone on its branch. Issue #351 and GitHub milestone 12 remain open pending integration on main.
