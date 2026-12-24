# Part 1b: the gate on the real evaluator

December 23, 2026 · Not a phase record, and C1 and C2a stay open. **Neither the evaluator (milestone 21 at 114ce5b9) nor any part of the gate has had an independent review.** All of this is run again on milestone 21's reviewed commit. Component admission was not passed (`ambiguous_scope`); the owner's exception applies. No Codex run was made.

## Lifecycle scenarios

All 86 scenarios (88 runs) give the decisions that were committed before any checker ran. In the first run 7 differed: one was a fault of the gate, the others came from the test policy or the test harness. Each is named in the [amendment](phase-1b-amendment.md). No expected decision was changed.

The gate's fault: a refusal can list several causes, and the gate read only the first. It said "check failed" where it should have named the missing facts. It stopped the call either way.

## Airline policy

Trace rules can express 6 of the 32 rules. `tests/gate_airline.py` gives a reason for each of the other 26.

| 33 labelled calls | |
|---|---|
| 18 | the labelled decision, with a rule that applies |
| 3 | allowed as labelled, but only because no expressed rule applies |
| 12 | **let through although the policy forbids them or cannot decide** |

The 12 need counting, sums, alternatives, or "was never seen". The test lists them by name and fails if the list changes.

## Offline check

`gnd check` ran on every prefix of the exported log of each scenario. It gives the findings that the gate acted on, for every call that was sent. Seven calls were judged by another process (crashes and races); those are named and not compared. The 1a double agrees with the real evaluator in 85 of 86 scenarios. In `precondition_fails` the double also expected a failed removal; the decision is the same.

## Limits

100 calls, 1,000 starting facts, 30 seconds. A check at both limits takes 3 to 4 seconds here, and took more than 10 while the machine was busy. Numbers: [amendment](phase-1b-amendment.md). A dispatched call is checked twice.

## Recorded sessions

13 of the 200 τ²-bench airline sessions, chosen and labelled in d2c30f89 before the gate ran on them. Every decision was as written down. They are not a random sample, so they give no rate.

| | Calls | Allowed | Blocked | Undecided |
|---|---|---|---|---|
| Bookings, changes, cancellations, certificates | 38 | 31 | 7 | 0 |
| All other calls | 129 | 129 | 0 | 0 |

| Blocked | Session | Verdict |
|---|---|---|
| 4 right | 4, 46 (twice), 141 | Reservation or user never looked up; a trip already flown |
| 2 disputed | 71, 86 | The trip was already flown. The policy text says the agent cannot help. The benchmark's reference answer cancels it, and session 86 has full marks |
| 1 wrong | 93 | The agent cancels a booking it has just made. The booking's answer showed all that a lookup shows, but the rule accepts only a lookup, and trace rules have no "either, or" |

Let through although wrong: a cancellation without any ground (71) and two repeated bookings (199, where the benchmark expects one). No trace rule can express either.

- Nothing was undecided, because these recordings are complete. The scenarios cover missing answers and timeouts.
- After a block the recording goes on as if the call had run. What an agent would do instead is not measured.
- The recordings have no check for flown flights. The translation derives it from the flight dates in a lookup, and leaves it out for a flight on the policy's own day.

## Checks

| Check | Result |
|---|---|
| `tests/test_runtime_monitor.py` and `tests/test_gate_journal.py` | 479 passed: 312 with the real evaluator, 167 with the double |
| Affected tests since e92b44f2 | 689 passed, 1 failed: the time test at the limits, with the 10 s deadline. It passes with 30 s |
| Guard list | 940 passed, 2 deselected |
| 27 safety checks removed one at a time | Each makes a test fail. The row-9 check fails 15 tests with the double and 6 with the real evaluator |
| `ruff` | Nothing on the new files; 116 in the repository, as on main |

The guard list and the removals ran before the deadline went from 10 s to 30 s. After it, both gate test files and two of the guard files passed again (503).

## Open

1. The owner: the independent review and the 650-line limit. `gate.py` has 804 lines, `gate_checker.py` 78.
2. The owner: does the policy text or the benchmark's reference answer decide about trips already flown?
3. Milestone 21: `max_work` in `api.transition`.
4. When the coordinating session sends milestone 21's reviewed commit: merge it, run everything here again, then write the phase record.
