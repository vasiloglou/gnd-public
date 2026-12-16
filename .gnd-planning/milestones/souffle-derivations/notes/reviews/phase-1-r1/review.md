# Review: souffle-derivations phase 1 adapter (packet-only, static)

No execution environment is available; all "predicted" outcomes below are derived by reading the supplied code. Files not in the packet (notably `src/gnd/derivation_backends.py`, `src/gnd/terms.py`, `src/gnd/prepared_derivations.py`, `src/gnd/derivation_backend_process.py`, pytest config, fixture predecessors) could not be inspected.

## Findings

### SD-1 · Medium · Global Integer/Number width blow-up falsely refuses legal models
`src/gnd/derivation_backend_souffle.py:97–101` (`_work_bound`):

```python
if any(clause.rule.get("aggregate") for cs in head_clauses.values() for clause in cs):
    widths["Integer"] = MAX_INTERMEDIATE_ROWS
    widths["Number"] = MAX_INTERMEDIATE_ROWS
```

Once *any* aggregate exists, **every** non-count Integer/Number role of **every** head is costed at 100,000 (lines 113–119). Only roles equal to an aggregate's `as` term are skipped (106–116).

Discriminating legal input (extends the native test's own model, which is in-fragment — `souffle_runtime.extensions` explicitly propagates count columns "through relational copies/joins"): add a copy head `deg2(source, count) :- degree(source, $n)` (or any head projecting a base Integer column while an unrelated count exists). Predicted: `counts[deg2] = width(String) × 100,000 > 100,000` → `BackendRefused("souffle","resource-limit")` at prepare. Expected: execution succeeds with rows `{(A,2),(B,1),(C,1)}` (or a handful of rows) — actual work is single-digit. This violates §11's "complete eligible roster … All success cases must match roles and rows exactly" for a legal input class. Fail-safe direction, but a wrong refusal class for a supported model.

### SD-2 · Medium · Frozen C1.2 "wrong role" control is missing; role comparator untested
Spec §8 case 2 (frozen "including every listed variation" per §11) requires testing **wrong role**. No test drives a mismatch through `prepare_bundle`'s role comparator (`src/gnd/derivation_backend_souffle.py:~184–191`, `actual_roles != plan.roles[head]`) or `execute_bundle`'s per-cell primitive check (`:~247–252`). `tests/test_souffle_derivations.py` covers unknown relation (`extra=True`), invented token (`s:63`), duplicate row, column count, malformed token (`evil`), and wrong token type (`n:0:1` — caught in `decode`, not by the role table). A regression that compared only role *counts*, or deleted the check, would pass the suite. Add a case that mutates `symbols.json` role names/order (rehash the manifest) and asserts `malformed-result`.

### SD-3 · Low · Bridge-level resource branches never distinguished
`execute_bundle`'s returned-cells cap (`:~263–265`) and 8 MiB encoded-output cap (`:~277–279`), plus the `json.dumps` failure branch, are untested. The only output-limit test (`native_output_bytes=100`) trips the *engine* byte cap inside `command()`, not these branches, despite `docs/reference/souffle-derivations.md` claiming both checks. Constants are not limit parameters, so a test must monkeypatch them; per §4 "each new branch needs an input that distinguishes it."

### SD-4 · Low · Deadline/SIGTERM branches unexercised
- The post-verify deadline check (`execute_bundle`, `:~228–230`) can never fire in `test_deadline_at_4999_and_5000_milliseconds` — the first check (or success) always decides, so deleting it is undetectable.
- `_terminate` (`:35–38`) installed by `SouffleAdapter.compile` (`:301–305`) is never exercised; no test delivers SIGTERM to a worker. Cleanup-on-signal is claimed in the docstring and is unproven.

### SD-5 · Low · `_refusal` crashes on unlisted exit code; dead refusal branch
`_refusal` (`:55–59`) raises `KeyError` for any exit code outside `{2,3,4}` (e.g., a future `1`) — an unhandled exception instead of a value-free refusal. Also `if name not in counts: raise … "unsupported-feature"` (`:~134–135`) is unreachable: an unknown body relation KeyErrors earlier at `relation_roles[name]` (`:~90`). Both are robustness issues contingent on `build_plan` invariants I could not inspect.

### SD-6 · Low · Oracle tests hard-fail without `soufflé`; focused command runs the file unfiltered
`tests/test_souffle_derivations.py` (`test_native_integer_edge_and_empty_head`, `test_native_complete_join_cycle_count_and_negation`) use `assert tool` rather than skip — by design for the `-m derivation_oracle` lane (docs say so), but the §8 focused command (`uv run pytest -q tests/test_souffle_derivations.py …`, no `-m`) exits non-zero on any machine without Soufflé unless pytest config deselects the marker by default. Config is not in the packet; if there is no default exclusion, the "default CI has no native dependency" claim in `docs/reference/souffle-derivations.md:24–26` is false for the focused selection.

### SD-7 · Low · C1.4 "customer and raw policy" only half-covered
`test_prepared_public_rows_and_disclosure` tests only customer-mode refusal of `unredacted=True` (accepting either `ValueError` or `PermissionError`). There is no customer-mode *redacted success* through this backend and no raw-policy leg in this file, though §8 case 4 lists both.

### SD-8 · Info · Out-of-milestone scaffold exemption with unverifiable pin
`tests/test_development_scaffold.py:98–100` adds `derivation-backends/notes/close-delta.md` to `RETAINED_DOCUMENT_ORIGINS` (digest `3cda952a…`). Neither the file nor its hash is in the packet; the gate restricts changes to §6/§11 plus "tests, documentation and inventories," so this is plausibly inventory-adjacent but should be justified in the phase record. Note also the adapter is 321 lines vs. §6's "120–210 lines" — §10/§11 frame these as estimates requiring separately recorded actuals; the record is not in the packet.

## Branch probes with other legal inputs (incl. standing check matchers)

| Branch / matcher | Input tried (predicted) | Result |
|---|---|---|
| `_format` suffix map (`:62–68`) | `.yml` → yaml (ok); extension-less → `unsupported-feature` (plausibly correct); `.JSON` → `unsupported-feature` — reachability via prepared snapshot unknown | **Style** (no established legal breaking input; may duplicate an export-CLI suffix helper I cannot see) |
| Aggregate widening | `deg2` count-copy head (SD-1) | **Finding SD-1** |
| Recursive rounds (`:121–129`) | Mutual recursion `p`/`q` in one component → `rounds = 1+counts[p]+counts[q]`, bound computed; no misbehavior found | OK |
| `_refusal` map | exit code `1` → `KeyError` | **Finding SD-5** |
| Reason sets (`:232–244`) | `tool-error` → `execution-failure`; unknown reason → `execution-failure` fallback | Fail-closed, OK |
| `_SUPPORTED` (`:32`) | `Duration` role → `unsupported-feature` at prepare | Consistent with scope, OK |
| Test byte-replaces (`b"right: 3000"`, `b'operator: ">="'`) | Guards exist (`alternate.exit_code == 0`, `invalid != raw`) | Self-checking, not example-fitted |
| `_stub` shebang | `sys.executable` containing a space → broken stub | Test-infra style only |

## What I verified

- Gate↔spec hash: `phase-1-spec.md` sha256 `c83b61ae…` matches the packet file and the gate's input list.
- Byte binding and isolation: bundle files pinned to original snapshot bytes (`prepare_bundle` `:~188–191`, asserted in `test_first_query`); exclusive `TemporaryDirectory`s; cleanup on `BaseException` and on both success/failure paths (asserted `not root.exists()`); tool resolved via `shutil.which`, version/width enforced twice; public response is value-free on refusal.
- Tamper controls: substituted-but-valid bundle refused via `verified.files != bundle.files`; rehashed foreign program refused by re-verification (exit 3 → `malformed-result`); duplicates rejected **before** set normalization (`souffle_runtime.py:~347`, `strict_rows=True` only for the bridge).
- Deadline: single budget threaded `execute_bundle → run_souffle → prepare/invoke/extensions`; 4999/5000 ms tested separately per §11; worker gets `min(4.0, native_seconds)` inside the 5 s budget (cleanup reserve), matching the docs.
- Typed identity: `plan.roles` compared against `symbols.json` at prepare; positional rows checked for arity and primitive tags; complete-roster (`unsupported-closure`) and empty-vs-incomplete-coverage distinctness tested.
- Native hand answers recomputed: `reach` (6 pairs), `clear` (4), `degree` {(A,2),(B,1),(C,1)}, `branch` {A} — all correct independent literals; 2999/3000 boundary logic correct.
- Regressions in `src/gnd/export/souffle_runtime.py`: all new params are keyword-only with behavior-preserving defaults; `native_witness`'s `prepare`/`invoke` call sites unchanged; public `run_souffle` path identical when `deadline=None`; `strict_rows` default `False` keeps public dedup. No regression found in-packet.
- Inventories: `COMPONENTS.md`, `graph.md`, `modules/_root.md` symbol/line tables and `tools/gnd_layers.json` placement (`lanes`→`checking`/`model` imports are rank-legal) are consistent with the module's imports.
- Successor fixtures: `predecessor` fields match the previous last entries in both lists in `tests/support/pyrel_application_successors.py`; claimed per-expression counts of 1 are plausible for subscript-*load* metrics.

## What I could not check

- Values of `DEADLINE_SECONDS`, `MAX_INTERMEDIATE_ROWS`, `MAX_RETURNED_CELLS`, `MAX_OUTPUT_BYTES` (5 s / 100 k / 100 k / 8 MiB claimed), the `BackendRefused` reason vocabulary (is `execution-failure` public-legal?), `build_plan` clause kinds vs `supports`' set, and component stratification — `derivation_backends.py` not supplied.
- `where_uses_membership` coverage (e.g., list-valued `right` with `operator: "="`); `render_souffle` exit-code domain (is `1` possible?) and whether SD-1's input is renderable (count-column propagation in `extensions` strongly implies it is).
- Fixture totals (9998/12374, 244/303/236) and all `predecessor_sha256` chains; the scaffold exemption's pinned digest.
- Pytest marker config (SD-6), disclosure layer behavior, worker threading vs `signal.signal` main-thread constraint, adapter pickling across the worker boundary.
- Any actual execution, including the §8 selections, the 1260→1422-word spec-growth claim, and identical-Ruff-baseline claims in the gate.

VERDICT: CHANGES_REQUESTED