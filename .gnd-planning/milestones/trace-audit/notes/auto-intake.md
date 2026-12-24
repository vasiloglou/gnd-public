# Milestone 21 permissions

Recorded December 23, 2026. The owner answered in the coordinating session, which relayed the answers here. This note is the agent's transcription.

| Subject | Owner's choice | Limit |
|---|---|---|
| Approvals | `auto=true` for all eight milestones | Plan, spec and close rulings for `trace-audit`. Open questions get the conservative answer and are listed for the owner. |
| Coding | "use claude for all the coding" | Codex and other tools review only |
| Usage | "keep going until we exhaust the tokens. I will reset it once we hit the limit" | Commit after each step and keep the next step written below |
| Plan and close review | Light panel; three valid reviews are enough | Below three, stop and ask |
| Phase review | One read-only Codex review per phase diff | At most one more after a blocking fix |
| Token capture and commit hook | Installed by the coordinating session | It arms capture for each phase |
| Component admission | Go past the `ambiguous_scope` error | Every record says admission was not passed. Keep `dev/components` current. |
| Documentation | Full user documentation | Required for close |

Not authorized: merge, push, pull requests, GitHub posts, certification, release, paid live-model runs, handing code to another tool.

## Status entries

- December 23, 2026 · Workflow selector exited 0 with `milestone`.
- December 23, 2026 · Component admission, `ontology_admission.py start --kind milestone --target trace-audit`, exited 2 with `ambiguous_scope`. It was not passed. Work continues under the owner's exception.
- December 23, 2026 · `install.py --phase-readiness` exited 0 and reported the plugin's own hook check as missing from the installed hook file. The repository's earlier hook is the one in use.
- December 23, 2026 · `usage_capture.py check` for phase 1 exited 1: capture is not armed for this worktree and phase. No implementation starts before it exits 0.
- December 23, 2026 · A light panel run over plan r2 was started and stopped by the agent within minutes, before any reviewer result was read. Milestone 22's interface request arrived and changed the format. The one plan round runs over r3.
- December 23, 2026 · `usage_capture.py check` for phase 1 exited 0 after the coordinating session armed it.
- December 23, 2026 · The plan panel finished with three valid reviews. Plan r4 and contract r3 repair its findings.
- December 23, 2026 · Milestone 22 asked for state checks to resume after a settled timeout (N1). The coordinating session recommended it. Adopted in contract r3; the panel did not read it.
