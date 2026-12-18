## Review: C3 selected operation checks (phase packet)

### What I verified against the actual source

**GND state reuse (operation_backends.py `_reference`, ~121–183; transition.py `_evaluate_to_state` observer hooks).** The walk is the authoritative `transition._evaluate_to_state` with a default-None `state_observer`; legacy `evaluate`/`evaluate_plan` are untouched (observer no-op, same 3-tuple return). States are captured in order (index 0 = pre, one per step), enforced by `remember` (`index != len(states)` → resource-limit; None → missing-intermediate-state), and cross-checked against `report.steps` length/index/operation (incomplete-walk). Intermediates are the re-validated populations, so no second state constructor exists.

**Locater identity and selection.** `_declarations` builds locators with the same f-string spelling transition.py uses (`$.steps[n].preconditions[id=…]`, `dynamic_rules[j]`), matched by exact string equality — no parsing, no fitted matcher. Registered dynamic rules are gated by the same `_touched_by` the walk uses, so untouched/derived-subject rules are unselectable (unknown-operation-locator) rather than default-passed. Step coverage guards run in the same multi_clause/legacy order as the generated plan program; all TransitionLoadError paths collapse to `invalid-steps`, including supplied `pre_digest` with a loaded pre (verify_digests, pre_path=None).

**Default-pass soundness.** Absence of a walk row → `pass` only for registered precondition/dynamic occurrences. I traced every removal path: `_unavailable_precondition_verdicts` and `_unknown_precondition_verdicts` always add an explicit unchecked row for any obligation they pin out; dynamic rules emit unchecked (non-functional), vacuous (missing old/new), or fail/warning rows; comparison-clean is the only silent case. Duplicate rows per locator refuse (`reference-error`). Compiled-subset never defaults: missing composer row refuses.

**Native parity (rule_backend_pyrel_operations_worker.py `_evaluate`; export/pyrel_rules.py `_plan_checks`/`_compiled_checks`).** Precondition: denial query over state k−1, fail/warning on hits else pass — conjunction polarity matches `_evaluate_step`. Dynamic: `:old`/`:new` presence ⇒ vacuity, functional gate, ≤1 row each (multiplicity ⇒ ValueError → native-error, never a wrong verdict). Compiled: judged at step 0 only, vacuous iff left relation empty on the pre-state, coverage checked against state-0 covers; the diff's `"op": op["id"]` addition to the COMPILED table is what the worker's operation-identity check consumes, and legacy standalone `compiled_verdicts` ignores the extra key. Parent compares native verdicts elementwise to reference and returns the reference rows (native-disagreement on any mismatch). Unchecked reference refuses before native (reference-unchecked); unchecked/uncovered/vacuous cases match the focused tests.

**Opt-in, refusal, and wire safety.** Compiled selection without `compiled_operations=True` refuses after locator validation and before any walk/native work. DuckDB/Soufflé refuse `unsupported-operation-backend` before steps validation. Worker input/output: exact 9-key schema, digest = sha256 over the pop-digest wire (identical `_wire` kwargs on both sides — byte-identical by sort_keys), runtime pin check, echoed-selection equality, verdict vocabulary closure. Malformed output → malformed-native-result/native-error; missing worker output (OSError) → malformed-native-result; spawn/status/cleanup failures map value-free (tested with a sensitive message). One native deadline spans render+launch+read; timed-out/elapsed → deadline-exceeded. `is_sha256_hex` reuse and the C2 `_run_worker`/`runtime_available` exception normalization in rule_backend_pyrel.py are refusal-only changes (no verdict path altered).

**PyRel admission.** `_typed_shape` refuses derived/semiderived/derivation_rule models, subtypes, non-popular/indirect entities, non-{String,Boolean,Integer} cells, exact-duplicate physical rows, incomplete coverage; the duplicate preflight precedes the reference walk (test pins the ordering). Retained-state and string-byte budgets are enforced in `remember` independently of `_bound_snapshot`.

### Concrete blockers

None found in the qualified public scope.

### Hardening / non-blocking observations

1. **Reason-vocabulary drift:** malformed native JSON from the operations worker surfaces as `native-error` (rule_backend_pyrel_operations.py ~97–101) where C2's constraint bridge uses `malformed-native-result` for the same condition. Both are safe, value-free refusals.
2. **Suffix whitelist is case-sensitive** (rule_backend_pyrel_operations.py ~38–40): a model saved as `model.orm.JSON` refuses `unsupported-model-format` even if the loader accepts it for constraint checks. Conservative refusal; loader behavior for that suffix is outside the packet.
3. **No wall-clock deadline covers the reference walk** (work-bounded by 501 states/100k cells/compiled work limit instead); matches C1's reference-side posture but differs from the derivation lane's single-deadline claim.
4. **Inventory overstates python dynamic-derived scope:** `tests/fixtures/rule_backends/operation-capabilities.json` marks python `dynamic-derived` as "delegated … selected occurrence", but `_declarations` makes derived-subject dynamic locators unselectable (refusal, which spec §2 sanctions). The inventory test checks completeness, not this status.
5. **graph.md regeneration removed `rule_backends.py -> derivation_backend_duckdb_numeric.py`** while rule_backends.py has no diff hunk — possibly a stale prior graph or a doc-regeneration discrepancy; generated-doc consistency only.

### Standing check (fitted-to-fixtures audit)

- Locator strings: exact-equality constructions shared with transition.py; tried ids containing `]`/spaces — both producer and checker emit identical strings, and user locators must match byte-exact; no parser to break.
- Digest matcher: hashlib over canonical wire — whole grammar, not fixture-fitted.
- Suffix set `{".json",".yaml",".yml"}`: legal variant `.JSON` refuses (item 2 above); could not confirm the loader's case handling from the packet.
- Worker `json.loads` lacks `parse_constant`, but any NaN/Infinity input cannot re-serialize under the digest's `allow_nan=False` wire, so it can never pass digest verification.
- No new regex over structured output; the pre-existing `DIGEST` regex in generated standalone code states a flat token grammar.

### Could not check (not in packet)

`compiled_obligations.compose`/`compiled_entries` source (the assumption that composer `constraint_ref` equals the entry locator underlies `_reference`'s standing lookup; only the passing focused tests evidence it); `rule_backends._bound_snapshot`/`MAX_RESULT_BYTES`; `checker.check(compiled_operations=…)`; `derivation_backend_pyrel._run_worker`; `small_case` and `pyrel-rules-plans/review` fixtures; the phase-3 successor census counts (10,201/12,642; 252/313); actual test execution — the "12 default / 5 native passed" figures are claimed, not reproduced; whether the disclosure surface-registry test requires registering `check_operations_result`.

VERDICT: APPROVE