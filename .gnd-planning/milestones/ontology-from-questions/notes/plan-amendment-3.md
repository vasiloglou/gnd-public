# Plan amendment 3: general checks, what the size rule counts, the review brief

Amends [plan amendment 1](plan-amendment-1.md) (SHA-256
`5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958`), sections
A3 and A5, and [plan amendment 2](plan-amendment-2.md) (SHA-256
`69ccc8fd737dd161ad3c20f1e1ee303920153baaaa2a3085a7f81ebe40aa4309`), section
B2. Where they differ, this amendment governs. It applies from unit U3.
Dated 2026-12-14.

## Why

The owner asked that the code of this milestone be general, "not custom
hacks and fragile case by case checks". Run on two models from other
domains at the checkpoint after U2, the needs check showed two defects that
no test on the regression case or on the unit's own made-up model had shown
(record 015). And U2's size was measured against an estimate that did not
say what it counts.

## C1. A test on an unrelated model (amends A3)

Every check or reader that a unit from U3 onward adds ships with at least
one test on a model that has nothing to do with the regression case: a
model the repository already holds for another purpose, not one written for
this milestone. The unit's spec names that test in its test list, with the
model's path. Inputs the model lacks (a needs file, a population) are made
up for the test and kept under
`tests/fixtures/ontology-from-questions/other-domain/`; the model stays
where it is. A wrong result on such a model is a blocking finding of the
unit.

## C2. What the size rule counts (amends A5)

The estimate and the stop line of A5 count lines written by hand in product
code, tests and reference pages. Generated files (inventories, successor
files, goldens), review packets and planning notes are listed separately in
the record and do not count toward the stop line. The record names each
generated file and what produced it.

## C3. The review brief (amends B2)

The brief of each checkpoint's Codex round asks the reviewer, beside its
other questions, to name any rule that works only for the shapes of the
regression case: its names, its sizes, the order of its parts or atoms, its
primitives. Such a rule is a blocking finding.

## What does not change

Everything else in amendments 1 and 2; the close review by the six-seat
panel.
