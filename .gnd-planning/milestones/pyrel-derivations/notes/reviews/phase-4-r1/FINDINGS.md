# Independent review of phase 4

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Persistent group probe permission errors | yes | hardening | deferred | — | Track nuisance refusals with #443 process integration. After a clean exit on beast-3 one forced EPERM yielded succeeded, two yielded failed, persistent errors yielded cleanup-failed. No success claimed under ambiguous cleanup. |
| 2 | Abrupt loss of compiler owner | yes | hardening | deferred | — | Track orphan recovery under #443. Killing only a controlled request parent after the compiler signaled readiness allowed the serial compiler to finish and leave one program file in the private test tree. The test removed the tree. Native execution had not started. Spawn itself is synchronous. Late results are discarded. |
| 3 | Nonfinite JSON metadata | no | hardening | rejected | — | The shared input_policy loader refused 1e400, -1e450 and NaN on beast-3 before the additional size walk. Finite 1.1 survived. |
| 4 | Uppercase JSON suffix selects general parser | yes | completeness | deferred | — | The branch inspects the exact captured suffix. Retain bounded general parsing for other formats. Revisit case normalization during #443 integration if justified by profiling. |
