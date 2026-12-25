# Codex review of the gate: findings

December 24, 2026. Codex CLI 0.179.0, effort `high`, read and ran `gnd.gate` and its evaluator at e5c49b59 in a separate copy without network. It changed no existing file. Verdict: changes requested. Its own run of the four test files: 1,061 passed, 5 skipped.

Every row was reproduced again from the reviewer's scripts. The classes are ours.

**All ten are fixed** in the change that carries this file, on the owner's word of December 25, 2026 ("Yes, fix all ten"). Each code fix has a test that fails at e5c49b59: `tests/test_transition_values.py` and the last part of `tests/test_runtime_monitor.py`. F5 and F10 are corrections of the guide. For F5 the gate itself still cannot notice the change.

Found while fixing, same cause as F2 and F3, fixed with them:

- Date-times were compared as text as well, so 13:00+02:00 counted as later than 12:00Z.
- A precondition on a computed decimal or rational never held.

| Id | Finding | Class | What happens |
|---|---|---|---|
| F2 | A step rule compares Decimal and Rational values as text (`transition.py`, `_compare_values`) | blocking | "Never fewer bags" allows 10 → 2 and 1/2 → 1/3. Integers are right. **Also in v0.7.8**: a plain `gnd check --steps` exits 0 where it must exit 1 |
| F3 | An exact number written in an operation is not brought to its usual spelling | blocking | `+01.00` and `1` count as two values: a second creation of the same thing is allowed, and a true precondition fails. **The precondition fault is also in v0.7.8**; the creation fault was not tried there |
| F1 | The gate ignores a false claim about a computed relation in the starting facts | blocking | The write runs and `finish` reports no failure, but `gnd check --steps` exits 1 |
| F4 | `GateSettings.audit_after` can be changed after the session is open | hardening | The host's own code can turn an undecided call into an allowed one. An agent cannot reach it |
| F6 | Two arguments of 6 MiB are allowed, although together they pass the 10 MiB limit | hardening | The second call runs, stays unknown and cannot be reconciled, so the session cannot be completed |
| F7 | A report that points at an earlier step of the same operation is accepted | hardening | Only with a planted fault in the checker |
| F8 | A rule about a computed relation is undecided even if nothing changed | hardening | Too strict, never too free |
| F9 | A role named `fact_type` is read as the name of a relation (`model_queries.py`, `named_elements`) | hardening | A true precondition is undecided. Too strict, never too free |
| F5 | The guide says that a changed file is noticed. A change to the *last* entry while no gate is open is not | documentation | Someone who can write to the folder can change the last answer |
| F10 | The guide does not say that a refused call uses up its ID, that a missing field can be a definite failure, or that one 9 MiB answer becomes unknown | documentation | |

Checked by the reviewer without a fault: races between threads and processes, interrupted writes, crash recovery, and that no tool starts before its call is recorded. Not checked: power loss, other operating systems, network disks.
