## Verdict: **FAIL (Blocking)**

Inspected all 2,676 lines (lines 1–2676, 100%) of `diff.patch` read-only; nothing was executed.

### Blocking Findings

1. **Protected identity and reason leak across sibling subtypes** (`src/gnd/acceptance.py:355-361`)
   - **Input:** In `examples/model.orm.yaml`, add subtypes `lease` and `secret_hire` (`subtype_of: ["hire"]`, `inherits_reference: true`), move `hire_due_on`'s `hire` role to `lease`, and add redacted `secret_flag(hire: secret_hire)`. Populate `H-1`..`H-4` in `hire_due_on`, `instances.lease: ["H-5"]`, and `facts.secret_flag: [{"hire": "H-5"}]`, covering all relations.
   - **Wrong vs expected:** `private_types` is `{"secret_hire"}` while `related` for `"lease"` is `{"lease", "hire"}` (disjoint), omitting `"lease"` from `hidden`. Both `customer` and `internal` modes emit `"H-5"` and its `hire_due_on` reason in `kinds.lease.unusable`. Expected: expand identity families downward from `supertype_closure` via `universe_types` so `"lease"` is hidden (`unknown: 5, unusable: 0`, no `"H-5"` or reason; Spec T5, §9).

2. **Excluded subject retained in view and missed in fixed references on ungoverned sibling subtypes** (`src/gnd/acceptance.py:187-193, 271-281, 385-386, 458-461`)
   - **Input:** Same `lease` plus sibling `insured_hire` (`subtype_of: ["hire"]`, `inherits_reference: true`) with unredacted `insured_tag(insured_hire, asset_tag)`, `instances: {"lease": ["H-5"], "insured_hire": ["H-5"]}`, and `facts.insured_tag: [{"insured_hire": "H-5", "asset_tag": "A-1"}]` (or pin `insured_tag` in `reference_populations`).
   - **Wrong vs expected:** `_Subjects.lookup` lacks `("insured_hire", key)`, so `subjects.get("insured_hire", "H-5")` returns `None`. With `--view`, `gnd accept` exits `0` (`view.status: "ready"`) and writes `"H-5"` into `instances.insured_hire` and `facts.insured_tag`; when `insured_tag` is a fixed reference, `--view` still publishes `ready` (exit `0`). Expected: prune `"H-5"` across all sibling subtypes, or withhold with `view.status: "fixed-reference"` and exit `1` when pinned (Spec T2, T3, D1).

3. **`$opaque` positional keys split or collide across supertype/subtype rosters** (`src/gnd/acceptance.py:172-183, 309-310`)
   - **Input:** Format-v2 population with mandatory `hire_due_on` on `hire` and mandatory `lease_term` on subtype `lease`, `facts: {hire_due_on: [{"hire": "H-1", "return_date": "2026-03-08"}], lease_term: []}`, `instances: {"lease": [{"$opaque": "s"}]}`, both covered (2 entities).
   - **Wrong vs expected:** `{"$opaque": "s"}` receives `("unreadable", 1)` in `hire` and `("unreadable", 0)` in `lease`, linking to `("hire", ("unreadable", 0))`, minting 3 subject IDs and reporting `unknown: 3` (or merging distinct `$opaque` subjects if `hire` has another `$opaque` at index 0). Expected: `unknown: 2`.

### Hardening

4. **Zero-remaining-visit policy boundary** (`src/gnd/acceptance.py:96, 102, 540-541`): An input exhausting `MAX_VISITS` precisely at `_policy`'s fact charge (`budget.visits == 0`) passes `limit=0` to `extension_request`; if `extension_request` raises `ValueError`, `run()` returns exit `3` (ill-formed) instead of exit `1` (`Withheld`).

### Completeness

5. **YAML and composite-vacuity coverage** (`tests/test_oq3d_acceptance.py`, `src/gnd/acceptance.py:237-239, 258-259`): Tests only pass `.json` candidate files; direct `.pop.yaml` inputs and covered-empty vacuity on composite-identified entities lack tests.

### Checks

- **Confirmed:** No ad-hoc regex/split/slice message parsing; native policy partition (`src/gnd/policies/acceptance.orm.yaml`) over integer keys; covered-empty inquiry; derived-claim/coverage stripping; `_restore_members` cascade retention; wire-spelling preservation; preflight budgets (64 passes, 100k visits, 128 MiB input, 32 MiB report, guarded/derivation joins); TOCTOU recheck and create-only publication; exits 0/1/3/66/74; CLI, disclosure, skill, and inventory updates; T1–T6 test coverage.
- **Not verifiable by diff-only inspection:** `diff.patch` SHA-256, base `b4ae3cc54f2555f708b7dbee1ceae262d81da24b`, D7 comparison against `507ee843711a1874e13d95b96a9de3f4b17ac220`, pytest/ruff/index runs, and unseen modules (`model.validation` on cross-subtype `mandatory-disjunctive` at `src/gnd/acceptance.py:138-140, 454-455`, `canonical_scalar` on composite keys, `_parse_document_bytes` on raw YAML scalars, `extension_request` at `limit=0`, positional `covers:` normalization).
