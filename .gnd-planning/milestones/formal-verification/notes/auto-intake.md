# Intake for formal-verification

## December 23, 2026

The coordinating session relayed these owner decisions, made on December 23, 2026 by selecting options there. This session did not hear them from the owner directly.

- Approvals: "All eight, auto=true". Plan, spec and close rulings are delegated for this milestone. Open questions take the most conservative answer and are recorded for the owner.
- Reviews: "Light panel" for every plan and close, using the maintained GND panel.
- Documentation: "Full user docs", including an extended Lean tutorial.

Not authorized: merging, pushing, pull requests, posting on GitHub, certification, releases, paid live-model experiments, and deleting other branches or worktrees. Commits stay on the local branch `claude/formal-verification-ff8245`.

## Entry checks on December 23, 2026

| Check | Result | Handling |
|---|---|---|
| Workflow selection | `milestone`, exit 0 | Continue |
| Usage capture | No hook is configured on this machine | Setup changes owner settings. Asked through the coordinating session. Implementation waits |
| Commit hook readiness | Exit 1, not installed in this clone | Same question |
| Phase diff reviewer | Not named in the owner's review decision | Same question |
| Component admission | Exit 2, `ambiguous_scope` on `.claude/skills/components/scripts/python_reach.py` | The project rules say to skip the shared text's component-index steps. The catalog in `dev/components/` is still kept current. Reported to the coordinating session |
| Decision adoption | `incremental` by default | Procedural. The example adds no GND decision and changes no model |
| Panel credentials | Names loaded and OpenRouter accepted the key | Ready |

## Status after plan review round 1, December 23, 2026

- **Gate:** plan review. **Failure:** the light panel exited 16 with two valid responses. See [the round](reviews/plan-r1/FINDINGS.md).
- **To resume:** a panel that reaches quorum. The process-cleanup race in `gnd.process` disables two seats and needs its own fix, which is outside this milestone. The owner or the coordinating session decides on the fix and on a second round.
- **Also open:** usage capture, the commit hook and the phase diff reviewer. No implementation file exists.

## Owner answers relayed on December 23, 2026

The coordinating session reports that the owner answered there by selecting options.

- Usage capture: "Install capture". The coordinating session installed the hooks and armed this worktree. The entry check in this session exited 0 on the first captured prompt.
- Commit hook: "Install the hook". Delivered by merging the coordinating session's local branch at `c9d6507e`, which also fixes the process-exit race.
- Plan review: a second light round. Four valid responses are required. No third round.
- Component admission: following the project rules and keeping `dev/components` current is accepted by the coordinating session.

Not answered yet: whether Codex may review the phase diff.

## Status after plan review round 2, December 23, 2026

- **Gate:** plan review. **Failure:** three valid responses of the four required. See [the round](reviews/plan-r2/FINDINGS.md). The round budget is spent.
- **To resume:** an owner decision on the review bar. Draft r3 repairs all six findings and is unreviewed.
- **Also open:** the phase diff reviewer. No implementation file exists.

## Owner answer in this session, December 23, 2026

Asked "Are three valid reviews enough for this plan gate?", the owner typed "yes" here. It covers this plan gate only. The phase diff reviewer and the bar for the close panel are not covered.

## Owner answers in this session, December 23, 2026, before the phase review

Selected in the question dialog.

- Phase diff review: "Yes, up to two". Codex may read this milestone's diff, read-only, on the owner's existing login. A second review only if a blocking finding has to be repaired.
- Close panel: "Three is enough". One light panel run. Stop and report below three valid responses.

## Status after the close panel

- **Gate:** milestone close. The panel has four valid responses. See [the round](reviews/close-r1/FINDINGS.md).
- **Paused:** weekly usage reached 88%, the owner's stop line, before any repair began.
- **To resume:** reproduce and repair the two code findings with failing cases first, make the three record corrections, rerun the direct tests, tutorial, component check and required close gates on the new revision, then rule and commit `003-milestone-close.md`. No close ruling exists.
