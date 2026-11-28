---
milestone: public-import-retirement
station: phase-RI1
scope: phase-RI1
date: 2026-11-28
---

# RI1 · Compatibility audit and release eligibility

The [plan and spec gate](001-plan-gate.md) authorizes the audit at the MQ2 close. The [release decision packet](notes/RI1-release-packet.md) reconciles all 1,373 moves and 1,252 spellings. One canonical import target and 31 rows of source/patch observations changed since F7. All 1,368 same-object rows, both rule-specific wrappers, 26 defining homes and the three earlier retirements retain their contract. The on-disk checkout and GitHub/PyPI release ledgers establish that the first public release carrying the notice is still pending.

The actual dispatch and ineffective patch controls, conflict controls, F7 and FU5 tests passed 18 cases. The full historical spec selection returned 245 passes and 16 failures, exactly the inherited RF6 package subset recorded in MQ2. Across the 16-file ordinary project guards, 873 passed with two normal exclusions. Whole-repository Ruff and the strict component index passed. Refactoring review retained F7 as the shared audit and parsed the evidence structurally. The source-use breakdown comes from the scanner's structured path sets in the archived tree.

Claude Code independently approved 96cb0f81. The [opinion](notes/RI1-Claude-review.md) identified two omissions in the packet. The [dispositions](notes/reviews/phase-RI1-r1/FINDINGS.md) document the follow-up observations. The helper reports no managed opinion. The post-review evidence was checked locally.

Delegated approval (auto=true), November 28, accepts RI1 within the [effective plan](notes/public-import-retirement-plan.md). Mandatory RI2 awaits a public notice-bearing release with retained aliases and a later public API release and named dispositions from the release owner. The milestone remains open. The independent consolidation and AMIE milestones follow on the roadmap. [PR #354](https://github.com/vasiloglou/gnd-public/pull/354).
