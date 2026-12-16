# Prepared Python derivations

Revision 2 · December 15, 2026 · 4 phases · [Series](../README.md) · [First spec](phase-1-spec.md). [Plan review](reviews/plan-r1/FINDINGS.md) covers r1 with the driver declaration at a93ba742. The following repairs have no later review. See [delegation](auto-intake.md).

Validate one population once and answer many questions with the reference evaluator. Completion requires a bounded loader, an isolated snapshot, observable pruning of unrelated work and an end-to-end comparison against the current single-question workflow.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Preserve validation markers and require complete asserted coverage before relying on absence. No change to existing check reports or assurance decisions.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. The issue's Why section reports about 620,000 facts across 73 fact types, 35 MB JSON, 1.1 s model loading, 0.3 s bare JSON decoding, 11.3 s population loading and 13.3 s evaluation per question, roughly 12 minutes on eight processes for several hundred questions. These are reported observations. Bare decoding is a comparator inside loading. No reproduction, hardware match or millisecond target is assumed.

## 2. Proposed contract

Propose a context-managed `api.prepare_derivations(model, population, *, max_input_bytes=None)` for paths, loading both inputs privately. Initially support one validated model containing multiple structured heads. `snapshot.evaluate(*, fact_types, max_rows=1000, unredacted=False)` returns only requested extensions in request order. Follow the existing 1–64 distinct name and 0–10,000 total row contract. Split hundreds of questions into successive requests. Complete empty rows, protected results, limits and unavailability have distinct representations. No truncation, claim comparison or whole-model verdict. Close releases all resources. Reject concurrent use, use after close and unsupported reference contexts explicitly.

Keep private immutable data or equivalent exclusive ownership. Build the typed base once, retain physical multiplicity and coverage, never expose a mutable cache. Discard request-local intermediates on failure. Avoid repeated full population hashing by construction, never by weakening a public marker check. The first iteration needs no derived-result cache across calls. Preserve the broader dispatch semantics and measure setup costs separately. Take result limits and disclosure behavior from the [existing selection tests](../../../../tests/test_checked_extensions.py).

Compute the transitive union of dependencies from every clause, including negated and aggregate-domain atoms. Include whole strongly connected components (SCCs) in dependency order. Asserted leaves alone cannot identify the intermediate heads to run. Reuse the existing legacy, exact and fixpoint logic, including global dispatch selection. Compare against fresh full dispatch on the identical model. Treat inaccessible or ambiguous inputs conservatively. Preserve reasons without returning bindings. Document any wider validation performed before pruning.

### Decisions after plan review (r1)

Accept only str or text PathLike paths. Reject live objects before opening either file. Only population reads use max_input_bytes (None selects C1 defaults). Keep the model cap. At open verify matches_validation_marker once and retain privately owned base relations. Add a relation-level calculation function in extensions.py using the model-wide choice of ordinary, exact or stratified calculator. Follow default full dispatch for opaque inputs, including filtering dependent heads. Count reads while replacing both files after opening. Test default, oversize and raised limits through prepare_derivations too.

Return a list of dicts with fact_type and status. Apply disclosure per request. In order, unknown or nonstructured heads are unavailable (reason unsupported-head), protected heads are protected, incomplete closure or uncovered leaves are unavailable (incomplete-coverage), then honor relation unavailability (copy its reason only), opaque or possible data (opaque-value) and missing relations (missing-relation). Above the remaining budget return output-limit without spending it. Only complete results include rows, possibly empty. Only unavailable results include reason. Derive expected reasons independently from full relations, affected opaque heads and coverage. Test an unclaimed computed head, uncovered leaf and exact term failure. Claim verdicts cannot supply availability.

## 3. Dependencies and artifact homes

No upstream milestone. Use `src/gnd/population.py`, `input_policy.py`, `api.py`, a private query service and `extensions.py`. Keep calculation below checker. The [snapshot close](../../python-snapshot-evaluation/009-milestone-close.md) fixes check semantics. The [IE6 sweep](../../incremental-evaluation/notes/IE6-close-question-sweep.md) reports slower elapsed session medians than receipts. The [assurance close](../../assurance-check-performance/006-milestone-close.md) retains producer checks. Neither session tuning nor assurance changes transfer here.

Component IDs below or in §4 are search leads checked against source. The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Bound inputs | #443 smaller ask 3. `model.population_loading` and `infra.input_policy` already share a decoder. [EP2 reader inventory](../../input-and-evidence-portability/notes/EP2-reader-inventory.md) preserves bounded reads. | **C1** Pass a caller bound through every population read and JSON decode. Keep 10 MiB default and 256 MiB ceiling. Reject oversize with an accurate size error. |
| 2 · Prepare once | #443 smaller ask 1. `cli.api` EvaluationSession reuses work between checks. `check.calculation_scope` is ephemeral. | **C2** Open one private model and validated population. Prove exactly one load, structural validation and base preparation across repeated queries, including changes to source files after opening. Initially compute all heads per request. |
| 3 · Select dependencies | #443 smaller ask 2. `model.validation` provides labelled edges and strata. `semantics.extensions` has a selective stratified path. | **C3** Visit zero unrelated rule bodies and run a shared prerequisite once per batch except required recursive rounds. Return the same requested results as full evaluation. Exercise all dispatch modes. |
| 4 · Measure and document | #443 Why and [IE6 phase](../../incremental-evaluation/011-phase-IE6.md) distinguish counts from elapsed time. | **C4** Publish the reproducible comparison below and the caller example. Require lower median total time for a multi-question prepared run against the repeated-load control, at identical answers. If it misses, retain results and revisit the design. |

