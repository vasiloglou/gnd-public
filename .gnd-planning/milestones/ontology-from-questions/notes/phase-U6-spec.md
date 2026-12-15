# Unit U6 spec: rules, acceptance and scoring (phases OQ2d, OQ3d, OQ4a, OQ4b)

Governed by plan r4 section 4, "OQ2d", "OQ3d", "OQ4a" and "OQ4b", and plan
amendments 1 to 5. This spec does not restate them. Dated 2026-12-14.

## Obligations

| # | Obligation | Source | Test |
|---|---|---|---|
| O1 | A measurement, on the regression case, of which of combined, largest of, how many and grew fastest today's joins, negation and aggregates express | OQ2d | M1 |
| O2 | Over the repaired population `gnd check` matches the answer key for Q11 to Q14 (exit 0) and a wrong claim for each exits 1; ranking by absolute change is a wrong claim for Q13; the tie case returns exactly the two firms | OQ2d | M2, M3 |
| O3 | An acceptance command marks, by kind, the instances a confirmed required-part rule leaves incomplete, each with its reason. It exits 0, removes nothing and blocks nothing; the population is unchanged byte for byte | OQ3d | A1 |
| O4 | On the repaired gold facts plus the ledger's three incomplete observations it marks exactly those 3 and leaves 38 usable | OQ3d | A1 |
| O5 | Rules read only usable instances through an accepted-view population; hand-written rules for Q01 and Q02 over the view return the answer key | OQ3d | A2 |
| O6 | The assisted-extraction text of `gnd-populate` and `gnd-extract` names the catalogue | OQ3d | A3 |
| O7 | A packaged skill `gnd-question-rules`: one rule per question, each answer classed as reported or computed, the aggregate forms, what cannot be expressed, a test of each rule on made-up cases | OQ4a | R1 |
| O8 | The rules for all 14 regression questions return the answer key on the repaired gold population, 14 of 14, through acceptance; and again on the population with the 3 incomplete observations | OQ4a | R2 |
| O9 | A scoring command over an extraction, the expected facts and the cases: six scores as exact fractions, equal to the ledger's key on the extraction with the three planted errors, and all 1 on the error-free one | OQ4b | S1, S2 |
| O10 | The readiness report holds the six scores and leaves every field of OQ3b as it was; a hostile file exits 3 | OQ4b | S3, S4 |
| O11 | A test on unrelated material for every new reader, check and command; one normative home per format; the component index; the guard list | C1, B7, E2 | X1 |

## Today's behaviour (measured at commit `67abdf70`)

The four questions were written as structured derived fact types over the
repaired model and evaluated on the repaired population with the checker's
own evaluator.

| Question | Form used | Result |
|---|---|---|
| Q11 combined | `sum` of `mul(amount, power)` over the firm | 37850000 |
| Q12 largest of | a helper fact type "revenue is exceeded" with a `where` comparison, then negation | Alderbrook Pantry plc; with the ledger's tie, the two firms |
| Q13 grew fastest | the same pattern; the two ratios are compared by cross-multiplying, so the arithmetic is exact | Cobwell Instruments plc |
| Q14 how many | `count` over the division's name | 2 |

All four are expressible today. Two limits were met and are worked around
inside the language: an aggregate's `over` variable needs a primitive, so an
externally identified entity is counted by a value that identifies it; and a
Decimal is compared with a Decimal term, not with an integer literal.

The set of firms is not a rule parameter today: a rule's literal is one
value. It enters as a role. A fact type declared with the rules holds the
firms a question names, each instance fills it, and the rules join it. With
two of the three firms the same rules return that pair's sum and largest.

## Design in brief

### Question rules (`gnd.questionrules`, `gnd rules check`)

A rules file (`gnd-question-rules-v1`) holds declarations and a question
list. `object_types` and `fact_types` are written as a model declares them:
derived fact types, their helpers, and the asserted fact types that hold a
question's set. Each question names its `result` fact type, its `answer`
class (`reported` or `computed`), `parameters` (name to role of the result),
`sets` (name to a role of a declared asserted fact type), `returns` (answer
column to role of the result) and optionally the `needs` it answers. A
question that cannot be written has `inexpressible` with the reason, and no
result. A `reported` answer's rule has no aggregate and no computed head.

A cases file (`gnd-question-cases-v1`) holds made-up or expected cases: an
id, a question, parameter values and the expected rows.

