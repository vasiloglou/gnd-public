---
milestone: model-query-migration
station: phase-MQ2
scope: phase-MQ2
date: 2026-11-28
---

# MQ2 · Shared queries and consumer parity

The [spec gate](003-MQ2-spec-gate.md) binds the 67 qualified caller observations. The [routing decisions](notes/MQ2-routing.md) account for all 351 original occurrences. The whole-repository scanners, affected caller tests, cold imports and archived predecessor comparison are described in [the results](notes/close-results.md). The ordinary guards passed 873 tests with two repository exclusions in 254.10s. Ruff and the strict component index passed.

Claude Code independently [approved](notes/MQ2-Claude-review.md) the diff at c0afc59e. The [ledger](notes/reviews/phase-MQ2-r1/FINDINGS.md) records one corrected retention explanation and a cosmetic deferral. The subsequent checker test successors and documentation have local verification. The helper reports no managed opinion. Refactoring review retained the three counted owner reads, explicit live-model sort and unchanged caller error behavior.

Delegated approval (auto=true), 2026-11-28, under the owner's named MQ milestone and review selections, accepts the scoped phase and its residuals. Seventeen historical test failures reproduced by exact node ID on the predecessor. The [comparison](evidence/MQ2/historical-test-comparison.json) preserves them.
