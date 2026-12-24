# Documentation plan

Milestone 22 · December 23, 2026 · draft. Phase 3 writes the guide and the reference updates. The coordinating session writes the tutorial from the outline.

## What each page is for

| Page | Reader's question | Owner |
|---|---|---|
| `docs/how-to/check-tool-call-policies.md` (exists) | Did a recorded session follow the policy? | Milestone 19, small edits here |
| `docs/how-to/gate-tool-calls.md` (new) | How do I stop a call that breaks the policy? | Milestone 22, phase 3 |
| `docs/tutorials/audit-and-gate-an-agent.md` (new) | Show me the whole path once | Coordinating session |
| API reference for `gnd.gate` | What does each function do? | Milestone 22, phase 3 |

## Gate guide

Every command and Python block runs under the tutorial test, with a fake tool.

1. **What you get, and what you do not.** The gate stops a call only if your program sends it through the gate. It cannot see calls made elsewhere or changes by other people.
2. **First gated call.** Copy the packaged example. A cancellation is blocked, the check is made, the same request runs once. Print the tool's counter each time.
3. **The three answers.** `allow`, `block`, `undecided`. The decision table moves here from the plan. A warning box: treat `undecided` as no.
4. **Set up a session.** The starting facts, which tools only read, and the size limits. What happens when you forget one.
5. **Tell the agent what to do next.** Turn the rule name and the missing field into a message. No values are included.
6. **When a tool times out.** Unknown, blocked, look up, `reconcile`. Why the gate never retries. Say "nothing happened" only when it is certain.
7. **When your program crashes.** Reopen, `recover`, `reconcile`.
8. **Two calls at once.** One runs; preview the other again.
9. **End the session.** `finish`, duties left open, what `aborted` keeps.
10. **Audit the session later.** Export the log, run `gnd check`, get the same findings.
11. **What is stored.** The journal holds customer data. Location, access, deletion.
12. **How well it works.** Measured results with sample sizes and times, from the results page.

## Changes to existing pages

| Page | Change |
|---|---|
| `docs/how-to/check-tool-call-policies.md` | "It does not … block a call" gets a link to the gate guide |
| `docs/reference/trace-compatibility.md` | "GND does not run or block your actions" and the rows for `codegen`, `conformance` and `exp run` |
| `docs/agents/codegen-conformance.md` | A generated project holds no operation rules, and the new notice says which |
| `docs/agents/recorded-sessions.md` | `gnd exp run` refuses models with trace rules, and does not stand between an agent and its tools |
| gnd-build, gnd-experiment and gnd-orm-core skill texts | One sentence each, if the shipped behaviour needs it |
| `docs/release-notes.md`, `zensical.toml`, `PROJECT.md` | Entries listed in the close record for the coordinating session |

## Credits

The guide, the tutorial, the packaged example and the release note name the sources of the airline policy: τ²-bench by Sierra Research (MIT), Soteria's adapted copy (Apache-2.0) and the [Soteria paper](https://arxiv.org/abs/2611.17880) (CC BY 4.0). They use the wording of [`NOTICE`](../../../../NOTICE) and of the "Sources" section in `docs/how-to/check-tool-call-policies.md`. Soteria also enforces policies at run time, so the guide says how the two differ without claiming to be first. The new example's folder is added to `NOTICE`.

## Tutorial outline: audit and gate an agent's tool calls

One story: an airline agent, reservation R1, and a customer who wants to cancel. About 30 minutes. No API key: the agent is a short script, so every reader sees the same output.

| # | Step | Reader does | Reader sees | Depends on |
|---|---|---|---|---|
| 1 | The problem | Runs the agent without any check | R1 is cancelled although a flight was flown | fake tool from the gate example |
| 2 | The policy | Reads two sentences of policy and the rules made from them | Each rule carries its sentence | `tool_policy` example (milestone 19) |
| 3 | Record | Runs the agent again with recording on | A log of calls, answers and one missing answer | milestone 21 event format |
| 4 | Audit | `gnd check` on a good and a bad log | One pass; one failure naming the call and the rule | milestone 21 |
| 5 | Missing is not "no" | Audits the log with the missing answer | `unchecked` for that call only | milestone 21 |
| 6 | Gate | Puts the gate in front of the tool | The bad cancellation is blocked and the counter stays 0 | milestone 22 phase 1 |
| 7 | Repair | Gives the reason back to the agent, which makes the check | `allow`, counter 1 | phase 1; wording from milestone 24 if it ships |
| 8 | Things go wrong | Makes the tool time out | Later writes blocked until the reader reconciles | phase 1 |
| 9 | Finish and replay | Ends the session and audits its log | The same decisions offline | phase 1 |
| 10 | Limits | Cancels R1 outside the gate | The gate does not notice | none |
| 11 | Your own agent | Swaps the script for a real tool function | A checklist: list reading tools, wrap errors, decide who reconciles | none |

Rules for the tutorial: show the failure before the fix; print the tool counter at each step; state in step 6 that a block is about the recorded evidence and does not prove that a flight was flown. Do not claim an accuracy figure that phase 3 did not measure.

**Can start now:** steps 1, 2 and 10. **After milestone 21:** 3 to 5. **After phase 1:** 6 to 9.
