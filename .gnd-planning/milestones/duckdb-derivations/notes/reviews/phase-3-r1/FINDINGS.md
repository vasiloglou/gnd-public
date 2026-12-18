# Findings ledger: phase-3-r1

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
| C3-R1 | Accumulator survives refusal | yes | blocking | fixed | b2487c67 | A three-edge chain under budget four raised resource-limit. Reuse with budget 100000 raised CatalogException on d1. Clean up partial state and test reuse. |
| C3-R2 | Packet lacks completed measurements | yes | completeness | deferred | — | Parent owns the separate C3 benchmark and evidence before the record. Initial 181 answers per scale are insufficient. |
| C3-R3 | Unexpected outcome semantics | yes | completeness | fixed | b2487c67 | Keep the full denominator and conservative failure for unexpected omissions. Align documentation and suppress claims on incomplete runs. |
| C3-R4 | Decode timing overlaps execution | yes | completeness | fixed | b2487c67 | The timer currently covers only parent validation. Separate collection and decoding from execution, and document boundaries. |
| C3-R5 | Explicit empty predicates | yes | hardening | fixed | b2487c67 | A directly supplied empty where list changed qualified_shape to false. Accept equivalent empty lists without accepting nonempty recursion filters. |
| C3-R6 | Missing recursive controls | yes | completeness | fixed | b2487c67 | Add direct branch tests for unsupported edges, reverse order, multiple closures, seed limit and protected output. |
| Local-1 | Runtime import cycle | yes | blocking | fixed | b2487c67 | RF1 and RF8 detect adapter to recursive module and back. Supply SQL type and column helpers from the caller. |
| Local-2 | Typed String equality unsupported | yes | blocking | fixed | b2487c67 | Both 200-head runs refused 19 joins. Direct compile of q_join_03 refuses at line 269 for the String variable. Generalize safely, including literal-first, Unicode, quotes, variable pairs and mismatches. |
| Local-3 | SIM117 | yes | blocking | fixed | b2487c67 | Nested with in the new public-limit test adds one Ruff finding. |
