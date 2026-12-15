# Plan amendment 1: fewer units, lighter gates

Amends [ontology-from-questions-plan.md](ontology-from-questions-plan.md) r4
(SHA-256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`).
The plan's bytes are unchanged; where this amendment and the plan differ,
this amendment governs. Dated 2026-12-13.

## Why

Phase OQ0 changed no product code and cost three plan panels, two diff-review
rounds and about 3.5 times its estimated size (record 011). The plan grew
from 6,600 to 12,000 words across three review cycles, every fix adding text
and most of it landing on OQ0. The owner asked for the work to be trimmed.

## A1. Units and order

The fifteen remaining phases run as seven units. A unit has one spec, one
diff review and one record. This replaces the order of plan section 8 and
rule B10.

| Unit | Phases | What it delivers |
|---|---|---|
| U1 | OQ1c | date aggregates and the normative home |
| U2 | OQ2a | the typed needs file and the round-trip check (the core) |
| -- | owner checkpoint | see A2 |
| U3 | OQ1b, OQ2c | the vocabulary catalogue and the confirmation gate |
| U4 | OQ1a, OQ1d, OQ2b | the finder, the run tooling and the gap report |
| U5 | OQ3a, OQ3c, OQ3b | the three skill changes for specification mode |
| U6 | OQ2d, OQ3d, OQ4a, OQ4b | forms over several firms, populate and extract, the rules skill, scoring |
| U7 | OQ5 | the end-to-end proof |

Inside a unit the phases keep the plan's order. If a unit's spec finds that
one of its gates needs a phase from a later unit, it says so and the owner
rules; it does not pull the phase in on its own.

## A2. The owner checkpoint after U2

After U2's record the run stops. The owner sees what U1 and U2 delivered and
what they cost, and rules one of: continue with U3 to U7 here; or close this
milestone at the core and move U3 to U7 to a successor milestone planned
with what was learned. Delegation (auto=true) does not cover this ruling.
The publication groups of plan section 8 are settled at the same point.

## A3. Specs

- One spec per unit, at `notes/phase-U<n>-spec.md`, of at most about 1,500
  words. It holds the obligations table, the design in brief, the decisions,
  and the test list. It does not restate the plan.
- A unit's gates are the gates of its phases as plan r4 section 4 writes
  them. A spec may not add a gate. It may defer one to the close with a
  reason, recorded as an open question.
- Before the spec is ruled, each statement about today's behaviour that a
  gate depends on is probed by running it, and the spec marks it measured,
  with the command. An unprobed statement is marked assumed.
- The spec states a size estimate in lines. No external review of a spec.
  The ruling is delegated (auto=true), recorded with the spec's SHA-256.

## A4. Diff review

- One Codex round per unit, one reviewer, prompt on stdin.
- Every finding is reproduced, then classed before any fix: blocking (a gate
  passes while the behaviour it names is wrong, or product behaviour is
  wrong), hardening, or completeness.
- Blocking findings are fixed, each with a regression test that fails
  before the fix. Hardening and completeness findings are not fixed in the
  unit; they become rows in the record's open questions.
- No second round unless the owner asks for one. The record says that the
  repaired bytes are unreviewed.

## A5. Size

The record compares the estimate with the result. If the implementation
passes twice the estimate before the gates are green, the run stops and
reports to the owner instead of finishing the unit.

## A6. OQ0 stays as it is

Later units read OQ0's ledger and fixtures. No unit moves a new obligation
onto OQ0. Where a unit needs an input OQ0 did not author, the unit authors
it in its own fixtures and says so. Where OQ0's ledger fixes an expected
value that a unit finds wrong, the unit records a refuted premise and the
changed value under a delegated ruling; it does not reopen OQ0.

## A7. Gates common to every unit

The unit's direct tests, the guard list of the repository's project rules,
and `uv run ruff check` over the files the unit changes. The repository-wide
lint is not a unit gate (record 011, question OQ0-Q3); it stays open for the
close.

## A8. Records

`NNN-phase-U<n>.md`, scope `phase-U<n>`, naming the phases the unit covers,
each phase's gate commands and exits verbatim. Rule B5's targets still
apply: a unit that owns a strict target makes it pass and removes its mark.

## What does not change

Rules B1 to B9 of plan section 0; the made-up material rule; the ban on
reading the planning folder from tests; every gate's content; the close
review by the six-seat panel; the decisions recorded in the plan; the
answers to questions 19 to 21 (record 009).
