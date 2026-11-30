I found no defects. Every file in the brief matches its SHA-256. HEAD is now `8e1bf670`, one commit past `bebcf8b7`, but that commit only adds the r2 review files.

## 1. Findings

None.

## 2. What I checked and found true

**Hashes at both ends.** All 17 files in the brief match. I hashed the source and test files at each commit:

| File | `ebf3562d` | `bebcf8b7` | HEAD |
|---|---|---|---|
| `src/gnd/export/ilp_amie.py` | `a68ca0da…` | `db1f8f88…` | same as `bebcf8b7` |
| `tests/test_ilp_amie.py` | `e3a0a3bf…` | `de869197…` | same as `bebcf8b7` |
| `tests/support/pyrel_application_successors.py` | `ba55ebb9…` | `b6618fe4…` | same as `bebcf8b7` |

`git diff bebcf8b7 HEAD` touches only `notes/reviews/phase-AF1-r2/*`.

**C1, tagged head variable IDs.** `_functional_spelling` (`src/gnd/export/ilp_amie.py:281-289`) maps `?x` to `-(index+1)` for a variable in either head position. That matches the AMIE evidence in `native-variable-positions.tsv` (`?a`→-1, `?b`→-2, `?c`→-3, `?z`→-26, in both positions). Probe 1 results:
- **Accepted:** `?c r ?c => ?c s ?c` with -3; `?b r ?c => ?c s site:north` with -3; `?z … ?c` with -26; extra spaces between tokens with -4.
- **Refused:** -2 when `?b` is only in the body; -3 when the head is all constants; `-1 `, `?A`, `+3`, `-3\r`.
- **Other refusals:** the tests already cover `-02`, `-0`, Unicode digits, U+2212 and `?aa`.

**C1, atomic multirow refusal.** `parse_rules` raises before it returns anything. In probe 1, three rows with a bad third row were refused with `line 3: functional variable '-2'`, and the same file without that row parsed to 2 rules. The receipt-bound test checks that a bad ID or wrong support writes no proposal and no stdout, and that a later malformed rerun leaves the existing output byte-for-byte unchanged (exit 11).

**C1, earlier input behavior.** The old pattern `-1|\?[a-z]` accepted a subset of what the new code accepts, so earlier inputs still pass: `-1` and `_VARIABLE` (`\?[a-z]`) are accepted before any head check. The field order and the error text are unchanged, so the first error reported for a line is the same as before. One legacy case survives: `-1` is still accepted for a head made only of constants. The docs describe this on purpose.

**Standing check, matchers tried:**
- `_functional_spelling` exact-string compare: tried with whitespace, a CR, a leading `+`, a leading zero, uppercase, and variables repeated in a head.
- `_VARIABLE` (`\?[a-z]`): states the whole token grammar, so it is not fitted to the examples.
- The `atom=head[0]` lambda binding: tried with heads whose positions are both variables, mixed, and both constants.

None of these broke. The matching is not fitted to the fixtures.

**Policy delta.** `docs/reference/ilp-bridge.md` states the -1…-26 rule and the legacy exception exactly as the code does. `docs/how-to/compare-ilp-learners.md` only adds advice on thresholds. `dev/components/modules/export.md` only shifts line numbers.

**Public replay (probe 2).** I reran `replay_reported.py`, and its output matches `public-replay.json` after normalising both as JSON:
- the `-26` row is refused with exit 3 and no proposal;
- the clean pair passes with exit 0 and two operations, functional IDs `-1` and `-2`, and support 30/30.

## 3. What I could not check

- I did not run the pytest suite, as the brief asked. The test claims were checked by reading them, plus the two probes.
- I did not rerun AMIE or Java. The native ID mapping rests on the committed `native-variable-positions.tsv`.
- I did not check `dynamic-query-successor.json` beyond its hash and its registration in `tests/support/pyrel_application_successors.py`.

VERDICT: APPROVE
