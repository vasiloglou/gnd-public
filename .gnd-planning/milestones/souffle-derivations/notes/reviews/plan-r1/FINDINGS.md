# Plan round 1

Three complete responses. Project quorum pending. See [panel report](PANEL-REVIEW.md).

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| native-execution-gate | The close ledger does not require evidence of native execution | yes | blocking | open |  | Require a verified native run with no required skips. | codex | add | C1 |  |  | none |
| projection-limit-order | Admission order can defeat selective projection | yes | blocking | open |  | Validate the original inputs before applying native limits to the projection. | codex | add | C2 |  |  | none |
| workload-denominator | The workload fit claim has no defined denominator | yes | hardening | open |  | Freeze a workload manifest and count refused closures. | codex | add | C2 |  |  | none |
| sd-plan-ossie-expression-gap | Required grouped count and negation have no expression path through the mandated Ossie interchange | yes | hardening | open |  | Identify the typed source clauses for count and negation. The typed Plan is named already. Clarify how clauses reach each engine. | qwen | add | C1 |  |  | none |
| sd-plan-time-budget-mismatch | C2's 2999/3000 ms boundary matches no stated limit | yes | blocking | open |  | Use the actual shared request deadline for boundary tests. | qwen | add | C2 |  |  | none |
| sd-plan-mvp-gate-coverage | MVP gate runs one test for a two-behaviour checkpoint | yes | hardening | open |  | Require both outcomes in the named smoke test. | qwen | add | C1 |  |  | none |
| souffle-worker-refusal-collapse | Worker boundary collapses Souffle unsupported/resource refusals into execution-failure and supports() lacks type context | yes | blocking | open |  | Preserve capability and resource refusal reasons across the worker boundary. | kimi | add | C1 |  |  | none |
| souffle-deadline-process-cleanup | Five-second request deadline conflicts with 30s native runner and leaks detached Souffle process and temp directory | yes | blocking | open |  | Propagate a single deadline and reap the native process before removing artifacts. | kimi | add | C1 |  |  | none |
| souffle-close-gate-missing-native-lane | Close gate omits the derivation_oracle marker lane so native parity tests are silently deselected | yes | blocking | open |  | Require a verified native run with no required skips. | kimi | add | C1 |  |  | none |
| souffle-intermediate-rows-unmeasured | Adapter payload must report intermediate_rows (cap 100,000) but run_souffle cannot observe count helpers or recursion intermediates | yes | blocking | open |  | Bound helper and recursive work before invoking Soufflé. | kimi | add | C1 |  |  | none |
| souffle-whole-model-vs-head-selection | Whole-model C1 admission conflicts with per-head eligibility filtering and mixed complete/incomplete requests | yes | blocking | open |  | Define whole-model admission using eligible dependency closures. | kimi | add | C1 |  |  | none |
| souffle-duplicate-row-normalization | run_souffle silently deduplicates native rows before validate_output can refuse malformed-result | yes | hardening | open |  | Check duplicate rows before set normalization. | kimi | add | C1 |  |  | none |
| souffle-fit-ledger-output-caps | C2 fit analysis omits tighter common-contract output caps (100k cells, 8 MiB IPC, default max_rows=1000) | yes | hardening | open |  | Include caller rows, cells and wire bytes in the fit ledger. | kimi | add | C2 |  |  | none |
| souffle-module-path-inconsistency | Plan cites nonexistent export.souffle_lowering/export.souffle_bundle modules and spec adapter path conflicts with registry module | yes | hardening | open |  | Align the adapter and export module names with source. | kimi | add | C1 |  |  | none |
