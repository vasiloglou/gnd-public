# Derivations in DuckDB SQL

Review draft r3 · December 16, 2026 · 3 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). Plan and spec rulings pending under auto=true. See [intake](auto-intake.md).

Execute a selected closure as local SQL and measure both its startup cost and its steady-state throughput. Require real DuckDB results for the common core, a bounded exact numeric fragment and positive recursion.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Keep DuckDB optional and outside checker. Preserve the separate read-only database check path. Prove every intermediate has an exact representation before accepting the operation.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. Ask 1–3 and Why. The [DuckDB close](../../duckdb-rule-checking/007-milestone-close.md) covers specific constraints and resource behavior. Its physical uniqueness example needs repeated rows. A derivation can deduplicate a logical relation without destroying that evidence.

## 2. Proposed contract

Load typed columns into a private in-memory database once per prepared snapshot. Use engine-owned names, bound data parameters and explicit binary string comparison. Build one relation per fact type and CTEs or views for dependencies. Preserve raw rows separately. Use positional joins and same-row equalities, correlated NOT EXISTS over covered relations, union with set semantics and ordered filters. Treat missing coverage separately from an empty table. Reject null or unsupported cells. Do not forward arbitrary SQL, identifiers or file paths.

For groups, deduplicate the ordered over tuple **and** evaluated value within each key. Apply the aggregate before its post-filter and project once. A domain count includes zeros. Check actual candidate/intermediate work under the reference limits before discarding duplicates. A large source with one surviving binding must remain eligible. Require bounded Integer count/sum/min/max, fixed-scale Decimal sum and a bounded exact Rational computation, including a non-terminating mean such as 1/3. Represent a rational as a signed numerator and positive denominator with exact normalization. Use scaled integers or DECIMAL/HUGEINT only within demonstrated precision and intermediate ranges. Require integer-only arithmetic for ratios. Prove each cast, product, sum, comparison and division including cancellation, zero and sign. Reject unproved overflow or rounding. If the reference would report unavailability in an admitted case, reproduce it. No floating division or silent decimal narrowing.

Require one recursive transitive closure. Use recursive SQL with duplicate elimination when proved equivalent or iterate SQL deltas over the whole component with a finite stop and a work budget. Finish lower strata before negation. Reject unsupported mutual recursion explicitly if equivalence cannot be established. An exhausted loop never publishes its prefix.

### Integration after #27

Use the typed Plan, ordered components, full source clauses, selected base relations and current private capability checks from [the common contract](../../derivation-backends/004-milestone-close.md). Keep the adapter in src/gnd/derivation_backend_duckdb.py beside the existing registry module. Reuse shared selection, disclosure and refusal precedence. Preserve exact name and type identity and refuse unsupported combinations without Python fallback. Keep Ossie as interchange. Its current formula subset cannot express the required grouped count and negation.

DuckDB 1.5.5. Maintain a bounded snapshot-owned worker with private in-memory tables. Terminate and invalidate it on interruption. Exercise a second query without reloading and a second snapshot with different rows. Extend the exact result validator only for verified typed encodings. Keep the shared five-second deadline for public requests, with lower limits for fault tests. Speed is required for an acceleration claim only.

Freeze version, source digests, supported case IDs and refusal reasons before execution. Compare private typed rows and public outcomes to the independent hand answers and Python. Demonstrate the two-sample count despite three proof paths, one shared value and a count-two filter. Require zero unexpected skips, missing cases or discrepancies. Report unsupported features separately. Retain the reserved public name until qualification. Serialize shared edits and rerun affected checks on the integrated bytes.

### Execution and verification decisions

C1 owns the optional snapshot session in prepared_derivations and derivation_backend_process. Keep the existing one-shot path for other adapters. Lazily spawn one supervised worker per snapshot. Load the validated snapshot once, keep selected relations separate, and close and reap on shutdown, startup failure, timeout or protocol error. Invalidate a failed session. Verify one ingest over two different requests, disjoint rows in a second snapshot with identical names, explicit close, repeated close and hung compilation under a reduced deadline. Exercise the existing prepared and backend consumers. Carry caller max_rows into execution. Read at most one extra row per head to identify overflow and discard that head's prefix.

C2 owns capability checks against Plan roles and a typed wire codec for exact primitives. Restrict admission to proved domains and validate canonical results in the parent. Distinguish precision refusal from runtime failure. Check one unavailable aggregate, its dependent and an independent success against Python in the same batch. Use exact numerator and denominator for avg. For a required rounded projection use the reference float conversion and ties-to-even only in the final declared Float operation with proved finite inputs and bounded precision. Preserve the exact intermediate. Implement Integer mod with floor quotient and divisor sign. Exercise negative operands and zero. Refuse general Float div and unproved casts.

Bound raw candidate stages before DISTINCT and grouping with a limit-plus-one probe over qualifying bindings. Include duplicate proofs. Count recursive deltas and enforce iteration limits in C3. Reduce the budget to one step short of closure and require resource refusal with no prefix. Require the public derivation parity corpus and an independent native benchmark in C3. The benchmark test records the paired timings and crossover from §9.

Read each Plan.components entry in order. Translate Clause.source_rule using its original role bindings, including the negated atom and the group key, over tuple and count operand. Test both constructs through the private typed request and the qualified public prepared API. Preserve existing unsupported formula refusals on standalone Ossie export. No execution depends on an Ossie round trip.

