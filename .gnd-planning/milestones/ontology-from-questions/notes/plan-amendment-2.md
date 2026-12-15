# Plan amendment 2: the guard list once per unit, the review at the checkpoints

Amends [plan amendment 1](plan-amendment-1.md) (SHA-256
`5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958`), sections
A4 and A7. Where the two differ, this amendment governs. It applies from
unit U2; U1 keeps its own completed review (record 013). Dated 2026-12-13.

## Why

Unit U1 took 54 minutes, and most of the waiting was the guard list, run in
full three times at 9 to 12.5 minutes each (record 013, question U1-Q7).

## B1. The guard list runs once per unit (amends A7)

The guard list of the project rules runs once, after the unit's
implementation and its direct and focused tests are green. Its failures are
repaired in the unit, and the tests that failed are rerun, not the whole
list. The unit's direct tests and focused affected-consumer tests run as
often as the work needs. The record says which run the guard-list line comes
from and which bytes it covered.

## B2. One review round per checkpoint (amends A4)

The per-unit Codex round is replaced by one round at each checkpoint:

| Checkpoint | Covers |
|---|---|
| after U2 | U1's repaired bytes and U2 |
| the next checkpoint | U3 to U6 |

The rules of A4 are unchanged: one Codex round, one reviewer, prompt on
stdin; every finding reproduced and classed; only blocking findings fixed,
each with a test that fails first; the rest deferred to open questions; no
second round unless the owner asks. The findings of the round after U2 are
recorded in U2's record, with a row in U1's open questions pointing there.

## B3. Left for the checkpoint after U2

Whether U3 to U6 become one unit is the owner's decision at that checkpoint,
with the decisions amendment 1 section A2 already places there.

## What does not change

Everything else in amendment 1; the close review by the six-seat panel.
