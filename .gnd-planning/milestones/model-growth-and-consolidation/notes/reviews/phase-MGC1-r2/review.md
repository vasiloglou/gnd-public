All ten files match the SHA-256 values in the brief. The change under review is `e9d744c0` plus one uncommitted edit: the three filled rows in `phase-MGC1-r1/FINDINGS.md`. I edited nothing in the repository. My only write was the required plan file outside it.

## 1. Findings

**F1 — `MGC1-results.md` still contains the claims the correction withdraws (lines 3, 9 and 7). No code is affected.**
- **Line 9:** the K3 row still says "returns both readings". The fix round one asked for was to reword that row. Instead, the author added a "Correction after independent review" paragraph (line 24) and left the table as it was.
- **Line 7:** the K1 row still says nothing about subtype links.
- **Line 3:** it still records "194 passed" as measured on `ed7adf10`. On `e9d744c0` the same command now gives **197 passed** (the three new subtype cases). The file records no count for the commit that holds the repair.
- **Consequence:** whoever repeats K3 at close from the table, as plan §11 requires, will look for the claim the correction withdraws. The file contradicts itself unless it is read to the end.
- **Reproduce:** read lines 9 and 24 of the file. Then run `uv run python scripts/test_affected.py tests/test_evolve_kind_report.py tests/test_evolve_substitutions.py tests/test_identical_readings.py`, which exits 0 with 197 passed.
- **Fix:** edit the K3 and K1 rows in place and record the count for `e9d744c0`.

## 2. Checked and found true

- **C1, four distinct subtype-link grades are exercised.** `tests/test_evolve_kind_report.py:82-96` is parametrized over exact (`["Child"]`), singleton (`["one"]`), multiple (`["a","b"]`) and insufficient (`[]`).
  - Each case asserts `evidence_grade`, and `new_supertypes == ["parent"]` with `added` false. So the graded row really is an existing entity that gained a link, and its samples come from `candidate-including-retained`.
  - Running `-k subtype` gives 4 passed.
  - The four expected grades are all different. A regression that gave subtype rows a constant grade, or left them at `incomplete`, would fail at least three cases.
  - Read only, not run: subtype rows go through the same `_sample_grade` call as added entities (`src/gnd/evolve/kinds.py:242-287`), so the test exercises the real path.
- **Round-one F1 (K3):** `tests/test_evolve_substitutions.py:114-122` asserts the whole match dictionary, which holds the existing fact ID, the existing reading and the substitution mapping. The correction's wording, "existing ID, its reading and the substitution mapping", is exact. The leftover table row is F1 above.
- **Round-one F3 (H1):** `unattended-growth.md:353` routes only the shape and kind reports to the grower. The correction now scopes H1 to that and sends the duplicate-reading diagnostic to validate/preview. That matches the bytes and turns round one's style finding into a scope statement.
- **Correction's #396 claim:** the reporter's latest comment on #396 corrects their earlier attribution of the subtype links and reports replaying on v0.6.6. I read this with `gh issue view 396`.
- **Standing check (code fitted to its examples):** no product code changed. The test diff adds only literal parameter lists and no regular expression, split, slice or literal-name branch, so there was no matcher to try an input on.

## 3. Not checked

- **The `modifier` and `unresolved` grades on subtype links.** The claim names four grades, so they were not required.
- **Retained versus candidate samples.** Base and final hold the same samples in these cases, so the test cannot tell whether grading reads retained or candidate rows. This is outside the claim.
- **The private replay behind the #396 follow-up.** It is not in this repository.

VERDICT: APPROVE
