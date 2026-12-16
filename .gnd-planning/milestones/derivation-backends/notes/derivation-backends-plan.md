# A common derivation backend and differential corpus

Decision text r3 · December 16, 2026 · 2 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). [Scope and review budget](auto-intake.md). The owner delegated local decisions with auto=true. See the numbered plan ruling for authority.

Make correctness a condition for adding an execution engine. Finish with a real Python adapter, an independently checked corpus and a public selection path that refuses an unqualified engine.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Python remains the default and reference. An explicit backend request must never silently rerun in Python or expose intermediate data.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. Ask 1–3. The issue describes a missing uniform entry point. There is already a test-only DuckDB evaluator, PyRel rule emission and a verified Soufflé runner. Neither exports nor legacy comparisons establish equivalence for the new service. Keep the [exact aggregate close](../../exact-numeric-aggregates/007-milestone-close.md) and [parity identity question](../../../open-questions.md#oq-v52-close-canonjson-1) intact.

## 2. Proposed contract

Extend preparation with a keyword-only `backend="python"` and an explicit local runtime configuration where needed. The closed registry names `python`, `duckdb`, `pyrel` and `souffle`. Reserve names separately from registering a qualified implementation. Reject unknown names. For a known missing runtime give a stable reason. Keep dependencies lazy. No dynamic plugin loading.

The service owns validated inputs, dependency closure, resource budgets, disclosure and result projection. For verified bundle execution the service must also retain bounded original bytes and format at intake, bound to the validated snapshot, without reopening a mutable path. Release this data on close. A backend receives typed base relations and an ordered plan of whole components with all clauses, role positions, primitive tags, bound variables, constants, negative atoms, domains, aggregate keys, ordered filters and head terms. Retain original IDs for diagnostics. Reuse GND's typed term trees. Do not parse rendered rules. The private lifecycle is prepare once, check capabilities for the requested closure, compile, execute, validate output and close on every exit. Register capability predicates per rule kind so later constraints can return verdicts separately.

Propose a result with backend identity, status, safe reason and extensions. Whole-request unsupported feature, resource refusal, missing runtime or execution failure returns no rows. Semantic unavailability is a per-head outcome with propagation to dependents. Complete empty, unavailable, protected and output-limit stay distinct. Never expose a partial relation, raw engine exception, executable path, binding or hidden count. Validate the request and disclosure first, then input binding, coverage, support, resources and execution. Check role arity, type, head roster, duplicates and output limits before projection. Preserve stricter existing exporter precedence inside each adapter.

### Admission matrix

Freeze the case list and expected fragment per engine **before** running it. Every engine must compute at least the shared core of covered String and bounded Integer joins, repeated variables, union and projection deduplication, closed-world negation, an Integer comparison and grouped count. Include empty and non-empty results. Require both atomic and composed cases, including the two-sample count from the series guide. Freeze a common set of individually demonstrated operations and legal compositions, keeping expanded numeric and recursive cases as separate features. Every syntax, type, limit and composition outside a proved envelope gets a specific refusal. No vacuous admission by refusing everything.

Compare requested head IDs, ordered roles and primitive metadata, complete typed row sets and semantic failure reasons. Ignore only row order within each relation. Compare unavailable reason and source relation privately, subject to the same disclosure policy. An unavailable Python result cannot be credited as a successful external computation. Preserve the reference's identity rules, including Boolean versus numeric, exact ratios and canonical Decimal and Rational. Compare results before and after public projection. Use hand-calculated examples to detect common errors. Require 100% exact matches among declared supported pairs, 100% correct negative controls, zero unexpected skips, errors or mismatches. Report planned, executed, matched, refused, missing, errored and mismatched counts by backend, version and feature, with explicit denominators. Keep resource tests separate. A failure blocks the affected feature until repaired and rerun. Reclassifying a case needs a scope ruling.

### Compatibility and evidence after milestone 26

[The Python close](../../prepared-derivations/006-milestone-close.md) and follow-up #450 establish the input boundary. Retain the source paths and population-only byte allowance. Default and explicit Python callers keep the ordered list from snapshot.evaluate. Add snapshot.evaluate_result with the same request options for a structured response containing backend, status, reason and extensions. Both methods use one execution path. A whole-request refusal yields no extensions, and the list method raises a documented exception carrying only the safe backend and reason. Unknown names fail before file I/O. The three unqualified names cannot execute even if their libraries are installed. Distinguish an unqualified adapter from a qualified adapter with no local runtime. Do not load an engine to test a reserved name.

Start with no external implementation and no claim for any external version. Retain original bytes only for an admitted backend that requires them. Do not reopen paths to obtain them. Exercise that intake with a test adapter. Keep the verified bundle format and actual execution in milestone 30. Validate private typed results before exposing any rows. Preserve the disclosure policy, including protected results under zero row budget, and the existing per-head output-limit behavior. Whole-request resource refusal covers internal execution bounds. Freeze scope, numeric budgets and deterministic exception precedence before C2 implementation. Check that a failed request cannot poison the next one or bypass close.

For C1 build a model with two sample IDs carrying the same value and three proofs, two reaching the same sample. Group on the subject and count distinct sample/value pairs. A filter for count two must keep the subject. Both a proof count of three and a distinct-value count of one must be detected. Compare the full reference and the prepared path to hand-labelled facts separately. Include a covered empty group and a missing-coverage control. Keep metadata for unavailable causes private. Freeze per-version case decisions before execution. A reserved engine has no admitted positives and cannot pass by returning refusals. Future milestones own live evidence for their versions.

### Required observations from review

At preparation, reject unknown names, then reserved names, then qualified adapters missing a runtime, before paths or disclosure. Test absent paths and discoverable DuckDB with an import trap. At evaluation keep existing request and disclosure validation. Classify unsupported heads, protected heads and incomplete coverage in that order. Only remaining closures participate in whole-request capability and resource checks. Test zero budget, exact aggregates and mixed opaque and semiderived requests through a spy. A successful envelope has status ok, null reason and the unchanged ordered evaluate items including rows on complete heads only. Test complete and limited together. A refused envelope has status refused, a safe code and an empty list.

Python retains current limits. For optional adapters supervise compile through execution, output validation and cleanup under a common deadline. Prove termination and reaping on a non-returning compile as well as partial execution. Limit private work before projection.

C1 captures selective typed relations before evaluate strips primitive tags. Mutate one tag without changing public rows. Count unstratifiable intake as an executed validation refusal before dispatch. A wrong refusal reason fails the frozen case. Keep the separate DuckDB corpus outside focused execution because it connects to the engine.

## 3. Dependencies and artifact homes

Requires [prepared derivations](../../prepared-derivations/notes/prepared-derivations-plan.md). Reuse `semantics.extensions` in `src/gnd/extensions.py`, `model.validation`, `model.scalar_terms`, `infra.exact_numbers` and `cli.api`. Keep the protocol, registry and Python adapter in checking beside prepared_derivations. Inject future adapters from entry. Check the layer map for upward imports. The optional external engine must stay out of the checker. Keep test oracles out of runtime imports.

Component IDs below or in §4 are search leads checked against source. The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Freeze the comparator | #443 Ask 2–3. [Parity tests](../../../../tests/test_public_derivation_parity_corpus.py) include private SQL, SCC and count oracles. [Aggregate tests](../../../../tests/test_public_v62_aggregate_optional.py) exercise all three external engines. | **C1** Build independent typed goldens and a differential driver. Verify fresh full Python dispatch, selective Python and the fixed cases agree. Reject deliberate data, status and provenance mutations. |
| 2 · Expose the contract | #443 Ask 1 and 4. The calculator argument in `extensions._evaluate_derivations_dispatch` does not cover every exact or opaque route. | **C2** Implement the shared lifecycle, Python backend, capability matrix, selection and closed failure contract. Prove no dispatch bypass, fallback, checker coupling or optional import. Reserve distinct rule kinds for later use. |

## 5. Documentation and compatibility

C1 owns corpus instructions and versioned coverage policy. C2 owns API, capability and disclosure tables, registry, optional-install guidance and Python-only package smoke. Preserve old receipts, checker result formats and CLI output. Link future engine documentation to this contract.

## 6. Risks and controls

Keep manually labelled cases separate from engine code. Verify the compared model and population digests, head set, adapter revision and runtime identity. A mismatched digest invalidates evidence even on equal output. Bound compile work, intermediate rows, execution time, returned cells and bytes independently. Pin numeric budgets at C2 before adding engines.

## 7. Out of scope

A replacement model grammar, cost-based selection, automatic fallback, certification, remote services or modifying historical oracle receipts.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Exercise all five aggregates, duplicate proofs, equal values under different over keys, domain zero, arithmetic width and division failure, recursion, unstratifiable input, negation with missing coverage, post-aggregate filters, opaque and semiderived inputs. Include exact limits and shuffled declarations. Verify materialized case IDs against the manifest. |
| C2 | Run through the Python public API with a spy backend, missing dependency and malformed result. Force unsupported features at a dependency, a timeout after partial work and a failure on close. Verify no Python fallback. Import and run a Python-only installed candidate under separately selected packaging controls. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short`

Close requires C1–C2, the evidence and separate ruling in §8, and a recorded answer to **Which cases and versions qualify an engine for each supported fragment?** The following selection is for installed native progression if adopted.

dvt-close {"phases":["phase-1","phase-2"],"questions":["Which cases and versions qualify an engine for each supported fragment?"],"requirements":{"exit":"uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short","lint":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Open owner decisions

1. Adopt whole-request refusal for unsupported closures, with semantic outcomes per head, or permit mixed execution? Mixed execution needs explicit provenance and a second parity design.
2. Approve the shared minimum and proof per combination, including rejection of older mismatched receipts as admission evidence?


dvt-plan-review {"driver":"codex"}

dvt-mvp {"version":1,"core":["phase-1"],"outcome":"Distinguish two distinct sample pairs from three proofs and one value.","requirement":"C1","command":"uv run pytest -q tests/test_derivation_backend.py::test_two_sample_count --tb=short","expected":"1 passed","checkpoint":"Show one surviving group with count two, reject one and three and prove fresh full and prepared agreement before C2."}
