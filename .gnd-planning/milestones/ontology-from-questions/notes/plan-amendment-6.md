# Plan amendment 6: the milestone is cut to the minimum

Amends [ontology-from-questions-plan.md](ontology-from-questions-plan.md) r4
(SHA-256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`)
as amendments 1 to 5 left it. The plan's bytes are unchanged; where this
amendment and an earlier one differ, this amendment governs. Dated
2026-12-14.

## Why

While unit U6 was in its review step the owner said, verbatim: "pause and
cut it to the minimum. Then merge it to gnd-public and create a new
milestone". The starting session relayed it with the cut below. This
session did not see the owner's message itself.

## F1. What stays as it landed

Units U3, U4 and U5 were committed before the ruling (records 023, 024 and
025), each with its gates and its one Codex round. They stay. The relayed
cut asked for U5 as skill text only and assumed it was not yet committed;
it was (commit `67abdf70`), and the starting session ruled that it stays as
committed.

## F2. Unit U6 is dropped and parked

U6 (plan phases OQ2d, OQ3d, OQ4a and OQ4b) leaves this milestone. Its spec
(`phase-U6-spec.md`, commit `90a8ae2e`) stays in the folder as a record of
what was planned; nothing of it is in force. The work stood as follows when
it stopped:

| Part | State |
|---|---|
| `gnd rules check`: a rules file with one derived result for each question, checked against cases | implemented, its tests green |
| `gnd accept`: marks instances that lack a required part; the accepted view | implemented, its tests green |
| `gnd score`: six scores of an extraction as exact fractions | implemented, its tests green |
| `gnd ontology run readiness --scores` | implemented, its tests green |
| Packaged skill `gnd-question-rules` with a worked example and three format pages | written |
| Four test modules (`test_oq2d_rule_forms.py`, `test_oq3d_acceptance.py`, `test_oq4a_question_rules.py`, `test_oq4b_scores.py`) and the rules for the 14 regression questions as a fixture | written, passing |
| The Codex round | started and stopped before it returned; no findings exist |
| The affected-tests gate, the record | not done |

All of it is one unreviewed commit, `9d71afeb`, on the local branch
`ontology-from-questions-u6-parked`. That branch is not pushed and is not
for merge. The milestone branch holds none of it.

One measurement of U6 is worth carrying, and it is unreviewed: the four
question forms the plan asked about (combined, largest of, how many, grew
fastest) were all written with today's joins, negation, aggregates and
exact arithmetic, with the set a question names held as a role. No new rule
form was needed.

## F3. Unit U7 is one run

U7 (plan phase OQ5) is one run on made-up material: from questions to a
needs file to `gnd needs check` passing, written up in a short record. The
five-case end-to-end proof of the plan is not built. No code is added for
it. If the run cannot be done without a piece of U6, only that piece is
taken, the record says so, and one Codex round reads it.

## F4. Not in this milestone

- The automated end-to-end cases of OQ5 and the completion criterion of
  amendment 4, D5, item 2.
- Rules, acceptance and scoring (U6, F2).
- Two error-message hints found downstream: `semantic:aggregate-where-scope`
  (and `semantic:derivation-term-unbound` on a `where` term of an
  aggregating rule) should name the two-rule form, a lower rule that
  filters and an upper rule that aggregates; `semantic:reading-placeholders`
  should say when a reading's placeholders are in another order than the
  roles. The two-rule form works today, so this is guidance and not a
  missing ability. It is the first issue of the next milestone.

## F5. The close

A short close record replaces the final close of amendment 5, E6. It
carries one run of the guard list on the final code, the open questions
for the owner, and the inventory of every file under the milestone folder
with a one-line description and a suggested public or private flag. The
replay of every unit's gates and a close review are not run. Nothing is
pushed, opened or merged from this session; the starting session does that
after the owner chooses the files.