### C4 workload and measurement budget

Use a deterministic mix of 200 heads over the shared base. Propose 60 joins and projections, 40 anti-joins, 40 ordered filters, 30 aggregates, 20 exact arithmetic cases and 10 recursive queries. Count each question in one primary group. Include overlap, selective and nonselective joins, skew, empty answers and shared lower strata. Keep a common-core cohort for all engines, with independent expected answers and no case selection based on timings. Limit public answers to fit the same per-batch budget. Test overflow separately.

On a fixed host, including beast-3 for heavy work, preselect a stratified 20-question timing subset in the same proportions. Run 5 alternating paired repetitions at small scale and 3 on the large population. Compare repeated loading per question, full combined evaluation, prepared singletons and prepared batches on the same 20. Separately execute all 200 on the prepared and combined paths, and compare every result with its individually compiled reference at least once. The result of a 20-question comparison must never be labelled a measured 200-question baseline. At the reported 25 seconds per question, one cold reference sweep and 60 timed cold calls would take about 108 minutes on one worker. Propose a four-hour total limit for the large run. Stop and report missing evidence if exhausted. Freeze the seed, scale, hardware, concurrency, repetitions and resource budget before the first run. No tuning on the final comparison set.

### Comparison protocol (r1)

Time the fixed 20 first. Use one single-question model per cold call and a combined model with exactly the same questions and prerequisites for each other arm. Cold and full combined use load_model, load_population, typed base construction, full relation calculation and bounded projection per model. Prepared arms open prepare_derivations once per repetition and call evaluate individually or in batches. Include setup, projection and teardown. Exclude constraints and claim comparisons throughout. Use full dispatch separately for parity. Pass 64 MiB explicitly for large populations in all arms and the runnable example. Freeze maximum join fanout and recursion depth. Budget 260 cold calls and all combined and prepared calls under one four-hour deadline. Exhaustion leaves C4 pending even if timings succeed.

## 5. Documentation and compatibility

C1 owns the Python loader contract and preserves other readers. C2–C3 own the Python and disclosure inventories. C4 owns the runnable batch example, performance table, release note and install smoke. Keep `check_with_extensions`, worker, session, references, CLI and existing receipts unchanged. No new skill or visual asset is needed.

## 6. Risks and controls

A privately loaded caller model avoids a stale validation stamp. Verify edits to nested outputs cannot affect later answers. Include a legal unrelated branch with costly work, a covered empty input and an uncovered one. A fast path that returns fewer answers fails. Serialized questions may have conflicting head names, implicit model references or different schemas. Compare individual and combined models before timing.

## 7. Out of scope

Sharing mutable snapshots, persistent caches, unvalidated rule injection, rebinding arbitrary models, changing CLI defaults, adding external engines or replacing the checker.

## 8. Execution, approval and review

Use the [series protocol](../README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Exercise the path and bytes APIs at N and N+1 for both syntaxes, actual JSON above 10 MiB and invalid bounds. Run RF7, loader, Ossie and API consumers. |
| C2 | Count real validation and preparation calls across at least 100 requests, run a second snapshot with different data, close twice and exercise busy, error and reopened states. Verify disclosure and snapshot behavior. |
| C3 | Use a diamond, multi-clause alternative, negated derived head, domain count, recursive cycle, empty relation, opaque data and an unrelated branch. Instrument rule visits and compare selected rows and reasons with full dispatch plus existing output policy. Mutate the plan to drop an edge and require a failure. |
| C4 | Run §4 C4 at small scale and about 620k base rows across 73 types. Record byte count, fanout and mix. Verify all 200 answers at both scales, including prepared batches of up to 64. Require the C4 timing criterion on the fixed 20 at both scales. Show wall time, peak RSS, per-stage medians, p95 query latency, setup, counts and refusals. Compare equal process counts, separately label any eight-process run. Preserve seeds, hashes, tools and raw samples. No downstream claim without the reporter's workload. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short`

Close requires C1–C4, the evidence and separate ruling in §8, and a recorded answer to **Which workloads fit one validated model and what speed did they achieve?** The following selection is for installed native progression if adopted.

dvt-close {"phases":["phase-1","phase-2","phase-3","phase-4"],"questions":["Which workloads fit one validated model and what speed did they achieve?"],"requirements":{"exit":"uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short","lint":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Decisions for the plan gate

1. Accept one model with many questions first, or require independently compiled models on the first release? The latter needs a separate validation-equivalence design.
2. Accept the proposed row limits and strict coverage, or design a bounded streaming API now?
3. Approve the scale budget at C4 and the relative timing criterion, or set a stronger target before measurement?

dvt-plan-review {"driver":"codex"}

dvt-mvp {"version":1,"core":["phase-1"],"outcome":"Load 10485761 bytes of valid population JSON with an explicit bound and retain default refusal.","requirement":"C1","command":"uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short","expected":"1 passed","checkpoint":"Show default refusal, exact-bound success and default refusal again before C2."}
