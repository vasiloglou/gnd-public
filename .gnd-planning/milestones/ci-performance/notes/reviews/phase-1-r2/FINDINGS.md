# Findings ledger: phase-1-r2

Gemini via agy requested changes. The coordinator reproduced the issues and checked the corrections locally. The second round read the first repairs. The final changes have no further external opinion.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Session failure escaped outcome comparison | yes | blocking | fixed | 148c6275 | test_timing_compare_session_failure_status compares successful and failed sessions in both directions with empty shards. |
| 2 | Empty second collection silently fell back | yes | blocking | fixed | 148c6275 | test_timing_cli_success_and_refusal supplies an empty path and expects refusal. |
