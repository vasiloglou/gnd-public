# Derivations in local PyRel

Review draft r3 · December 16, 2026 · 2 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). Plan and spec rulings pending under auto=true. See [intake](auto-intake.md).

Return computed relations from actual PyRel execution on a local DuckDB runtime. Qualify the common core and a recursive example in isolation with a measured cost per batch.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Keep the generated checker, independent oracle and service distinct. PyRel on DuckDB and direct DuckDB SQL are different front ends with a common storage engine. Do not count them as independent execution engines for corroboration.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. Ask 1–3. [PyRel documentation](../../../../docs/runtimes/pyrel.md) already shows computed definitions. The [rules coverage close](../../pyrel-rules-coverage/007-milestone-close.md) limits LQP claims. [Input portability](../../input-and-evidence-portability/008-milestone-close.md) assigns the generated open_app read to the next emitted-runtime revision.

## 2. Proposed contract

Compile validated structured heads using the existing PyRel definition builders. Select computed relations explicitly in declared role order. Do not parse a human violation report, a claimed relation or a post-state file as inferred rows. Use local PyRel APIs and a bounded private worker protocol. Check package identities in the actual isolated interpreter. Prohibit hosted access, arbitrary caller programs and ambient credentials. Count program creation, data staging and engine initialization separately from parent validation. Avoid repeating population validation per requested head.

Require joins, union, negation, Integer filters, grouped count and positive recursion. Attempt sum and extrema on proven exact types. Exercise the translation for repeated proof paths and distinct over keys. Guard every arithmetic input, intermediate and output against narrowing, including dataframe conversion. Refuse unproved Decimal or Rational, binary coercions, domain counts, computed aggregate operands, rounding and unsupported recursive combinations. Every refused case remains visible in the matrix. No assumption that an existing exporter refusal can be dropped safely.

### Integration after #27

Use the typed Plan, ordered components, full source clauses, selected base relations and current private capability checks from [the common contract](../../derivation-backends/004-milestone-close.md). Keep the adapter in src/gnd/derivation_backend_pyrel.py beside the existing registry module. Reuse shared selection, disclosure and refusal precedence. Preserve exact name and type identity and refuse unsupported combinations without Python fallback. Keep Ossie as interchange. Its current formula subset cannot express the required grouped count and negation.

Pin relationalai 2.5.0 with DuckDB 1.5.6 for the private PyRel derivation adapter. Use one isolated process per batch and an explicit interpreter verified in that process. Count transfer and startup inside the shared five-second deadline. Prove that changing a supplied claim does not change a computed result. Fail closed before any narrowing.

Freeze version, source digests, supported case IDs and refusal reasons before execution. Compare private typed rows and public outcomes to the independent hand answers and Python. Demonstrate the two-sample count despite three proof paths, one shared value and a count-two filter. Require zero unexpected skips, missing cases or discrepancies. Report unsupported features separately. Retain the reserved public name until qualification. Serialize shared edits and rerun affected checks on the integrated bytes.

### Execution and verification decisions

C1 uses one process per batch. Bound raw join fanout, helper groups and recursive growth by conservative cardinality checks before submitting work. Refuse an unproved bound. Test high fanout with tiny final output and one-over wire and cell cases. Require every supported batch, including the first launch, to finish within five seconds. A timeout on a required success fails qualification.

C2 admits positive single-head binary transitive closure with a base edge and one linear recursive extension over a finite active domain. Complete lower strata first. Refuse mutual, nonlinear, aggregate and negative recursion. Require signed 64-bit Integer inputs, intermediate proof and output checks, including dataframe conversion. Exercise both endpoints, one-over, sum overflow and an empty typed population for every mandatory construct. Measure first launch separately from subsequent fresh processes with warm host caches. Count launches and transfers, including startup every time. Record chain depth for each recursive question. Include a four-edge chain with a four-hop answer as a separate native control.

Read each Plan.components entry in order. Translate Clause.source_rule using its original role bindings, including the negated atom and the group key, over tuple and count operand. Test both constructs through the private typed request and the qualified public prepared API. Preserve existing unsupported formula refusals on standalone Ossie export. No execution depends on an Ossie round trip.

Apply the common 100,000 intermediate row, 100,000 returned cell and 8 MiB encoded output limits. Compare caller max_rows (default 1,000 per head) separately. Exercise equality and overflow. Keep the five-second request budget and one-second cleanup allowance separate.

## 3. Dependencies and artifact homes

Depends on [backend contract](../../derivation-backends/notes/derivation-backends-plan.md), independently of direct SQL. Keep a dedicated interpreter for the adapter. Preserve the separate PyRel 1.30.1 and DuckDB 1.5.5 tutorial pair from the [earlier comparison](../../duckdb-rule-checking/007-milestone-close.md). Reuse `export.pyrel_rules` and `export.pyrel_runtime` in `src/gnd/export/`, `infra.bounded_process` in `process.py`, and the common service. No PyRel imports in core or test-oracle imports in production.

