### Verdict

**REFUTED (2 blocking findings).** Inspected all 2,891 lines of `diff.patch` in chunks (lines 1–750 across bytes 0–91,271, plus lines 751–1500, 1501–2250, and 2251–2891). No execution performed.

### Blocking Findings

1. **Early return on `unknown` skips cascading exclusions and misreports dependent subjects as `usable`** (`src/gnd/acceptance.py`, `_evaluate`, lines 404–417).
   - **Untested legal input**: In `src/gnd/skills/gnd-question-rules/examples/model.orm.yaml` and `hires.pop.json`, make `hire_by_customer.hire` confirmed mandatory; add covered unary `customer_verified(customer)` (confirmed mandatory) populated only for `AC-10` and `AC-20` (excluding `AC-30`, customer of `H-4` and `H-5`); add uncovered unary `tool_checked(tool)` (confirmed mandatory).
   - **Wrong vs expected**: Pass 1 marks `T-1`..`T-4` `unknown`, `AC-30` and `H-5` `excluded`, and `H-4` `usable`. Unlike `elif protected and not excluded:` (line 408), `if "unknown" in disposition.values():` (line 406) stops on Pass 1 before pruning `AC-30`. The report claims `kinds.hire.usable = 4` and omits `H-4` from `kinds.hire.unusable` (`unusable = 2`), even though `H-4`'s required customer `AC-30` is reported `unusable`. Expected: propagate conclusive non-fixed exclusions to fixed point first, yielding `kinds.hire.usable = 3`, `kinds.hire.unusable` listing `H-4` and `H-5` (`unusable = 3`), and `view.status = "unknown"` (view withheld).

2. **Role-level `redact: true` on one role of a multi-role fact type hides unredacted co-player entity types** (`src/gnd/acceptance.py`, `_evaluate`, lines 362 and 382).
   - **Untested legal input**: To `model.orm.yaml` and `hires.pop.json`, add covered empty binary `hire_tag` with roles `hire` (`object_type: hire`, unredacted) and `tag` (`object_type: asset_tag`, `redact: true`).
   - **Wrong vs expected**: `private_types = {t for name in protected for t in players[name].values()}` marks every role type of `hire_tag`—including `hire`—as private rather than only redacted roles. This forces `hire` into `hidden`, reporting `usable = 0`, `unusable = []`, `unknown = 5`, and `view.status = "unknown"`. Expected (matching role-level protection in `docs/reference/disclosure.md`): only `asset_tag` (and denoted `tool`) is private, reporting `usable = 4`, `unusable = [H-5]`, `unknown = 0`, and `view.status = "protected"`.

### Hardening

- `src/gnd/acceptance.py` (`_stamp`, `_publish`, lines 499–522): Root `model` and `population` are rechecked only via `stat()` metadata rather than byte comparison, and `resolve_context(model)` runs a second time during publication.

### Completeness

- `tests/test_oq3d_acceptance.py` exercises composite keys only on empty relations with `String`/`Integer` components (`test_yaml_composite_vacuity`), leaving non-empty composite mandatory breaches and `Decimal`/`Number` composite components untested.

### Checks

- **Confirmed by inspection**: No regexes, string splits/slices, message parsing, or example-fitted special cases. Verified prior repairs: SCC subtype/sibling disclosure and pruning (including fixed-reference withholding and multiple-inheritance bridges without linking coincidental IDs), per-cell `$opaque` isolation, zero remaining visits before `_policy`, YAML composite vacuity, native policy authority (`src/gnd/policies/acceptance.orm.yaml`), preflight work/input/output budgets, atomic create-only publication, exit codes (0/1/3/66/74), CLI/disclosure pins, skill routes, and component maps.
- **Not verifiable by diff inspection**: Test/lint/`d7.py` runs against `507ee843711a1874e13d95b96a9de3f4b17ac220`, wheel packaging of `src/gnd/policies/acceptance.orm.yaml`, `RedactionPolicy.fact_roles` return type, `_build_population` duplicate handling under `zip(..., strict=True)`, and `adapt_snapshot` normalization inside composite keys.
