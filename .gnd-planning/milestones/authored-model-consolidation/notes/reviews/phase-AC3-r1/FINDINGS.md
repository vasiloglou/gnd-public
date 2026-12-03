# AC3 independent review disposition

Claude Opus verified all 15 file digests in the brief and requested changes.

| Id | Reproduced | Class | Disposition and evidence |
|---|---|---|---|
| F1 | Yes | Blocking | Fixed in this phase. One extra group with a zero denominator made the rate relation unavailable even though another group's cited rate was correct. The new public regression first failed on the generic missing-answer diagnostic, then passed after preview reported the evaluator's relation-level reason. Source and destination both preserve term:div-zero. Preview refuses when it cannot substantiate an existing citation. |
| F2 | Yes, the indicated public coverage was absent from the reviewed snapshot | Completeness | Added preview cases for objectification and indirect seed references through a negated atom and an explicit aggregate domain. Both retain a downstream rule that reads the intermediate. The ordinary mapped-input control also exercises the common resolver. |

The final code and supplemental tests postdate the independent review. One reviewer is one reviewer. The review also found an unrelated previously failing standalone PyRel output pin in both checkouts. The phase did not change the exporter.
