# Phase 1 · Retrieve computed PyRel relations

Phase specification r2 · December 16, 2026 · [Plan decision](../001-plan-gate.md).

## 2. Provenance

[Plan r3](pyrel-derivations-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. Apply the plan ruling and panel dispositions. The [rule exporter](../../../../src/gnd/export/pyrel_rules.py) already emits definitions. [EP2](../../input-and-evidence-portability/notes/EP2-reader-inventory.md) identifies a separate generated application intake limitation.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Use computed PyRel relations as the answer source and validate the actual isolated worker result. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Bound worker input and output before decoding. Refuse malformed, extra or missing heads, untyped cells and non-finite values.
- **Bound the algorithm** — Cap generated program, transferred facts, returned cells, elapsed time and worker output separately. Test a hung child and a large emitted plan.
- **Validation order** — Check closure and types, interpreter identity, bounded staging, exit status and the entire envelope before returning rows.
- **One policy walk** — Use one model-to-PyRel name map and one ordered role projection for all supported heads.
- **One normative home** — The backend table owns service coverage. The exporter contract continues to own generated checkers.
- **Measure contested choices** — Run a case with an intentionally wrong claim. Compare selected computed rows with Python and the hand-labelled answer.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

One real PyRel worker returns two requested typed relations for a single staged population and detects invalid transport. Default and separately authorized native pytest selections exit 0.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Definitions and queries | `pyrel rules`, `pyrel runtime` → `export.pyrel_rules`, `export.pyrel_runtime`. Inspect `_derivations`, `_clause_lines` and `_derived_relation`. | Adapt structured definition generation and select every requested computed symbol directly. |
| Isolated process | `bounded process`, `pyrel runtime` → `infra.bounded_process`, `export.pyrel_runtime`. | Reuse the bounded runner and isolated interpreter pattern. Do not run a user-supplied program. |
| Independent controls | `derivation parity`, `backend` and source search of `tests/support/public_pyrel_derivation_isolation.py`. | Reuse the test-side isolation checks with the new fixture. No oracle imports into the service. |

Propose `src/gnd/derivation_backend_pyrel.py` (160–230 lines) with private `compile_projection(plan, *, limits)` and `execute_projection(program, snapshot, *, interpreter, limits)`. Adapt `src/gnd/export/pyrel_rules.py` (50–100 lines) for structured selection. Final types depend on the shared interface. Keep existing `render` reports stable. The current computed-result capture is conditional on head mode. Explicitly select ordinary derived heads as well as any admitted semiderived heads. Never read back violation prose.

Use local isolated Python, check distribution names relationalai and duckdb and versions inside the worker, then define staged typed inputs and emit only approved PyRel nodes. Preserve inert data as data, including model labels, readings and literals with line breaks. Share no model-specific ambient configuration. One invocation per batch. Require a bounded structured result bound to the request, containing version, runtime pair, head IDs, declared roles and typed rows. Pin literal fields and schema with the shared contract before approval. Reject duplicate keys, extra data, truncation and invalid type conversion. Proposed first ceilings of 30 s per batch and 10 MiB result bytes are subordinate to stricter common limits. Close the interpreter and discard temporary data on all exits.

If the emitted application runtime changes, repair the [open_app intake](../../../../src/gnd/export/pyrel_runtime.py) at its actual reader, add a bounded-read negative control and replay affected output contracts. Otherwise preserve the EP2 transfer with the export owner.

## 7. Decisions

All rows are open. The first reading is proposed.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Use one isolated process per batch initially. | A persistent worker may reduce setup but needs explicit reset and cross-snapshot isolation. |
| D2 | Use a private structured result independent of the human report. | Changing generated check output would break consumers and still fail to expose every inferred row. |

## 8. Tests and verification selection

Add `tests/test_pyrel_derivations.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Request two heads, including one lacking a claim and one with an incorrect claim. Observe actual computed results, empty results and order. Substitute claims for the computed relation and require red.
2. Vary names, labels, text containing punctuation, non-ASCII and line breaks. Check an Integer beyond exact binary float range, a Boolean and a refused unproved conversion. Change column order and supply an extra head.
3. Reject an unknown interpreter, failed import, wrong runtime version, duplicate key, stderr noise with a failed exit, partial JSON, timeout and excessive bytes. Assert cleanup, disclosure and zero fallback.
4. Time a doubled synthetic definition set under the phase cap. Run actual two-head staging in one invocation. Preserve legacy generated outputs or document and test every changed emitted-runtime byte contract.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Native run selected. Use tutorials/runtimes/.venv/bin/python -I with relationalai 1.30.1 and DuckDB 1.5.5. Run `uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short` with exit 0, at least one native execution and zero required skips. Requalify on tool, input, policy or implementation changes.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

Hosted enforcement, generic Python execution, LQP evaluation, complete numeric qualification and enabling the backend publicly.

## 10. Size

Estimate 210–330 runtime lines plus 180–280 tests. Re-estimate if the emitted application reader changes. Record actual source and test deltas separately.

## 11. Approval instrument

Adopt D1 and D2 and the complete r3 C1 obligations. The following controls supersede provisional choices in the draft. Use an isolated interpreter and deterministic local definitions. Bind request digest, exact version pair and ordered typed columns to a strict response. Preserve the generated application contract. Verify two launches on distinct inputs and preflight the work bound.

Use the #27 Plan, typed relations and private registration only. Preserve the public reserved name. Freeze case groups C1.1 through C1.4 in §8 in order, including every listed variation. Use the #27 hand answers where applicable and independent literals for additional examples. Keep complete empty rows distinct from incomplete-coverage. Unsupported constructs yield unsupported-feature, excess work resource-limit, malformed results malformed-result and hung execution timeout. Keep existing distinct public refusal codes. Require the plan MVP test_first_query and separate native lane. All success cases must match roles and rows exactly without fallback.

Apply 256 heads, 1,024 clauses, 100,000 intermediate rows and returned cells each, 8 MiB encoded output, 1,000 default rows per head and five seconds total with one second cleanup. Preserve tighter engine ceilings. The default verification selection includes the current plan exit command. Apply the approved identical baseline and manual staged check for this phase. Shared files are serialized by the supervisor. Estimate up to 1,800 changed source and test lines for the lifecycle, protocol and fault controls. Record actual growth separately.
