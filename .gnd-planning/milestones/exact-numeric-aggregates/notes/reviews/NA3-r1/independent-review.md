**A difference you should know first:** when I started, every hash in the brief matched. `diff.patch` is byte-identical to `git diff cde24b4a 01a447b9`. But during the review the live worktree changed: another session made uncommitted edits to `src/gnd/extensions.py`, `src/gnd/model/_validation.py`, `dev/components/modules/_root.md`, `dev/components/modules/model.md` and the phase 2 and phase 3 tests. It also added untracked files: `evidence/NA3/bounds.log`, `shared.log`, `repair-policies.log`, `evidence/integrated/` and three new fixtures under `tests/fixtures/exact-numeric/`. As a result, `extensions.py` (and at least `_validation.py`) on disk no longer have the brief's hashes. I reviewed the committed bytes only: I exported `01a447b9` with `git archive` to `/tmp/na3-head-Q7dJ` and the base commit to `/tmp/na3-base-rr8k`, and ran everything there. The blob hashes in that export match the brief.

## 1. Findings

**F1: tests don't cover several cases the spec names** (`tests/test_exact_numeric_aggregates_phase3.py`, whole file)
- The spec (`phase-NA3-spec.md` lines 5–7) requires tests for:
  - the 10,000-contribution bound;
  - repeated contributions;
  - negative halfway cases in computed rows;
  - validation refusals (mixed kinds, needing an explicit conversion);
  - separate pins of the old integer and Number behaviour;
  - integrated replay.
- The committed file has none of these. Its only halfway cases are positive ones on `to_binary64`, and its only negative case is underflow. The overflow test checks only `status == "unavailable"`, not the reason.
- **Consequence:** if any of these behaviours broke, the 107-test run in `focused.log` would still pass. I checked each behaviour by hand and all are correct today (see section 2).
- **Reproduce:** compare the spec with the test file. For example, 10,001 Float readings give `aggregate:contribution-limit`, and nothing in the file exercises that.

**F2: in the partial-population path the limit applies per group, not per aggregate** (`src/gnd/extensions.py:550` and `:567`). Read only; I did not reproduce this.
- In the possible-row branch, `_aggregate_bindings` is called once per group with that group's `members`. So the `len(bindings) > DOMAIN_ROW_LIMIT` check at `:1376` applies to each group, and the `_partial_bindings` body join before it has no bound.
- **Consequence:** in that path, two groups of 10,000 bindings each could be admitted, against the spec's "bound the new aggregate input … to 10,000".
- The uncommitted worktree edit adds a `row_limit` to `_partial_bindings` for exactly this path, which suggests the author found the same thing.

**F3: style/docs — an aggregate loses the sign of zero** (`src/gnd/extensions.py:1502`, `docs/reference/formats.md:133-146`)
- A Float sum of `[-0.0]` publishes `0.0`; IEEE addition gives `-0.0`. `to_binary64(-1/2^1075)` does keep `-0.0`.
- The checker still passes, because `-0.0 == 0.0`. Only the published row changes.
- The spec asks for signed underflow to be documented, and the docs mention it only for conversion.

**F4: style — the same primitive sets are written out by hand in several places**
- `{"Integer","Float","Number","Decimal","Rational"}` and its subsets appear at `_validation.py:3216`, `:3254`, `:3321`, `:4180` and `extensions.py:1375`, instead of being built from `exact_numbers.KINDS` and the numeric primitives.
- The nested conditional expression at `_validation.py:3253-3255` is hard to read.
- I found no input that breaks them; Duration and String are still refused.

## 2. What I checked and found true

All of these ran on the commit export, compared with `Fraction`, and with each list's input order reversed:

- **Decimal and Rational aggregates:**
  - Decimal sum of 0.1 + 0.2 + 0.10 gives `"0.3"`.
  - Rational 1/3 + 2/3 gives `"1/1"`.
  - Decimal average of 0.1, 0.2, 0.4 gives `"7/30"`.
  - Rational average of 1/3 and 1/6 gives `"1/4"`.
  - Min and max return the input kind.
- **Float and Number aggregates:**
  - Average of 0.1, 0.2, 0.4 equals `float(exact mean)`.
  - Cancellation: 1e16 + 1 − 1e16 gives 1.0.
  - Overflow boundary: DBL_MAX + 2^969 rounds to DBL_MAX; DBL_MAX + 2^970 (the ties-to-even point) is refused.
  - Subnormal halfway: the average of 5e-324 and 1e-323 gives 1e-323 (round half to even).
  - Number [2^53, 1] gives 2^53 (correct single rounding). Number [1, 2] gives `3.0`, which is what the spec says.
- **Bounds:**
  - 10,000 contributions pass and 10,001 are refused for Decimal and Float. Integer sums with 10,001 are unchanged.
  - Sums wider than 4,096 bits are refused.
  - NaN and Infinity are rejected at population load.
  - A 1,200-character Decimal product is refused as `term:exact-value-too-wide`, and the check reports "unchecked" with exit 4, never a partial row.
- **`to_binary64`:**
  - Ties go to even.
  - The largest decimal below the overflow threshold gives DBL_MAX; the threshold itself gives `term:float-overflow`.
  - Decimal `-0.0` canonicalizes to `0`.
  - Integer and variable arguments are refused.
- **Guarded checks:**
  - Exact add, sub, mul, neg, abs and nested exact terms all pass.
  - Decimal compared with Rational, Decimal + Rational, Decimal + Integer, and `div` on a Decimal are refused at validation.
  - `to_binary64(.1 + .2) = 0.3` passes, and `to_binary64(.1) + to_binary64(.2) = 0.3` fails, as expected.
- **Head typing:**
  - A Decimal average written to a Decimal head is refused, and a Decimal sum written to a Float head without conversion is refused.
  - Head terms using `to_binary64` or exact `add`/`mul` work.
- **Old behaviour, base commit vs HEAD:**
  - Integer sum, min, and average with `round` give identical results.
  - The Integer-average-needs-`round` refusal is kept.
  - Float and Number aggregates, previously refused as `semantic:aggregate-input-type`, are now accepted.
- **Exporters:**
  - Souffle refuses the new models.
  - PyRel refuses `to_binary64`, Decimal and Rational primitives, and literals in guarded terms; by reading the code, it also refuses sums over Float.
- **Test suites:** phase 1–3, the public aggregate tests, the derivation-rule tests and the exact-scope guards (217 tests) all pass on the commit export.
- **Code fitted to its examples:**
  - The diff adds no new regular expression, string split or slice.
  - I tried the new same-kind test (`type(item) is type(operands[0])`), the `len(set(primitives)) == 1` check and `primitives[0] in KINDS` with mixed Decimal/Rational, exact/Integer, nested and single-argument inputs. All refused or computed correctly.

## 3. What I couldn't check

- **F2 in practice:** I didn't build a population that reaches the partial (uncertain-row) path.
- **Lean export:** I didn't run it, because `export_lean` needs a `toolchain` argument. Reading the code, it refuses aggregates (`lean.py:211`).
- **Integrated replay and the full shared suite:** I didn't run either.
- **The uncommitted worktree edits:** I didn't review them; they aren't the bytes this brief names.

VERDICT: CHANGES_REQUESTED
