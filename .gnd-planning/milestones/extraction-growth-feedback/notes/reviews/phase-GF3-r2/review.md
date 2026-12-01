The phase can't close yet: one of the three repairs breaks a merge that worked before. All 12 file hashes in the brief match, and the diff under review is byte-identical to `git diff 6b62d9c5 6f337f37`.

## 1. Findings

**F1: merging duplicate facts is now refused when one fact comes from an included file (blocking).** `src/gnd/evolve/consolidation.py:146-151`
- **What changed:** the pinned-survivor guard used to run only for groups with an entity assessment (nominated groups). It now runs for every group with `action == "merge"`, including fact groups.
- **Why it breaks:** for a fact group, `pinned` holds fact IDs (included facts have `root_owned: False`). But `surviving` intersects the members with *object-type* IDs, so it is always empty and `surviving != pinned` always holds.
- **Consequence:** suppose an included file declares fact `listed` and the root model declares `archived` with the same reading `{Code} is listed`. That forms an `identical` fact group. The natural merge deletes the root copy and keeps the included one, and it is now refused with `ValueError: the pinned member must be the unique survivor`.
- **Reproduce:** `/private/tmp/gf3r2-scratch/repro_fact.py` does exactly that merge through `consolidation.step`.
  - At base `6b62d9c5` it returns `completed`, and `archived` is removed.
  - At HEAD it raises the error above.
- **Fix:** apply the guard only when `group["kind"] == "object"`, or intersect with the fact collection for fact groups. Add this case as a regression test. No test reaches the "unique survivor" message today.

**F2: the missing-snapshot refusal only fires if the work budget lasts long enough (hardening).** `src/gnd/evolve/kinds.py:142-143`
- **What happens:** with a seed and `proposal=None`, the `ValueError` is raised only after the earlier kind-report work runs. If the budget runs out first, the call returns a normal partial result instead of refusing.
- **Reproduce:** `/private/tmp/gf3r2-scratch/repro_seed.py` runs this with the fixture seed:

  | `limit` | Result |
  |---|---|
  | 0 | returns `complete=False`, `incomplete` / `kind-limit` |
  | 10 | returns `complete=False`, `incomplete` / `kind-limit` |
  | 10**6 | raises `ValueError` |

- **Scope:** the only caller, `service.py:1845`, always passes a proposal, so the command line is unaffected. The new test only covers the large budget.
- **Fix:** move the check to the top of `kind_evidence`.

**F3 (style):** `src/gnd/evolve/candidates.py:425-426`. A substitution group with two pinned members is limited to `["leave"]` but gets no `leave_reason`, while nominated groups set one. Nothing observable breaks.

**F4 (style):** `test_seed_text_cites_reference` (`tests/test_kind_growth_feedback.py:205-210`) only checks that `popular` and `publication_id` appear somewhere in stdout, not on the finding line.

## 2. What I checked and found true

- **Each repair has a real regression test.** The new tests for the snapshot refusal, one vs. two pinned members, and the text citation fail against base `src` and pass at HEAD. Base text output lacked the reference type; HEAD prints `(popular reference to publication_id)`.
- **Pinned survivors work as intended:**
  - With one pinned member, a substitution group allows `leave` and `merge`. A real merge that deletes `framework` and points its fact at the included `method` completes (`/private/tmp/gf3r2-scratch/repro_sub.py`).
  - With two pinned members, only `leave` is allowed.
  - A survivor can't be renamed: `_check_mutation` requires the removed member's roles to point at a surviving group member.
- **Other parts of the diff:**
  - Adding `assert … != "reading-substitution"` to the cross-model test is sound.
  - The `_evolve_emit_claim` digest pin in `cli-successors.json` passes in `test_rf5_commands`.
- **Adjacent suites:** 829 of 834 tests passed across 16 suites (consolidation, kind report, shape matches, cross-model, includes, rf5). The 5 failures check historical bytes or digests in code this diff doesn't touch:
  - `pyrel_runtime.py` against `459ca8d2`
  - the export program digest
  - the `exp close` message wording
  - `ArtifactSizeError` vs. `ArtifactError`
- **Code fitted to its examples:** the diff adds no regular expression, string split or slice.
  - `len(pinned) == 1` is a rule over pinned-member count, and it is tested at 1 and 2.
  - The new text line formats model data rather than parsing rendered output.
  - The breaking input I found (F1) is a whole class the tests and fixtures lack: an `identical` fact group with mixed ownership.

## 3. What I could not check

- I didn't run the full suite or `scripts/test_affected.py`. To avoid writing into this checkout I used another worktree's virtual environment with `PYTHONPATH` pointed here.
- I didn't confirm the 5 unrelated failures on base: my exported base copy lacked the planning tree those tests need.
- My first `uv run` accidentally created an empty, gitignored `.venv` in the repository. I deleted it straight away, and the tree now differs from the start only by the existing untracked review directory.
- Scratch files are in `/private/tmp/gf3r2-scratch/`, outside the repository. You can delete that directory.

VERDICT: CHANGES_REQUESTED