The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Select actual rows | #443 Ask 1. `pyrel_rules._derivations` emits definitions. [EP2 inventory](../../input-and-evidence-portability/notes/EP2-reader-inventory.md) notes the generated application reader's late cap. | **C1** Run one multi-head projection in an isolated local interpreter and validate typed rows, including one result that disagrees with the input claim. Bound all new reads before parsing. Resolve EP2 if the generated runtime changes. |
| 2 · Qualify the fragment | #443 Ask 2–3. [PyRel derivation tests](../../../../tests/test_pyrel_rules_derivations.py) and the [independence guards](../../../../tests/test_public_pyrel_derivation_isolation.py) cover different surfaces. | **C2** Verify the mandatory fragment, numeric refusals and version gates on the real pair. Measure end-to-end batches. Publish coverage and enable only the qualified profile. |

## 5. Documentation and compatibility

C1 owns the worker contract and any generated-reader repairs with byte compatibility tests. C2 owns PyRel instructions, dependency isolation, support and refusal tables, disclosure review, installed absence smoke and regenerated examples if touched. Preserve `--rules duckdb`, LQP and application behavior.

## 6. Risks and controls

If program generation changes, compare existing generated artifacts and refusal precedence. Keep the corpus compiler independent of the production emitter. Do not allow dataframe inference to coerce a large signed identifier or empty column. Treat runtime absence, malformed output and unsupported rules differently.

## 7. Out of scope

Cloud execution, LQP enforcement, automatic installation, accepting untrusted scripts or inferring general exact arithmetic from a passing Integer case.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Run the projected program against an empty and a nonempty population, divergent claims, reordered roles and missing coverage. Kill a stalled process and reject oversized or malformed output. Keep generated application checks in the impact set if that runtime changes. |
| C2 | Compare the full frozen matrix with Python, including union, count, negation, transitive closure, duplicate proofs, unsupported arithmetic and renamed identifiers. Record actual versions, number of launches, input copies, preparation and warm/cold samples on the frozen C4 workload defined below. Report omissions and any unamortized cost. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short`

Close requires C1–C2, the evidence and separate ruling in §8, and a recorded answer to **Which local runtime pair and rule combinations produced complete typed relations?** Run every listed requirement at close. Use the pinned runtime identified above. Record actual identity, nonzero selected and executed counts, case IDs, zero required skips and zero mismatches. Fail on missing runtime or substitute execution. Keep the default selection runnable by extending the same first test module each phase. Mark the native tests with derivation_oracle and run the measurement separately to retain its output.

Freeze the [C4 comparison](../../prepared-derivations/evidence/phase-4/comparison.md) inputs using tools/measure_prepared_derivations.py before sampling. Record generator revision, hashes, ordered IDs, closures and the original stratified timing subset of 20. Keep all 200 heads at each scale (6,200 and 620,000 rows over 73 types) in the denominator, including unsupported and refused cases. Partition fit by reason and time only predeclared supported requests. Use five paired samples at small scale and three at large scale. Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which local runtime pair and rule combinations produced complete typed relations?"],"requirements":{"exit":"uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short","lint":"uv run ruff check","native":"uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short","measurement":"uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Open owner decisions

1. Approve local PyRel on the pinned DuckDB pair as the PyRel target? LQP compilation cannot answer the query.
2. Accept a worker per batch initially, with process reuse deferred until measurements justify it?

dvt-plan-review {"driver":"codex"}

dvt-mvp {"version": 1, "core": ["phase-1"], "outcome": "One isolated multi-head batch returns computed rows despite a divergent claim.", "requirement": "C1", "command": "uv run pytest -q tests/test_pyrel_derivations.py::test_first_query --tb=short", "expected": "1 passed", "checkpoint": "One isolated multi-head batch returns computed rows despite a divergent claim."}

## 11. Owner-approved runtime amendment · December 17, 2026

[Round six F2](reviews/close-r6/FINDINGS.md) identified a discrepancy between the tested pair and the historical qualification target. The owner approved the private adapter pin change in the request authorizing the next #29 repair. This supersedes “Pin PyRel 1.30.1 with DuckDB 1.5.5.” and the direction to start with that pair in section 3. The [original gate](../001-plan-gate.md) covers plan SHA-256 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91. Prior evidence and missed deadlines stay attached to their actual versions. The original panel did not review the amendment.

The [phase 6 gate](phase-6-gate.md) records the revised digest. Recheck both installed distributions and historical-pair refusal. Rerun the native matrix, resource bounds, focused checks and two-scale measurements on the candidate. Require an independent phase review and a new four-review close decision before qualification. The tutorial pair, release status and private registration policy are unchanged.
