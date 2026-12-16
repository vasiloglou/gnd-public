# Constraints and remaining rule kinds

Draft r1 · December 15, 2026 · 3 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). Review has not run because no panel was selected for this planning request. Owner rulings pending. `auto=false`.

Extend the same engine selection and conformance process to constraints first, then to operation rules. Deliver marked support for real verdicts and an exhaustive account of remaining gaps.

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Preserve registered constraint family hooks, effective-view semantics, vacuity and refusal ordering. A computed extension is never a conformance verdict. No inference about occurrence admission from standing obligations.

## 1. Scope, sources and authority

[Issue #443](https://github.com/vasiloglou/gnd-public/issues/443) · Framework proposal against `a0c606c2`. An experiment-claim census cannot establish runtime equivalence or speed. Section 4 maps the requested and inherited obligations to tests. Ask 4. The [DuckDB close](../../duckdb-rule-checking/007-milestone-close.md) records an unbound table where native and database verdicts differ. The [compiled obligations sweep](../../compiled-snapshot-obligations/004-milestone-close.md) retains explicit opt-in, unchecked uncertainty and a separate occurrence-admission owner. These boundaries constrain the comparison domain.

## 2. Proposed contract

Add tagged request/result variants for constraints, compiled snapshot obligations and dynamic rules to the same backend interface. Reuse binding, version, resource and disclosure checks. Each variant declares required data, coverage and evidence. Compare equivalent inputs with the corresponding Python check or transition, including stable rule reference, modality, outcome, reason, visibility and any promised witnesses. Include aggregate exit only for complete runs with like scope. Partial selections cannot assert success of the whole model.

Map every registered family through `FAMILIES`, including unimplemented or opaque kinds. Keep physical input rows for uniqueness. Resolve applicable rosters, dependency coverage, claims versus computed views, scope, vacuity and uncertainty through the existing policy. A capable checker can report unchecked for missing evidence. An unsupported translation must refuse without fabricating a verdict.

Start with direct DuckDB uniqueness, mandatory and subset. Add a derived-input constraint using the appropriate Python effective view. Require a guarded rule comparison on at least one capable external backend. Then implement one standing compiled subset and one old/new comparison over a supplied transition on an external engine. Agree on the ordered states and operation identity before evaluating the rule. Python continues to own state construction. Classify remaining operation predicates, textual rules and other schema variants by supported shape, explicit refusal or a separately owned follow-up.

## 3. Dependencies and artifact homes

C1 needs [the contract](../../derivation-backends/notes/derivation-backends-plan.md) and [DuckDB](../../duckdb-derivations/notes/duckdb-derivations-plan.md). C3 needs the final support decisions from [PyRel](../../pyrel-derivations/notes/pyrel-derivations-plan.md) and [Soufflé](../../souffle-derivations/notes/souffle-derivations-plan.md). Use `check.constraint_families`, `check.duckdb`, `model.operation_obligations` and `semantics.transitions` under `src/gnd/`. Family-specific adapters stay below shared policy and outside the evidence registry.

Component IDs below or in §4 are search leads checked against source. The project has a live `dev/components/` index despite the older skip instruction. Its review flagged 95 descriptions older than their code. Ontology admission is advisory with source scope and exclusions missing. No ownership transfer is implied.

## 4. Obligations and phase ownership

Phases are sequential within this plan. Each row owns its named criterion and the corresponding verification in §9.

| Phase | Source and observed baseline | Proposed deliverable and exit criterion |
|---|---|---|
| 1 · Agree on constraints | #443 Ask 4. `constraint_families.FAMILIES`, `duckdb_check._queries` and [DB3](../../duckdb-rule-checking/006-phase-DB3.md) identify supported shapes and mismatches. | **C1** Inventory every family and construct paired population/database fixtures. Differentially compare the current common subset, reject incomplete equivalence claims and detect a dropped family. |
| 2 · Execute constraints | #443 Ask 4, [report interpretation](../../python-snapshot-evaluation/009-milestone-close.md) and existing guarded PyRel checks. | **C2** Implement tagged execution on the common interface for the three direct families, at least one derived relation and a guarded rule. Demonstrate fail, pass, warning, vacuous, unchecked and distinct unsupported outcomes. |
| 3 · Cover remaining vocabulary | #443 Ask 4 and [CS2](../../compiled-snapshot-obligations/003-phase-CS2.md). | **C3** Deliver the two operation examples, a machine-checked inventory across engines and a runnable mixed example. Record every unresolved kind with refusal, owner and next decision. No silent omission. |

## 5. Documentation and compatibility

C1 owns reference and comparison definitions. C2 owns the capability and API tables. C3 owns the rule-kind guide, redacted example, installation check and release note. Preserve existing reports, legacy checker API, transition defaults and branch identities. Update packaged guidance only through the normal source and inventory workflow.

## 6. Risks and controls

A set conversion can erase duplicate violations. A missing roster can produce a false pass. A final-state-only comparison can miss an intermediate violation. Construct pairs differing in just that dimension. Do not infer a shared reason where the two public formats expose different evidence. Restrict admission to a declared equivalent projection.

## 7. Out of scope

Changing operation semantics, execution of effects by a foreign engine, expanding occurrence admission, backend-generated proofs or claims of universal coverage. Gaps beyond the initial fragments require explicit owner disposition before treating the entire issue as resolved.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase) for every phase and close. This plan and its first spec need separate decisions. Pin the plan path and SHA-256 in a numbered plan-gate record only after ruling. No previous delegation applies.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Compare repeated rows, empty scope, incomplete table binding, incomplete roster, warning modality and joint subset keys. Require the recorded non-equivalence to stay outside supported pairs. Keep native API and database reports unchanged. |
| C2 | Test a derived role used by a constraint, claimed and computed rows that differ, a guarded antecedent with a missing witness, opaque input and customer disclosure. Validate mixed outcomes and no manufactured report-wide success. |
| C3 | Check compiled mode off/on, cell-limit exhaustion, a two-step transition that fails only at the intermediate state, wrong operation or step and missing pre-state. Fail coverage checks for an added family or removed refusal. Run qualified external cases separately and preserve all unsupported cells. |

Use the following focused selection from phase 1 onward, extending the proposed first module with the subsequent phase controls. Add the affected and guard checks in the series protocol. Expect exit 0 and retain counts. The command alone cannot prove performance or native execution.

`uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py --tb=short`

Close requires C1–C3, the evidence and separate ruling in §8, and a recorded answer to **Which rule kinds have equivalent outcomes on each engine and who owns the remaining gaps?** The following selection is for installed native progression if adopted.

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which rule kinds have equivalent outcomes on each engine and who owns the remaining gaps?"],"requirements":{"exit":"uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py --tb=short","lint":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Open owner decisions

1. Accept the three direct families plus a derived and a guarded example as the initial constraint release, or require broader support first?
2. Approve the two operation examples and explicit gap ledger as the first remaining-vocabulary increment? Full coverage would need additional sized work after the inventory.
