# Review: duckdb-derivations phase 1 packet

## Scope and method

Packet-only review: `diff.patch` plus the gate, spec, docs, three source files, the new test module, fixture/inventory files. No test-run output, logs, or engine transcripts are in the packet, so **nothing could be executed**; all runtime claims below are hand-traces with predicted outcomes. Files not in the packet (see Limits) could not be inspected even where the diff depends on them.

## What I verified (by reading / hand-tracing)

**Adapter — `src/gnd/derivation_backend_duckdb.py`**

- Load path (lines 76–127): one `CREATE TABLE` + one `executemany` per covered, typed base relation; derived names skipped (93–95); unsupported-role/uncovered relations silently have no table, and any later reference refuses `unsupported-feature` (141–144) — this gives the covered-empty vs. uncovered distinction the spec requires. Per-cell validation before any narrowing conversion (`_cell`, 18–25, exact `type() is` checks, bool≠int, int64 bounds, NUL excluded). Any failure closes the connection before re-raising (125–127).
- Row bound at load: cumulative `loaded_rows` checked per row against `MAX_INTERMEDIATE_ROWS` (116–117).
- SQL generation (146–245): generated identifiers only (`t{i}`, `c{i}`, `a{i}`, `n{i}`, `d{i}`); all constants parameterized; strings compared under `COLLATE "binary"`; per-clause variable map with type checking; negation = correlated `NOT EXISTS` per atom, fresh variables in negation refused (177–178); `where` restricted to Integer variables/int64 constants (209–217); head must cover exactly the head roles and projection follows `head_roles` order (typed row identity).
- **Parameter ordering** (241–244): hand-traced three shapes — constants in body+projection (the `quote` clause), constants only in projection, variables only — the projection-first reorder matches SQL textual placeholder order in each case, and `count_parameters` matches the WHERE-only count SQL. A negate-constant + where-constant + projection-constant combination also traces consistently (parameters are appended in the same order predicates are emitted).
- Execution (247–304): `max_rows` strictly `type is int`, 0..10,000 (no LIMIT injection); per-clause `COUNT(*) ... LIMIT 100001` pre-check with cumulative work bound (264–270); `UNION` + `SELECT DISTINCT` (covers single-clause DISTINCT too); `LIMIT max_rows+1` sentinel; returned-cells cap per head and cumulative post-check; per-row output validation → `malformed-result`. The sentinel row is deliberately returned inside `produced` and the caller's `len(rows) > remaining` check produces `output-limit` (confirmed by the `max_rows=0` test's logic); sentinel counted in `used_cells` — noted, by design.
- Failure semantics: any refusal in `run` propagates; the worker closes the whole session, which satisfies "drop temporary objects or explicitly close the session".

**Worker — `src/gnd/derivation_backend_process.py`**

- Fixed, value-free reason allowlist `_WORKER_REFUSALS` (17–20); unknown reasons collapse to `execution-failure` at every send site (138–139, 165–166); 8 MiB streamed payload cap switching to `resource-limit` (`_send_payload`); errors carry no values, paths, or SQL (disclosure boundary).
- `SnapshotSession` (182–276): lazy spawn on first request; deadline covers startup + send + receive + validate (five-second total per docs; constant values not in packet); any `BackendRefused`/exception invalidates and closes; reap ladder join→terminate→kill inside the cleanup window; "close" handshake skipped when invalid (still reaped). Startup failure leaves no half-open pipe (writer closed in `finally`).
- One-shot `_worker` behavior change: refusal pass-through widened from {execution-failure, close-failure, resource-limit} to the full allowlist — covered by `test_one_shot_worker_preserves_safe_refusal`; other adapters' consumers are outside the packet, so cross-adapter regression is unverified.

**Wiring — `src/gnd/prepared_derivations.py`**

- `run_backend` (28–42): new params are keyword-only with defaults (backward compatible); non-session path unchanged. Session created only for adapters with `snapshot_session` (46–67); `close()` closes the session before clearing state (82–95); classification/disclosure (`values_allowed`, `_head_status`) runs before the backend call, so the duckdb path inherits per-call disclosure unchanged.

**Tests vs. frozen C1 cases** — hand-checked all fixture expectations (binary string semantics, DISTINCT/UNION, anti-join, swap projection, filter) and they are arithmetically correct; load counters (7 rows / 2 batches) match the fixture; reserved names, missing dependency, uncovered, aggregate, recursive, wide Integer, NULL cell, wrong column count, bounded fan-out (317² > 100,000), settings, isolation, second-snapshot, hung compile are all present. Inventory line numbers for the new module (44/49/56/72) match the actual file.

## Findings

