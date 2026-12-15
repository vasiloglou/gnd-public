# Findings ledger: phase-OQ0-r1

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
| F1 | Repaired Q07 bindings drop the acquisition, so announcement and seller cross-join | yes | blocking | fixed | 62f10140 | repaired heads of N07, N07a, N07b, N07c carry the acquisition; test_g05_t08_repaired_bindings_return_wanted_rows claims all four and fails a swap of two announcement dates |
| F2 | The planning guard missed another spelling of the folder, io.FileIO and os.open; lint ran from the repository root | yes | blocking | fixed | 62f10140 | audit hook with on-disk identity; test_g06_t06b_runtime_guard_refuses_planning_open (twelve ways in, a symbolic link among them); lint runs from a temporary folder |
| F3 | R9 passed with the disconnected join connected and the seller kind corrected | yes | blocking | fixed | 62f10140 | test_g03_r09 computes connectivity, part kinds and unbound parts from the bindings; test_g02_t07_ledger_counts ties each outcome to the same computation |
| F4 | X7 and X8a accepted one group of everything; seven pairs could be one pair seven times | yes | blocking | fixed | 62f10140 | X7 wants exactly one group equal to each family; X8a wants each pair in a group of family and pair members only and counts any other group as noise; the pairs are checked distinct |
| F5 | X8b checked only the exit code; X8c trusted the ownership flag | yes | blocking | fixed | 62f10140 | X8b wants the nominated group and the missing entity in the output; ownership is read from the root model |
| F6 | X15 did not ask for the fixed mark; R15 checked one table's verbalization | yes | blocking | fixed | 62f10140 | both tests read the verbalization paragraph of each table; the exact form of the mark is for OQ1b's spec to fix |
| F7 | No need for Q12 and Q13; N01 carries no scale | yes | completeness | deferred |  | the approved spec section 6.4 fixes the fifteen needs and N01's parts; OQ2a designs version 1 of the format (question OQ0-Q1 in the phase record) |
| F8 | Four repaired bindings return the division's name where the part declares an entity | yes | blocking | fixed | 62f10140 | the heads bind the division entity and carry its name as division_name; test_g05_t08_every_repaired_binding_validates computes kind agreement for all fifteen |
| F9 | The name check missed pieces of roster names, tab and newline, title case and YAML sets and pairs | yes | blocking | fixed | 62f10140 | test_g06_t05_names_are_in_the_roster plants each. A run of whole roster names one after another is accepted, so the reviewer's first two rows are accepted by design: they hold made-up names only |
| F10 | R1, R2, R3, R4 and R10 checked a symptom | yes | hardening | fixed | 62f10140 | R1 reads decoded JSON strings; R2 and R4 assert the discriminating rows of the population; R3 names the warned rule; R10 asserts the aggregate is max over a Date |
| F11 | The ledger and answer checks accepted wrong expected data | yes | hardening | fixed | 62f10140 | each reproduction must read its finding's ledger row (from its source); the test kind is read from the name's own token; the unclosed text type is computed; each Q13 fraction is recomputed; the printed amount is read under its column |
| F12 | The scoring helper could report recall above one; period_end was not a scored part | yes | hardening | fixed | 62f10140 | multiset counts; period_end is a part. test_g02_t10_ledger_inputs recomputes the six scores |
| F13 | The rerun cited an unrelated passage; T10 compared ids and counts only | yes | hardening | fixed | 62f10140 | the rerun carries no open question; test_g02_t10_later_replies_parse_and_locate compares roles, derivation rules, constraints and the seven question texts |
| F14 | The repaired acquisition key rested on a sentence that does not state it | yes | blocking | fixed | 62f10140 | spec/03-transactions.md states the rule and the repaired reply cites it; derived files rebuilt |
