# Independent review of phase 5

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Forged private clause kind tags | yes | hardening | deferred | — | On beast-3 removing the reverse branch kind left the complete four-row result and bound of four unchanged. The capability loop uses tags but _work_bound reads actual atoms and aggregates. The normal builder assigns tags. Track private tag consistency under #443 integration. |
| 2 | YAML date normalization | no | hardening | rejected | — | A bare 2024-01-01 was a date in both readers, the quoted equivalent a string in both. Integer zero and Boolean true also compared equal across readers. No differing payload reproduced. |
| 3 | Numeric group identifier reuse | no | hardening | deferred | — | The supervisor stops signaling after observed disappearance. No reuse reproduced. The process integration owner under #443 retains the scheduler risk between a probe and signal. |
| 4 | Earlier refusal wins over temporary cleanup failure | yes | hardening | deferred | — | Required refusal precedence is covered by test_cleanup_failure_preserves_refusal_precedence. A failed removal can leave a directory. Retain cleanup diagnostics as follow-up under #443 without exposing paths in the API. |