- **DD-P1-01 · Medium · frozen C1.4 variation "timeout after the first chunk" is not tested.** `tests/test_duckdb_derivations.py::test_hung_compile_is_reaped_and_session_invalidated` hangs in `_compile_clause` (`src/gnd/derivation_backend_duckdb.py:146`) **before any chunk, row, or derived table exists**. §11 freezes "every listed variation." Legal discriminating input: a `_Session` subclass that sleeps only while compiling the **second** component (first component's `d*` table already inserted), or sleeps inside the row fetch. Predicted outcome: `timeout`, session invalidated, worker reaped, partial `d*` state discarded with the connection — but no test proves cleanup after partial state. Also, with `deadline=0.4` the test cannot distinguish startup timeout from compile timeout (same asserted reason), weakening the control.
- **DD-P1-02 · Medium · Boolean has zero coverage despite being in the supported fragment.** `_TYPES` (`derivation_backend_duckdb.py:9`) admits `Boolean`; §6 requires round-trip checks for String, Boolean, and Integer. No fixture relation, bind, projection, or load/output validation test uses a Boolean cell (all tests are String/Integer). Legal input: relation roles `(("on","Boolean"),)`, rows `((True,),(False,))`, clause binding `on="$f"`, head `{"on":"$f"}`; predicted `[[False],[True]]`-shaped complete rows with bool-typed cells — unverified.
- **DD-P1-03 · Low · untested refusal branches.** Fresh variable in a negate atom (177–178); String/Boolean variable in `where` (209–211); non-int `where` constant including `True` (213–217); NUL-containing string constant (`_cell` line 20); empty-bind negation producing `WHERE TRUE` (197); constant inside a negate atom (parameter order through NOT EXISTS). Predicted: `unsupported-feature` for the refusals; correct rows for constant-in-negate. No test exercises any of them.
- **DD-P1-04 · Low · `where` operator coverage is one of six.** Only `>` is exercised (`test_integer_filter_and_result_shape_controls`); `=`, `!=`, `<`, `<=`, `>=` and constant-on-left (`{"left": 1, "operator": "<", "right": "$score"}`) are untested. The code is symmetric; predicted correct.
- **DD-P1-05 · Low · public-path gaps.** Only `output-limit` is exercised through `prepare_derivations`; a refusal envelope (`status: "refused"`, reason from the worker) is untested for duckdb, and nothing in this file asserts the public `duckdb` name stays unregistered/reserved by default (the test monkeypatches `_REGISTERED`, assuming it). Relies on tests outside the packet.
- **DD-P1-06 · Low/robustness (style absent a legal plan) · duplicate-head components.** `reset()` (135–139) would `del self.roles[name]` twice → `KeyError`, and `produced[head]` would be silently overwritten (301) if two components shared a head. Reachability depends on `build_plan` (not in packet); no breaking legal input demonstrated, so labeled per the standing rule.
- **DD-P1-07 · Info · weak reap/clean-close assertions.** The hung test asserts `worker._process is None` (a field reset in `close()`), not OS-level reaping; C1.3's "clean close" has no explicit worker-exit assertion.
- **DD-P1-08 · Info · test-only version fittings.** `COLLATE "binary"` acceptance and the `current_setting` rendering `"0 bytes"` are DuckDB-1.5.5-specific assertions; unverifiable without the engine.

## Standing check: code fitted to its examples

No regex/split/index over structured text exists in the diff; SQL identifiers are generated, constants parameterized, and reserved relation/head names (`select`, `from`) are tested. Matchers tried statically: `_variable` with `"$x"`, `"$"`, `"$100"`, `"a"` (a `$`-prefixed string *constant* is unrepresentable — divergence only if upstream treats such strings as constants; no evidence, style note); `_cell` with `"a\x00b"` (predicted conservative `unsupported-feature`, not wrong rows); the COLLATE suffix (String-only, correct); the projection-first parameter reorder (traced on four shapes, all consistent). No standing-rule finding with a breaking legal input.

## Limits — could not check

- **No execution evidence in the packet**: no pytest output; all native-lane claims (settings assertions, `COLLATE "binary"`, spawn pickling of `_TypedRelation`/test classes, `test_first_query` in the default lane, `derivation_oracle` marker registration) unverified.
- `src/gnd/derivation_backends.py` text is absent despite being a gate input: `validate_output` semantics (incl. duplicate-row rejection and sentinel tolerance), `MAX_INTERMEDIATE_ROWS`/`MAX_RETURNED_CELLS`/`MAX_OUTPUT_BYTES`/`DEADLINE_SECONDS`/`CLEANUP_SECONDS` values, `Clause`/`Component`/`Plan` definitions, `resolve`/reserved-name behavior, and the 256-head/1,024-clause preflight budgets.
- `_TypedRelation`, `_pair`, `api.prepare_derivations` internals; scaffold digest `3cda952a…` and predecessor sha `abb94606…`; dynamic-successor totals 9993/12372; whether `build_plan` can emit duplicate-head components.
- Cross-adapter regressions from the widened `_WORKER_REFUSALS` pass-through (other adapters' suites not in packet).

## Assessment

The implementation is structurally sound and the hand-checkable expected rows are correct, but the phase gate freezes every C1 variation and this packet omits a faithful "timeout after the first chunk" control and any Boolean round-trip, with several smaller negative controls untested and no execution evidence supplied.

VERDICT: CHANGES_REQUESTED