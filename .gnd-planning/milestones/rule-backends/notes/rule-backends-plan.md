# Integrate existing constraint and operation-rule backends

Draft r2 · December 18, 2026 · 3 phases · [Series](../../prepared-derivations/README.md) · [First spec](phase-1-spec.md). The owner delegated `auto=true` for milestone #31 and directed reuse of existing constraint implementations. Plan and phase reviews and separate recorded rulings remain pending. Base `4418c42f494b82bba110c226d2f2ba18eaffe13d`.

Extend the [public prepared derivation API](../../../../docs/reference/python-api.md#reusing-one-validated-pair-for-derivations) with explicitly selected constraint and operation-rule requests. Reuse the existing Python, DuckDB and PyRel rule evaluators and their native semantics. Build only the adaptation, admission, reporting and execution seams that are missing. Where a compatible existing implementation or a faithful translation cannot be proved, refuse the request and retain a specific gap.

The first useful result is a caller selecting DuckDB when preparing a model and population and requesting the verdict of a covered uniqueness constraint using its stable reference. The public result must agree with the Python checker on a passing and a violating fixture and carry the same rule identity and modality. Timebox the first implementation turn to one hour after the plan and spec gates. Check the demonstration before widening the supported scope.

dvt-mvp {"version":1,"outcome":"Read a selected constraint verdict from one prepared snapshot using the existing DuckDB checker","core":["phase-1"],"requirement":"C1","command":"uv run pytest -q tests/test_rule_backends.py::test_public_duckdb_constraint_result_matches_reference --tb=short","expected":"Passing and violating typed cases return the same stable reference, modality and verdict as GND Python; unsupported or unaligned inputs refuse","checkpoint":"first focused run"}

## 0. Binding design rules

Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md) and [development agreements](../../../../AGENTS.md). Use ModelIndex with explicit primitive policy, established parsers and shared policy walks. Preserve identity aliases, branch evidence, layer direction and zero new allowances. [Structured derivation semantics](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types) and [disclosure](../../../../docs/reference/disclosure.md) retain their own authority. Keep family hooks, effective-view semantics, multiplicity, vacuity and refusal order. No duplicate implementation of already supported rules. A computed extension alone does not establish a conformance verdict.

## 1. Scope, sources and authority

