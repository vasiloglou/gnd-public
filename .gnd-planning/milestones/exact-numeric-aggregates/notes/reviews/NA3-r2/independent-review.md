The fixes in 2ddb6257 are correct on every point the panel named except one. Moving the bound inside the join stages broke a case the previous commit got right: a body that filters a big table now refuses aggregates it should compute.

All 70 hashes in the brief match the files on disk, and `src/` and `tests/` are byte-identical between 2ddb6257 and beb44e0b. All checks ran against `git archive` copies of 2ddb6257 and 01a447b9 under `/private/tmp/na3r2-audit`. I ran each with `PYTHONPATH=src` and confirmed `gnd.__file__` pointed into the archive.

## 1. Findings

**F1: the bound counts each body atom's matching rows, not the bindings that reach the aggregate, so filtered joins over large tables are refused (regression).**
- **Where:**
  - `src/gnd/extensions.py:1006-1013`: `_clause_bindings` now passes `row_limit` to `_joined_bindings`.
  - `_joined_atom_candidates` (`extensions.py:734-735`) raises `_DomainLimit` once any one atom has 10,000 matching rows.
  - The partial path does the same at `extensions.py:414-415`.
- **What's wrong:** `docs/reference/formats.md:138` says these aggregates "admit up to 10,000 candidate body bindings". In practice a single atom with more than 10,000 rows fails, even when the join leaves only one binding.
- **What you'd see:** a Decimal, Rational, Float or Number sum/min/max/avg returns `aggregate:contribution-limit` with exit 4. The same model with Integer values computes normally. At 01a447b9 the cap was a post-join `len(bindings) > DOMAIN_ROW_LIMIT`, and this case computed fine. The partial path refuses the same way.
- **Reproduce (read-only, real limit, no monkeypatch):**
  - Model: `count_model()` with the domain atom moved back into the body. The body is `catalogue(id=$i), reading(id=$i, amount=$a)` and the aggregate is `sum`.
  - Population: `catalogue=[{id:a}]`, and `reading` holds one row for `a` plus 10,000 rows for keys `x1…x10000`. So only one binding reaches the aggregate.
  - At 2ddb6257, Decimal and Float are `unavailable … aggregate:contribution-limit`, exit 4. Integer is `complete [{id:a, n:0}]`, exit 0.
  - At 01a447b9, Decimal is `complete [{id:a, n:"0"}]`, exit 0.
- **Fix direction:** keep the per-stage cap on the joined and product rows (that is what stops the blow-up), and stop applying it to each atom's raw candidate list. Or, if the stricter rule is intended, document it and add a test, because the current docs promise the opposite.
- **Test gap:** no test has a filtering join. Every limit test uses a single-atom body.

No other substantive defect found.

## 2. What I checked and found true

- **Partial limit across the whole aggregate:** the count is taken before grouping, in both the definite and possible passes. It is the same on the complete and partial paths:
  - 3 contributions over 2 groups at limit 3: `complete` on both paths.
  - The existing over-limit test across groups also passes.
  - An opaque cell in `reading` still gives "read an opaque role".
- **Join stages:** joins and the products of separate body parts are capped too (`_component_product`). A filtered join with 3 rows at limit 3 computes on both paths. F1 is the only join defect.
- **Result type:** `analyze_aggregate` names the result kind with explicit branches:
  - count gives Integer;
  - avg of Integer gives ExactRational;
  - avg of Decimal or Rational gives Rational;
  - everything else keeps its input kind.
- **Projected heads:**

  | Aggregate | Role | Head term | Result |
  |---|---|---|---|
  | Float or Number | Integer | `$n` | refused, `head-term-type` |
  | Float | Decimal | `$n` | refused, `head-term-type` |
  | Float | Integer | `abs` or `neg` of `$n` | refused, `head-needs-round` |
  | Decimal | Integer | `abs(to_binary64(...))` | refused, `head-needs-round` |
  | Decimal | Float | `$n` | refused |
  | Decimal | Integer or Decimal | `to_binary64($n)` | refused |
  | Decimal | Float | `to_binary64($n)` | valid; computes 0.3 for 0.1 + 0.2 and −0.3 for the negated inputs |

- **Negative tie:**
  - The Rational sum −(2^53+1)/2^53 through `to_binary64` gives −1.0, and −(2^53+3)/2^53 gives −(1+2^-51).
  - Float sum [−1.0, −2^-53] gives −1.0.
  - Rounding is Python's correctly rounded `Fraction.__float__`, so ties go to even.
- **Signed zero:**
  - Float sum, min, max and avg of [−0.0] all give `0x0.0p+0`, i.e. positive zero.
  - Cancellation [−0.5, 0.5] gives 0.0.
  - Decimal "−0.0" sums and mins to "0".
  - This matches the new sentence in `formats.md`.
- **Tests:** phase 1, 2 and 3 tests give 49 passed against the archive. The phase-2 legacy Number test now reads the `legacy-tokens.json` fixture.
- **Number:** integer inputs become binary64. [1, 2] gives 3.0. [2^53+1, 0] gives 2^53 and fails a claim of 2^53+1. Both match the spec's "round once to nearest-even binary64" for Number.
- **Code fitted to its examples:** the diff adds no regular expression, string split or slice over structured text. The new code tests membership in `frozenset` values (`EXTENDED_AGGREGATES`, `BINARY_KINDS`) and checks the head term with `is_function_term`.
  - I tried `to_binary64` nested under `abs`: correctly refused.
  - I tried a bare aggregate variable against each role type: correct verdicts (table above).
  - The only literal-name branch is `fn == "to_binary64"`, which names the function under test rather than a fixture.

## 3. What I could not check

- I did not rerun the full shared suite, the wheel replay or `close-shared.log`. I only read their file hashes.
- I did not read the panel reviewers' outputs under `close-review-r1/`; they don't change the runtime verdict.
- NaN or infinity in Float populations: `Fraction(nan)` at `extensions.py:1450` is not caught. I did not test whether the population loader rejects those values first.

VERDICT: CHANGES_REQUESTED
