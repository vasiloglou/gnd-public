# Plan round 1

Three complete responses. Project quorum pending. See [panel report](PANEL-REVIEW.md). The revisions address plan obligations only. The panel saw r2. Native results remain unverified.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| native-gate | Closure command can pass without native PyRel execution | yes | blocking | fixed | 2c69ff65 | Require a pinned isolated native run with no required skips. | codex | add | C2 |  |  | none |
| intermediate-work-bound | Deadline and output limits do not bound intermediate joins | yes | blocking | fixed | 2c69ff65 | Bound join expansion before executing and check a high fan-out case. | codex | add | C1 |  |  | none |
| pyrel-plan-c4-workload-undefined | C2 measurement evidence is bound to an undefined "C4 workload" | yes | blocking | fixed | 2c69ff65 | Freeze the measurement population, heads and recursion depth. | qwen | add | C2 |  |  | none |
| pyrel-plan-mandatory-ops-carrier | No pinned request carrier for the mandatory grouped count and negation | yes | hardening | fixed | 2c69ff65 | Carry negation and count via typed source clauses. The typed Plan is named already. Clarify how clauses reach each engine. | qwen | add | C2 |  |  | none |
| pyrel-plan-warm-cold-undefined | Warm/cold sampling is undefined under one-process-per-batch | yes | hardening | fixed | 2c69ff65 | Distinguish first and subsequent fresh process samples. | qwen | add | C2 |  |  | none |
| pyrel-plan-oversized-cap-missing | "Oversized output" refusal has no pinned threshold | yes | hardening | fixed | 2c69ff65 | Pin work and output ceilings and exercise one-over cases. | qwen | add | C2 |  |  | none |
| pyrel-plan-component-ids-dangling | Dangling reference to component IDs not present in the plan | yes | hardening | fixed | 2c69ff65 | Remove the dangling component reference. | qwen | simplify | C1 |  |  | none |
| pyrel-plan-recursive-fragment-undefined | Supported recursive fragment is undefined, so the frozen case/refusal matrix cannot be frozen as the plan claims | yes | blocking | fixed | 2c69ff65 | Define exactly which recursive components qualify. | kimi | add | C2 |  |  | none |
| pyrel-plan-integer-overflow-unbounded-parity | Integer arithmetic parity with Python has no representable-range bound and overflow is not covered by the narrowing guard | yes | blocking | fixed | 2c69ff65 | Guard signed integers throughout and test overflow. | kimi | add | C2 |  |  | none |
| pyrel-plan-deadline-breach-no-exit-rule | Cold-start breach of the shared five-second deadline has no defined pass/fail outcome | yes | hardening | fixed | 2c69ff65 | Fail qualification if a required batch exceeds five seconds. | kimi | add | C2 |  |  | none |
| pyrel-plan-empty-run-not-per-construct | Empty-population verification is not required per construct, leaving grouped-count and recursion empty-input semantics unchecked | yes | hardening | fixed | 2c69ff65 | Exercise each mandatory construct on empty data. | kimi | add | C2 |  |  | none |
| pyrel-plan-c4-workload-undefined | The 'applicable C4 workload' referenced by the C2 evidence ledger is undefined in this plan | yes | hardening | fixed | 2c69ff65 | Freeze the measurement population, heads and recursion depth. | kimi | add | C2 |  |  | none |
