# Plan round 1

Three complete responses. Project quorum pending. See [panel report](PANEL-REVIEW.md).

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes | Seat | Action | Obligation | Target | Why now | Prior repair |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| duckdb-unavailability-propagation | Per-head unavailability propagation lacks a distinguishing case | yes | blocking | open |  | Compare unavailable, dependent and independent heads in one batch. | codex | add | C2 |  |  | none |
| duckdb-recursion-budget | Recursive work exhaustion and prefix suppression are unverified | yes | blocking | open |  | Exhaust the iteration budget one step before closure and reject partial output. | codex | add | C3 |  |  | none |
| duckdb-compile-deadline | The deadline is not demonstrated across compilation | yes | hardening | open |  | Hang compilation and verify timeout and reaping. | codex | add | C1 |  |  | none |
| ossie-interchange-required-cases-undisposed | Required grouped-count and negation cases have no public-track disposition | yes | hardening | open |  | Use typed source clauses for count and negation and state the public export boundary. The typed Plan is named already. Clarify how clauses reach each engine. | qwen | add | C2 |  |  | none |
| snapshot-lifecycle-evidence-missing-from-ledger | C1 ledger omits the snapshot reuse and isolation observations required by Section 2 | yes | hardening | open |  | Count ingests across repeated requests and verify two snapshots stay isolated. | qwen | add | C1 |  |  | none |
| corpus-completion-not-in-closure-command | C3 claims corpus completion but the closure command never runs the corpus | yes | hardening | open |  | Require the shared parity corpus at exit. | qwen | add | C3 |  |  | none |
| focused-selection-not-runnable-at-phase-1 | The Section 9 selection as written cannot exit 0 at the phase-1 gate | no | hardening | rejected |  | Section 9 already extends a single new module. All other named test files already exist. | qwen | reject | C1 |  |  | none |
| persistent-worker-lifecycle-conflict | Load-once snapshot worker conflicts with the inherited per-request spawned-process lifecycle | yes | blocking | open |  | Bind worker lifetime to a snapshot and invalidate after failure. | kimi | add | C1 |  |  | none |
| exact-numeric-admission-and-unavailability-transport | Shared admission and worker transport block C2 Decimal/Rational support, specific precision refusals, and per-head unavailability | yes | blocking | open |  | Extend primitive checks, exact wire values and per-head availability together. | kimi | add | C2 |  |  | none |
| close-gate-omits-native-and-benchmark-lanes | dvt-close ledger can pass with all real DuckDB runs deselected and names no performance command | yes | blocking | open |  | Require a pinned native run and performance measurements at close. | kimi | add | C3 |  |  | none |
| avg-round-mod-div-lowering-semantics | Numeric subset leaves mandatory avg-head round and floor-mod lowering unspecified and conflicts with float-tier div | yes | blocking | open |  | Specify rounding, modulo and division behavior for the exact subset. | kimi | add | C2 |  |  | none |
| pre-dedup-intermediate-work-enforcement | Candidate and recursive intermediate work limits are post-hoc self-reports rather than enforced before deduplication | yes | hardening | open |  | Enforce candidate bounds before SQL deduplication. | kimi | add | C1 |  |  | none |
| caller-row-budget-not-visible-to-adapter | Caller max_rows budget never reaches the adapter, misaligning SQL sentinel reads with per-head output-limit parity | yes | hardening | open |  | Pass the per-head row sentinel to the worker. | kimi | add | C1 |  |  | none |
