# Phase 1 · Run a verified Soufflé bundle

Blocked draft · r1 · Requires shared snapshot bindings, corpus and authorization for a real 64-bit Soufflé run. No implementation authorized.

## 2. Provenance

[Plan r1](souffle-derivations-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. No earlier phase, review opinion or decision in this milestone. [SF2](../../souffle-integer-filters/003-phase-SF2.md) and the [close sweep](../../souffle-integer-filters/005-milestone-close.md) establish the supported filter fragment and the work-limit precedence exception.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Reuse verified programs and facts with unchanged public bundles and no accidental proof claim. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Validate all returned symbols, primitive tags, roles and tokens. Reject hostile bundle contents, changed bytes and malformed output.
- **Bound the algorithm** — Keep the current document, row, cell, emission, native time and volume bounds. Exercise both compilation and child limits.
- **Validation order** — Preserve the admission and verification order in the exporter. A work-limit refusal can precede an unsupported operand. Never run an invalid bundle.
- **One policy walk** — Use one symbol table for every selected head and the existing token decoder.
- **One normative home** — The existing export contract owns bundle bytes. The capability table owns the private adapter mapping.
- **Measure contested choices** — Compare the original and projected identities, legacy bundle bytes, CLI newline and manually expected filter rows before any digest caller change.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

One fully selected model compiles to a verified bundle and runs in the actual tool. Every selected row matches Python. Invalid bundles and missing runtime yield no results. Both test selections exit 0 when available and authorized.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Program and facts | `souffle`, `render_souffle` → `export.souffle_lowering`, `export.souffle_bundle`. | Reuse render, private bundle writing and verification without widening limits. |
| Execution and output | `bounded process`, `souffle` → `export.souffle_runtime`, `infra.bounded_process`. | Keep the existing Soufflé-specific verified process path and decoding. Add only the validated bridge. |
| Integer expressions | `stratified`, `render_souffle` and source search of `souffle_integer.py`. | Reuse IntegerFilters, including signed range and expansion controls. |

Propose private `src/gnd/derivation_backends/souffle.py` (120–210 lines), with `prepare_bundle(snapshot, plan, *, limits)` and `execute_bundle(bundle, *, executable, limits)`. Types and snapshot byte retention await the common contract. Require the full validated input identity and complete selected head roster. Reject any projection in this phase. Do not reopen mutable source paths after preparation.

Preserve exact input bytes and format in the private snapshot or refuse if a faithful binding is unavailable. Reuse `render_souffle`, `write_souffle_bundle` in an exclusive private directory and `run_souffle`, whose prepare step verifies before invoking a resolved tool. Bind the verified bytes to the original prepared input as well as the manifest. Check version and width through the selected runner. Use the existing bounded decoder, checking duplicates before any set normalization if required by the shared protocol. For admissible output map symbols, head and primitive tags back through the checked role table. Reject any missing or unexpected relation, token or column. No worker output or raw file is part of the public response.

Retain existing unsupported, malformed and exhausted distinctions. Keep verified extension evidence at assurance none. Require cleanup after all exits. No edit to the named digest or display callers is planned. If needed, first characterize bytes and newline under OQ-V72-P1-ARTIFACT-COPIES.

## 7. Decisions

All rows are open. The first reading is proposed.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Require a complete selected model for the first bridge. | Projection at entry would require deciding how every retained constraint, reference and unused relation is bound. |
| D2 | Keep the export limits and signed Integer profile. | A different limit set changes bundle eligibility and verification, requiring its own evidence. |

## 8. Tests and verification selection

Add `tests/test_souffle_derivations.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Replay the Integer filter fixture and direct comparison, including 2999 versus 3000, with independently expected rows. Include a covered empty head, join, count, positive cycle and stratified negation.
2. Substitute a different valid bundle and a rehashed edited program. Test wrong role, unknown relation, invented or duplicate token row, malformed output and an over-limit file. No partial response or public raw paths.
3. Pin unsupported membership, guarded disjunction, unproved signed arithmetic, absent or wrong-width tool, timeout and competing 35/36-visit failures. Assert invocation count zero where refusal precedes execution.
4. Use lowered limits and real output growth. Compare unchanged bundle inventory and CLI bytes, test customer and raw policy, and check private directory removal after success and failure.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Proposed native run `uv run pytest -q -m derivation_oracle tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py --tb=short` → 0, no skipped required cases. Final executable selection is unresolved. Requalify for tool, platform, bundle, decoder, fixture or limit changes.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

Projecting a subset of the model, widening ceilings, new filters, witness/constraint support or registration as a qualified backend.

## 10. Size

Estimate 120–210 adapter lines, 170–260 tests and up to 40 lines in existing validation seams. Record actual source and test deltas separately.

## 11. Approval instrument

Propose corpus-first with bundle mutations under `tests/fixtures/derivation_backends/souffle/`, expected results separate. The actual corpus and projection-independent input binding require the common contract. Resolve every open row and any requested spec review at the separate gate after plan review and approval. Confirm driver, commands and slow selection then. Require private capture with live and completed checks, independent diff and refactoring reviews and a numbered phase record under the [series gates](../../prepared-derivations/README.md#gates-for-every-phase).
