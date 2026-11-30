I found one blocking bug: an `allowed` value list on a Decimal or Rational type fails even when the value is in the list. The rest of the parsing, canonical text, equality, ordering and round-trip behaviour I tested is correct. All 22 files match the SHA-256 values in the brief. I changed nothing in the repository; the only file I wrote is the plan-mode note.

## 1. Findings

**F1: an `allowed` list never matches a Decimal or Rational value.** The cause is the interaction between two places:
- `src/gnd/values.py:414-420`, new in this diff: `canonical_scalar` now gives a Decimal or Rational cell its own kind (`Scalar("Decimal", …)`).
- `src/gnd/semantic_adapter.py:420`, not in this diff: `allowed` entries are read with `_scalar(value, None)`, so they get the plain `string` kind.

The population cell and the allowed entry therefore never have the same identity, even when the text is the same.

- **What you'd see:** a value constraint on a Decimal or Rational type fails for every population, so `gnd check` exits 1 when it should exit 0. No `allowed` list can ever pass, so the opt-in types can't use value constraints at all.
- **Reproduce:** set `amount` to primitive Decimal, add `{type: value, object_type: amount, allowed: ["1.5"]}`, and use a fact with `a: "1.5"`. `api.check` exits 1 with "Each amount value must be one of ['1.5'] — violated: '1.5', '1.5'." `allowed: ["1.50"]` against the value `1.50` fails the same way.
- **Suggested fix:** read `allowed` entries using the subject's resolved primitive when it is Decimal or Rational, and refuse invalid exact text when the model is validated. Add the case to `tests/test_exact_numeric_aggregates_phase2.py`.

## 2. What I checked and found true
I ran each of these.
- **`_DECIMAL` and `_RATIONAL` patterns** (standing check), on inputs the fixtures lack:
  - Rejected, as they should be: `" 1"`, `"1_0"`, `"1."`, `".5"`, `"1\n"`, `"1/ 2"`, a JSON float, `True`, Arabic-Indic digits, `1e3`, `NaN`, `1/0`, `1/-2`, and text of 1,025 characters.
  - Canonicalized correctly: `"-0/5"` → `0/1`, `"+3/6"` → `1/2`, `-0.0` → `0`, and a 1,024-character negative decimal.
  - Both patterns state the whole grammar of a flat token, so they are the right tool here. There is no breaking input.
- **`encode` slices** (`digits[:-scale]`, `digits[-scale:]`): correct for values with both twos and fives in the denominator, for negatives and for zero.
- **Value-comparison:** `10 <= 9` correctly fails, and `1.50 = 1.5` passes.
- **Guarded rules:**
  - `$a < {decimal: "9"}` with `a = 10` fails, which is right.
  - `$a = {decimal: "10.0"}` passes, and `$a > $b` gives the numeric answer, not the text one.
  - A Rational `10/3 < {rational: "1/2"}` fails, which is right.
  - A plain-string literal is refused at validation (exit 3).
- **Uniqueness:** a Decimal entity reference mode catches `1.50` and `1.5` as the same value, and `-0.0` and `0` collide as they should.
- **Derivations:** a `where` filter on a Decimal value works, and the claimed spelling `10.0` matches the computed `10`.
- **Grouping and generated rows:** the NA1 catalogue grouping with Rational ids works, and the typed-row writer and reload canonicalize the values.
- **Malformed populations:** these hit the schema errors before the new normalizer runs, so it cannot crash on them.

## 3. What I could not check
- I didn't run the full test lane.
- I didn't look at the export targets (Lean, Souffle, PyRel, Ossie) with exact roles.
- I didn't test Decimal parts inside composite records, beyond what the loader already covers.
- Value ranges and `in`/membership lists on these types are refused outright, by semantic validation (ranges) and by the schema (membership). The spec doesn't require them, so I'm noting this as a gap rather than a bug.
- The 4,096-bit limit can never be reached under the 1,024-character limit. That's harmless, so it's style only.

VERDICT: CHANGES_REQUESTED
