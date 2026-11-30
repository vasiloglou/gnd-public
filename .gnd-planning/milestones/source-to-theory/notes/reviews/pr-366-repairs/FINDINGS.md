# Repair verification dispositions

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Malformed JSON lines, arrays and null items can abort before a diagnostic receipt | yes | hardening | fixed | d6e6990f | Invalid event shapes now retain a receipt with a line number before refusal. All three regression inputs failed against the reviewed commit. |
| F2 | Planning and error events may receive a misleading tool-use diagnostic | yes | hardening | fixed | d6e6990f | The reviewer could not verify the vendor’s planning event spelling. The reader contract requires reasoning and final messages only. Other item types now receive a diagnostic covering unrecognized items and tool use; the obsolete planning allowance was removed. |
| F3 | Historical one-shot examples read like current instructions for unattended work | yes | blocking | fixed | d6e6990f | The walkthrough now identifies the historical guide and wheel, points to the checked unattended example, and gives the document-bound validation command. |
| F4 | A trace with two completed turns is accepted | yes | hardening | fixed | d6e6990f | The duplicate terminal event regression failed on the reviewed commit. Both duplicate turn starts and completions fail the single-turn check. |
