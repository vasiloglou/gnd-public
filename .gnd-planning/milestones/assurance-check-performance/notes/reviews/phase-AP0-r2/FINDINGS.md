# AP0 independent review, round 2

Claude Code (Opus) approved both claims at 81bb99a6. The reviewer checked all
21 named hashes, ran 30 focused tests, challenged the validators and wheel
fixture, and did not run the timed replay. The parent reproduced all four points.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | HEAD alone does not prove clean inputs | yes | hardening | deferred | — | Real replay code with simulated children in a temporary Git repo accepted an unstaged source edit. For these runs independently verify source and inputs with Git before and after, including untracked files. A future change to the standalone tool should enforce cleanliness automatically. |
| F2 | Positive candidate mode requires both walks | yes | completeness | rejected | — | Removing either caller and adjusting the total failed validation. AP1 D3 keeps independent producer and fingerprint reads. Weakening that test would lose a control. |
| F3 | Historical rows lack labels | yes | completeness | fixed | 37ff5f86 | All 44 old rows fail validation. Use the new 22-job replay as the paired baseline, retaining the old bytes and disclosing unrelated host load. The runtime subtree matches 69abaffb. |
| F4 | Relative paths can contain a username | yes | hardening | deferred | — | With cwd /, a synthetic /Users/test-owner/nested/gnd returned Users/test-owner/nested/gnd. Run only at the repository root and inspect origins before retention. Future standalone tool maintenance should restrict relative labels to project paths. |

Four findings after six. F2 and F4 concern new validation and origin logic,
F3 concerns its interaction with old rows and F1 predates the repairs. Counting
all three as repair-related gives 3/4, with 0/4 blocking. The maximum stated
severity was low on F4, others unrated. Stop under the convergence rule.
No further review authorized. The separate replay validates the actual jobs.
The optional extensions are limits of standalone or adversarial input handling.
Check mode and route from the replay schedule, verify complete digests and
run mutation controls. Empty output never counts as a measurement.
