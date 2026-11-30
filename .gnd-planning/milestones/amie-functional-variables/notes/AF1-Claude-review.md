**Hash mismatch: some of the files changed while I was reviewing.** All eight files matched the brief when I started. Later, two no longer did, and they don't match `diff.patch` either:
- `src/gnd/export/ilp_amie.py` now hashes to `db1f8f88…`. Another session rewrote the field-check loop in `parse_rules`. The functional-variable check is now a `lambda` inside that loop instead of a separate `if`, and it gains an `isascii()` guard. I don't think that guard can change any result: the matcher already accepts only exact ASCII strings. The refusal message is the same.
- `dev/components/modules/export.md` now hashes to `da247b22…`. Its line index was regenerated for the new layout (`extract_rules` at 349, `count` at 564), so it matches the current source.

I can't tell whether my first probe ran against the briefed version or the new one.

## 1. Findings

- **F1 (process, not a code defect): the working tree is no longer the diff under review.** The current `ilp_amie.py` and `export.md` differ from `diff.patch`. The new code behaves the same on every input I tried. Whoever approves should approve the current bytes, or have the diff regenerated. Reproduce with `shasum -a 256 src/gnd/export/ilp_amie.py` and `git diff ebf3562d -- src/gnd/export/ilp_amie.py`.

The functional-variable matcher has no defect that I could show with a breaking input.

## 2. What I checked and found true

**The new matcher, `_functional_spelling` (`ilp_amie.py:281`), run on legal inputs the tests lack:**

| Input | Result | Correct? |
|---|---|---|
| `c:x r ?b => c:x s ?b`, `-2` (constant subject, variable object) | accepted | yes |
| `?b r c:x => ?b s c:x`, `-2` (variable subject, constant object) | accepted | yes |
| `?z r ?y => ?z s ?y`, `-25` and `-26` | both accepted | yes |
| `?a  r  ?b   => ?a  s  ?b`, `-2` (AMIE's double-space spacing) | accepted | yes |
| `?a r ?b => ?b s -2`, `-2` (head constant spelled like an ID) | accepted, matched to `?b` | yes |
| Body-only variable: `?f … => ?a s ?b`, `-6` | refused | yes |
| `?a r ?a => ?a s ?a`, `-2` (letter not in the head) | refused | yes |
| `?a r ?b => ?a s ?b`, `-3` | refused | yes |
| `+2`, `" -2"`, `"-2 "`, `"-2\r"`, `?A` | refused | yes |
| Constant-only head, `-1` | accepted (historical form) | yes |
| Constant-only head, `-2` | refused | yes |
| `?q` with no `?q` in the head | accepted (historical form) | yes |

The committed tests also cover `-02`, `-0`, `0`, `-27`, a non-ASCII digit, a Unicode minus sign, `?aa` and the empty string.

**Head positions and variable numbering.** The upstream probe (`GndAmieFunctionalProbe.java` and `native-variable-positions.tsv`) shows `?a`…`?z` numbered `-1`…`-26`, with either head position selectable. The code computes `-(index+1)` for whichever head terms are variables, which matches.

**Evidence fixtures.** `parse_rules` on `reported-rules.tsv` returns exactly `reported-parsed.json`. One rule there uses `-2` for the head object `?b`.

**Receipt support and atomic import (C1).** `test_mixed_functional_ids_at_receipt_bound_import` covers four cases, and I read it rather than ran it:
- A bad ID on line 2 is refused with exit 3 and no output file.
- A wrong support figure gives `support-mismatch` and no output.
- An empty file gives `unparsable: no rule`.
- A malformed re-import exits 11 and leaves the earlier proposal byte-identical.

`functional_variable` only flows into the reported figures, through `ilp_service.py:755` and the schema's string field. Nothing in `src/` reads it during the recount, so the recount can't depend on it.

**Small-population docs.** `threshold-runs.json` records zero rules and a search space of 0 with the default thresholds, and two rules with `-mins 3 -minis 3`. `upstream-threshold-help.txt` confirms both defaults are 100. `upstream-release.json` confirms the jar name `amie4.0.0.jar`. The docs also match the code: `-2`…`-26` must name a head variable, while `-1` and `?x` are accepted whatever the head holds.

**Fitted-to-examples check.** No regex was added; one was removed. The matcher compares exact strings built from the parsed head atom, not from the raw text.

## 3. What I could not check

- I didn't run AMIE or the full test suite: the brief allows two probes and no full suite. That leaves the new tests and the atomic re-import case as read, not run.
- `ilp-bridge.md` says "historical receipts may use…", but the code accepts those spellings on any input, not only on old receipts. That is wording, with no observable consequence.

VERDICT: APPROVE