`gnd rules check MODEL RULES --population FILE --cases FILE` binds the
declarations to the model as the needs check binds its probe, evaluates each
result with the checker's evaluator, keeps the rows whose parameter roles
hold the case's values, projects the `returns` columns and compares them
with the expected rows as sets of typed values. It prints
`gnd-question-rules-report-v1` and exits 0 when every case passes, 1 when
one fails or its question is inexpressible, 3 for a refused input, 66 and
74 as elsewhere. The binding of extra declarations is factored out of
`gnd.needs.check` and shared.

### Acceptance (`gnd.acceptance`, `gnd accept`)

`gnd accept MODEL POPULATION [--view FILE]` runs the checker and reads the
verdicts of confirmed mandatory rules. An instance a verdict names is
unusable, with the rule as its reason. The report (`gnd-acceptance-v1`)
lists, for each entity type that plays a role of such a rule, its instances,
how many are usable and the unusable ones with their reasons. With `--view`
it writes the accepted view: a copy of the population without the rows in
which an unusable instance plays a role of its type, and without the claims
of derived fact types, which were made about the whole population. The
input file is never written. Exit 0 when it ran, whatever it marked; 3 for a
population the model refuses.

### Scoring (`gnd.scoring`, `gnd score`, `gnd ontology run readiness --scores`)

`gnd score MODEL --rules R --cases C --expected GOLD --extracted FILE
--scoring SPEC [--needs NEEDS]` prints `gnd-scores-v1` with six fields, each
an exact fraction as text. The scoring spec (`gnd-scoring-v1`) names the
entity type scored, the roles that say where an instance was read (its
source unit) and the role whose value a source unit must hold once.

- `recall`, `precision`: an instance is described by every row it plays a
  role in, without its own key. The instances of the extraction that have
  the description of an expected instance are right.
- `captions_on_one_measure`: source units of the expected facts whose
  extracted instances hold exactly one value of the named role.
- `rules_that_run`, `answers_right`: cases that return a row, and cases
  whose rows equal the expected rows, over the cases, on the extraction.
- `needs_that_rejoin`: needs all of whose questions' cases are right.

The readiness report takes `--scores FILE` and adds a `scores` field with
the six; no other field changes and the scores do not decide readiness.

### The skills

`gnd-question-rules` is the 36th packaged skill. Its worked example is small
and made up (a tool-hire shop): a model, a population, a rules file and a
cases file that pass `gnd rules check`. The rules for the 14 regression
questions are a test fixture, not skill content. `gnd-populate` and
`gnd-extract` gain the instruction to give the extractor the catalogue's
definitions, aliases and exclusions.

## Decisions (delegated)

| # | Decision | Reason |
|---|---|---|
| 1 | No direct form is added. OQ2d pins the four answers, the wrong claims and the tie case, and the rules skill documents the four patterns | the measurement found every question expressible; the plan gives this ruling to the owner, and the smaller change is taken under the delegation (question U6-Q1) |
| 2 | The set of firms enters as a role of a fact type declared with the rules | PP §5.2's open point, decided by the measurement; a literal holds one value |
| 3 | `gnd rules check` compares rows from the checker's evaluator with the expected rows. The plan's words are "`gnd check` exit 0"; the four OQ2d answers are also shown through `gnd check` with a claim | one evaluator; a claim per case through the CLI would add nothing a reviewer could not read from the rows |
| 4 | The caption score counts source units, which the scoring spec names by role, not printed lines. The ledger's definition and by-hand note are amended; its expected fraction, 18/19, does not change | the model holds no line, and a rule that parsed the line out of a reference would be fitted to the fixture |
| 5 | The command names are `gnd rules check`, `gnd accept` and `gnd score` (plan question 10) | short, and none collides with a present command |
| 6 | The 14 regression rules are a fixture, and the skill's example is separate | a skill's example is read by an agent, and 14 rules over a 37-fact-type model would bury the procedure |

## Tests

M1 to M3 the measurement, the four answers and the tie; A1 to A3
acceptance; R1, R2 the skill and the 14 rules; S1 to S4 scoring and
readiness; X1 unrelated material (the tool-hire example, the lending
library) and the pages.

## Size

Estimate, hand-written lines: 2,900 (rules 380, acceptance 200, scoring 260,
commands 150, skill, pages and example 520, tests 900, fixtures 490). Stop
line 5,800 (A5).

## Out of scope

A live run (OQ5); direct forms for largest-of and fastest (decision 1);
calibration of extraction rates, which `gnd fidelity` owns.

## Ruling

Delegated approval (auto=true), 2026-12-14, under the owner's instruction
relayed by the starting session on that date ("carry on with U4 ... and then
go through U5 to U7 under amendment 5 without waiting for me"). Scope: this
spec for unit U6. It is not the owner's reading of the spec.
