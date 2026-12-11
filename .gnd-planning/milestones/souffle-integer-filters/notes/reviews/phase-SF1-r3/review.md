**Request changes.** The three round-two reproductions are repaired, but the work budget still lets legal filters export and then time out in Soufflé. All 11 hashes match the brief, and HEAD is `82df3ded`.

## Findings

### F1 (high): deeply nested arithmetic still exceeds the native time limit
**Where:** `src/gnd/export/souffle_integer.py:121-136` (cost) and `:171-178` (clause charge)

**Problem:** native time roughly doubles with each nesting level when an expression has both a lower and an upper bound. `add`, `sub` and `neg` cost only 1 per level, so the new charge grows polynomially. `=` triggers this alone because it becomes two bounds, and so does an explicit `>=` and `<=` pair. This is round-two F1 again, without mixed-sign `abs`.

**Consequence:** export returns 0, then `run_souffle` returns exit 4, `tool-timeout`, so the whole bundle's results are lost. It should refuse with `work-limit` at export. The contract's new budget wording (`export-contract.md:105`) doesn't disclose this remaining case.

**Reproduce:** nest `add(term, 1)` or `neg(term)` from `$a`, using `mixed_sign_population()`:

| Filter | Levels | Visits (limit 1,000,000) | Native result |
|---|---|---|---|
| `add` chain `=` itself | 20 | 28,677 | 2.6 s |
| `add` chain `=` itself | 22 | 34,441 | 10.3 s |
| `add` chain `=` itself | 24 | 40,733 | **timeout, 30 s** |
| `add` chain `= 5` | 24 | 11,189 | 20.6 s |
| `add` chain `= 5` | 28 | 14,945 | **timeout, 30 s** |
| `neg` chain `=` itself | 24 | 11,189 | **timeout, 30 s** |
| `sub` chain `>= -50` and `<= 50` | 24 | 11,940 | 28.5 s |
| `add` chain `>= 5` | 28 | 4,502 | 0.08 s |

- **Population:** it doesn't need negative values. On the unmodified `base.pop.json`, 24 `add` levels with `= 5` took 30.03 s, right at the limit.
- **Likely fix:** charge by expression depth when bounds combine. Inlining the `N` aliases doesn't help: at 24 levels that took 33.5 s.

### F2 (low): no test detects losing equality's doubled charge
**Where:** `tests/test_souffle_integer_filters.py:184-196`

**Problem:** with `len(operators) * comparison_size` changed to `comparison_size` in memory, `test_native_compilation_work_is_bounded_before_emission` still passes. Its seven-level case is far over the limit either way.

**Consequence:** a regression that undercharges equality would go unnoticed.

## Checked and found true
- **Round-two F1 (reproduced shapes):** nested `abs(sub(t, 1))` with `=` or two bounds now refuses from four levels. Every admitted depth ran in under 0.1 s.
- **Round-two F2:** 1,500 comparisons refuse at export. The largest case I tried that exports, 330 simple comparisons at 982,444 visits, ran in 0.61 s.
- **Round-two F3:** removing either the new clause charge or the `4 * left_cost` charge makes the regression fail. The native two-level test also passes.
- **Included regressions:** all 34 tests in the file pass, including the opt-in native ones.
- **Other legal cases:** repeated equalities, wide sums of `abs`, and repeated nested `abs` either ran in under 0.4 s or refused.
- **Fitted-code check:** the delta adds no regex, split, slice or literal-name branch. The cost rule itself is fitted to mixed-sign `abs` and comparison count. F1 gives the breaking input.

## Not checked
- **Soufflé internals:** I didn't find which optimizer step causes the doubling.
- **Broader suites:** I didn't run the full or affected suites, or recursive rules with several filtered atoms.
- **Files:** native runs used auto-deleted temporary directories, and I changed nothing in the repository.

VERDICT: CHANGES_REQUESTED
