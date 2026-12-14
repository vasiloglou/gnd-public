# Findings ledger for phase 1, round 3

The independent reviewer approved `bd38793b`. The author reproduced
the three observations against those exact bytes in temporary fixtures.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Terminal color sequences can obscure the banner version. | yes | hardening | deferred | n/a | With forced green SGR around 1.2.3 the token was absent, so the package was eligible again. The updater maintainer owns terminal formatting in a subsequent banner-reader change. Avoid forced colors when piping version output. |
| F2 | A different executable release can also lack the inventory build. | yes | completeness | rejected | n/a | For inventory 1.2.3+b5, banner kimi 1.2.4 and registry 1.2.3 the reason identifies the absent build confirmation, the three observations remain visible and status is mismatch as required. This reason does not enumerate every difference. |
| F3 | A user interrupt can leave no JSON. | yes | hardening | deferred | n/a | The N04 interruption probe yields empty stdout. As in the earlier rounds, the next CLI cancellation review belongs to the updater maintainer. |

## Convergence

| Round | Seats | Per-seat counts | Self-inflicted / total | Blocking / total | Severity ceiling | Verdict |
|---|---|---|---|---|---|---|
| 1 | Claude Code | 3 | 0/3 | 1/3 | low | APPROVE |
| 2 | Claude Code | 4 | 1/4 | 1/4 | correctness | CHANGES_REQUESTED |
| 3 | Claude Code | 3 | 1/3 | 0/3 | low | APPROVE |

F1 targets the new whole-word boundary. The F2 reason and F3 cancellation
semantics predate that repair. The count fell from four to three. There
are no remaining review calls in the owner's amended budget.
