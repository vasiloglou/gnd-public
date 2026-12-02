# GF4 repair review

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Unsafe or oversized siblings cause a lookup refusal | yes | hardening | rejected | — | The bounded selection intentionally refuses symlinks, special files and oversized inputs. An ordinary unrelated directory and malformed JSON no longer prevent selection. A link to a directory remains a link under no-follow selection. |
| F2 | No-match diagnostic omits the recorded and actual digest values | yes | completeness | deferred | — | The refusal names the missing matching digest condition and the ordinary index name, preserving the LX4 checker contract. More detailed per-index diagnostics belong to future verifier usability work. |
| F3 | Operation outcomes reference described all other gates as unassessed | yes | blocking | fixed | 0bdfb3b3 | The outcomes section now describes no-change after the policy checks. The outcome regression and the reviewer's policy-refused cancellation confirm the behavior. |
| F4 | Include-backed named bundles reject linked projection files; narrowing a dependent delete/re-add can fail | yes | completeness | deferred | — | Both predate GF4. Keep existing pinned-include input policy. Carry dependency-aware narrowing to the evolution maintainer's next narrowing scope; no-change reports retain the actual verdicts. |

The reviewer approved all five prior repairs and measured 308 passing tests. This round produced one correction to text about the repaired outcome gate. The final wording follows the demonstrated behavior; the runtime bytes remain those reviewed. The minor residuals have no effect on the six milestone acceptance criteria.
