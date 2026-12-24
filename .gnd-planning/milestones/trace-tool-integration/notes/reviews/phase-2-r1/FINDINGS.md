# Findings ledger: phase-2-r1

One reviewer, Codex, fresh session. Links to this machine's folders became plain repository paths in `review.md`; nothing else was edited. The reviewer labelled the nine cases before reading the vectors, and **all nine verdicts agree**. For K9 it points at the missing result (e1) and names e2 as the affected event; the vector lists both.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | No pending refusal expectation per gap or excluded consumer | yes | blocking | fixed | c53f7f4a | Plan C2 asks for it |
| F2 | Upgrade steps lack a stop condition; rollback does not repeat walk checks | yes | blocking | fixed | c53f7f4a | |
| F3 | No runnable example of a missing earlier step | yes | blocking | fixed | c53f7f4a | |
| F4 | The PyRel exception does not apply to include roots | yes | hardening | fixed | c53f7f4a | |
| F5 | Future expectations are not bound to their events | yes | hardening | fixed | c53f7f4a | |
| F6 | A report without steps passes | yes | hardening | fixed | c53f7f4a | |
| F7 | The public table is checked in one column only | yes | blocking | fixed | c53f7f4a | Spec T7 |
| F8 | The test has its own reading renderer | yes | hardening | fixed | c53f7f4a | |
| F9 | Compact JSON defeats the silence check | yes | hardening | fixed | c53f7f4a | |
| F10 | Verbalization check accepts missing readings | yes | hardening | fixed | c53f7f4a | |
| F11 | Structured bindings are not masked | yes | hardening | fixed | c53f7f4a | No such value is in the samples today |
| F12 | The rules program check proves a usage message only | yes | hardening | fixed | c53f7f4a | |

| Round | Findings | Blocking | Caused by a previous repair |
|---|---|---|---|
| 1 | 12 | 4 | 5 (F8 to F12, all from the phase 1 repairs) |
