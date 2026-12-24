# What would justify milestones 23 and 25

Milestone 22 · December 23, 2026 · draft, fixed before any measurement. The limits are proposals for the owner. Phase 3 fills in the numbers and may not move the limits.

**Default: recommend against.** Each milestone needs every "go" row. One missing measurement means "not shown", which is not a go.

## Milestone 23 · where a value came from ([issue 478](https://github.com/vasiloglou/gnd-public/issues/478))

The case for it: two lookups return the same amount, and the policy cares which one the agent used.

| ID | Measure | Go | Recommend against |
|---|---|---|---|
| O1 | Written policy clauses (128 airline clauses and 98 printed formulas) where equal values from different calls need different decisions, **and** recording the object's key cannot separate them. Two readers judge independently | At least one clause, both agree | None. The refund example in the paper is an illustration and does not count |
| O2 | Gate scenarios built from such a clause that the gate decides wrongly with every key recorded | At least one, reproduced | All decided correctly once the key is recorded |
| O3 | Recorded calls with an argument equal to result fields of two or more earlier calls on different objects, and the share where the choice changes the decision | At least one changed decision | Matches exist but never change a decision |
| O4 | Can the host program record the source without asking the model? Tried with the fake tool, for direct copies | Yes, for every direct copy tried | Only the model could state the source. A statement by the model is not evidence |

O4 is the likely blocker: recorded agents type plain values, and nothing shows which result they were copied from. If O1 passes and O4 fails, recommend a design note on passing references to tools, not milestone 23.

## Milestone 25 · summaries and plan search ([issue 480](https://github.com/vasiloglou/gnd-public/issues/480))

The case for it: checking one call at a time lets an agent walk into a dead end that a look ahead would have shown. A second case is that long histories are too slow to replay.

| ID | Measure | Go | Recommend against |
|---|---|---|---|
| W1 | Dead ends: sessions where an allowed write made it impossible to finish within the policy, by hand-checked trace | At least 3 sessions **and** 5% of sessions with a write | Fewer, or one extra rule on the first write would have blocked it |
| W2 | Repeated workflows: the same sequence of three or more calls on one object | In at least 20% of sessions, in two different workflows | Rare, or only lookups |
| W3 | Gate time at p99 with full replay, on the longest recorded histories and on 1,000 entries | Above 250 ms **after** GND's existing reuse was tried | At or below 250 ms, or reuse fixes it |
| W4 | Can a summary hide a broken rule? Two written sessions, same end state, one with a violation inside | Shown on a real workflow from W2, so there is something to protect | No workflow from W2 |

Phase 1 of milestone 25 (summaries) needs W2 with W3 or W4. Phase 2 (path search) needs W1. Its Z3 phase needs a separate decision whatever the numbers say.

## Limits of these measurements

- The recorded runs come from one agent, one policy and 200 sessions. If something is seen zero times in 200 independent sessions, its true rate could still be about 1.5%. The runs are 50 tasks repeated four times, so they are less independent than that and the real limit is higher.
- If the recorded inputs are not available (plan question Q5), O3, W1 and W2 are "not measured", and the recommendation is "not shown" for both.
- Our own scenarios can show that a problem exists. They cannot show how often it happens.
