# Gate review: findings

December 24, 2026. A fresh Claude session read and ran the gate at 78b8a89d with the contract and the completion criteria, and changed nothing. It is the same model family as the author, so this is weaker than the planned Codex review, which is still owed.

Every fixed row has a test that fails at 78b8a89d. The fixes were read by no reviewer before the closing panel.

| Id | Finding | Class | Reproduced | Disposition |
|---|---|---|---|---|
| F1 | A rule about facts reads a fact type that the starting facts do not cover. The call was allowed | blocking | yes | fixed: `Gate.open` refuses such a policy (`facts-uncovered`) |
| F2 | An open gate did not notice a damaged journal | blocking | yes | fixed: each answer reads the whole folder again. Deleting the *last* entries while no gate is open cannot be noticed; the guide says so |
| F3 | `dispatch` said "not started" after a tool closed the lock file, although the tool ran | hardening | yes | fixed |
| F4 | When all arguments and answers of a session pass 10 MiB, a good answer is recorded as unknown | hardening | yes | rejected as a fault: later writes are blocked, nothing runs wrongly. The guide states the limit |
| F5 | A broken rule about facts was named by its place in the model, not its ID | hardening | yes | fixed |
| F6 | At `max_calls`, wrong arguments give `check-failed`, not `invalid-request` | completeness | yes | rejected: the limit must stop the check before it starts, and only the check knows the arguments. Nothing runs |
| F7 | Wrong host input to `reconcile` and `recover` raised a raw error | hardening | yes | fixed: `GateError` |
| F8 | Opening while another process writes could report a gap that is none | hardening | no, seen by the reviewer above 1,200 files | fixed: a missing file is looked for by name |
| F9 | If flushing fails after an entry was written, `recorded` is False although the entry exists | hardening | yes | rejected as a fault: no call runs or repeats, and the next answer shows the true state. The description of `recorded` is corrected |
| P1 | A new session folder was not flushed to the disk | hardening | by reading | fixed |
| P2 | `max_work` above the default had no effect in the second check | hardening | by reading | goes away with the merge of milestone 21, whose `api.transition` takes the limit |
| T1 | Three safety checks could be removed without a failing test | hardening | yes | fixed: tests for the folder's owner, earlier failures in the start, and each kind of step entry |

The reviewer found no code that could be removed.
