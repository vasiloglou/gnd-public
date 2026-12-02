# GF1 r2 review: the extraction change implements the GF1 contract

All 15 SHA-256 values in the brief match the files on disk, and HEAD is `9ea134be29c2`. The only place I wrote was `/tmp/gf1-review` (a v0.6.6 copy taken from `b3083a89` with `git archive`, plus probe scripts). Nothing in the repository was edited.

**Answer:** yes. For every legal type-wide String enumeration I tested, the change follows the approved GF1 contract. Blind extraction bytes and checker verdicts are the same as in v0.6.6.

## 1. Findings

Nothing blocks approval. There are two style items, and neither changes behaviour:

- **F1 (style): `src/gnd/skills/gnd-extract/references/extraction-contract.md:166`.** For an unnamed constraint that comes from an include, the label is its address in the combined model, for example `location "constraints[2]"`. `gnd validate` names the same constraint as `includes[vocab]:$.constraints[1]`.
  - The extractor can still find it: the bundle's `flat.orm.json` has that constraint at index 2, and `flattening.json` maps it back to its source file.
  - The spec requires the reference ModelIndex returns, so the code is correct. The docs just don't say which document the location points into.
  - To reproduce: make a root at version 5 that declares one unnamed proposed/deontic list and includes a version-4 model with an unnamed proposed/alethic list. The labelled lines read `location "constraints[0]"` and `location "constraints[2]"`.
- **F2 (style): `src/gnd/commands/extract.py:44`.** The help text "show type-wide String codes, labelling proposed and deontic lists" doesn't say the lists must contain only strings. This only affects wording.

## 2. What I checked and found true

- **T3 (blind bytes match v0.6.6):** I extracted the fixture with v0.6.6, from the same relative model path, in all four modes: blind, `--guidelines`, `--value-lists`, and both together. The four index hashes equal the pins in the test file, and the working tree produces the same four. Every extract exited 0.
- **T4 (checker unchanged):**
  - I ran the new `test_verify_preserves_out_of_list_literal_in_either_mode[False/True]` against the v0.6.6 source and it passed. So the confirmed fixture still exits 0 for `asserted` and 1 for `positive`, the labelled fixture exits 0 for both, and a mismatched disclosure exits 3, all on the old checker too.
  - The new T1 tests fail on v0.6.6, so they really detect the new behaviour.
- **T1 (labelled lines):**
  - Proposed/deontic on an unattended model that passes validation, with and without `--guidelines`: exactly one expected line per prose file.
  - Proposed/alethic, unnamed and declared on a fact type, comes out as `fact_types[assertion_has_polarity].constraints[0]`.
  - Confirmed/deontic declared inside an include, by ID: shown with its label, and the strict line is unchanged.
  - Conflicting lists stay separate. Quotes, newlines and ß are JSON-escaped. Duplicate codes are removed and upper/lower case are kept distinct.
- **Supertype probe:** a list declared on a supertype shows under the supertype, and a list on the subtype shows under the subtype. Neither appears under the other.
- **Eligibility:** status is restricted to `proposed`, `confirmed` or `rejected`, and modality is required with only `alethic` or `deontic` allowed. So comparing `rule.get("modality")` against a fixed set of pairs can't skip a constraint that relies on a default. `rejected` is correctly left out.
- **Excluded lists:** role-scoped, numeric, range and mixed lists produce no labelled line. Advisory codes never become an enum in the projection schema: an out-of-list literal still validates in both modes.
- **Matcher check (code fitted to its examples):** the change adds no regular expression, split or slice.
  - `rule.get("id") or location`, the `(status, modality)` membership test and `endswith((".txt", ".md"))` in the tests all handle their whole input class.
  - Extra inputs I tried: a root plus an include with unnamed lists, a subtype with its own list, and the escaped code `Q"\nß`. All gave correct output.
- **Tests:** the three named test files pass (425 tests). Of the other test files I ran — the extract, public-extract and prose-policy tests, `test_verify_cli`, `test_rf6_query_policy`, `test_rf2_pre_move_pins` and `test_mc1_model_includes` — four tests fail, and all four fail the same way on v0.6.6 source:
  - `test_rf2_pre_move_pins::test_standalone_pyrel_output_bytes`
  - `test_mc1_model_includes` T49, T50 and T51

  Since they also fail on v0.6.6, this change doesn't cause them.
- **Evidence files:** the new GF1 successor records are consumed by the RF5 and RF6 tests, and those pass.

## 3. What I could not check

- I didn't run `scripts/test_affected.py` or the full test suite, which would mean broader execution than a read-only review needs.
- I didn't check whether the two "conflicting" declarations are in conflict in a deeper sense than having different codes.

VERDICT: APPROVE
