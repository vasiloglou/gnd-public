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
| 1 | Malformed native JSON reason differs between operation and constraint bridges. | yes (source normalization) | hardening | deferred | — | Both are closed safe refusals; future native transport normalization owns reason harmonization. No wrong verdict. |
| 2 | Case-sensitive model suffix whitelist. | yes (source scope) | hardening | deferred | — | Conservative refusal for unqualified source format. Future native source-format admission owns additional variants; no proved incorrect verdict. |
| 3 | Reference walk has work bounds, not a hard wall deadline. | yes | hardening | deferred | — | Public C3 native deadline covers render, launch and validation. Existing synchronous GND walk is bounded by states and cells; future reference execution supervision owns hard wall bound. No observed breach of claimed native deadline. |
| 4 | Python dynamic-derived inventory label overstates selected scope. | yes | hardening | fixed | final phase record | Executed existing dynamic corpus prepared request for $.steps[2].dynamic_rules[0] and observed unknown-operation-locator. Corrected exactly the inventory evidence row; production unchanged. Inventory test passed. Close panel receives corrected matrix. |
| 5 | Catalog graph apparent loss of existing numeric dependency edge. | no | hardening | rejected | — | Generator intentionally shows the first three example edges per component pair (`components_index.py` slice); actual import and component-level dependency remain. Strict catalog, layer and RF6 gates pass. |

GLM-5.4 APPROVE; no blocking findings. Code candidate fully reviewed by source tracing. Live default/native, focused regressions and targeted structural checks independently executed on beast-3. The single evidence-label correction was made in the parent after reviewer identification; code is identical and corrected inventory is covered by the close panel.
