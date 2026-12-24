# Milestone 24 permissions

Recorded December 23, 2026. The owner answered in the coordinating session, which relayed the answers in the task that started this session. This is the agent's transcription, not the owner's own text.

| Subject | Owner's choice | Limit |
|---|---|---|
| Approvals | `auto=true` for all eight milestones | Plan, spec and close approvals. Not merge, push, pull requests, GitHub posts, certification or release |
| Live hint trial | **Zero spend approved** | No paid model run. No simulated result may stand in for one |
| Code | "use claude for all the coding" | Other tools only review |
| Plan and close review | Light panel, three valid reviews are enough | Below three, stop and ask |
| Phase review | One read-only Codex review per phase, and one more after a blocking fix | |
| Token capture and commit hook | Installed; the coordinating session arms capture | The check runs before each implementation |
| Component admission | Proceed past the `ambiguous_scope` error | Every record states that admission exited 2 and was not passed |
| Usage | Keep going until the limit | Commit after each finished step |

## Status entries

- December 23, 2026 · Admission. `ontology_admission.py start --kind milestone --target trace-repair-feedback` (dvtm 0.3.0) exited 2, `ambiguous_scope`. Not passed. The draft plan existed before this run.
- December 23, 2026 · Token capture. The phase 1 check exited 1: capture is armed, but no run is bound until the next prompt in this session. No implementation has started.
- Next step if interrupted: light panel over the committed plan, then the plan ruling, then phase 1.
