I found two problems, so I'm requesting changes. The locator change itself holds up on every new legal input I tried. All 11 SHA-256 values match the brief, so I was reading the bytes it names.

The diff replaces `type(x) is int` with `_is_int` (`src/gnd/model/_unattended.py:119`, which accepts integers but not booleans) at four sites. That lets YAML models work: the YAML loader returns an int subclass (ruamel's `ScalarInt`), which the old exact-type check refused.

## 1. Findings

**F1 — `tests/test_development_scaffold.py:334-337`: the new test entries point at files that aren't in the reviewed tree.** The diff pins two snapshots, `.gnd-planning/milestones/authored-model-consolidation/evidence/plan-review-r1/reviewed-plan.md` and `.../plan-review-r2/reviewed-plan.md`. The untracked milestone folder has only `notes/` and no `evidence/`.
- **Consequence:** `uv run pytest tests/test_development_scaffold.py` gives 7 failed, 89 passed. Six failures are `FileNotFoundError` on those two paths.
- The seventh, `test_reference_closure_and_declared_bootstrap`, fails on a missing link target in the `source-to-theory` milestone. That looks unrelated to this diff, but I didn't check it against the base commit.
- **Fix:** add the evidence files to the change, or remove the pins until they exist.

**F2 — `src/gnd/evolve/consolidation_inputs.py:301`: the inventory checks the row strictly but doesn't check the span at all for ordinary (non-unattended) models.** For these models, `gnd validate` doesn't check `sample_spans`. The inventory only checks that the span is a dict, then emits it as an "original row and span coordinate".
- **Inputs I ran:** the JSON workspace from `tests/test_consolidation_loop.py`, with one change each:
  - `span: {}`: inventory exits 0 and lists `{"row": 0, "span": {}}`.
  - `start: -5, end: -1`: exits 0 and lists the negative span.
  - an extra key on the locator: exits 0.
- **For comparison:** in the same models a row of `0.0` or `7` is refused with exit 3. The new reference text says "Each span identifies its document independently", and `{}` identifies no document.
- **Should be:** a refusal, or `nominations.located_spans`' structural check applied here.
- This behaviour predates the diff (the dict-only check was already there), but it answers no to the "reject invalid inputs" half of the question.

## 2. What I checked and found true

- **Tests:** `test_consolidation_candidates.py` and `test_consolidation_loop.py` pass (60 tests).
- **New legal YAML inputs on `consolidate candidates --inventory`** (unattended fixture against the original): row `0x1`, row `0o1`, row `+1`, span start `0x59`, and the two `sample_spans` entries in reverse order. Each validates, exits 0, and reports occurrences `[(0, 89), (1, 124)]`, which matches the plain fixture.
- **YAML merge through `step`:** I rewrote the rows as `0x0` and `0o0`. The merge completes, and the merged fact keeps both rows with their own document digests.
- **Invalid merges are refused:**
  - dropping the moved row: "a removed declaration lost its source span"
  - a moved citation with `start` changed: same refusal
  - `row: True` in the proposal: "invalid source span entry"
- **Invalid JSON unattended inputs:** row `1.0` and an extra key on the locator are refused with exit 3 (`unattended-u6`). The new tests also cover a boolean, `"0"`, `0.5`, `-1`, `2`, a repeated row and a bad span.
- **Unchanged exact-int sites:**
  - `population_check.py:301/305` reads the evolve proposal JSON, not the YAML-loaded model, so it never sees `ScalarInt`. Not a defect.
  - `publication_model.py:733`, `publication_keys.py:135` and the `version` checks read JSON decision files. Also fine.
- **Code fitted to its examples:** the diff adds no regular expressions, string splits or literal special cases. `_is_int` is the existing helper, reused rather than duplicated.

## 3. What I could not check

- I didn't run the full test suite or the remote union-transport path (`--union` with a base64 payload) on YAML hex rows.
- I didn't check whether the `source-to-theory` scaffold failure also happens at `ec8bf7bc`; that would need a second checkout.
- Running `uv run` built a local environment in the repo (it installed 20 packages, probably into the gitignored `.venv`). I wrote temporary models under `/private/tmp`, then deleted them; nothing tracked changed.

VERDICT: CHANGES_REQUESTED
