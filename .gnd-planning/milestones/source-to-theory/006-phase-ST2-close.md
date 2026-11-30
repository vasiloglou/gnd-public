# ST2 closed · single-document GND authoring

The owner authorized closure if fresh readers verified that the roster claims and derivations survived the poster identity attribution correction. Both final models passed that gate. Use the [final compact model](st2/final/compact/model.json) and its [population](st2/final/compact/population.json) for the retained example. The [final baseline](st2/final/baseline/model.json) is the comparison arm.

## Change and evidence

Only the mandatory identity constraint's attribution, status and rationale changed in either model. It now identifies mandatory membership as a proposed encoding rule chosen by the model author and carries no source quotation. The separate invitation constraint still cites the document. The mandatory rule retains hard enforcement. GND emits its expected modality-policy warning because a proposed inference ordinarily defaults to advisory enforcement. The rationale records why a missing membership row makes this encoding invalid.

Two independent fresh sessions compared the four-line source with the complete official schema and row renderings. Both supported all 24 rows, both directions of scheduling and the roster-scoped invitation obligation. Neither found a contradiction or substantive source omission. Both recognized that the document leaves storage types and technical membership representation to the author. The compact reader also questioned the explicit provenance attached to the universal formulations of the exclusive-status constraints. Those constraints implement the meaning of “only” for the named statuses. The reviewer supported the resulting claims and deductions. This is a qualification on those metadata labels, not evidence of a changed conclusion. [Baseline report](st2/final/baseline/review/response.txt) · [Compact report](st2/final/compact/review/response.txt)

| Gate | Final result |
|---|---|
| Model and population | Each validated. Each source check had 11 passes and one vacuous obligation. The text names no roster members. |
| Material claims | The rendered population in each arm was byte-identical to its reviewed predecessor. Elm, Iris and Yew are scheduled. Ash and Rue are known to be unscheduled. |
| Executable proofs | All 18 source and counterfactual probes and all 16 scheduling truth-table verdicts matched the prior results in each arm. |
| Poster identity enforcement | A new rostered poster lacking its identity row fails. Adding that row exposes the missing-invitation warning as expected. |
| Compression | Full schema tokens fell from 3,462 to 3,365. Row tokens were 581 in both arms. Total saving was 97 of 4,043 tokens (2.4%). |
| Host regression | The source-to-theory fixture and live reader host suites passed all 43 tests. The preceding phase regression record covers the five inherited test failures and six inherited lint findings accepted by the owner. |

The final directories contain the exact reader packets and receipts, input digests, official renderings, checker results and probe outputs. The [previous record](005-phase-ST2-repair.md) preserves the rejected versions, six repaired review findings, uncued author test, grader calibration and wider regression run. The [first ST2 record](004-phase-ST2.md) preserves the sealed trial scores.

## Refactoring review and scope

No refactor was needed for this correction. The existing provenance vocabulary expresses the modeling decision, and the existing checker exercises its enforcement. Closure covers ST2 of the single-document authoring milestone.
