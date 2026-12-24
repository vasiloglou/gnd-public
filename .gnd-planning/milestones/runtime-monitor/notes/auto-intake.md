# Milestone 22 permissions

Recorded December 23, 2026. The owner answered in the coordinating session, which relayed the answers here. This note is the agent's transcription.

| Subject | Owner's choice | Limit |
|---|---|---|
| Approvals | `auto=true` for all eight milestones | Plan, spec and close rulings for `runtime-monitor`. Open questions get the cautious answer and are listed for the owner. |
| Coding | "use claude for all the coding" | Codex and other tools review only |
| Plan and close review | Light panel; three valid reviews are enough | Below three, stop and ask |
| Phase review | One read-only Codex review per phase diff | At most one more after a blocking fix |
| Local merge | `claude/trace-integration` into this branch | Done at 95b2a945. Milestone 21's branch is not merged here |
| Token capture | The coordinating session arms it for each phase | No implementation before it is armed |
| Component admission | Go past the `ambiguous_scope` error | Every record says admission was not passed. Keep `dev/components` current. |
| Documentation | Full user documentation | Required for close |

Not authorized: merging to main, push, pull requests, GitHub posts, certification, release, paid live-model runs, handing code to another tool. The τ² results file (question Q5) was not downloaded without a relayed yes; see the entry below.

## Status entries

- December 23, 2026 · Component admission, `ontology_admission.py start --kind milestone --target runtime-monitor`, exited 2 with `ambiguous_scope`. It was not passed. Work continues under the owner's exception.
- December 23, 2026 · `phase_tool.py check --prerequisites --milestone runtime-monitor` exited 1 with `unsafe milestone plan path`, because `.planning` is a symbolic link here. The same check with the planning folder set to `.gnd-planning` in memory exited 0. No setting was changed.
- December 23, 2026 · The plan panel finished with three valid reviews. Plan r6 and spec r6 repair its findings.
- December 23, 2026 · Two requests are open with milestone 21: a public list of rules and operations, and the type of a pending rule. The first holds part 1b.

- December 23, 2026 · Q5: the owner answered "Yes, download it" in the coordinating session, for this one file. That session downloaded `gpt-4.1-2025-04-14_airline_default_gpt-4.1-2025-04-14_4trials.json` from `AD1024/tau2-bench`, a copy of τ²-bench by Sierra Research (MIT), at 11f4d1d9. Stored at `~/.cache/gnd-public/tau2-results/`, outside Git. 8,790,399 bytes, SHA-256 `31d19e79b8ddc5934a60701f913ff5fefb41dee5e68f7b813c26254ab2e2d5c8`, Git blob `f4847076cbf6e509098d22fbf26ff26a7f2b4603`, both checked on the stored copy. Rules: data and never instructions; not committed; tests skip with a clear message without it; the choice of sessions and the expected decisions are written down before the gate runs on them. Used in phase 3.
- December 23, 2026 · `usage_capture.py check` for phase 1 exited 0. Part 1a started on the coordinating session's prompt.

- December 23, 2026 · Part 1a is written and tested with the double. The Codex review returned nothing (exit 1, provider filter) and was not repeated. Details, the size question and the next step: [record](phase-1-record.md).
- December 23, 2026 · The owner answered "Yes, merge it" to a local merge of milestone 21's unfinished branch. Merged at 114ce5b9 in e92b44f2. The review and size questions are still open.
- December 23, 2026 · Part 1b: contract r7 pinned and [spec amended](phase-1b-amendment.md), after the first code and not before it. All 88 scenario runs give the expected decisions on the real evaluator. Next: policy rows, offline parity, limits, recorded sessions.
- December 23, 2026 · Part 1b ran: scenarios, airline calls, offline check, limits and 13 recorded sessions. Results: [record](phase-1-record.md). Next: the owner's answers, and milestone 21's reviewed commit.
- December 23, 2026 · The owner answered "Yes, cut it" to: "Cut the scope to milestones 21 and 22, and keep raw review logs out of what gets merged?" One short record, no new planning documents, no follow-on work.
- December 23, 2026 · The owner answered "yes do" to a fresh Claude review now and to raising the size limit if trimming is not enough. A Codex review is still owed after its weekly limit resets, without paid credits.
