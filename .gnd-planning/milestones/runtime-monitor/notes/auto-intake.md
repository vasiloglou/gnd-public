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

Not authorized: merging to main, push, pull requests, GitHub posts, certification, release, paid live-model runs, handing code to another tool. The τ² results file (question Q5) is not downloaded without a relayed yes.

## Status entries

- December 23, 2026 · Component admission, `ontology_admission.py start --kind milestone --target runtime-monitor`, exited 2 with `ambiguous_scope`. It was not passed. Work continues under the owner's exception.
- December 23, 2026 · `phase_tool.py check --prerequisites --milestone runtime-monitor` exited 1 with `unsafe milestone plan path`, because `.planning` is a symbolic link here. The same check with the planning folder set to `.gnd-planning` in memory exited 0. No setting was changed.
- December 23, 2026 · The plan panel finished with three valid reviews. Plan r6 and spec r6 repair its findings.
- December 23, 2026 · Two requests are open with milestone 21: a public list of rules and operations, and the type of a pending rule. The first holds part 1b.

Next step: part 1a of phase 1, after the coordinating session arms token capture and sends a fresh prompt.
