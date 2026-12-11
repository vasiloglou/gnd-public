**Request changes.** The equality and joined-column repairs (r1 F1 and F5) hold. The expression-expansion repair (r1 F2) doesn't: legal filters still export cleanly, then time out in Soufflé. All 10 hashes match the brief, and HEAD is `a42a1227`.

## Findings

### F1 (high): nested `abs` with `=` still exceeds the native time limit
**Where:** `src/gnd/export/souffle_integer.py:144-148` (cost) and `:167-170` (equality lowering)

**Problem:** the cost of 4 per mixed-sign `abs` level doesn't cover the new equality form, `L <= R, L >= R`. When both bounds apply to one nested `abs` expression, native time grows about 10x per level instead of staying within the charge. A user-written `>=` and `<=` pair does the same. My guess is that Soufflé expands the two bounds together; I didn't inspect its internals.

**Consequence:** export returns 0, then `run_souffle` returns exit 4, `tool-timeout`, so every relation in the bundle is lost. The intended result is exit 4, `work-limit`, at export.

**Reproduce:** use the fixture model with rows covering `start` −9 to 10. Start with `t = $a`, apply `t = abs(sub(t, 1))` the given number of times, then filter on `t <op> $a`:

| Levels | Op | Visits (limit 1,000,000) | Native result |
|---|---|---|---|
| 4 | `=` | 1,795 | 0.09 s |
| 6 | `=` | 27,401 | 3.7 s |
| 7 | `=` | 109,324 | **timeout, 30 s** |
| 8 | `=` | 437,007 | **timeout, 30 s** |
| 8 | `>=` | 437,007 | 0.27 s |
| 9 | `=` | refused | `work-limit`, as intended |

With three rows covering `start` −5 to 5, seven levels took 14.4 s with `=`. A `t >= 0` and `t <= 9` pair took 14.3 s, while `!=` and `>` took 0.08 s. So a fix limited to `=` would miss the two-bound case.

### F2 (medium): many simple comparisons also exceed the time limit
**Where:** `src/gnd/export/souffle_integer.py:156-170`

**Problem:** native time grows roughly quadratically with the number of comparisons in a clause, but the charge grows linearly. Spec §4.2 asks for a timed case of many repeated comparisons, and there isn't one.

**Reproduce:** repeat `sub($b,$a) >= -i-100` for `i` from 0 to k−1:

| k | Visits | Native time |
|---|---|---|
| 400 (bounds `-i`) | 6,076 | 5.4 s |
| 1,200 | 18,041 | 20.2 s |
| 1,500 | 22,541 | 31.6 s, about 1 s past the limit (no timeout reported) |

**Consequence:** the 4,096-site ceiling allows larger filters, which I expect to end in `tool-timeout` after a clean export. Such filters are unlikely in practice.

### F3 (medium): the tests miss the mixed-sign path that F1 breaks
**Where:** `tests/test_souffle_integer_filters.py:125-160`

- **Expansion test:** `test_nested_abs_has_bounded_native_expression_size` uses a nonnegative column, so every `abs` simplifies away. It asserts that no `max(` is emitted, so it never reaches the cost rule.
- **Native matrix:** it uses the same nonnegative column, so its `abs` cases never emit `max(` either.

Nothing in this file would fail if the `4 * left_cost` charge were removed.

## Checked and found true
- **Equality repair:** the r1 shapes I re-ran, such as `$a = $a` and nested `abs` or `neg` with shared operands, no longer fail as ungrounded.
- **Row parity:** 150 random models matched `exact_extension_envelope` in real `run_souffle` runs, weighted toward `=`. They covered plain filters, recursion, negation with chained derivations, multiple clauses with constant heads, and joins. Values were small, including negatives.
- **Joined bounds (read, plus the existing test):** bounds are unioned over every positive occurrence, so a wide column refuses in either atom order. A variable joining different primitives is refused, which is conservative.
- **Literals:** `abs(-5)`, `neg(-5)`, `sub(-3,-4)` and expressions at both ends of the signed range ran correctly.
- **Issue 417 and related behavior:** 44 tests passed across the new file and two public Soufflé suites, with opt-in markers enabled. That includes both issue filters, overflow refusals, the witness refusal and the legacy golden bundle.
- **Repository checks:** the query-policy and pre-move suites passed (21 tests), and the strict component-index check and Ruff on the changed export code and test file are clean.
- **Fitted-code check:** the change adds no regex, literal-name branch or input splitting. The one slice is the emitted `substr(V, 2, strlen(V) - 4)`, which decodes a token this exporter writes; it handled negative, zero and multi-digit tokens.

## Not checked
- **Reference populations:** I didn't run filters over them natively. Count-derived operands were covered only by the export test.
- **Broader suites:** I didn't run the full suite or the affected-test selection.
- **Files:** native runs need a bundle on disk, so I used auto-deleted temporary directories. Nothing in the repository changed.

VERDICT: CHANGES_REQUESTED
