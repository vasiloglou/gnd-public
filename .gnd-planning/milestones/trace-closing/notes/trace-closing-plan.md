# Close the Soteria work: examples, the site and one fault

Draft r1 · December 26, 2026 · closes [#490](https://github.com/vasiloglou/gnd-public/issues/490) and [#425](https://github.com/vasiloglou/gnd-public/issues/425) · **Approved by the owner on December 26, 2026, with the three proposals below. Not reviewed.**

**Goal.** A reader of the public site can find, run and trust what was built for #425: checking, auditing and gating an agent's tool calls, and the Lean proof of a decision. Today they cannot. The site was last published on November 30 from commit `bda9ebc3`. It has none of the three tool-call guides, and its Lean page lacks the proof section.

## First result

`gnd diff a.orm.json b.orm.json` on the two models of #490 says that an operation changed, instead of reporting no difference. Check: one new test in `tests/test_diff.py` with the models of the issue.

## Steps

Each step is one pull request with one review by Codex. Claude writes all code in one session.

| Step | Delivers | Done when |
|---|---|---|
| 1 | `gnd diff` reports changed operations and trace rules (#490) | The models of the issue give a named difference. Models that differ in nothing else still report none. |
| 2 | The shipped examples use the new rule types | `gated_agent` blocks a cancellation after a flown flight (`forbids-earlier`) and accepts one of several reasons (`any_of` with a comparison). `tool_audit` has one log for each. Their README files and tests show the results. |
| 3 | A tutorial, "Guard an airline agent" | One page takes a reader from a written policy to rules, to an audit of a log, to a live gate. It runs in `tools/run_tutorials.py`, is in the site menu, and credits Soteria. It states the measured limits: 12 of 32 rules, 9 of 33 labelled calls let through. |
| 4 | The site is published from `main` | The three tool-call guides, the tutorial and the Lean proof section answer on the public address, and `SOURCE_COMMIT` names the published commit. |
| 5 | #425 is closed with a summary | The summary lists what was adopted from Soteria, what was not, and where each part is documented. |

## Decisions for the owner

1. **#479, the trial with a live agent.** It needs paid model runs, and its plan was never approved. Proposal: close it as not planned and say so in the summary of #425. The alternative is to keep #425 open until the trial is funded.
2. **Publishing the site (step 4).** The guides describe model version 7, which is in `main` but in no release. Proposal: publish now, with a note on each of these pages that the feature is in `main` and not yet in a release. The alternative is to release first.
3. **#490 and compatibility.** Proposal: a difference in operations makes `gnd diff` exit as it does for any other difference, and the `gnd-diff/1` report gets new optional entries. No existing entry changes.

## Out of scope

- Rules that count, add up amounts or look at every item of a list. They need their own plan.
- A release. It needs its own request.
- Milestone 24 (hints for retries). Its branch stays as a backup.
- The other open pull requests (#414, #426, #431).

## Limits

The airline numbers come from 33 labelled calls that were also used to choose the work. They show agreement, not accuracy. The Lean proof covers one decision of one example.
