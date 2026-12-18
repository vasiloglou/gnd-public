# Phase 1 · Integrate the existing DuckDB constraint checker

Approved r3 · December 18, 2026 · owner delegated auto=true for #31; plan reviewed and separately ruled; see [phase gate](phase-1-gate.md). Depends on the merged [public derivation API](../../derivation-backends/notes/public-integration-443.md), the existing direct DuckDB checker and exact snapshot/constraint identity. Existing phase ID retained.

## 2. Provenance

[Plan r2](rule-backends-plan.md) §§0–10, criterion C1 · base `4418c42f494b82bba110c226d2f2ba18eaffe13d` · owner instruction to reuse the existing constraint implementations and integrate the common API. [DB3](../../duckdb-rule-checking/006-phase-DB3.md) and its [close](../../duckdb-rule-checking/007-milestone-close.md) record existing direct families and important incomplete coverage and repeated-row boundaries. The [PyRel rule documentation](../../../../docs/runtimes/pyrel.md) and [compiled obligations close](../../compiled-snapshot-obligations/004-milestone-close.md) establish later integration sources.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §2, §4 C1, §9 | First public prepared constraint request with Python and existing DuckDB checker, observable verdict equivalence on supported shapes | §§5–6 and §8 |
| Plan §§1, 3, 5 | Reuse original checker implementation and legacy direct API; inventory existing Python, DuckDB, PyRel and Soufflé family shapes | §6 and §8 |
| Plan §§0, 6–7 | Keep physical rows, coverage, stable identities, disclosure, limits and refusal ordering | §§4, 6, 8–9 |
| Plan §8, [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Separate recorded spec ruling, measured driver, focused verification, independent review and phase record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Refuse invalid or unknown references, incompatible bindings and native/protocol errors without fabricating a verdict.
- **Bound the algorithm** — Bound selected references, physical inputs, native execution and returned examples. Preserve the existing DuckDB limits. Use an explicit deadline for the fan-out comparison.
- **Validation order** — Verify equivalent scope, typed physical rows and explicit roster coverage before qualifying a result. Preserve native vacuity and unchecked distinctions.
- **One policy walk** — Enumerate the live `FAMILIES` registry and independently confirm each family/engine inventory cell. Reuse its hooks and the actual checker.
- **One normative home** — The direct DuckDB evaluator owns its SQL; an entry adapter binds inputs and normalizes structured verdicts. The Python checker owns reference semantics. No duplicate constraint implementation.
- **Measure contested choices** — Compare missing binding versus covered empty relation and repeated physical rows versus deduplication. A result obtained on a changed multiset cannot qualify the translation.

## 5. Goal

A caller can open the existing prepared API with `backend="duckdb"` or `backend="python"` and call the proposed `snapshot.check_constraints_result(constraint_refs=[...])`. A returned verdict for a proved shape agrees with the Python checker in stable rule identity, family, modality, supported reason and outcome. The convenience method raises on refusal. Unsupported or unaligned requests reason safely and return no verdict. The first discriminating test is `tests/test_rule_backends.py::test_public_duckdb_constraint_result_matches_reference`.

## 6. Design

| Capability | Existing component and source | Decision |
|---|---|---|
| Public entry and prepared snapshots | `cli.api`, `check.prepared_derivations`; `src/gnd/api.py`, `prepared_derivations.py` | Adapt the existing explicit backend/runtime selection and private snapshot. Preserve derivation methods and signatures. |
| Python reference and families | `check.constraint_families`, `gnd.checker.check`, `FAMILIES`, ModelIndex | Reuse actual checker verdicts, stable references and projection policy on the validated snapshot. |
| DuckDB binding and execution | `check.duckdb`, `duckdb_check._relations`, `_queries`, `_evaluate`, `run` | Reuse the existing direct binding/evaluation logic. Factor a narrow in-memory entry or selected-scope parameter only if necessary, preserving existing database path behavior. No duplicate SQL. |
| Later adapters | `export.pyrel_rules`, `export.pyrel_runtime`, Soufflé bridge, `model.operation_obligations` | Inventory existing shape claims and runtime restrictions, defer actual PyRel execution to phase 2 and operation checks to phase 3. Confirm Soufflé unsupported verdict requests. |

The approved signature is `check_constraints_result(*, constraint_refs, max_examples=20, unredacted=False)` and `check_constraints` with the same keywords. Require one to 64 distinct nonempty string references (list or tuple); unknown references refuse; invalid argument shapes raise a safe `ValueError` or `TypeError`. `max_examples` is an integer 0–100, excluding booleans. `unredacted` is a boolean. The result is exactly `{"backend": <name>, "kind": "constraints", "status": "ok"|"refused", "reason": null|<closed value-free code>, "verdicts": [...]}` in input order. On refusal verdicts are empty. The convenience method returns the verdict list or raises existing `BackendRefused` with the same code. Each row has `constraint_ref`, `constraint_type`, `modality`, `verdict` and `reason_code` (null for decisive/vacuous results and the reference reason for qualified unchecked). Optional `examples`, `violation_count`, `truncated` are present only for an equivalent bounded, disclosed native/reference witness projection; no model-wide aggregate. Native divergence refuses the whole request. Reference results are obtained from `checker.check` and native results from the real existing evaluator. Validate the full reference selection before native work. For unsupported selected shapes return an empty refusal, preserving the convenience exception. Do not attach model-wide acceptance or exit code to a partial selection.

Reuse the loaded, validated population and model from the prepared snapshot. Retain the original validated Population and its model identity privately until close. Preserve `covers`, explicit `instances` (missing object key denotes empty roster in GND), physical row multiplicity and claimed/computed distinction. Do not reuse the derivation plan/session output decoder. Use the existing DuckDB interrupt/connection memory and work bounds or a dedicated bounded process seam and validate the structured rule envelope. Bind only covered tables, use exact native types, require complete contributing scope for mandatory, and refuse unsupported/direct-legacy divergences. Native 5-second deadline and 100,000 input cells, 100,000 returned cells and 8 MiB result bounds apply. Use the actual runtime version gate already in the prepared adapter. Never materialize from a deduplicated derivation set when that would discard repeated rows. If a source shape cannot be represented equivalently in the existing DuckDB checker, refuse before querying. Keep the adapter allocation and worker under the existing runtime/limit policies. Preserve the legacy `api.check_duckdb` report and `api.check` behavior.

Use existing `tests/test_duckdb_backend_parity.py`, `tests/test_duckdb_bindings.py` and their fixtures for paired relational comparisons. Extend only missing API/admission assertions in `tests/test_rule_backends.py`. The capability inventory under `tests/fixtures/rule_backends/` records all live family/engine cells and distinguishes implementation presence from proven common-API support. Reject missing or duplicate decisions. Record the existing PyRel native rule families and runtime pin as observed leads; no new PyRel implementation in this phase.

## 7. Decisions

| ID | Proposed ruling for delegated gate |
|---|---|
| D1 | Identical typed physical facts, coverage and necessary roster bind each qualified DuckDB comparison. Refuse unaligned inputs. |
| D2 | Compare stable identity, modality and actual verdict, with reason and examples only where the native and reference evidence are equivalent. |
| D3 | Use existing prepared backend selection and explicit constraint request methods. Preserve prior derivation and legacy direct check interfaces. |
| D4 | Reuse the DuckDB evaluator; limit runtime edits to selected-scope, binding, structured projection and supervision seams. |
| D5 | Keep a complete family/engine decision matrix; PyRel and operation integration proceed in their named later phases. |

## 8. Tests and verification selection

Use existing fixtures before adding new data. Run a red public-method or selected-verdict test before a qualified green result.

1. Public Python and DuckDB selection on a passing and a violating uniqueness case (first useful test), mandatory with explicit roster, and multi-role subset. Preserve stable identity and modality, including deontic warning and alethic fail.
2. Verify explicitly covered empty inputs, incomplete table/roster coverage, repeated identical physical rows and incompatible typed bindings. Refuse any pair whose scope or multiset differs from the Python reference. Preserve unsupported and unchecked distinctions.
3. Mutate a family/engine inventory cell, duplicate a cell, change modality, swap a role projection or drop repeated rows. Each control must fail pairing, validation or comparison.
4. Confirm per-call disclosure with withheld examples, row limits and stable witness prefixes at 0, 1 and 100 examples. Exercise the existing 10,000-row bounded database case without adding another constraint compiler. Verify public Python derivation and legacy direct DuckDB checks remain compatible.

| Obligation and disposition | Command and expected exit | Reason |
|---|---|---|
| First useful result | `uv run pytest -q tests/test_rule_backends.py::test_public_duckdb_constraint_result_matches_reference --tb=short` → 0 | Same selected typed verdict on equivalent passing and violating cases. |
| C1 and consumers | `uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_derivation_backend_api.py tests/test_public_api.py --tb=short` → 0 | API, checker, binding and compatibility controls. |
| Impacts | `uv run python scripts/test_affected.py` → 0 | Recompute from actual diff. |
| Structure | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Layer, disclosure, API and import consumers. |
| Index and lint | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` | Require zero new findings; compare any existing lint failure against the actual untouched phase base and record only an authorized exception. |
| Historical | `uv run pytest -q -m "evidence or census"` only when separately selected | No broad historical rerun or certification. |

Run focused project code and the native DuckDB 1.5.5 controls on beast-3. Bind selected tests and runtime version. Do not infer PyRel compatibility or Soufflé constraint coverage from a compiler-only result.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

A second SQL implementation of uniqueness, mandatory or subset; new constraint families; general PyRel, Soufflé or operation execution; report schema changes in legacy APIs; default transition changes.

## 10. Size

Prefer a small adapter and a selected-scope seam in the existing evaluator. Actual source/test deltas will be recorded. One measured first-result turn before expanding to the remaining two direct families.

## 11. Approval instrument

The separate [phase gate](phase-1-gate.md) binds the exact spec digest and approved result schema, input/projected evidence contract, case hashes, verification selection and delegated ruling. Require measured implementation capture, independent diff review, refactoring review and a numbered record. Mark every unresolved or unsupported shape explicitly. Keep the previous draft in Git history.
