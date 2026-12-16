# Phase 1 · An independent relation comparison

Revision 2 under 001. See the separate phase decision.

## 2. Provenance

[Plan r3](derivation-backends-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. No earlier phase, review opinion or decision in this milestone. Use the [existing parity corpus](../../../../tests/test_public_derivation_parity_corpus.py), typed constants and [numeric close](../../exact-numeric-aggregates/007-milestone-close.md) as sources for cases. Historical assertions retain their own byte identity.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Detect incorrect rows, stale evidence and false equivalence before admitting an engine. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Reject malformed case inventories and observations, unknown keys, duplicate IDs and non-finite scalars with bounded input errors.
- **Bound the algorithm** — Limit generated graph size, cases, stored cells and per-case execution. Time the comparator on doubled row sets and include a wide key.
- **Validation order** — Check input and revision identity, case and head roster, status and role metadata before comparing typed row sets.
- **One policy walk** — One comparison function covers every backend and reports missing, extra and differing results.
- **One normative home** — Use the ORM++ reference for values and the new corpus README for comparison rules. Keep golden answers outside that README.
- **Measure contested choices** — Fail a deliberately wrong Boolean/numeric identity and a Decimal/string collision even when plain Python equality succeeds.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

Full-dispatch results match the hand-labelled supported cases and the prepared Python selection under the agreed projection. An intentionally deleted head or changed type fails the comparator. Pytest exits 0 only when every control behaves as labelled.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Reference observations | `exact_extension_envelope`, `derivation parity` → `semantics.extensions`. Source search finds `_evaluate_derivations_dispatch` and the independent parity tests. | Reuse dispatch on validated inputs. The exact-only envelope alone misses legacy and opaque paths. |
| Types and operators | `exact numbers`, `membership` → `infra.exact_numbers`, `model.scalar_terms`. | Reuse existing cases. Keep the test identity implementation independent of production. |
| Case decisions | `backend`, `derivation parity` and source search in `tests/support/public_parity_disposition.py`. | Adapt freshness checks in a new test helper. Historical allowed discrepancies cannot count as matches. |

Proposed `tests/support/derivation_backend_cases.py` (180–260 lines) with `observe_reference(model, population, *, fact_types)`, `compare_case(expected, observed, *, identity)` and `summarize(cases, results)`. Inputs are test-owned records. The first function runs a fresh validated full dispatch, never the selective implementation. Keep raw oracle output, projected expectation and actual projection distinct. For uncovered inputs derive the expected disclosure/status from the public rule, not from rows alone.

In `tests/fixtures/derivation_backends/`, make case IDs independent of ordering. Separate model, population, request, expected result and per-engine support decision. For each result record case ID, backend, runtime identity, source and input digests, ordered head IDs, status, reason, ordered roles with primitive tags and canonical typed tuples. Reject duplicate returned rows before set comparison. Unsupported cases require their precise reason. Keep both original rows and projected results synthetic only. Use a manifest with SHA-256 over input bytes, including the empty case. Freeze the literal schema, canonical producer and corpus count when the upstream envelope is approved. No production wire change.

Use at least one positive and one distinguishing counterexample per feature in plan §2, plus joins combined with negation and aggregation. Reuse immutable public fixtures by reference where valid. Do not import the optional native test programs during default collection.

## 7. Decisions

D1 and D2 are submitted together.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Require typed set equality, exact reason and complete roster. | Row count or rendered JSON equality can accept incorrect bindings or reject harmless row order. |
| D2 | Require a separate supported/refused decision per version and case. | A single engine-wide success number hides absent executions. |

## 8. Tests and verification selection

Add `tests/test_derivation_backend.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Compare declared role order with swapped columns, shuffled rows, duplicate outputs, missing versus empty heads, Boolean versus one, integer versus equivalent binary numeric identity, Decimal versus text and 1/3 versus rounded output.
2. Use equal-value distinct samples and repeated proof paths, zero-domain count, one failing term among two groups, positive recursion, an unavailable input, opaque and semiderived cases. Inspect the exact reason and absence of leaked values.
3. Change each of input digest, interpreter version, evaluator, backend and case ID alone. Delete and duplicate one case while keeping totals fixed. Mismatches, unexpected refusal, skipped engine and simulated execution must fail qualification.
4. With a proposed 30 s comparator-only bound for 5,000 and 10,000 distinct rows, show complete comparison, reject an extra last row and disclose measured work. Freeze the final budget before running.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Additionally run `uv run pytest -q tests/test_public_pyrel_derivation_isolation.py --tb=short` → 0 for test-oracle isolation. Revisit on disclosure or test-helper changes. Real engine comparison commands belong to their own milestones.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

Registering any engine, changing evaluator results, adding production codecs or writing historical receipts.

## 10. Size

Estimate zero runtime lines, 180–260 helper lines, 150–240 tests plus the separately counted fixtures. Record actual source and test deltas separately.

## 11. Approval instrument

Use the 18 cases and literal schemas in tests/fixtures/derivation_backends. The decision pins manifest, instructions and answers. Capture the actual selective relations before projection and compare against fresh dispatch and hand controls. Check source identities against independently recorded digests. Count invalid intake separately. Bound generated cases at 64, with at most 64 fact types and 10,000 rows per ordinary relation. Use a 30 s comparison budget per size including the wide control. Allow 120 seconds for the small corpus. No native execution. Run the plan MVP first. Estimate up to 1,200 lines of helpers and tests together to cover the independent materializer, mutations and summaries. Preserve the earlier estimate for comparison.
