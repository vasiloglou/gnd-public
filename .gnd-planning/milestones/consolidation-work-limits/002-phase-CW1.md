---
milestone: consolidation-work-limits
station: phase-CW1
scope: phase-CW1
date: 2026-11-28
---

# CW1 · Bounded consolidation search

The [plan and spec gate](001-plan-gate.md) selected the larger finite limits and exit 19. The [measured outcomes](notes/close-results.md) and [scope](notes/close-delta.md) cover the original fixture, exact and crossed caps, complete empty, partial with visible groups, rank reversals, cumulative journal costs, no selection on partial results and retry. The new exit is distinct from every allocated CLI band. The source of the shared limits is gnd.evolve.candidates. Refactoring review verified the public parser reaches this information through its designated discovery handler, preserving zero layer allowances.

The direct [Claude Code opinion](notes/CW1-Claude-review.md) approved d003c307. The [ledger](notes/reviews/phase-CW1-r1/FINDINGS.md) explains the time/memory tradeoff and the post-review repair at 9d0f46cc. The helper reports no managed opinion. The candidate, loop and exit suites passed 75 cases after the repair. Ruff and the strict component index passed. The broader CLI/RF2 suite reproduced one inherited encoder-body failure, with 166 other cases passing.

The final sixteen-file ordinary guard run reported **873 passed, 2 deselected in 139.77s (0:02:19)**.

Delegated approval (auto=true), November 28, accepts the single scoped phase and the stated private-corpus limitation. The integrated close has its own light panel.
