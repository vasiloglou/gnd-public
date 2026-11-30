---
milestone: analytics-m3-repairs
station: milestone-close
scope: delivered repairs and owner acceptance of partial downstream measurement
date: 2026-11-29
---

# Analytics M3 repairs — closed as delivered

On November 29 the owner accepted the delivered repairs with partial native agreement coverage. This decision supersedes the November 25 decision to leave the milestone open. The frozen corpus comprised 109 questions and 872 candidates, capped at eight per question. The fast and full checkers agreed on all 96 measured candidates across 12 questions, with zero mismatches and zero errors. The other 776 candidates remain unverified. The exhaustive audit is deferred.

[Phase 13](013-phase-13.md) records the last public repair. On the tree merged as b513813e, all eight public M3 regression modules passed (158 tests). Those tests exercise the repaired code paths. The candidate coverage above comes from the downstream native audit. The owner previously accepted a 134-second observation on one tuning question. The 29-question held-out median remains unmeasured.

The downstream Analytics milestone owns the frozen input identities, per-question receipt references, performance ruling and future audit policy. The owner accepted this residual for release preparation. A future exhaustive audit requires separate selection.

Independent close review checked the two closure records against the stopped audit, frozen corpus and latency ruling. The reviewer approved closure and requested the clarification above distinguishing corpus size from measured coverage.
