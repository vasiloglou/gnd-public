# Milestone 22: record

December 24, 2026 · One record for the milestone, after the owner cut the scope on December 23, 2026. It replaces the two status notes. Milestones 23 and 25 will not start, so the follow-on criteria are dropped. That `gnd codegen` and `gnd conformance` do not name operations (G3) is a limit stated in the guide.

- The evaluator is milestone 21 as merged in `claude/trace-integration` at 09d12b68 (contract r10; no verdict changed since r9). The gate tests ran on it. The times below are from the version named beside them. No expected decision changed with it.
- Component admission was not passed (`ambiguous_scope`); the owner's exception applies.
- Contract changes and the measurement of the limits: [amendment](phase-1b-amendment.md).

## Completion criteria

| Issue 477 asks for | Shown by |
|---|---|
| Separate preview, single-use permission, recorded result and completion; history kept on denial; writes blocked after a timeout | `tests/test_runtime_monitor.py`, 86 scenarios on the real evaluator |
| No tool run for denied, stale, altered, repeated or undecided requests; one run when two callers race | The same scenarios, in threads and in processes |
| Every prefix compared offline; unsupported paths, wrong blocks, misses, unknowns, sample sizes, times | The tables below and the [guide](../../../../docs/how-to/gate-tool-calls.md). Success rates with the gate need a live agent and were not measured |

## Lifecycle scenarios

All 86 scenarios (88 runs) give the decisions that were committed before any checker ran. In the first run 7 differed: one was a fault of the gate, the others came from the test policy or the test harness. Each is named in the [amendment](phase-1b-amendment.md). No expected decision was changed.

The gate's fault: a refusal can list several causes, and the gate read only the first. It said "check failed" where it should have named the missing facts. It stopped the call either way.

The independent review found a second one that no scenario covered: a rule about facts that nobody supplied was allowed. The gate now refuses to open. The closing panel found the same gap for rules over all instances of an object type and for creating an object; that is closed too.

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

## Time

167 calls of the recorded sessions, one Mac.

| | `preview` p50 / p99 | `dispatch` without the tool, p50 / p99 |
|---|---|---|
| Other work running (load 10), 78b8a89d | 24 / 78 ms | 27 / 72 ms |
| Much other work running (load 40), final code | 47 / 155 ms | 52 / 158 ms |
| The same minute (load 40), 78b8a89d | 49 / 163 ms | 54 / 171 ms |

So the repairs and contract r9 did not make it slower; the load did.

## Review

- A fresh Claude session reviewed 78b8a89d: two blocking findings and seven smaller ones, all judged and the real faults fixed ([findings](reviews/gate-r1/FINDINGS.md)). It is the same model family as the author.
- A light panel closed the milestone with four valid reviews: two more blocking findings about facts that nobody supplied, both fixed ([findings](reviews/close-r1/FINDINGS.md)). No reviewer has read these last repairs.
- The evaluator's last repairs (0fd57477) were read by no reviewer.
- A Codex review of the gate is still owed (the Codex seat of the panel only read three files): one run after the weekly limit resets, without paid credits. An earlier attempt was stopped by the provider's filter and returned nothing.

## Checks

After the merge of 09d12b68, with no expected decision changed:

| Tests | Passed | Skipped |
|---|---|---|
| Gate, with the scenarios, airline calls and 13 recorded sessions | 501 | 0 |
| Trace checker and trace compatibility | 833 | 5 |
| Tutorials and other documentation, `tests/test_development_scaffold.py`, packaged skills, public API | 686 | 0 |
| Coverage, source guards, layer map | 121 | 0 |

`ruff` still has 116 findings, none new. The full default suite was not run.

Before that merge, on contract r9:

- Gate tests, after the last repairs: 501 passed (180 with the double, 321 mostly with the real evaluator, including the 13 recorded sessions).
- Tests of every other component touched since e92b44f2, the source guards, the layer map, the packaged skills and the guide pages: 1,625 passed, 5 skipped. After the last repairs only the guards, the layer map, the packaged skills and the gate guide were run again; they pass.
- 36 safety checks were removed one at a time. Each removal made at least one test fail. The 7 that the last repairs touched were tried on the final code, the other 29 before them.
- `ruff`: 116 findings, the same number as on main. None in a gate file.
- The full default test suite was not run. `tests/test_rf1_session_pins.py` has 4 failures on main and was not run here.
