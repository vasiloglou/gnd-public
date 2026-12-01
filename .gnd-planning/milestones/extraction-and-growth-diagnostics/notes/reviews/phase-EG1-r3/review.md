# Review: phase-EG1-r3 (`d47ef765` → `7ad1e3a0222a`)

All 29 SHA-256 values in the brief matched when I started. **Partway through the review, another session rebased the branch.** At 11:46 it amended `7ad1e3a0` into `da3e6f57` and added `4723fc22`, "test(eg1): account for reviewed selector reads". That commit adds `evidence/EG1-review/dynamic-query-successor.json` and one line to `tests/support/pyrel_application_successors.py`. That file now hashes `f5a2133b…`, not the brief's `6a8a771a…`. Untracked `phase-EG3-spec.md` and `phase-EG4-spec.md` also appeared. The other code and test files still match the brief.

I ran every test below on a `git archive` export of exactly `7ad1e3a0`, so the results describe the bytes the brief names.

## 1. Findings

**F1 (blocking): a value subtype's code list ignores its supertype's list.** `src/gnd/extract/guidelines.py:78-103`
- **What's wrong:** `string_code_lists` intersects lists only by each constraint's own `object_type`. But the checker also applies a supertype's type-wide enumeration to the values of its value subtypes.
- **What someone sees:** the prose offers a label for the subtype that `gnd verify` rejects. That breaks "every item disclosed survives type-wide list intersection".
- **How I reproduced it:**
  1. Start from `polarity_codes.orm.yaml`.
  2. Add a value type `{id: strong, kind: value, primitive: String, subtype_of: [polarity], inherits_reference: true}`.
  3. Add a fact type `assertion_has_strong` whose second role is played by `strong`.
  4. Add a confirmed, alethic, top-level `{type: value, object_type: strong, allowed: [asserted, emphatic]}`.
  5. `gnd validate` reports OK.
  6. `gnd extract --value-lists` prints `String codes for "strong": ["asserted", "emphatic"]`.
  7. A population whose only fact is `assertion_has_strong` with `emphatic` gets verify exit 1, failing `constraints[0]`: "Each polarity value must be one of ['asserted', 'negated', 'speculated']".
  8. The same population with `asserted` exits 0.
- **Should have:** listed `["asserted"]` for `strong`. The supertype lists should be intersected in along the `subtype_of` closure.
- **Not covered:** no test or fixture has a value subtype. `test_selector_targets_and_exclusions` covers only an *entity* subtype.

**F2 (blocking at the reviewed bytes, repaired by an unreviewed later commit): the RF6 inventory guard fails at `7ad1e3a0`.** `publication-query-reconciliation.json` and `tests/support/pyrel_application_successors.py:206-209`
- **What's wrong:** the repair adds `declared: set[str] = set()` at `guidelines.py:82`. The live scan now finds `('src/gnd/extract/guidelines.py', 'string_code_lists', 'set[str]')` twice, but the authenticated successor chain approves it once.
- **What someone sees:** at `7ad1e3a0`, two tests fail:
  - `tests/test_rf6_query_policy.py::test_dynamic_candidate_inventory_is_complete_and_live`
  - `tests/test_rf6_query_policy.py::test_dynamic_duplicate_inventory_row_is_refused`

  The failing assertion is `{… 'set[str]'): 2} != {… 'set[str]'): 1}`. So the guard does detect the change, but the repaired guard state the brief claims is red at these bytes.
- **Reproduce:** `git archive 7ad1e3a0 | tar -x -C DIR`, then `uv run pytest tests/test_rf6_query_policy.py` in `DIR`.
- **Later fix, not reviewed:** both tests pass at `4723fc22`, which adds the `EG1-review` successor row. That commit is outside this brief and has not been reviewed.

**F3 (pre-existing, not caused by this change): `tests/test_rf2_pre_move_pins.py::test_standalone_pyrel_output_bytes` fails.**
- **What someone sees:** the rendered bytes are `a3da4625…` (99138 bytes), but the test expects `60a263a1…` (98872 bytes).
- **Where it fails:** at `d47ef765`, at `7ad1e3a0` and at `4723fc22`, all on this machine.
- **Why it matters here:** the expected value is built from the same successor helper module (`rendered_bytes`). Neither the inherited-guard ruling nor the r3 diff mentions this failure.

## 2. What I checked and found true

- **The r2 repairs work:**
  - An inline type-wide list narrows the codes (F1 of r2).
  - A mixed list `["asserted", 2]` narrows them to `["asserted"]` (F2 of r2).
  - A mixed-only target stays undisclosed.
  - The updated `"polarity": ()` expectation agrees with the checker.
- **Matcher probes from the standing check.** The new code adds no regex, split or slice; it uses `isinstance` filtering and set intersection. I tried:
  - **String "2" against a mixed list.** Probe: an all-string list `["asserted","2","x"]` plus a mixed list `["asserted", 2]`. The selector shows `["asserted"]`. Verify rejects the string `"2"`, because it matches exactly and does not coerce. Consistent.
  - **Unicode normalization.** Probe: NFC `café` in one list and NFD `cafe\u0301` in the other. The intersection drops both. Verify also rejects NFC `café`, because it matches bytes exactly and does not normalize. Consistent.
- **Blind scoring (F3 of r2):**
  - `ExtractionSidecar.value_lists` is a strict boolean that defaults to false.
  - `_cmd_fidelity` returns 3 with "is a disclosed extraction" before it checks any binding or scores anything, even when it is handed a regenerated blind bundle. `test_disclosed_case_cannot_be_scored_using_rebuilt_blind_bundle` passes.
  - A non-boolean value fails the sidecar load. That marks the case failed, not exit 3, which is acceptable.
  - Omitting the field is the documented host assertion; I did not count it as a finding.
- **Scaffold guard:** `test_retained_document_origin_still_checks_bytes_and_targets` passes for both new `source-to-theory` entries in all three modes: none, changed-snapshot and missing-target. `test_reference_closure_and_declared_bootstrap` passes on the real tree. So a changed snapshot or a missing link target is detected.
- **Other tests:** everything else in the focused run passes on the `7ad1e3a0` export. That covers `test_extract_value_lists.py`, `test_development_scaffold.py`, `test_verify_cli.py` and `test_rf1_cli_pins.py`: 287 passed, 3 failed (F2 and F3).
- **Docs:** the `SKILL.md`, `extraction-contract.md` and `COMPONENTS.md` prose matches the code. The grammar slip from r2 is fixed.
- **EG2 spec:** I read `phase-EG2-spec.md` in full (hash matches). It is a draft for the next phase and makes no claim about EG1.

## 3. What I could not check

- I did not run `scripts/test_affected.py` or the full suite. I ran only the focused set above.
- I did not find out why the RF2 PyRel byte pin (F3) fails, for example whether it depends on the environment.
- I did not review `4723fc22`, `da3e6f57`, or the new EG3 and EG4 specs; they fall outside this brief.
- I did not read the `FINDINGS.md`, `review.md` and `review.log` files already in `phase-EG1-r3/`, so that this review stays independent of them.

I did not write anything in the repository. The probe files and three exported trees are in `/tmp/eg1r3probe`, `/tmp/eg1r3tree`, `/tmp/eg1r3base` and `/tmp/eg1r3head`. A safety check blocked my attempt to remove them, so please delete them yourself.

VERDICT: CHANGES_REQUESTED
