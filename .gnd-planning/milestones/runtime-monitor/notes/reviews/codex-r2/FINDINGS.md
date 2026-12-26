# Codex review of the fixes: findings

December 25, 2026. Codex CLI, effort `high`, read and ran the change from e5c49b59 to 3dd619cf in a separate copy without network. Verdict: changes requested. Its scripts were run again on the corrected code. The code fixes have tests in `tests/test_transition_values.py` and the last part of `tests/test_runtime_monitor.py`.

| Id | Finding | New in this change? | Outcome |
|---|---|---|---|
| G1 | A number was normalized by the type of its parameter, not of the role where it is used. With a decimal subtype of a text name, a rule judged another fact: exit 0 instead of 1, and the gate allowed the call | yes | fixed; the report shows the value as the caller wrote it again |
| G2 | A computed relation that could not be computed counted as unchanged, so the gate allowed the call | yes | fixed; the step checker now says `unchecked` also if only the old value is missing |
| G3 | Date-times without an order were a `fail`, not `unchecked`. Values of an unresolved kind stopped the check with exit 70 | the first part | both fixed. Not changed, as in v0.7.8: `true` is more than `false`, and for a type without a primitive `true` equals `1` |
| G4 | Two more readers took a role named `fact_type` for a reference | no | fixed |
| G5 | Room in the log was kept for calls that were already settled | yes | fixed |
| G6 | A rule about one computed row is undecided if another row of the relation changed | no | not changed: too strict, never too free |
| G7 | An open gate notices a change only in files that it has read | no | guide corrected |
| G8 | One call of more than 10 MiB is a `block`, not `max_log` | no | guide corrected |
| G9 | A report without the step of the call was accepted, with a planted fault in the checker | no | fixed |

Found while fixing: a computed relation outside `covers` made every step `unchecked` (`intermediate-unloadable`), also at e5c49b59. Fixed.

## The corrections, looked at once more

The same day Codex read only the corrections, 3dd619cf to cd41e276. It found no further fault in the plain step checker.

| Id | Finding | New in this change? | Outcome |
|---|---|---|---|
| H1 | The call log normalized a number by its parameter before the step checker saw it, so the gate still allowed the call of G1 | no | fixed: a call keeps its values as they were sent, and each comparison spells them for the place that it compares |
| H2 | An open gate does not notice that files it has not read yet are gone | no | guide corrected |
| H3 | The size of a single call is counted in UTF-8, not as `json.dump` writes it | no | guide corrected |
