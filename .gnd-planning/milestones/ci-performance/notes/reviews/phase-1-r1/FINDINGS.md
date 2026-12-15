# Findings ledger: phase-1-r1

Gemini via agy requested changes. The coordinator reproduced the issues and checked the corrections locally. The second round read the first repairs. The final changes have no further external opinion.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Cross-revision comparison | yes | blocking | fixed | 148c6275 | Separate references bind each schedule to its own revision. Covered by test_timing_cli_success_and_refusal. |
| 2 | Failed training or replay | yes | blocking | fixed | 148c6275 | test_timing_failed_runs_are_diagnostic_only rejects failed captures for refresh and scoring. |
| 3 | CLI, refreshed weights and identity coverage | yes | completeness | fixed | 148c6275 | Exercised commands, changed selections, capture opt-in and missing identity. |
| 4 | Bounds, reused evaluation data and artifact selection | yes | hardening | fixed | 148c6275 | Invalid counts, oversized inputs and same-run scoring now fail. Download patterns include attempts. |
