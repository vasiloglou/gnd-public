# Independent PR review dispositions

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Unreviewed one-shot work can claim user confirmation | yes | blocking | fixed | 4df6ee05 | Switching the synthetic fixture to unattended reproduced U2 and U3 errors. The guide now selects unattended for machine-only operation, including an independent model reviewer. One-shot requires a human review arrangement. |
| F2 | Whitespace-prefixed tool traces and empty responses accepted | yes | blocking | fixed | 4df6ee05 | Three adversarial cases failed on the old host. Regression cases now cover empty output, incomplete traces, leading whitespace around a tool event and a legitimate complete trace. |
| F3 | The route for single-document authoring appears after the questionnaire | yes | hardening | fixed | 4df6ee05 | Moved the entry point ahead of the summary and all mode questions. The wheel includes the corrected wording. |
| F4 | Inventory comments, index ordering and replay prerequisites | yes | completeness | fixed | 4df6ee05 | Removed the stale skill name, sorted the entries and documented the offline tokenizer, live CLI, account/model access and GND executable. |