Apply the common 100,000 intermediate row, 100,000 returned cell and 8 MiB encoded output limits. Compare caller max_rows (default 1,000 per head) separately. Exercise equality and overflow. Keep the five-second request budget and one-second cleanup allowance separate.

## 3. Dependencies and artifact homes

Requires the [shared contract](../../derivation-backends/notes/derivation-backends-plan.md). Target the repository's DuckDB 1.5.5 development pin for the first qualification. Use a private adapter in `src/gnd/`. Reuse `check.duckdb` settings and role policy where compatible. Its read-only connection cannot create the new tables. Avoid importing `tests/` SQL helpers. Use `infra.bounded_process` for isolated execution where required.

The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Load and query | #443 Ask 1. `check.duckdb` in `duckdb_check.py` checks bound base tables. The [pin test](../../../../tests/test_public_derivation_parity_local.py) protects checker imports. | **C1** Produce real typed results for a nonrecursive join, filter, union and anti-join. Count a single table load over repeated queries. Keep registration private pending C2–C3. |
| 2 · Aggregate exactly | #443 Ask 2. `semantics.extensions` in extensions.py, function `_aggregate_bindings`, and [NA3](../../exact-numeric-aggregates/006-phase-NA3.md) define discriminating cases. | **C2** Qualify the §2 numeric subset and domain counts. Check narrower SQL bounds on both sides and require a specific refusal for unsupported precision. Demonstrate exact results beyond binary float accuracy. |
| 3 · Recur and measure | #443 Ask 2–3 and Why. Existing [test-only SQL](../../../../tests/test_public_derivation_parity_corpus.py) has a separate SCC oracle. | **C3** Run recursive and mixed plans, complete the shared corpus and enable the adapter only on qualifying versions. Compare against both prepared and repeated Python on identical supported questions. Require a lower median warm batch time than prepared Python to claim acceleration. |

## 5. Documentation and compatibility

C1 documents private database isolation. C2 owns exact support limits. C3 owns installation, API and disclosure examples, the capability matrix, performance table and optional dependency smoke with and without DuckDB. Preserve the existing `check_duckdb` report, inputs and limits.

## 6. Risks and controls

Cap memory, threads, intermediate work, spill, elapsed time and result transfer. Disable external access and automatic extensions. Prove cleanup after engine faults. Optimizer reordering must not turn a guarded failed term into a different answer. Refuse unsafe combinations before execution. Use the same accepted question set across timing arms and report exclusions against the full workload.

## 7. Out of scope

Hosted databases, mutating caller databases, arbitrary SQL, general constraint checking, unconditional arbitrary-precision support and a default dependency.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Exercise reserved names, Unicode, user-supplied quotes as data, binary string equality, repeated role bindings, covered versus uncovered negation, duplicate physical facts, output limits and failure cleanup. Re-run existing binding/parity consumers. |
| C2 | Use repeated proofs, two different samples worth 7 each, a missing domain member, 0.1 + 0.2, exact 1/3, a 2**53+1 distinction, maximum safe width, one-over intermediate, divide-by-zero and a rejected approximate path. Check every case against Python and manual goldens. |
| C3 | Compare a cycle, a diamond and a negative higher stratum. Force timeout, memory and output exhaustion. Repeat the prepared-derivations C4 design with table ingest, compile, execute, decode and end-to-end samples separated. Pin settings and show the crossover batch size or report none. A missed speed target blocks a speed claim, never relaxes parity. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short`

Close requires C1–C3, the evidence and separate ruling in §8, and a recorded answer to **Which SQL numeric bounds, recursion forms and performance claims survived differential testing?** Run every listed requirement at close. Use the pinned runtime identified above. Record actual identity, nonzero selected and executed counts, case IDs, zero required skips and zero mismatches. Fail on missing runtime or substitute execution. Keep the default selection runnable by extending the same first test module each phase. Mark the native tests with derivation_oracle and run the measurement separately to retain its output.

Freeze the [C4 comparison](../../prepared-derivations/evidence/phase-4/comparison.md) inputs using tools/measure_prepared_derivations.py before sampling. Record generator revision, hashes, ordered IDs, closures and the original stratified timing subset of 20. Keep all 200 heads at each scale (6,200 and 620,000 rows over 73 types) in the denominator, including unsupported and refused cases. Partition fit by reason and time only predeclared supported requests. Use five paired samples at small scale and three at large scale. Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which SQL numeric bounds, recursion forms and performance claims survived differential testing?"],"requirements":{"exit":"uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short","lint":"uv run ruff check","native":"uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short","measurement":"uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short","corpus":"uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Open owner decisions

1. Approve the in-memory snapshot first, with read-only physical database binding for derivations deferred?
2. Require the proposed exact Rational subset and single-component recursion before public admission, or release a narrower labelled engine earlier?
3. Should warm speedup be a release gate as well as a condition for a performance claim?

dvt-plan-review {"driver":"codex"}

dvt-mvp {"version": 1, "core": ["phase-1"], "outcome": "Two private queries reuse one ingest and a covered anti-join suppresses a matching row.", "requirement": "C1", "command": "uv run pytest -q tests/test_duckdb_derivations.py::test_first_query --tb=short", "expected": "1 passed", "checkpoint": "Two private queries reuse one ingest and a covered anti-join suppresses a matching row."}
