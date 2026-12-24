# Close review round 1: three valid responses, project bar of four missed

December 23, 2026. Light panel, effort `high` (bound for Claude and Codex only), over 83850fd9 from a disposable worktree. Launcher and `gnd review finalize` exited 0. Claude, Codex and GLM ask for revisions. Gemini cannot run on this account. Kimi and Qwen exited nonzero. The owner decides whether three are enough. No second round is authorized.

| Seat | Id | Class | Reproduced | Action | Disposition | Obligation | Target | Notes |
|---|---|---|---|---|---|---|---|---|
| claude | stale-export-not-refused | blocking | yes | add | fixed (64cb7f7f) | C3 | | An exported program embeds its model and compares nothing with the new one |
| claude | gaps-g1-g4-without-owning-milestone | blocking | yes | add | fixed (64cb7f7f) | C2 | | |
| codex | gap-owners-unassigned | blocking | yes | add | fixed (64cb7f7f) | C2 | | Same defect |
| codex | coverage-refusal-cause | blocking | yes | add | fixed (64cb7f7f) | C3 | | The control never passed, so the cause was not shown |
| claude | rollback-needs-files-never-kept | hardening | yes | add | fixed (64cb7f7f) | C3 | | |
| glm | loader-only-rows-not-probed | hardening | yes | add | fixed (64cb7f7f) | C1 | | |
| claude | results-overstate-two-model-probe | completeness | yes | add | fixed (64cb7f7f) | C1 | | 22 of 24 rows ran on model B. Corrected in the close record |
