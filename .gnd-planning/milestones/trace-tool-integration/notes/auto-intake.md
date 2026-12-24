# Milestone 20 · authorized auto intake

December 23, 2026. Scope: `trace-tool-integration` only, base `92096d86c28f5fb79ae5300438fccae1340a1d20`.

Source: the owner's selections in the coordinating session on December 23, 2026, relayed verbatim in the task that started this session. This note is the agent's transcription, not the owner's own text.

| Subject | Owner selection | Effect here |
|---|---|---|
| Approvals | "All eight, auto=true" | Plan, spec and close rulings are delegated. Open questions take the most conservative answer and are listed for the owner. |
| Reviews | "Light panel" | The maintained GND panel at its lighter setting reviews the plan and the close, through `tools/run_gnd_review_panel.py --light`. The launcher handles credentials. If it cannot run, stop and report. |
| Documentation | "Full user docs" | Guide and reference updates are required for close. The coordinating session owns the tutorial, `PROJECT.md`, the docs index and the navigation. |

Not authorized: merge, push, pull requests, GitHub posts, certification, releases, paid live-model experiments, deleting other branches or worktrees.

Not covered by the relayed selections: consent to change client settings for private token capture. See the status entries below.

## Status entries

- December 23, 2026 · Ontology admission. The installed 0.3.0 `ontology_admission.py start --kind milestone --target trace-tool-integration` exited 2 with cause `missing_reader`: it expects `skills/components/scripts/components_index.py` inside this repository, which keeps its reader at `scripts/components_index.py`. The repository's admission policy is advisory. No start state was written. The plan existed before this run, so work continues from it.
- December 23, 2026 · Commit hook. `install.py --phase-readiness` exited 1: the pre-commit hook is not installed in this clone. Installing it changes the shared Git directory, so it was not done.
- December 23, 2026 · Token capture. `usage_capture.py check` for phase 1 exited 1: no worktree is armed and no submit or stop hook is configured for Claude Code. Setup needs the owner's explicit consent.
- December 23, 2026 · Plan review. The light panel exited 16 with two of six valid responses ([evidence](reviews/plan-r1/FINDINGS.md)). The plan gate is open. To resume: a go-ahead for a second run over draft r3, and working seats. Two more valid seats are needed for this project's bar of four.
- December 23, 2026 · Relayed by the coordinating session: the owner selected "Install capture" and "Install the hook" for all eight milestones. The coordinating session authorized plan review round 2 and ruled out a third. The Gemini seat cannot run on this account, so the gate needs four of claude, codex, qwen, glm and kimi. The local branch `claude/read-452-456-425-9fb969` (c9d6507e) is merged here for the hook files and the process cleanup fix.
- December 23, 2026 · Token capture. The entry check for phase 1 exited 0 in this session. The run ID stays private.
- December 23, 2026 · Plan review round 2 returned three valid responses (claude, codex, qwen); the bar is four ([evidence](reviews/plan-r2/FINDINGS.md)). The plan gate stays open and phase 1 implementation has not started. To resume: a ruling on the review bar, or authority for another round.
- December 23, 2026 · Owner ruling, given directly in this session. Asked "Accept three valid reviews and let me rule on draft r4?", the owner answered "yes". Effect: the plan gate accepts round 2's three valid responses, and r4 may be ruled on without another review. The question named the plan review only, so the close still needs four valid responses.
- December 23, 2026 · Relayed by the coordinating session, for all eight milestones: the owner selected "Yes, all eight" for one read-only Codex review per phase on the existing login, plus at most one more after a blocking fix; and "Yes, all eight" for proceeding with the older component checker that the commit hook runs. The newer component check has not passed here: admission exits 2 with `missing_reader`. The coordinating session confirmed the plan gate ruling and asked that work pause at 70% of the 5-hour limit or 88% of the weekly limit.
- December 23, 2026 · Relayed by the coordinating session: the owner lifted the usage stop lines ("keep going until we exhaust the tokens. I will reset it once we hit the limit"). Phase 2 may start. Phase review: one Codex review, plus one after a blocking fix; its brief must include the unreviewed repairs in 6b6e946b. Close: one light panel; exactly three valid responses go to the owner before the close is recorded. Issue drafts are not to be posted.
- Next step if interrupted: build `tests/fixtures/trace-compatibility/v1/`, then `tests/test_trace_vectors.py`, then the public guide, the phase review, the record, the close panel.
- Next step if interrupted: run the phase 2 gates on the tip, write `003-phase-2.md`, then the light close panel over the plan, records and contract.
- Next step if interrupted: gates on the tip, then ask the owner whether three valid close responses are enough. Do not record the close before the answer.
- December 23, 2026 · Relayed by the coordinating session: told that Claude, Codex and GLM were valid, that all three asked for changes and that no reviewer has read the fixes, the owner was asked "Accept three valid reviews?" and selected "Yes, all milestones". Milestone 20 closes once its gates pass; later plan and close gates also pass with three. The owner approved posting both issues, now #489 and #490, and chose to fix #489 in a separate session.