The original [#443](https://github.com/vasiloglou/gnd-public/issues/443) backend work is closed following [PR #457](https://github.com/vasiloglou/gnd-public/pull/457) and its [public API integration record](../../derivation-backends/notes/public-integration-443.md). The owner explicitly left constraints and operation rules to #31, then requested the reuse-first revision. Existing exports and direct checker APIs remain supported. Earlier benchmark and review evidence stays bound to its original revisions.

| Existing capability | Source and evidence | Decision |
|---|---|---|
| Python reference constraint verdicts | `gnd.checker.check`, `gnd.constraint_families.FAMILIES`, existing effective-view and disclosure paths | Reuse the authoritative checker and family registry. |
| DuckDB database constraints | `gnd.api.check_duckdb`, `gnd.duckdb_check._queries`, `_evaluate`, [DB3 close](../../duckdb-rule-checking/007-milestone-close.md) | Adapt the existing internal uniqueness, mandatory and top-level subset evaluator to compatible prepared snapshots. Preserve physical rows and explicit roster coverage. No new SQL constraint compiler. |
| PyRel constraints | `gnd.export.pyrel_runtime.PyrelOracle`, `evaluate_document`, `report_document`; `gnd.export.pyrel_rules.render` and `render_report`; [rule support](../../../../docs/runtimes/pyrel.md) | Reuse the structured evaluator and established generated rules. Verify actual support for the qualified isolated runtime. Expose structured outcomes from existing evaluation, with narrow adapters where needed. No second constraint compiler or parsing printed reports. |
| PyRel operation rules | `gnd.export.pyrel_rules._plan_checks`, `_compiled_checks`, existing plan and snapshot fixtures; [compiled obligations close](../../compiled-snapshot-obligations/004-milestone-close.md) | Reuse step and standing-obligation checks over explicitly bound ordered states. Python owns transition semantics and state construction. |
| Soufflé | [Derivation bridge](../../../../docs/reference/souffle-derivations.md) | Preserve derivation support. The current bridge supplies relations, not constraint verdicts. Mark unsupported constraint/operation requests explicitly; no new Datalog constraint compiler in this milestone. |

The existing PyRel constraint and operation tutorials use relationalai 1.30.1 with DuckDB 1.5.5. The prepared derivation API qualifies an isolated 2.5.0 / 1.5.6 pair. Reuse the existing rule implementations and prove execution and equivalence on the admitted pair before enabling a common API path. Keep legacy runtime and standalone report contracts intact. A version mismatch or unproved fragment refuses.

## 2. Proposed common API contract

Use the already public prepared snapshot and the explicit `backend` / `backend_runtime` options. Expose a constraint-specific request, proposed as `snapshot.check_constraints_result(constraint_refs=[...], max_examples=..., unredacted=False)`, and a convenience `check_constraints` that raises the existing safe backend refusal when a selected translation cannot be proved. Keep `evaluate` and `evaluate_result` as derivation calls with their existing behavior. The shared envelope carries backend, request kind, status, reason and ordered verdicts. Each completed verdict identifies the constraint reference, family, modality, outcome, meaningful stable reason and any admitted projected examples. Do not report aggregate model success for a selection. Bind the exact signature and field schema at the phase gate.

Treat `pass`, `fail`, `warning`, `vacuous` and `unchecked` according to the authoritative checker. An engine unable to execute a selected shape returns a distinct safe refusal with no fabricated verdict. A request containing an unsupported selected constraint can be refused as a whole; the caller can separately select qualified constraints. Preserve claims versus computed rows, coverage and explicit rosters, physical multiplicity, disclosure, typed values, reference and input identities. Compare witnesses only on an explicitly equivalent projection. Do not convert missing coverage to verified absence.

Reuse the existing runtime selection, bounded execution and refusal protocol. Preserve direct physical-database checking, independently generated PyRel programs and their current report schemas. Distinguish the lower shared evaluation seams from entry-layer integration; retain existing layer map with zero new allowances. Use tagged operations/standing-obligation results for the existing qualified PyRel step checks after phase 2. GND remains the source of ordered state and operation identity; validate any supplied transition against that identity before native execution.

## 3. Dependencies and artifact homes

C1 uses the public derivation integration and the existing DuckDB check implementation. C2 uses the existing PyRel constraint oracle and generated-rule runtime, with the qualified runtime details from [PyRel close](../../pyrel-derivations/008-milestone-close.md). C3 uses the existing PyRel generated-plan and compiled-obligation paths and the approved [CS2](../../compiled-snapshot-obligations/003-phase-CS2.md) behavior.

Search the project component catalog for `check.constraint_families`, `check.duckdb`, `check.prepared_derivations`, `export.pyrel_rules`, `export.pyrel_runtime`, `model.operation_obligations` and `semantics.transitions`. Confirm exact code and test homes before edits. The existing component scope is advisory; strict catalog, layer and query guards remain required. Existing native evaluators own the family logic. The common adapter owns request selection, capability admission, data binding and safe result normalization. Store the machine-readable capability inventory once and cross-check it against the live registry. Keep tests and fixture data synthetic.

## 4. Obligations and phase ownership

Keep the original three stable phase IDs in sequence.

| Phase | Reuse | Deliverable and exit criterion |
|---|---|---|
| 1 · DuckDB and reference interface | `checker.check`, `FAMILIES`, `duckdb_check._queries` and `_evaluate`, existing binding/parity fixtures | **C1** Establish the explicit prepared constraint request and shared result contract. Integrate the existing three direct DuckDB families and Python reference over verified equivalent inputs. Inventory all existing family/engine shapes; exercise coverage, duplicate rows, modality, vacuity and unsupported selection. Preserve the direct checker API. |
| 2 · PyRel integration | Existing PyRel constraint oracle, generated rules and structured evaluation/report seams | **C2** Reuse native constraint execution for each proved supported PyRel shape; compare representative passing/violating cases for every admitted family, including a derived-input and guarded case. Verify exact runtime identity, refusal handling and disclosure. Keep an explicit supported/refused inventory for every family on all engines. Adapt only demonstrated interface or compatibility gaps. |
| 3 · Operation-rule integration | Existing PyRel `_plan_checks` and `_compiled_checks`, GND transition/compiled-obligation machinery and their parity fixtures | **C3** Expose qualified precondition/old-new and standing compiled subset outcomes through shared selection and normalized results. Reuse existing evaluation logic on ordered GND-authored states; preserve transition defaults, refusal and occurrence boundary. Complete the capability inventory and runnable mixed example. Record remaining limitations with owners. |

dvt-obligation {"id":"C1","producer":"phase-1","consumer":"phase-1"}
dvt-obligation {"id":"C2","producer":"phase-2","consumer":"phase-2"}
dvt-obligation {"id":"C3","producer":"phase-3","consumer":"phase-3"}

## 5. Documentation and compatibility

C1 owns the common request/result shape and public example, direct DuckDB compatibility and reference comparator. C2 owns PyRel runtime and support decisions by shape, with links to existing rule documentation and tests. C3 owns the operation-rule guide, final machine-readable capability inventory and mixed example. Preserve standalone exports, direct database checking, existing report fields, legacy transition defaults and branch identities. Keep the public derivation API and prior qualification evidence unchanged.

## 6. Risks and controls

A set conversion can erase duplicate violations; missing roster coverage can yield an incorrect pass. Require equality of typed physical rows and required scope before comparison. A successful standalone exporter example does not establish compatibility of a different runtime or all shapes. A textual report is not a machine-readable interface; normalize the existing structured results or expose their existing internal values. Validate the criterion for every advertised family, including incompleteness and refusal. A final-state-only comparison can miss an intermediate violation. Bind operation identity, step and prior state explicitly. Redaction must cover every witness and diagnostic. A failed or unsupported translation yields a safe exception or a structured empty refusal before reporting a verdict.

## 7. Out of scope

A second compiler/evaluator for existing constraint or operation families, broad new Soufflé constraint translation, arbitrary widening of supported shapes, changing operation semantics, foreign effect execution, expanding occurrence admission, certification or claims of universal coverage. Route genuinely missing functionality to a named future work item unless a bounded compatibility repair is necessary to complete the admitted API.

## 8. Execution, approval and review

Use the [series protocol](../../prepared-derivations/README.md#gates-for-every-phase). The December 18 owner instruction delegates `auto=true` for #31, including reuse-first plan/spec/close rulings after their verification. The revised draft is not the recorded plan gate. Record separate exact-digest rulings after the required independent review evidence. Confirm the external action and capture budget once for this scope and reuse its limits across phases. Use focused checks on beast-3 for runtime work. No broad historical suite, certification or release is selected. PR merge and publication retain owner authorization.

## 9. Verification and closure

| Criterion | Required observation and affected consumers |
|---|---|
| C1 | Public prepared Python and DuckDB calls agree for supported uniqueness, mandatory and subset cases. Reuse existing paired fixtures. Exercise repeated physical rows, empty scope, incomplete table and roster coverage, warning modality and multi-role subset keys. Refuse unaligned inputs and unsupported selections. Re-run legacy direct DuckDB check controls. |
| C2 | Use the existing PyRel constraint family/guarded/derivation fixtures, native oracle and generated program output controls. Verify the isolated runtime versions. For every advertised family compare independent passing and violating cases on equivalent scope; preserve vacuous, unchecked and unsupported reasons. Exercise claimed versus computed derived rows, a missing guarded witness, opaque input and customer redaction. Do not infer an engine's verdict solely from the reference. |
| C3 | Reuse PyRel plan and compiled-obligation fixtures: compiled mode off/on, cell limit, two-step intermediate violation, wrong operation or step and missing pre-state. Confirm qualified native comparisons and explicit refusal for remaining cells. Fail inventory tests for an added family or missing/duplicated decision. |

Focused exit command (new module and established consumers):

`uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_pyrel_rules.py tests/test_pyrel_rules_families.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_rules_plans.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py --tb=short`

Run affected selection, strict components, layer/query/disclosure guards and lint per the series protocol. The native PyRel oracle lanes are separately selected on beast-3 using the pinned isolated runtime and existing fixtures. Do not claim runtime support based on default compiler-only tests.

Close requires C1–C3, evidence and separate recorded ruling in §8, and the question **Which existing rule kinds have equivalent outcomes on each engine and who owns the remaining gaps?**

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which existing rule kinds have equivalent outcomes on each engine and who owns the remaining gaps?"],"requirements":{"exit":"uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_pyrel_rules.py tests/test_pyrel_rules_families.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_rules_plans.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py --tb=short","lint":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 10. Decisions

The owner instructed reuse of existing constraint implementations and common API integration, with `auto=true`. Adopt the first useful DuckDB/Python request as the core and advance to the existing broader PyRel support and operation checks only after the preceding proof. Soufflé unsupported constraint and operation cells remain explicit. Actual runtime compatibility and comparable fields must be derived from the existing implementation and measured fixtures; unsupported or unproven translations remain refused. Record the final plan ruling after the required review.
