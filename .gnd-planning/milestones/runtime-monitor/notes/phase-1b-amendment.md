# Part 1b amendment

December 23, 2026 · Changes [spec r6](phase-1-spec.md) for part 1b. Where the two differ, this file applies. The evaluator (milestone 21 at 114ce5b9) and part 1a have had no independent review. The component admission check was not passed (`ambiguous_scope`).

**Written late.** The [phase ruling](phase-1-gate.md) asks for this amendment before any 1b code. The connection (db75c6b7) and the scenario runs (f1e2ce29) were committed first. The reason codes had been compared before the code; the ruling had not been amended. The coordinating session is told.

| Point | Spec r6 | Now |
|---|---|---|
| Contract | r4 | [r7](inputs/trace-interface-r7.md), SHA-256 `6c69d7e1…3770680e`. The reason codes that the gate reads are the same. `trace:session-aborted` and `trace:budget-exhausted` occur only after a session has ended, when the gate judges no call |
| Place of the connection | A private class in `gate.py` | `src/gnd/gate_checker.py`, so that `gate.py` does not grow. It shrank from 841 to 803 lines |
| Digest of the starting facts | In the exported log | In journal entry 0 only. The log's `pre_digest` names the bytes of a file, and the evaluator refuses it for facts that are already loaded. Consequence: a log alone does not prove which facts it started from |
| `max_work` | Always passed | `api.transition` does not accept it. For a proposed call the trace rules run once alone with the limit; above it the answer is `undecided`. State checks have no work limit. They are bounded by `max_calls`, `max_facts` and the deadline |
| Name of the policy in the log | Model name | The model's ID. Models have no name |
| A refusal with several causes | The first is named | Uncovered starting facts are named first, because the host can repair those |

**Not settled here.** The 650-line limit of section 10 is exceeded and waits for the owner. So does the independent review. This amendment approves neither.

## What the first full run showed

88 runs of the 86 scenarios. 81 agreed at once. No expected decision was changed.

| Scenario | Wrong side | Repair |
|---|---|---|
| `precondition_facts_not_covered` | Gate. The evaluator lists three causes, and the gate read only the first, so it said `check-failed` instead of `missing-evidence`. It stopped the call in both cases | The last row of the table above |
| `compliant_session_exits_four`, `helper_inputs_not_covered` | Test policy. The computed relation was not listed as covered | The policy lists it |
| `change_rule_fails` | Test policy. An old and a new value can be compared only if a uniqueness rule says there is one | The policy has that rule, for this scenario only |
| `checker_exit_zero_with_unchecked_rule` | Test harness. The fault existed only in the double's prepared answers | The fault now also changes the real report |
| `precondition_fails`, `creates_what_exists` | Test harness. The evaluator warns when a write asserts what already holds. The scenarios do not mention it | The comparison ignores that one warning by name |
