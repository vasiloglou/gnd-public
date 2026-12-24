# Findings ledger: phase-1-r1

One reviewer, Codex. One reviewer is one reviewer. Classes are the driver's, set before any repair.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Retained samples contradict the contract | yes | blocking | fixed | 8ab5ad6e | The generator used an unresolved temporary folder; macOS reaches it through a symlink. pytest used resolved folders, so the tests did reach the claimed behaviour |
| F2 | Python, session and skill rows lack evidence or a decision | yes | blocking | fixed | 8ab5ad6e | C1 asks for both decisions and a sample per row |
| F3 | Census misses five modules under `examples` | yes | blocking | fixed | 8ab5ad6e | `plan_apps/core.py` checks proposed walks |
| F4 | Silence and program assertions pass on changed behaviour | yes | blocking | fixed | 8ab5ad6e | Each listed variation passed the old predicate |
| F5 | Completeness test cannot see a missing row | yes | hardening | fixed | 8ab5ad6e | |
| F6 | Diff test accepts a failed command | yes | hardening | fixed | 8ab5ad6e | |
| F7 | Not every step finding has a rule ID | yes | hardening | fixed | 8ab5ad6e | `retract-target` on `clear_tags` |
| F8 | Stale-receipt case depends on YAML quoting | yes | hardening | fixed | 8ab5ad6e | |
| F9 | JSON checked as text | yes | hardening | fixed | 8ab5ad6e | |
| F10 | Samples keep fixture bindings | yes | hardening | fixed | 8ab5ad6e | Synthetic data, but the spec forbids it |
