# Unit U1 spec: date aggregates and the normative home (phase OQ1c)

Governed by plan r4 section 4, "OQ1c", and
[plan amendment 1](plan-amendment-1.md). This spec does not restate them.
Dated 2026-12-13.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | `min` and `max` accept Date and DateTime and return the input text | OQ1c deliverable | T1, T3, T4 |
| O2 | DateTime is ordered by instant; equal instants give the text that sorts first | OQ1c deliverable | T4, T5 |
| O3 | A group that mixes values with and without an offset gives no result | OQ1c deliverable | T6 |
| O4 | `sum` and `avg` over Date and DateTime stay refused: four refusals | OQ1c gate 5 | T7 |
| O5 | The comparison-and-negation form stays pinned | OQ1c gate 2 | T2 |
| O6 | Q11's Decimal sum across three scales is pinned at 37850000 | OQ1c gate 6 | T8 |
| O7 | Strict target X10 passes; its mark and reproduction are removed | B5, A8 | T9 |
| O8 | The normative home states what the code does; `formats.md` cites it | OQ1c deliverable | T10 |
| O9 | `gnd-model-from-text` loses three stale statements; money names Decimal | OQ1c deliverable | T11 |

## Today's behaviour (probed on `4ffe7f0a`)

Each probe binds a derived fact type onto a copy of the repaired model with
the OQ0 support helper (`write_bound_model`), then runs the named command.

| # | Statement | Status | Command and result |
|---|---|---|---|
| S1 | `min`, `max`, `sum`, `avg` over the DateTime role `published_at` are refused | measured | `gnd validate`: exit 3, `semantic:aggregate-input-type`, four times |
| S2 | The same four over the Date role, on the grown model, are refused with the same code | measured for `max` (OQ0 test r10); assumed for the other three until T7 | `gnd validate`: exit 3 |
| S3 | On the repaired model an aggregate `over: [$o]` is refused before the input type is read, because `observation` has an external reference and so no primitive | measured | `gnd validate`: exit 3, `semantic:aggregate-over-unbound` |
| S4 | The comparison-and-negation form matches Q09 on the repaired population; a claim of 2026-Q3 for Cobwell fails | measured | `gnd check` repaired model and population: exit 0; altered claim: exit 1 |
| S5 | Q11's sum of `mul(amount, power)` with the quarter fixed and `over: [$firm]` equals 37850000 | measured | `gnd check`: exit 0; a claim of 37850001: exit 1 |
| S6 | An aggregate that fails while it is evaluated gives an `unchecked` verdict, not a refusal | measured | `api.check_with_extensions` on a Rational sum past the width limit: exit code 4, `term:exact-value-too-wide` |
| S7 | `gnd.values.canonical_scalar` already reads a Date as its day and a DateTime as its UTC instant, and tells offset-aware from offset-naive | measured (read, and used by the prototype probe) | n/a |
| S8 | One evaluator computes aggregates (`gnd.extensions._aggregate_bindings`); validation decides admission (`analyze_aggregate`) | measured by search | `grep` for `aggregate` over `src/gnd` |
| S9 | A derived fact type that no population claims makes `gnd check` exit 4 | measured | the two-step target with only the outer claim: exit 4 |

## Design in brief

- `gnd.model._validation.analyze_aggregate`: `min` and `max` admit a Date or
  DateTime `of`; the result primitive is the input primitive. `sum` and `avg`
  keep `semantic:aggregate-input-type`.
- `gnd.extensions._aggregate_bindings`: for a Date or DateTime input the
  group's values are ordered by `canonical_scalar` (S7) and the result is the
  chosen input text, unchanged. No new parser is written.
- Documentation and skill text: see D7 and D8.

## Decisions

- **D1. Result text.** The result is one of the inputs, byte for byte. A
  claim that writes the same instant differently does not match it. This is
  what "materialize the input primitive" means for a text-carried value.
- **D2. Ties.** Among inputs of one instant, `min` and `max` both return the
  text that sorts first by code point, so row order cannot change the result.
