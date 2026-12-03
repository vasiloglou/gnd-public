# Independent GR2 findings

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | A final partial interval bypassed review | yes | blocking | fixed | 6ebeebce | A twelve-document run last reviewed at ten returned verify. The reference now requests final review; tests exercise short and partial corpora and a completed final review. |
| F2 | A reviewed persistent entity-count imbalance retriggered every round | yes | blocking | fixed | 6ebeebce | Reproduced at rounds four and five. Persist acknowledgment of the current excess until the counts clear; a new crossing triggers review again. Check scheduled and pending reviews independently. |
| F3 | The test assumed JSON for an ORM YAML input | yes | hardening | fixed | 6ebeebce | Switched to gnd.model.load_model and exercised ordinary YAML in the located growth sample regression. |
| F4 | Authored computed claims and located growth samples lacked direct phase coverage | yes | completeness | fixed | 6ebeebce | Both are covered in test_goal_knowledge_workflows.py using the checker and the document-bound validator, alongside held-out verification. |

The reviewer checked the staged initial implementation. Three descriptions changed during the review; the reviewer explicitly identifies their original staged copies as the reviewed bytes. The final descriptions have separate blind evaluation evidence. The checkpoint repairs have executable regression evidence; the round-one opinion covers the earlier bytes.
