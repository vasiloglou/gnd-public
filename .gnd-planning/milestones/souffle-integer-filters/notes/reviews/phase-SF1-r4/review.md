**Request changes.** Both round-three findings are fixed, but recursive rules bring the compiler-work problem back. Every input below exports successfully, so the budget never refuses it.

All four SHA-256 values match. `HEAD` is now `d75a23f4`, not `068df4a5`; the extra commit only adds round-three review records.

## Findings

### F1 (medium): the budget ignores recursive atoms
**Where:** `src/gnd/export/souffle_integer.py:179-180`

**Problem:** the charge squares comparison size, but takes no account of how many recursive atoms the clause has. Native time grows with that count. My guess is that Soufflé compiles one copy of the clause per recursive atom; I did not confirm this.

**Consequence:** export returns 0, then `run_souffle` returns exit 4, `tool-timeout`, and all results are lost. `export-contract.md:105` describes no cost for recursion.

**Reproduce:** add a derived `reach(item, start, end)` with two `clauses`:
- **Base clause:** copies `item_spans`.
- **Recursive clause:** joins `item_spans` with k `reach` atoms that share the item and use fresh Integer variables. Its `where` holds n/2 bounds `$a0 <= 100+i` and n/2 bounds `$a0 >= -100-i`.

I used `mixed_sign_population()` with `native_seconds=5`:

| Clause | n | Visits (limit 1,000,000) | Native result |
|---|---|---|---|
| k=0 | 320 | 923,908 | 1.90 s |
| k=4 | 320 | 923,952 | 3.97 s |
| k=8 | 320 | 923,996 | **timeout, 5 s** |
| k=8, no input rows | 320 | 923,980 | **timeout, 5 s** |
| k=64 | 320 | 924,612 | **timeout, 5 s** |
| k=0 / 8 / 16 | 160 | about 231,700 | 0.96 / 2.25 / 3.89 s |
| Control: 64 atoms, not recursive | 320 | 924,612 | 2.50 s |

The zero-row timeout shows this is compile cost. I kept to your five-second cap, so exceeding the shipped 30 s limit at k=64 is an extrapolation.

**Likely fix:** multiply the clause charge by its number of recursive atoms, with a minimum of one.

### F2 (low): no test covers the right-operand charge
**Where:** `tests/test_souffle_integer_filters.py:219`, guarding `souffle_integer.py:129`

**Problem:** the deep chains nest only on the left. Changing `2 * right_cost` to `right_cost` in memory leaves the new deep-arithmetic and equality tests passing.

**Consequence:** that regression would go unnoticed. With it, `t = sub(1, t)` nested 24 deep with `= 5` exports and times out at 5 s. The shipped code correctly refuses it.

## Checked and found true
- **Round-three F1:** `add`, `sub`, `neg` and right-nested `sub` chains refuse before they get slow. Admitted ones ran in 0.15 s or less.
- **Round-three F2:** halving equality's charge now fails the new test. Undoing the left-operand doubling or the `abs` identity cost also fails tests.
- **Included tests:** all 38 pass (13 default, 25 native).
- **Numerical results:** 500 random filter sets, 25 rows each, matched the exact evaluator with no differences. Results at ±2⁶³ edges were also correct.
- **Other heavy non-recursive inputs:** equality rings, all-pairs comparisons and stacked bounds took at most 1.42 s or refused.
- **Fitted-code check:** the change adds no regex, split, slice or literal-name branch. The inputs I used against the cost rule were right-nested chains, balanced trees and recursive clauses; F1 is the one that breaks it.

## Not checked
- **Beyond 5 s:** I did not time any input against the 30 s default.
- **Wider suites:** I did not run the affected or full suites.
- **Files:** I used temporary scripts in `/private/tmp`, since deleted, and changed nothing in the repository.

VERDICT: CHANGES_REQUESTED
