All 15 SHA-256 values match the brief, so this review covers the bytes it names.

The change carries rules correctly. Every place a rule can name a fact gets rewritten, each source keeps its own scope, and the rules recompute on later populations. One case is wrong: a rule that can't be computed for an uncited row blocks publication, and the error calls it a contradiction.

## 1. Findings

**F1 — If a rule can't be computed for any row, publication is refused and the error calls it a contradiction.** `src/gnd/evolve/publication_checks.py:397-401`

- **What's wrong:** `_verify_carried_derivations` refuses whenever `target in extension.unavailable`. The evaluator drops the whole derived relation when any one binding is unavailable. So a single uncited division by zero makes every correct cited answer look missing. The refusal uses the same message as a real contradiction: "derived sample for … lacks a computed answer". The approved spec says to "Preserve evaluator unavailability as a distinct result", and this code does the opposite.
- **What someone would see:** a valid source can't be published. In that source, the cited `rate` for `shared` (3) is correct, and the source's own check reports `rate` as `unchecked` with `term:div-zero`, not as a failure. Preview exits 3 and the diagnostic points at the wrong cause. `qualified` becomes unavailable as well.
- **Reproduce (I ran this):**
  1. Use `roots(tmp, damage=...)` from `tests/test_carried_derivations.py` and add to source A: `numerator` gets `{"group":"g2","n":6}` and `part` gets `{"group":"g2","sample":"z","value":0}`.
  2. Run `Destination(load_bundle(inputs), {"identity_pairs":[], "same_results":[], "lift_constraints":[]}).build([])`, then `validate_destination(...)`.
  3. Result: `ValueError: derived sample for rate lacks a computed answer in gnd_1eae84a1…`.
- **Expected:** either publish and keep the unavailability as its own result (as the spec says), or refuse with a diagnostic that says the answer is unavailable and gives the reason (`term:div-zero`).

**F2 — Missing tests (no observed defect).** Spec item T4 lists refusals that no test runs:
- reaching a mapped or shared-seed input indirectly, through `negate` or `aggregate.domain`;
- objectification.

The code refuses these through the same resolver used for every atom. The unit test does show that `negate` and the domain get rewritten. But no public preview checks the refusal itself.

## 2. Checked and found true

- **Every fact reference is rewritten.** The schema allows facts to be named in `body`, `negate`, the root `aggregate.domain` and the clauses. Clauses can't carry an aggregate. `translate_carried_derivation` goes through the existing `_derivation_atoms` helper and visits the root plus each clause, so it reaches all of these. It leaves `bind` values, heads, `where` lists and literals alone, and the round-trip unit test confirms this.
- **Source scope holds.** `resolve` looks a fact up only in the rule's own source. It refuses facts that come from a pinned seed or are selected by a mapping. A rule naming an unknown fact is refused too. The set of fully carried facts is computed before any fact is visited, so input order can't change the result. Derived facts that are mapped were already refused at `publication_model.py:565`.
- **Recovering the source rule:** the check inverts names using only facts the same source owns. So if a rule ended up pointing at another source's fact, the lookup fails with `cannot recover …`. A changed rounding operand is caught, as the test shows.
- **Recursion (I ran this):** a recursive `reach` rule over `link` publishes with its reference to itself rewritten. A wrong cited answer for `reach` is refused.
- **Non-whole answers (I ran this):** `round(8/3, 2)` with a cited value of 2.67 matches and publishes. The comparison reuses `_sample_identity`.
- **Future populations:** the test changes A's numerator after publication and checks each source's answers. The `blocked`/`qualified` and `overlap` checks show B's rows don't reach A's rules. Divide-by-zero still shows as `term:div-zero` after publication.
- **`_measure`:** the reference binding moved out of `_measure` into `validate_destination`. `_measure` has no other caller, so its behaviour is unchanged.
- **Values aren't rewritten:** `SourceIdentities` sets `target_value = source_value`, so comparing the raw source citations against the destination's answers is sound.
- **Code fitted to its examples:** the change adds no regular expression, string split or slice. Traversal reuses `_derivation_atoms` and `_sample_identity`. The inputs I built beyond the fixtures were a recursive rule, the fractional value 2.67 and a partly unavailable relation. Only the last one failed (F1).
- **Tests:** `tests/test_carried_derivations.py` passes 9 of 9. Across the publication, cross-model, loop, measurement-review, rf6 query-policy and rf2 pin suites, 144 of 145 pass. The one failure is `test_rf2_pre_move_pins.py::test_standalone_pyrel_output_bytes`. It fails the same way on an extracted snapshot of base `08701c68`, so this diff didn't cause it.

## 3. Not checked

- Ruff, the strict component checks and the full test suite were not run.
- I did not run the end-to-end replay in `evidence/AC3/replay.py`. I read `results.jsonl`, and it matches the spec table.
- To run tests I used throwaway environments in `/tmp`, outside the repository. The working tree was unchanged afterwards.

VERDICT: CHANGES_REQUESTED
