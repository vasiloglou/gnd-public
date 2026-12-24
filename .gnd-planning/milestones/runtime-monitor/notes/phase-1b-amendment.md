# Part 1b amendment

December 23, 2026 · Changes [spec r6](phase-1-spec.md) for part 1b. Where the two differ, this file applies. The evaluator (milestone 21 at 114ce5b9) and part 1a have had no independent review. The component admission check was not passed (`ambiguous_scope`).

**Written late.** The [phase ruling](phase-1-gate.md) asks for this amendment before any 1b code. The connection (db75c6b7) and the scenario runs (f1e2ce29) were committed first. The reason codes had been compared before the code; the ruling had not been amended. The coordinating session is told.

| Point | Spec r6 | Now |
|---|---|---|
| Contract | r4 | [r10](../../trace-audit/notes/trace-interface.md), SHA-256 `6c49ce81…291ef310` (first built on r7). The reason codes that the gate reads are the same. `trace:session-aborted` and `trace:budget-exhausted` occur only after a session has ended, when the gate judges no call |
| Place of the connection | A private class in `gate.py` | `src/gnd/gate_checker.py`, so that `gate.py` does not grow |
| Digest of the starting facts | In the exported log | In journal entry 0 only. The log's `pre_digest` names the bytes of a file, and the evaluator refuses it for facts that are already loaded. Consequence: a log alone does not prove which facts it started from |
| `max_work` | Always passed | Passed to `api.transition`, which accepts it since r9. State checks have no work limit. They are bounded by `max_calls`, `max_facts` and the deadline |
| Name of the policy in the log | Model name | The model's ID. Models have no name |
| A refusal with several causes | The first is named | Uncovered starting facts are named first, because the host can repair those |
| A session that follows the policy and has a rule over a computed relation | The plan (section 2) says it exits 4 | It exits 0 when `covers` lists the relation and its inputs. It can exit 4 when the relation is left out and no tool can change its inputs. The gate reads verdicts either way |
| Facts that a rule or a `create` reads and nobody supplied | Not stated for plain rules | `Gate.open` refuses (`facts-uncovered`). The evaluator reads such facts as absent |
| A journal changed while the gate is open | Checked when opening | Every answer reads the whole folder again |

| Default limits | "Set from the first measurement" | 100 calls, 1,000 starting facts, a deadline of 30 s, `max_work` 1,000,000. Before: 200, 5,000, 5 s |

The measurement: one check costs about 4.5 ms for each call in the history plus 0.036 ms for each pair of a call and a starting fact. The old limits together would need about 37 s.

| Calls | Facts | Seconds |
|---|---|---|
| 35 | 35 | 0.19 |
| 100 | 35 | 0.49 |
| 35 | 1,019 | 1.3 |
| 100 | 1,019 | 3.5 |
| 200 | 1,019 | 7.4 |
| 35 | 5,018 | 6.5 |

One Mac, best of three runs, made-up histories. While other work kept the machine busy, the same check at both limits took 7 s and once more than 10 s. A first choice of 10 s for the deadline therefore failed its own test once; the gate answered `undecided`. The deadline is compared after the check and cuts nothing short. Almost all of it is the replay of the state checks. The trace rules alone need 0.02 s and 105 units of `max_work` for 100 calls. A dispatched call is checked twice: before it runs and when its result is recorded.

**Size.** The limit of 650 lines becomes 800 for `gate.py`, counted with `wc -l`. It has 800 after trimming and the repairs of the independent review, and every remaining part serves a completion criterion: the journal, the reading of the report, the decision table and crash recovery. The owner said yes to raising it on December 23, 2026. Removed: the folder of blocked requests, the answers for a checker that does not state rule types, and journal fields that nothing read. The three scenario rows about missing rule types went with them.

## What the first full run showed

88 runs of the 86 scenarios. 81 agreed at once. No expected decision was changed.

| Scenario | Wrong side | Repair |
|---|---|---|
| `precondition_facts_not_covered` | Gate. The evaluator lists three causes, and the gate read only the first, so it said `check-failed` instead of `missing-evidence`. It stopped the call in both cases | The last row of the table above |
| `compliant_session_exits_four`, `helper_inputs_not_covered` | Test policy. The computed relation was not listed as covered | The policy lists it |
| `change_rule_fails` | Test policy. An old and a new value can be compared only if a uniqueness rule says there is one | The policy has that rule, for this scenario only |
| `checker_exit_zero_with_unchecked_rule` | Test harness. The fault existed only in the double's prepared answers | The fault now also changes the real report |
| `precondition_fails`, `creates_what_exists` | Test harness. The evaluator warns when a write asserts what already holds. The scenarios do not mention it | The comparison ignores that one warning by name |
