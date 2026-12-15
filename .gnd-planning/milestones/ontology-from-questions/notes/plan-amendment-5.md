# Plan amendment 5: the milestone is reopened for units U3 to U7

Amends [ontology-from-questions-plan.md](ontology-from-questions-plan.md) r4
(SHA-256 `85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc`)
as amendments 1 to 4 left it. The plan's bytes are unchanged; where this
amendment and an earlier one differ, this amendment governs. Dated
2026-12-14.

## Why

After the close at the core (record 019) and the code-only push (record
020), the owner said, verbatim: "ok,let's continue, in the end we will see
all the planning files and we will decide what to include". The starting
session relayed it with the instruction to run units U3 to U7 here, under
the delegation (auto=true) as before. This session did not see the owner's
message itself.

## E1. Scope (replaces amendment 4, D1)

Units U3 to U7 of amendment 1 are back in this milestone, in amendment 1's
grouping and order. Record 019 stands as the record of the close at the
core; it is no longer the milestone's last record. The section "The
successor milestone" of record 019 now describes the rest of this
milestone, and its "preconditions the carried rows set" are inputs to the
units' specs. The sweep rows record 019 carried "to the successor" are
carried to the unit that owns the phase, or to the final close.

Amendment 4, D5, is read again over the whole plan: item 1 over every
phase, by unit; item 2 (the five end-to-end cases) is a completion
criterion again; item 3 is met anew by the final close record; item 4 and
the group closure gate stay deferred to the owner (E6).

## E2. Rules that stay

Amendment 1: one spec per unit of about 1,500 words, each statement about
today's behaviour probed (A3); findings reproduced and classed, blocking
ones fixed with a test that fails first, the rest deferred (A4); the stop at
twice the estimate (A5); OQ0 stays as it is (A6); the unit gates (A7) and
records (A8). Amendment 2, B1: the guard list once per unit, and once more
after a review that changes product code (amendment 4, D3 row 12).
Amendment 3: a test on an unrelated model for every new check or reader
(C1); what the size rule counts (C2); the review brief asks for rules
fitted to the regression case (C3). Amendment 4, D2: the lint gate is ruff
over the files the milestone changes.

Added from record 019's lessons: a spec makes no use of an uncommitted
prototype of the unit's change; it probes today's behaviour by running
today's commands (lesson 5). `uv run python scripts/components_index.py
--check` and `changed --base` are in every unit's gate list (lesson 6). A
unit whose core is a search states in its spec why the search is complete
(amendment 4, D4).

## E3. Reviews (replaces amendment 2, B2, from here)

One Codex round per unit, run when the unit's gates are green, over that
unit's diff: one reviewer, the brief on standard input, under A4 and C3.
The unit boundary is the review checkpoint. The reason is record 018's
finding that a large reviewed diff and a repair round each add defects;
four units in one round would repeat it. No second round unless the owner
asks; the record says the repaired bytes are unreviewed.

## E4. An entry round on the needs module, before U3

The needs module and its reader as repaired after the second round
(`src/gnd/needs.py` at the bytes of commit `bed36c5b`) have had no review,
and later units build on them (OQ2b, OQ3a, OQ3c, OQ3b, OQ5). One Codex
round reads them before U3's implementation starts. It is recorded on its
own, under A4: blocking findings fixed with a failing-first test, the rest
deferred. It is the third round over this module; no fourth unless the
owner asks.

## E5. Stops

The owner checkpoint of amendment 1, A2, was taken (record 017). No other
owner checkpoint is planned. The run stops at the final close, or earlier
where A1 (a gate needs a later unit), A5 (twice the estimate) or the intake
(something it does not cover) says so.

## E6. The final close

The final close record replaces nothing in record 019 and carries, beside
what the record format asks:

- an inventory of every file under the milestone folder, one line each,
  with a suggested flag, public or private, for the owner's decision on
  what is published;
- the replay of every unit's gates, the disposition of findings 1 to 15,
  and the sweep, over the whole milestone.

Plan section 8's four publication groups and the group closure gate are not
run. The owner decides what is published after reading the planning files;
rule B4 stays unproved until a published-only tree is built.

The intake authorized one six-seat panel run at close, and record 019 used
it. A second panel run at the final close is a paid call the intake does
not cover; it is put to the owner before the close (question PA5-Q1).

## What does not change

Rules B1 to B9 of plan section 0; the made-up material rule; the ban on
reading the planning folder from tests; every gate's content; local
delivery: this branch is not pushed, and the branch
`ontology-from-questions-code` on origin (record 020) is not updated.
Merge, publication and certification each need their own owner request.
The one live language-model run at OQ5 stays authorized by the intake.
