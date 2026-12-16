# Derivations through verified Soufflé programs

Review draft r2 · December 16, 2026 · 2 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). Plan and spec rulings pending under auto=true. See [intake](auto-intake.md).

Expose verified Soufflé compilation and execution through the same query contract. Retain the existing proof and bundle boundaries and quantify which real input sizes fit.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Bind the executed program and facts to the validated snapshot. Preserve token encoding, refusal precedence and exact signed bounds. Never return an unverified native prefix.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. Ask 1–3. [Integer filter close](../../souffle-integer-filters/005-milestone-close.md) already establishes a bounded working example, including parity with recursion and negation. Reuse that path and retain the unresolved membership, explicit projection and reference wording boundaries. Its run is historical.

## 2. Proposed contract

Compile the selected components to `program.dl` and typed `.facts` files. Map generated symbols back to original head IDs and role order. Initially use a whole-model bundle only when the requested union already covers all structured heads. Otherwise require an explicitly agreed projection rule in C2 or refuse. A query may not quietly strip an unsupported constraint from an existing export. Preserve the model, population and projection identities in private execution metadata.

Require covered set joins, stratified negation, positive recursive closure, grouped count and bounded Integer comparisons. Reuse the Integer filter range proof for add, sub, neg and abs at every intermediate, including the signed minimum. No sorting numeric tokens lexically. Refuse general Decimal and Rational arithmetic, unsupported aggregate combinations and membership unless a later proof is admitted. Keep base assertions and computed heads separate. Validate every returned relation, role, token, row and output bound. Use a private directory and the existing explicit verification and executable checks. Remove artifacts on failure and success.

The current [limits](../../../../src/gnd/export/souffle_types.py) include 10 MiB per document, 100,000 input rows, 400,000 cells and 30 native seconds. The reported population exceeds two limits before any execution. Increasing the Python loader limit cannot change them. Measure selected closures and serialization overhead. Keep an over-limit closure refused. Record the need for a separately budgeted large-input profile if projection is insufficient.

### Integration after #27

Use the typed Plan, ordered components, full source clauses, selected base relations and current private capability checks from [the common contract](../../derivation-backends/004-milestone-close.md). Keep the adapter in src/gnd/derivation_backend_souffle.py beside the existing registry module. Reuse shared selection, disclosure and refusal precedence. Preserve exact name and type identity and refuse unsupported combinations without Python fallback. Keep Ossie as interchange. Its current formula subset cannot express the required grouped count and negation.

Preserve the existing signed profile and input ceilings. Keep the shared five-second request deadline inside the thirty-second native ceiling. Test the entire bundle first. In C2 separately bind a dependency-closed projection to the source and reject dropping a guarded constraint. No change to historical bundle digests.

Freeze version, source digests, supported case IDs and refusal reasons before execution. Compare private typed rows and public outcomes to the independent hand answers and Python. Demonstrate the two-sample count despite three proof paths, one shared value and a count-two filter. Require zero unexpected skips, missing cases or discrepancies. Report unsupported features separately. Retain the reserved public name until qualification. Serialize shared edits and rerun affected checks on the integrated bytes.

## 3. Dependencies and artifact homes

Requires the [backend contract](../../derivation-backends/notes/derivation-backends-plan.md). Reuse `export.souffle_lowering`, `export.souffle_bundle` and `export.souffle_runtime` under `src/gnd/export/`. First candidate is the previously exercised 64-bit Soufflé 2.5. Keep [the digest compatibility trigger](../../../open-questions.md#oq-v72-p1-artifact-copies) before named caller changes.

Component IDs below or in §4 are search leads checked against source. The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Bridge verified results | #443 Ask 1. [SF2](../../souffle-integer-filters/003-phase-SF2.md) and `souffle_runtime.run_souffle` already return extensions. | **C1** Run a complete supported closure, compare native typed rows, verify bundle identity and cleanup, and reject substitutions, oversized input and unsupported terms. |
| 2 · Select and qualify | #443 Ask 2–3 and Why. [SF1](../../souffle-integer-filters/002-phase-SF1.md) covers signed Integer guards and work limits. | **C2** Define and verify a query-specific projection preserving dependencies, origin, bindings and refusal policy. Qualify the core, recursion and bounded Integer filters. Publish coverage, actual fit and costs, with unsupported shapes refused. |

## 5. Documentation and compatibility

C1 owns adapter and compatibility tests. C2 owns capability and limits tables, example, raw artifact warning and native installation smoke. Coordinate reference wording with the export maintainer if editing the guide. Leave existing public bundle schemas, witness rules, CLI, supported profiles and verifier semantics stable.

## 6. Risks and controls

Projection can change coverage, primitive resolution and admission. Check the original model first, separately bind projected inputs and compare against unprojected Python results. Preserve verifiable source ordinals. Avoid comparing two programs derived from the same faulty fixture without hand-labelled rows. Keep work exhaustion distinct from unsupported operands.

## 7. Out of scope

Automatic increases in bundle ceilings, new proof support, weakening verification, silent constraint skipping, approximate numbers and a guarantee that 620k facts fit.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Test a verified export and a rehashed altered program, unknown symbol, wrong token type, missing executable, timeout, output overflow, default disclosure and raw denial. Compare unchanged legacy bytes and preserve 2/3/4 unsupported, invalid and resource distinctions at the export boundary. |
| C2 | Use an irrelevant oversized relation and a required oversized relation, negated and domain edges, complete and incomplete coverage, recursion, 2999/3000 ms, numeric 2 versus 10, both signed endpoints and one-over. Record bytes, rows, cells, emission visits, startup, verification, execution and decode times. Report fitting and refused counts across the whole benchmark. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short`

Close requires C1–C2, the evidence and separate ruling in §8, and a recorded answer to **How much of the workload fits the verified limits and what happens beyond them?** The following selection is for installed native progression if adopted.

dvt-close {"phases":["phase-1","phase-2"],"questions":["How much of the workload fits the verified limits and what happens beyond them?"],"requirements":{"exit":"uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short","lint":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Open owner decisions

1. Authorize design of an explicit query-only projection while keeping the exporter's guarded constraint refusals? Without it, selective use remains restricted.
2. Keep the current resource ceiling until the measured closure sizes are available, or require a new verified large-input profile for this milestone?

dvt-plan-review {"driver":"codex"}

dvt-mvp {"version": 1, "core": ["phase-1"], "outcome": "Execute a full verified bundle and reject a substituted program even after rehashing.", "requirement": "C1", "command": "uv run pytest -q tests/test_souffle_derivations.py::test_first_query --tb=short", "expected": "1 passed", "checkpoint": "Execute a full verified bundle and reject a substituted program even after rehashing."}
