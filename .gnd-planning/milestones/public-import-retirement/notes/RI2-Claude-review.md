Reviewer output for 2323c518. Edited solely to redact the local home directory.

## RI2 review: 97b4d429..2323c518

**Verdict: approve.** Nothing blocks the PR. There are two low-severity notes.

### Issues

1. **Low: the archived F7 generator now fails at HEAD.**
   - **Reproduction:** run `.gnd-planning/milestones/refactoring-followups/evidence/F7/audit.py`'s `main()` with its output redirected to memory. It stops with `AttributeError: module 'gnd.checker' has no attribute 'annotations'`, inside `resolve(old)` on the first retired row.
   - **Expected?** Probably yes. The 0.6 table can still be regenerated at v0.6.0 (4fa91552), and the committed `refactoring-import-migration.tsv` is unchanged and still linked.
   - **The gap is wording.** The `migration.py` docstring says the archived generator "remain[s] available for reproducing the notice-bearing release", which reads as if it runs on this tree. The spec says "keep the 0.6 historical F7 report reproducible".
   - **Fix:** say "at the v0.6.0 tag" in the docstring and the guide.

2. **Low/info: two documentation scope gaps.**
   - Spec §5 says to update a "roadmap", but no roadmap file is tracked, so there was nothing to update. The phase record should say so explicitly.
   - The `docs/reference/evolve-policy.md` link change is outside RI2's scope. It looks like a fix for the strict site build, so it's harmless, but it should be mentioned in the PR body.

### What I verified
- **Exactly 17 exports removed.** The facade diff is exactly 17 `from gnd.checker._core import X as X` lines. That set equals `checker-exports.json`, the spec list and the guide's table.
  - `hasattr` is false for each name, and a star import doesn't leak any of them.
  - Each name still resolves in `_core` to the same object as its standard-library replacement, including `__future__.annotations`.
- **Other bindings still work.** Retained neighbours are still present: `BaseModel`, `Field`, `model_validator`, `check`, `check_partial` and `_evaluate_stratified_extensions`. The real `monkeypatch.setattr(checker, …)` sites target only retained names.
  - Grep found no import, use or literal patch path for the 17 names anywhere in `src`, `tests` or `tools`.
- **Tests:**
  - `test_ri2_checker_exports.py`: all 18 tests pass.
  - The new checker-only RF6 test passes. That includes the 210-row count and the two bound rules.
  - 128 focused checker tests pass (`why_not_kernel`, `snapshot_explanations`, `rf4_premove`, `public_adapter_derivation`).
- **16 RF6 failures are not caused by this diff.** They come from `gnd.model` metadata, verbatim-body and size drift: `_load_meta_schema`, `_authoring.py` scope, and a 5046-line file. `src/gnd/model` is untouched by the diff. That's why the separate checker test was needed.
- **The 0.7.0 TSV regenerates byte-for-byte.** I ran `migration.py` with its output in memory.
  - It has 1,373 rows: 17 retired under RI2, 3 under FU5, 2 bound rules and 1,232 unique live spellings, which matches the guide.
  - Every field in the historical, move, phase and target columns is preserved.
- **The guide matches the target.** The release-notes anchor `#checker-imports-in-070` matches the heading's slug.
- **Static checks:** ruff is clean, and both `components_index --check` and `changed --base 97b4d429` pass.

### Edge inputs tried
- **Star import:** no leaks.
- **`annotations`:** the guide's `import __future__` advice matches the object identity.
- **Validation in `migration.py`:** I found no case that slips through. It asserts that the retired-row targets equal the JSON, that each name is absent, that the identity matches, and that `seen == retired`.

### Limitations
- I didn't run the strict site build, the full test suite or a baseline run at 97b4d429. All three need writes, and this review was read-only. The claim about the base comes from the diff scope.
- An untracked `evidence/RI2/verification.json` (15:36) appeared during the review. None of my commands created it; it is probably the authoring session's evidence. I left it untouched.

I saved this report to `[home]/.claude/plans/independently-review-the-gnd-quizzical-octopus.md`.
