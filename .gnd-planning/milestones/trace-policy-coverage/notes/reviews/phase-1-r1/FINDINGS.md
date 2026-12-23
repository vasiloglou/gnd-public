# Phase 1 diff review, round 1: findings

Reviewed `84b0fa5e..d82e0cac`. Verdict: no blocker on C1. One reviewer, not a panel. [Recovered text](review.md).
Dispositions written December 23, 2026 after rerunning the current test and reading the repair in `6e08f663`.

| Id | Class | Finding | Disposition |
|---|---|---|---|
| F1 | hardening | Inventory check accepted a covered clause with no formula and duplicate links in one row | fixed in `6e08f663`: per-row disposition, modality, link and text checks |
| F2 | hardening | Case check depended on the reader's file name and left half the labels uncompared | fixed in `6e08f663`: both readers and the ledger are compared on every label |
| F3 | hardening | The ledger in `policy-map.md` could change without a failure | fixed in `6e08f663`: the ledger is parsed and must match the readers and stay `pending` |
| F4 | completeness | `policy-map.md` says a `revision` column identifies each clause; `clauses.tsv` has none | fixed December 23, 2026: `policy-map.md` now gives the revision for the whole table. The frozen table is unchanged |