- **D3. Mixed offsets (deviation from the gate's exit code).** A group that
  mixes offset-aware and offset-naive values makes the relation unavailable
  with reason `aggregate:mixed-offset`; `gnd check` reports it `unchecked`
  and exits 4. Plan r4 writes "refused, exit 3". S6 shows that every failure
  met while an aggregate is evaluated is `unchecked` today, and exit 3 is
  kept for a model or population file that is refused as input. Both DateTime
  forms are valid population values, so the file is not invalid; only this
  comparison has no answer. A second route to exit 3 for one reason code
  would be a special case. T6 therefore asserts exit 4 and the reason. This
  changes one expected value of a plan gate under the delegated ruling; it
  is recorded as a refuted premise and as an open question the owner may
  overrule.
- **D4. The target binding on the repaired model.** S3 forbids `over: [$o]`
  there. The target is two derived fact types: the latest quarter-end per
  firm, a `max` over `period_end` of the existing derived
  `firm_reported_period_ending` with `over: [$p]`; and its join back to that
  fact type, giving firm and quarter. Both are claimed (S9). X10 keeps OQ0's
  binding on the grown model, where `over: [$o]` is legal. S3 itself is not
  repaired here: it is an open question for U2, whose bindings will meet it.
- **D5. Inputs OQ0 did not author (A6).** The target bindings, the first
  quarter binding, the publication-time bindings, the offset-less copy and
  the Q11 sum binding are authored in this unit's test module. Every name in
  them is already in OQ0's roster.
- **D6. Retiring X10's reproduction.** The ledger gains a third target kind,
  `met`: the target test carries no mark and the row may have no
  reproduction. Finding 10 becomes `met` with `met_by: OQ1c`; its `observed`
  text stays as history. OQ0's structural tests accept the kind. Later units
  use the same kind for their targets. The half of finding 10 that OQ4a owns
  (the stored fact type in `covers`) stays a fact of the grown model and is
  not asserted any more by a reproduction.
- **D7. Normative home.** In `representation-format.md`: the "Exact
  aggregates" paragraph, the refusal table row and the layer-2 table row say
  which input kinds each function takes and what it materializes (Integer;
  Decimal, Rational, Float and Number since `exact-numeric-aggregates`; Date
  and DateTime for `min` and `max`), the tie and mixed-offset rules, and the
  `round` paragraph no longer says that no decimal or rational scalar
  exists. `docs/reference/formats.md` gains one short paragraph on Date and
  DateTime aggregates that links to the home.
- **D8. Skill.** `gnd-model-from-text`: the three statements that
  aggregation is not expressible (`SKILL.md`, `csdp-workflow.md`,
  `unattended-growth.md` step 3) are replaced by a pointer to the home; the
  typed-primitive guidance names `Decimal` for money.
- **D9. Not in scope.** Exporters (PyRel, Souffle, Lean), `why-not`, and
  `where` comparisons over DateTime in derivation bodies are not changed and
  not gated. What each does with a Date `max` is an open question in the
  record, probed where cheap.

## Tests

New module `tests/test_oq1c_date_aggregates.py`, under the planning guard.

| Test | Gate | Asserts |
|---|---|---|
| T1 | 1 | repaired population: `gnd check` with the three Q09 claims exits 0; 2026-Q3 for Cobwell exits 1 |
| T2 | 2 | the comparison-and-negation form: exit 0, and exit 1 on the wrong claim |
| T3 | 3 | `min`: 2026-Q1 for all three firms, exit 0; a wrong claim exits 1 |
| T4 | 4 | publication times: `max` and `min` equal the ledger's values, exit 0; the greatest text as the `max` claim exits 1 |
| T5 | 4 | two texts of one instant: the result is the one that sorts first, in both row orders |
| T6 | 4 | the offset-less copy: exit 4, `aggregate:mixed-offset`, for `min` and `max` (D3) |
| T7 | 5 | `sum` and `avg` over Date and DateTime: `gnd validate` exit 3, `semantic:aggregate-input-type`, four cases |
| T8 | 6 | Q11: 37850000 exits 0; 37850001 exits 1 |
| T9 | B5 | X10 unmarked and passing; the ledger and OQ0's structural tests on the `met` kind |
| T10 | docs | the home names Date and DateTime for `min` and `max` and no longer says "Integer-valued" only; `formats.md` links to it |
| T11 | docs | the three stale statements are gone and money names Decimal |

Affected consumers in the focused gate: `tests/test_exact_numeric_aggregates_phase1.py`
to `phase3.py`, `tests/test_v62_phase4_validation.py`,
`tests/test_oq0_regression_case.py`, `tests/test_model_validation.py`,
`tests/test_public_aggregate_surface_corpus_controls.py`, and the guard
list (which holds `tests/test_packaged_skills.py`).

## Size estimate

| Part | Lines |
|---|---|
| Product code | 50 |
| New test module | 260 |
| OQ0 module and ledger edits | 40 |
| Documentation and skill text | 90 |
| Total | 440 |

The stop line of amendment A5 is 880 changed lines.
