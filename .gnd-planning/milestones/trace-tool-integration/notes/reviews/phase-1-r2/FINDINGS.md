# Findings ledger: phase-1-r2

One reviewer, Codex, fresh session. It read the round 1 repairs. No third round is authorized, so the repairs below carry no reviewer's opinion.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | The kept `why-not/control` sample is cut mid-JSON | yes | blocking | open | | Checked before cutting, not after |
| F2 | extract and codegen checks accept missing or added content | yes | hardening | open | | The rows are right; the check is weak |
| F3 | Plain PyRel embeds the operations, so "silent" is wrong as defined | yes | blocking | open | | False statement in the contract |
| F4 | Plan apps are called supported without a walk being run | yes | blocking | open | | It also uses one backend per run, not both |
| F5 | The silence check discards real notices | yes | hardening | open | | |
| F6 | Quotes are promised where the model has none | yes | blocking | open | | Nine of 13 operations have no quote |
| F7 | Evolve, prepared and conformance outcomes are not kept one by one | yes | blocking | open | | C1 asks for a sample per row |
| F8 | `--steps` is found as a string, not as an option | yes | hardening | open | | |
| F9 | Some fixture values survive masking | yes | hardening | open | | |

| Round | Findings | Caused by the previous repair | Blocking |
|---|---|---|---|
| 1 | 10 | n/a | 4 |
| 2 | 9 | 6 (F1, F2, F4, F5, F8, F9) | 5 |

More than half of round 2 is about text the first repair wrote. The convergence rule says to stop reviewing there and prove the rest by running code.
