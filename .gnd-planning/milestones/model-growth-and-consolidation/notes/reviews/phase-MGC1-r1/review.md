I reviewed this read-only and changed nothing; the working tree was the same before and after my runs. The verdict is **CHANGES_REQUESTED**, but only for wording and record gaps: every requested behaviour I tested works on `ed7adf10`.

**Inputs checked.** All three files match their SHA-256 values in the brief. `diff.patch` is the empty-file hash (0 bytes), so the only change under review is the untracked `MGC1-results.md`. No product or test code changed, so the standing check for code fitted to its examples has no new matcher to apply to.

## 1. Findings

**F1 — "returns both readings" is an overclaim (`MGC1-results.md:9`, K3).** The only K3 control, `tests/test_evolve_substitutions.py:114-122`, checks that the whole `fact_matches` row equals a dict with one `reading` key. That key holds only the existing reading, `{Customer} prepares {Order}`. The added reading `{GoldCustomer} collects {LargeOrder}` is not in the match. Issue #396 item 3 asks only for the existing readings, so the product meets the request; the record says more than any test shows.
- **Consequence:** whoever repeats K3 at close, as plan §11 requires, will look for an observation that no control makes.
- **Reproduce:** read lines 114-122, or run that test and print `report["fact_matches"]`.
- **Fix:** reword to "returns the existing fact ID, its reading and the substitution mapping."

**F2 — Instance-named grading of added `subtype_of` links is not mapped or tested (`MGC1-results.md:7`, K1; `tests/test_evolve_kind_report.py:82-94`).** The owner's comments on #396 extend item 1 to added subtype links (CoffeeBench → Benchmark and similar). The only subtype test checks `new_supertypes`, `sample_source` and `distinct_references`. It never checks `evidence_grade` on a subtype link, and the K1 row of the results does not mention subtype links. The code does the right thing. I ran `kind_evidence` with the owner's examples as subtypes of an existing `Benchmark`:

| Subtype and samples | Grade |
|---|---|
| CoffeeBench / 'CoffeeBench' | exact |
| SWMBenchmark / 'SWM-Bench' | singleton |
| LargeAudioLanguageModel / 3 values | multiple |
| MIRAGE / none | insufficient |

- **Consequence:** a regression that stopped grading subtype links would still pass every MGC1 control.
- **Fix:** either cite this as an unmapped observation under D1, or add the one-line grade check to the existing subtype test.

**F3 — The host isn't told to route the preview's `reading_collisions` (style; plan §11 H1 says only "host routing").** `unattended-growth.md:353` tells the host to pass back only the shape and kind reports after each round. `evolution-contract.md:767` documents the `reading_collisions` field, but no host-facing guide tells the grower to act on it. The H1 row cites the guide only for the kind report.
- **Consequence:** a host following the growth guide sees newly created identical readings only if it reads the evolution contract.
- #397 did not ask for host routing, so this is a gap in the H1 record rather than a missed issue requirement.

## 2. Checked and found true

- **The recorded command:** `scripts/test_affected.py` on the three modules gives **194 passed, exit 0**. The spec's pytest selection gives **43 passed**.
- **K1:** I graded the #396 examples that no test covers:

  | Type / reference | Grade |
  |---|---|
  | GPS / 'GPS', GPS / 'gps', D2P, MLAgent / 'ML-Agent', Agent0VL / 'Agent0-VL', FoldingAgent / 'Folding Agent', IndicDB | exact |
  | SRTJFramework / 'SRTJ', FlowMatchingMethod / 'Flow Matching' | modifier |
  | BrouwerBench / 'BrouwerBench v1' | singleton |
  | CoffeeBench / 'coffee bench' and 'Coffee_Bench'; Café / 'CAFÉ'; Straße / 'STRASSE' | exact |

  Each grade is what the issue asks for and matches the owner's v0.6.6 table.
- **K2:** the alternatives pairs (including the two for LabelNoiseModel), incomplete status on a limited scan, and preview plus apply with blast radius equal to the plain preview are all asserted.
- **K3:** the product oracle, the prefix kept when the budget runs out, preimage and current IDs after rename, delete, modify and replace, the charged long readings, and v1/v2 historical apply are all asserted.
- **F1:** `gnd validate` on the #397 repro fixture, in text and JSON, exits 0 and names both IDs under `fact:identical-reading`. Preview reports the new collision and its prior group, apply succeeds, and a rename preserving an old collision produces no entry. Reordered, repeated-role and upper-cased readings are excluded.
- **F2:** in the small fixture, `identical` scores 100 against 90 and 90 for the loose groups, so the strict score check is not vacuous. With 40 more facts, the 42-member role-players group scores 90, many near-name groups score 95, and the exact pair stays first at 100. `--max-items 0` exits 19 with `complete: false`.
- **H1:** `unattended-growth.md:492` gives CoffeeBench as a possible Benchmark row and ClinicalBenchmark as a genuine subtype. Line 497 covers fact matches, distinct relations and completeness. `gnd-consolidate/SKILL.md:72` documents the `identical` signal.
- **Matcher:** `exact_reading_key` (`vocabulary.py:39`) builds its key with the same `reading_text` that verbalization uses. So the collision check follows the issue's "identical after substitution" for every placeholder form, not just the fixture's.

## 3. Not checked

- The private 200-round replay and the cross-paper reuse numbers; they are out of scope, and the record makes no such claim.
- #397 item 3, the verbalization marker, which D2 defers.
- Whether the gate commit's files differ from the working tree; there are no tracked changes, so I took them as the same.

VERDICT: CHANGES_REQUESTED
