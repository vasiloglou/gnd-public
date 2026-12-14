# Panel Review
## Summary
Five of six seats returned valid opinions on milestone 18. Codex, Qwen and Kimi approved. Claude and GLM requested revisions without identifying a blocking defect. Claude asked for a case mapping and an explicit limit on release ordering. GLM asked for a decision on the unreviewed final files and ownership of two operator risks. Claude considers the partition equivalent. GLM draws attention to the separate question of formal review coverage. The phase status remains 1. Gemini returned no valid opinion.
## MVP Triage
**0 of 4 retained concerns are blocking** (2 hardening, 2 completeness).
No blocking concern was reported. Every retained concern leaves the reviewed work demonstrably doing what it claims, so the next instrument is implementation rather than another round.
## Agreed Concerns
None.
## Divergent Views
- claude:pr431-subsumption-unmapped — .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Changes and evidence, line 9 — &quot;The five proposed \#431 scenarios were subsumed by the 17 two-mode cases and additional regressions.&quot; No \#431 scenario is mapped to an N-case or test. verification.json offline\_replay binds only the observations path and digest. It records no comparison with the answer key, though my own comparison against expected.json matched.
- claude:version-ordering-limit-unstated — .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md at §7 and §2 table, lines 118 and 51 — &quot;No SemVer sorting or general grammar redesign, tarball downloads, live upgrades,&quot; and &quot;\| Any other disagreement, including two explicit builds or a different release \| \`mismatch\` \| Yes \|&quot;
- glm:gnd430-close-deferred-cli-residuals-untracked — .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Review coverage and repair, paragraph 3 — &quot;Forced terminal colors may hide a version and lead to a redundant install. Avoid forcing colors. A keyboard interrupt can propagate without JSON. The updater maintainer owns these two follow-ups.&quot;
- glm:gnd430-close-final-updater-bytes-unreviewed — .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Review coverage and repair, paragraph 2 — &quot;The phase review status exited 0 before that refactor and 1 afterward. It marks the final updater and catalog unreviewed. The three phase reviews exhaust the owner grant. Assess the evidence and its limits for milestone close. This panel is separate from the phase diff review. No independent opinion on the full final diff is claimed.&quot; The phase record states the same: &quot;The final updater and catalog are marked unreviewed. ... No fourth review was requested.&quot;
## Prioritized Fix Plan
1. **Decide the scope of the phase review** — Record a distinct delegated decision on the two unreviewed files and the limits of the equivalence checks. Keep the merge decision separate. \(supporters: glm\)
   - .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Review coverage and repair, paragraph 2 — &quot;The phase review status exited 0 before that refactor and 1 afterward. It marks the final updater and catalog unreviewed. The three phase reviews exhaust the owner grant. Assess the evidence and its limits for milestone close. This panel is separate from the phase diff review. No independent opinion on the full final diff is claimed.&quot; The phase record states the same: &quot;The final updater and catalog are marked unreviewed. ... No fourth review was requested.&quot;
2. **Map all five candidate cases** — Map the five original candidate rows to the approved cases. Record the direct replay of the unchanged candidate tests against the final updater. Label the candidate comparison exploratory. \(supporters: claude\)
   - .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Changes and evidence, line 9 — &quot;The five proposed \#431 scenarios were subsumed by the 17 two-mode cases and additional regressions.&quot; No \#431 scenario is mapped to an N-case or test. verification.json offline\_replay binds only the observations path and digest. It records no comparison with the answer key, though my own comparison against expected.json matched.
3. **Describe the effect of an older registry release** — State that a different release selects @latest even when the installed version is newer. \(supporters: claude\)
   - .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md at §7 and §2 table, lines 118 and 51 — &quot;No SemVer sorting or general grammar redesign, tarball downloads, live upgrades,&quot; and &quot;\| Any other disagreement, including two explicit builds or a different release \| \`mismatch\` \| Yes \|&quot;
4. **Track terminal color and cancellation risks** — Give both residuals local tracking references, a maintainer, a target and immediate mitigations. Defer the proposed guide change to the terminal-handling follow-up. \(supporters: glm\)
   - .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md at Review coverage and repair, paragraph 3 — &quot;Forced terminal colors may hide a version and lead to a redundant install. Avoid forcing colors. A keyboard interrupt can propagate without JSON. The updater maintainer owns these two follow-ups.&quot;
## Response Completeness
- claude: 2 concerns, response read complete.
- codex: 0 concerns, response read complete.
- qwen: 0 concerns, response read complete.
- kimi: 0 concerns, response read complete.
- glm: 2 concerns, response read complete.
- claude reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md.
- claude reported reading .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md.
- claude reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md.
- claude: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
- codex reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md.
- codex reported reading .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md.
- codex reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md.
- qwen reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md.
- qwen reported reading .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md.
- qwen reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md.
- kimi reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md.
- kimi reported reading .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md.
- kimi reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md.
- glm reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md.
- glm reported reading .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md.
- glm reported reading .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md.
- glm: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
