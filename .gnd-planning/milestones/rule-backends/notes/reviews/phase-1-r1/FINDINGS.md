# Findings ledger: phase-1-r1

One row per finding the review returned, under the reviewer's own id. Fill every cell:

- Reproduced: yes or no. A finding is believed only once it is reproduced against the bytes.
- Class: blocking, hardening or completeness, assigned here, not by the reviewer
  (review-convergence.md).
- Disposition: fixed, deferred, rejected or open.
- Repaired at: for a fixed finding, the commit or tag that holds the repaired bytes. Those
  bytes are unreviewed until a later round reads them; `review_tool.py status` says which.
- Notes: the regression test for a fixed finding, the target for a deferred one, the reason
  for a rejected one.

If the review returned no findings, replace the table with the line: No findings.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Reference deadline also governs Python; documentation calls it native. | yes (shared deadline and post-reference check in source) | hardening | deferred | — | C2 owns common API docs; clarify that the synchronous reference call checks the deadline on return. Conservative refusal. |
| 2 | Mandatory empty bound with a nonempty roster might diverge. | no | hardening | rejected | — | Executed real prepared Python and DuckDB on covered empty pair, listed key and instance roster [7]; both returned vacuous. Preserve legacy semantics and whole refusal on divergence. |
| 3 | Named top-level constraint ID claim is unverified. | yes | hardening | deferred | — | `iter_constraints_shared` emits positional references; actual public selection of `listed_keys` refused unknown-constraint, `positional_constraint_ref(None,0)` succeeded. C2 will clarify docs; exact spec uses positional refs. |
| 4 | Possible decisive/vacuous reason or integer range mismatch. | no | hardening | rejected | — | `proof_kernel` preserves reason only for unchecked, branch descriptors govern reason codes; numeric `cell_reason` explicitly checks MIN_INT/MAX_INT and type. No breaking input; conservative refusal if a future family differs. |

Review verdict APPROVE, actual model glm-5.4, no blocking findings. Reviewer had the bound diff and relevant files and could trace but not execute them. Parent checked the two concrete scope questions on the same candidate on beast-3. No separate repair review needed for carried documentation hardening.
