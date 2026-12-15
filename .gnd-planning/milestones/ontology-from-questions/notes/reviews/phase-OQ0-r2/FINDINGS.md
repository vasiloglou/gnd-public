# Findings ledger: phase-OQ0-r2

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
| F1 | The guard let through a path relative to another folder's descriptor, and a listing of the current folder | yes | hardening | fixed | 295e7bfa | a relative path that names the folder is refused, a listing without a path is read as the current folder, and a change of folder is guarded; test_g06_t06b_runtime_guard_refuses_planning_open. A descriptor-relative path through a symbolic link of another name is not covered (boundary) |
| F2 | The name check missed capitals without a lower-case mapping, combining accents, a firm name without its last word and a piece of a registry number | yes | blocking | fixed | 295e7bfa | roster names are taken out whole before the runs are read; capitals by Unicode category on the NFC form; test_g06_t05_names_are_in_the_roster plants each |
| F3 | X7 and X8a accepted an unrelated cross-family group and a group of all nine members | yes | hardening | fixed | 295e7bfa | a group is real only within one family or one fact type and its parts; R8 classifies today's groups by the same rule |
| F4 | X8b ignored the nominated relation and the proposed entity's roles | yes | hardening | fixed | 295e7bfa | X8b compares both |
| F5 | X15 accepted 'not fixed' and refused a mark on the first line; the reading was rendered by stripping braces | yes | hardening | fixed | 295e7bfa | the reading is rendered by gnd.vocabulary.reading_text and matched within the first line; the mark is the word 'fixed'. A paragraph saying 'not fixed' still passes: the mark's exact text is OQ1b's to settle (question OQ0-Q2) |
| F6 | The part checks went by variable spelling in one place and role name in the other | yes | blocking | fixed | 295e7bfa | both go by head role; N08's repaired binding names the role of its two alternative parts under part_roles |
| F7 | R3 did not say which mandatory rule warned; R4 did not require two division and two region links | yes | hardening | fixed | 295e7bfa | both asserted |
| F8 | T3 accepted a wrong line, a wrong period column, a substring amount and a stated amount unlike the printed one | yes | hardening | fixed | 295e7bfa | test_g04_t03_gold_quotes_locate checks the line cell, the column against the period or region, the whole cell or word, and the decimal value |
| F9 | A contained pair outside the families passed; the xfail tests of two findings could be exchanged | yes | hardening | fixed | 295e7bfa | pair members must be family members; a target test's number must be its finding's |
| F10 | T10 accepted a duplicated rule, a dropped key, a wrong reference row, exchanged statuses and an unsupporting quote | yes | hardening | fixed | 295e7bfa | rules are compared one to one per host and reference rows against the reference populations. The two statuses and whether a located quote supports its rule are expected data and a reading; no test derives them (boundary) |
| F11 | The scoring helper raised on a missing or doubled company revenue figure; the printed amount was not scored | yes | hardening | fixed | 295e7bfa | an answer that rests on a figure not held exactly once has no rows; printed_amount is a scored part |
| F12 | X10 could pass on an evaluator that keeps the last date read | yes | hardening | fixed | 295e7bfa | X10 claims the answer over the population in both orders |
