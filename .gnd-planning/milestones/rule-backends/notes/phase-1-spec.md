# Phase 1 · Compare constraint outcomes on equivalent snapshots

Blocked draft · r1 · Requires the shared tagged request contract and qualified direct DuckDB adapter. No implementation authorized.

## 2. Provenance

[Plan r1](rule-backends-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. No earlier phase, review opinion or decision in this milestone. Use [DB3](../../duckdb-rule-checking/006-phase-DB3.md) and its [close](../../duckdb-rule-checking/007-milestone-close.md) for the repeated-row and uncovered-table distinctions.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Keep all families visible, compare the three current direct families and detect non-equivalent inputs. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Refuse malformed fixture descriptions, unknown roles and incompatible reports. Preserve the native input-failure status.
- **Bound the algorithm** — Bound the inventory walk, projected data, generated comparison cases and reported examples. Use an explicit timeout for a fan-out case.
- **Validation order** — Check binding and comparable scope before reasoning about verdicts. Preserve native vacuity and unchecked precedence.
- **One policy walk** — Enumerate the keys of FAMILIES and compare with a separately authored expectation. No second production dispatcher.
- **One normative home** — The comparison contract owns field mapping. Keep native checker and database report definitions in their own homes.
- **Measure contested choices** — Run one unbound table versus an explicitly covered empty relation and one repeated-row versus deduplicated relation.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

Every registered family has a decision, each supported shape matches the corresponding native outcome on identical inputs, and a known incompatible scope cannot be recorded as matched. Pytest exits 0.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Family roster | `constraint families`, `snapshot obligations` → `check.constraint_families`, `model.operation_obligations`. | Reuse the live registry and distinguish eligible operation obligations from families. |
| Input and verdict pairing | `database binding`, `duckdb` → `check.duckdb`. Inspect tests/test_duckdb_backend_parity.py and tests/test_duckdb_bindings.py. | Adapt existing paired fixtures. Retain base-row multiplicity. |
| Remaining vocabulary | `dynamic rules`, `snapshot obligations` → `semantics.transitions`, `model.operation_obligations`. | Record explicit follow-ups. No implicit occurrence admission. |

Propose `tests/support/rule_backend_cases.py` (130–200 lines) with `materialize_pair(case, *, root)`, `compare_verdicts(native, external, *, scope)` and `check_inventory(inventory, *, families)`. Place the fixture ledger in `tests/fixtures/rule_backends/`. Each row binds its case ID, registered family, supported shape, backend, role and roster projections, coverage, modality, input digests, comparison fields and expected disposition. Freeze the literal record schema against the common contract before approval.

Build synthetic ordered physical rows once, then independently read back both the population and database to verify the same multiset, types and roster. Call existing `api.check` and `api.check_duckdb`. Compare stable references, family, modality and verdict for every in-scope constraint, plus supported reason and projected evidence. Compare an exit code only when both APIs evaluate the same complete scope. Record native-only detail separately. Distinguish unaligned snapshots, unsupported shapes and mismatches. Private identifiers and examples cannot reach redacted evidence.

Inventory each engine column independently. Each unsupported cell carries its limitation and owner. Add a check for an unknown family, duplicate cell or gap. The later phase owns widening and running the common interface.

## 7. Decisions

All rows are open. The first reading is proposed.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Require identical physical facts and coverage before qualifying a case. | A set comparison erases duplicate violations. Treating missing tables as empty changes mandatory participation. |
| D2 | Agree on the shared observable fields with reasons where meaningful. | Whole-report equality includes different schemas and digests. Verdict-only comparison can hide wrong reference, modality or scope. |

## 8. Tests and verification selection

Add `tests/test_rule_backends.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Use all three current direct shapes. Exercise repeated identical facts, compound subset keys, empty scope, a missing role obligation, deontic warning and alethic failure. Compare both projected and withheld examples.
2. Run an incomplete roster and the recorded missing-table example. Assert an unchecked result stays distinguishable from a definite native verdict on a materialized population. Do not count that pair in successful comparisons.
3. Remove a family and duplicate another. Change the modality of one row, swap subset keys, drop duplicate physical rows and change the binding. Each mutation must fail either pairing or evaluation.
4. Measure a proposed 10,000-row fixture under a 30 s database deadline, cap witness examples at 0, 1 and 100 and require deterministic prefixes. Keep timing and result collection separate.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_rule_backends.py tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Use the already configured local DuckDB dependency for existing tests. Additional selected real-backend runs depend on the upstream matrix and commands. Revisit on any roster, view, report, projection or runtime change. No codegen, optional native or provider claim in C1.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

Adding new constraint families, implementing operation comparisons, modifying report fields, default transition behavior or any production dispatcher.

## 10. Size

Estimate zero runtime lines, 130–200 helper lines and 140–220 tests plus the inventory. Record actual source and test deltas separately.

## 11. Approval instrument

Propose corpus-first with a separate expected verdict table and a README naming only cases and inputs. Bind the actual roster, comparison field list and fixture hashes after the predecessor gates. Resolve every open row and any requested spec review at the separate gate after plan review and approval. Confirm driver, commands and slow selection then. Require private capture with live and completed checks, independent diff and refactoring reviews and a numbered phase record under the [series gates](../../prepared-derivations/README.md#gates-for-every-phase).
