I've finished the review, and my verdict is **changes requested**. Most of the change holds up, but one of the repairs it claims, the "rooted buffer" route (loading a model from in-memory bytes beneath a given root directory), now refuses legal input that the previous commit accepted.

All 12 files named in the brief match their SHA-256 values, so I was reading the bytes the brief describes. I edited nothing in the repository; `git status` shows only the untracked review directory that was already there.

## 1. Findings

**F1 — the rooted buffer route refuses a legal version-6 model it used to accept.** `src/gnd/model/_includes.py:427-433`, which gets its input from `src/gnd/model/__init__.py:229-234`.
- **What's wrong:** when bytes are loaded under a root, `_composed_view` works out the source's path inside that root. `_compose_tree` then looks up that path's identity on disk with a strict lookup that does not follow symlinks. Any failure other than "file not found" becomes `include:unreadable: source identity`. That catches two legal cases:
  - the source path passes through a symlinked directory under the root;
  - the source is a virtual name whose parent directory is actually a regular file.
- **Why it's a regression:** before this change (at `3863df48`) the root never looked itself up on disk. A version-5 document at the same location still loads fine. Child includes resolve from the root directory, not from the source's directory, so the lookup isn't needed to find anything. It only feeds cycle detection, which could simply be skipped when the lookup fails.
- **Who sees it:** a library caller using `load_model_bytes_composed(..., root=...)` inside `nested_resolution()`. `gnd validate` goes through `load_model` instead and is not affected.
- **Reproduce:** run `/private/tmp/ni2-review-scripts/probe1.py`. Its results:

| Case | Result |
|---|---|
| A: v6, source in a real directory | OK |
| B: v6, source `root/link/paper.json`, where `link` is a symlink to `real` | REFUSED `include:unreadable: source identity` |
| B: v5, same location | OK |
| C: v6, source `root/afile/candidate.json`, where `afile` is a regular file | REFUSED `include:unreadable: source identity` |
| C: v5, same location | OK |
| D: v6, source under a directory that doesn't exist | OK |
| E: v6, bare virtual name | OK |

**F2 (minor, wording only) — a collision message credits the wrong layer.** `src/gnd/model/_includes.py:189-190`.
- **What's wrong:** when an intermediate layer's own element collides with one from its child, the location is correct (`includes[["a2","x"]]:$.object_types[0]`). The message, though, reads `model and includes[["a2","x"]]`. Inside that merge, "model" means layer `a2`, not the root.
- **Consequence:** someone reading the error would look in the root file for a definition that isn't there. The rule id and location are unaffected.
- **Reproduce:** the "collision inside intermediate" case in `probe2.py`.

## 2. What I checked and found true

**Tests and lint:**
- `test_nested_model_includes.py` and `test_mc1_model_includes.py`: 156 passed.
- The include, flatten, judgments, PyRel, guard, temporal, unattended and VG3 suites: 331 passed, 2 deselected.
- The milestone Ruff gate: 16 findings, 0 outside the baseline.

**Version 5 stays stable:**
- The version-5 `compose` path is unchanged.
- `_merge` with its default `owner="model"` and no inherited origins produces the same collision and unknown-target locations as before.
- Attachment counting in `include_attribution` is gated on `model.version == 6`.

**Declaring-layer coordinates:**
- A collision between a grandchild and a sibling layer reports `includes[["c"]]:$.object_types[0]`.
- A nested unknown target is reported with its layer prefix, as the new test expects.
- A version-5 intermediate's attachment under a version-6 root keeps its origin `includes[["i5"]]` and is counted once in that layer's attribution row.

**Unicode and punctuation include ids** (`ναι`, `é"]x`) resolve correctly with the ASCII-escaped keys.

**Reordered checks:** a version-6 child that has `fact_type_constraints` but no `includes` now refuses with `include:declaration`. Before, those attachments were silently dropped.

**Temporal vocabulary:** version 6 is in the allowed set, and the only other version-gated model check I found is not part of this change.

**Documentation:**
- `gnd diff` on a version-6 root does report `diff:invalid-model:ModelValidationError`, as the reference now says.
- `gnd validate` accepts a version-6 root.
- The changed component tables match the source line numbers for `validate`, `check`, `EvaluationSession`, `load_model`, `compose` and `nested_resolution`.

**Code fitted to its examples** (inputs tried):
- **Bare-name branch in `_composed_view`:** tried a bare virtual name and `./x`. Both worked.
- **`rows[:16]` and `parents[5]` in `check_ruff.py`:** the 16 matches the digest-pinned baseline (16 findings plus a summary), and `parents[5]` is the repository root. This is style only, not a finding.
- **The `_merge` address regex:** it reads addresses the code writes itself, and nothing about it changed here.

## 3. What I could not check
- I did not run the full default suite or `scripts/test_affected.py`, only the related test files.
- I did not re-run the depth-8 timing and memory measurements.
- I confirmed the before-change behaviour behind F1 by reading the `3863df48` code, not by running it.
- For F2, I didn't check whether the NI2 contract requires the message text, as opposed to the location, to name the declaring layer.

To run the tests I created a virtual environment at `/private/tmp/ni2-review-venv` and probe scripts at `/private/tmp/ni2-review-scripts`, both outside the repository. You can delete them.

VERDICT: CHANGES_REQUESTED
