# Phase 1 · A prepared SQL join and anti-join

Phase specification r2 · December 16, 2026 · [Plan decision](../001-plan-gate.md).

## 2. Provenance

[Plan r3](duckdb-derivations-plan.md) §§0–10 · December 15, 2026 · [#443](https://github.com/vasiloglou/gnd-public/issues/443) · source `a0c606c2`. Apply the plan ruling and panel dispositions. Use [DB3](../../duckdb-rule-checking/006-phase-DB3.md) for isolation and [the existing SQL oracle](../../../../tests/test_public_derivation_parity_corpus.py) for independent checks.

## 3. Obligations

| Source | Required result | Discharge |
|---|---|---|
| Plan §§1–4, §9 C1 | Run a multi-head SQL query twice on one load and keep database checks unchanged. | §§5–6 and the C1 cases in §8 |
| Plan §§0, 3, 5–7 | Preserve inherited consumers, ownership, limits and refusals | §§4, 6, 8–9 |
| Plan §§8–10 and [series gates](../../prepared-derivations/README.md#gates-for-every-phase) | Resolve decisions and prerequisites, bind the test selection, independent review, capture and record | §§7–8 and 11 |

## 4. Standing rules

- **Totality belongs to the function** — Validate the plan, typed base cells and engine result shape even when a driver supplies malformed rows. Refuse NULL, unsupported types and unexpected columns.
- **Bound the algorithm** — Apply separate load, compile, join, memory, deadline and result budgets. Time a fan-out query under a reduced deadline.
- **Validation order** — Validate request, scope and plan support before building SQL. Enforce coverage before anti-join and role/type checks before publication.
- **One policy walk** — One variable binding map spans every occurrence, including repeated positions, constants, multiple clauses and negation.
- **One normative home** — Put supported SQL shapes in the backend capability table. Retain the existing database binding contract independently.
- **Measure contested choices** — Compare the same two calls against Python and count actual table loads. Record cold startup separately.

Use the established readers and typed identities. Changes to product code require the component, import, identity, query and disclosure guards. Keep host data private and preserve the independent controls. Each new branch needs an input that distinguishes it from its nearest wrong implementation.

## 5. Goal

A real DuckDB session produces exactly the requested typed rows for a legal multi-clause join and correlated anti-join. No unsupported query publishes rows. Focused pytest and selected integration both exit 0.

## 6. Design

| Capability | Component searches and evidence | Decision |
|---|---|---|
| Tables and settings | `duckdb`, `database binding` → `check.duckdb`. Inspect `_open`, `_projection` and `_relations`. | Reuse compatible policy and positional typing. Create a private writable in-memory session for validated data. |
| Join and closure | `derivation_dependencies`, `stratified` → `model.validation`, `semantics.extensions`. | Consume the upstream plan. Implement SQL emission separately from tests. |
| Version and parity | `backend`, `derivation parity` and source search for `_duckdb_extensions` in tests. | Keep the test SQL independent. Reuse the new shared comparison and admission rules. |

Propose `src/gnd/derivation_backend_duckdb.py` (260–400 lines), with private `prepare(snapshot, *, limits)`, `compile_query(plan, *, limits)`, `execute(session, query, *, limits)` and `close(session)`. Reconcile names and types with milestone 2 before approval. No global connection, no eager optional import and no public enablement in this phase.

Start with the pinned local engine. Apply one thread, 256 MB memory, zero spill, disabled external access and auto extensions, five-second request deadline including fetch. Enforce an interrupt plus a bounded worker when the in-process driver cannot guarantee shutdown. Solve memory limits on transfer as well as inside the engine. Keep one bulk load per base relation per session. Use generated ordinal aliases exclusively, parameterized constants and physical input column types String, Boolean and signed 64-bit Integer. Require round-trip checks. Reject values outside that fragment before the first narrowing conversion.

For each admitted clause, collect equalities from every variable occurrence. Produce ordered role columns via projection over joins. Use binary comparison for strings, NOT EXISTS for each covered negative atom, and a set union over clauses. Apply DISTINCT to single-clause results too. For now allow simple Integer comparisons only, with no terms that can fail. Read at most the approved result budget plus a sentinel. Discard a failed request and drop its temporary objects. Prove subsequent requests are clean or explicitly close the session.

## 7. Decisions

All rows are open. The first reading is proposed.

| ID | Proposed ruling | Alternative and cost |
|---|---|---|
| D1 | Private memory tables and a new adapter. | Using an existing bound database would require distinct snapshot binding, type and provenance rules. |
| D2 | Keep numeric aggregation and recursion out of C1 registration. | Early public registration would violate the shared core until grouped count qualifies. |

## 8. Tests and verification selection

Add `tests/test_duckdb_derivations.py`. Each C1 case below must pass under pytest (exit 0), including the expected rejections. A wrong observation must fail the test. Demonstrate a red control before crediting a new comparator.

1. Run a role permutation, a repeated variable in two roles, a constant with a quote and newline, non-ASCII text, case-sensitive matches, repeated proof and second clause projecting the same row. Compare rows and role order.
2. Correlate absence on two variables. Vary one key and then coverage, including covered empty. Distinguish no match from unavailable. Include a grouped count, recursive rule and wide Integer as unsupported controls in this phase.
3. Query twice with overlapping closures. Count physical inserts, verify one load, no caller database writes, clean close and no state crossing a second snapshot. Ensure the test fails on a duplicate inserted result.
4. Inject missing dependency, timeout after the first chunk, a NULL cell and wrong column count. Run an actual bounded fan-out and a real engine settings check. Retain only fixed diagnostics.

### Selection ledger

| Obligation and disposition | Command and expected exit | Inputs, reason and invalidation |
|---|---|---|
| C1 and existing consumers · run | `uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py --tb=short` → 0 | New cases plus direct regressions. Rerun for changed source, fixtures, filters, dependencies or tools. |
| Impact · run | `uv run python scripts/test_affected.py` → 0 | Smoke and component tests. Recompute for a changed base, catalog or diff. |
| Structure · run | Issue 171 command in [project rules](../../../../.claude/skills/process-phase/references/project.md#test-and-gate-commands-process-phase-step-3-verification-selectionmd) → 0 | Use the complete published guard block for changes outside planning. Rerun on any implementation or inventory change. |
| Index and lint · run | `python3 scripts/components_index.py changed --base main --strict` and `uv run ruff check` → 0 | Refresh for base, source or configuration changes. Compare to untouched base if red. |
| Historical · cadence | `uv run pytest -q -m "evidence or census"` only when selected | No inherited historical, certification or native result. Reassess if pinned bytes or replay scope change. Main push owns the default suite. |

Native run selected. Use DuckDB 1.5.5 in the project venv. Run `uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short` with exit 0, at least one native execution and zero required skips. Requalify on tool, input, policy or implementation changes.

dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection for historical or census claims","reason":"Focused checks cover the changed runtime and consumers"}}

## 9. Out of scope

External database binding, modifying `check_duckdb`, production admission, arithmetic expressions, aggregates and recursion.

## 10. Size

Estimate 260–400 runtime lines, 180–280 tests and 20–35 inventory lines. Record actual source and test deltas separately.

## 11. Approval instrument

Adopt D1 and D2 and the complete r3 C1 obligations. The following controls supersede provisional choices in the draft. Use the private snapshot session and supported types in r3. The shared worker owner also handles deadline, caller limits and allowlisted worker refusals. Verify a hung compiler, load counts and separate snapshots. Repair the retained #27 close packet origin in the existing scaffold inventory without changing reviewed bytes.

Use the #27 Plan, typed relations and private registration only. Preserve the public reserved name. Freeze case groups C1.1 through C1.4 in §8 in order, including every listed variation. Use the #27 hand answers where applicable and independent literals for additional examples. Keep complete empty rows distinct from incomplete-coverage. Unsupported constructs yield unsupported-feature, excess work resource-limit, malformed results malformed-result and hung execution timeout. Keep existing distinct public refusal codes. Require the plan MVP test_first_query and separate native lane. All success cases must match roles and rows exactly without fallback.

Apply 256 heads, 1,024 clauses, 100,000 intermediate rows and returned cells each, 8 MiB encoded output, 1,000 default rows per head and five seconds total with one second cleanup. Preserve tighter engine ceilings. The default verification selection includes the current plan exit command. Apply the approved identical baseline and manual staged check for this phase. Shared files are serialized by the supervisor. Estimate up to 1,800 changed source and test lines for the lifecycle, protocol and fault controls. Record actual growth separately.
