---
milestone: ontology-from-questions
station: owner-checkpoint
scope: owner-checkpoint
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner in person, three choices in chat on 2026-12-14 (close at the core; one more Codex round on the repaired bytes; the repository-wide lint is not in the exit gate), relayed by the starting session"
    exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/013-phase-U1.md
    sha256: 0095b518064b9b6fe534274fa96863f263b8bbd033127b2ae2a2d790ac687206
  - path: .gnd-planning/milestones/ontology-from-questions/015-phase-U2.md
    sha256: 981a14fc1ddbe44748b7b3cba9d36bfa1b66ef5354a9e07f8fc223abdd029b70
  - path: .gnd-planning/milestones/ontology-from-questions/notes/plan-amendment-1.md
    sha256: 5cb33dbec0b930e7eae689de28e12c6282392cd91ad316cbf6e8d2e8b878d958
---

# The owner's checkpoint after U2

## Claim

At the checkpoint that plan amendment 1, section A2, places after U2, the
owner ruled in person: the milestone closes at the core, with OQ0, U1 and
U2; one more Codex round reads the repaired bytes of U1 and U2 first; and
the repository-wide lint is not part of the milestone's exit gate. This is
not a delegated ruling: A2 says delegation (auto=true) does not cover it.

## Gate output (verbatim)

The owner's three choices, as the starting session relayed them on
2026-12-14, each an answer to a question that session put after reading
records 013 and 015:

- "Close at the core (Recommended)": finish this milestone with U1 and U2;
  U3 to U7 become a successor milestone, planned short with what was
  learned.
- "Yes, one more round (Recommended)": one Codex round over the repaired
  bytes only; fix blocking findings with failing-first tests; defer the
  rest; no third round.
- "Exclude from exit gate (Recommended)": the milestone's lint gate is ruff
  over the files it changes; the 116 pre-existing errors are a residual for
  a separate maintenance pass.

The words after each colon are the starting session's description of the
choice. This session did not see the owner's messages themselves.

## What the ruling settles

| Open question | Settled as |
|---|---|
| Continue with U3 to U7 here, or close at the core (A2) | close at the core |
| PA2-Q1: whether U3 to U6 become one unit | not decided here; a matter for the successor milestone's plan |
| U2-Q8: a second review round on the repaired bytes | one more round, same rules, no third |
| The repository-wide lint (plan section 9, A7) | not an exit gate of this milestone; a residual for a maintenance pass |
| Publication (plan section 8) | not ruled; on hold with the push to origin |

## A breach of the ordering rule: code before the spec was ruled

The protocol rules a unit's spec before its implementation starts. In both
units an uncommitted prototype of the product change was written before
the spec was ruled.

- **U2.** A prototype of the needs check (a reader, the three checks of a
  binding's text, the made-up instances, neighbours and the two-instance
  check; 671 lines as it stands in the scratch folder, where it also served later runs) was written in a scratch folder outside the
  repository between 23:34 and 23:57 on 2026-12-13, when the spec was
  committed with its delegated ruling. It was run over both fixture models
  of the regression case to measure the spec's probes S1 to S7: that the
  rules give the ledger's outcomes on the grown model and 15 passes on the
  repaired one, what the part rename of decision D7 and the rule of D6
  change, and what inlining reference rows saves. The spec says "Probes ran
  an uncommitted prototype". After the ruling the product module
  `src/gnd/needs.py` was written from that prototype; it was not written
  afresh from the spec.
- **U1.** The same happened on a smaller scale: a prototype of the change
  to `analyze_aggregate` and the evaluator was written to probe what a set
  of mixed DateTime forms does at the command line (record 013,
  "Deviations").

What this cost: the spec's decisions were made with an implementation
already in hand, so the spec described that implementation rather than
constraining one. Rules that the joint review later found wrong (part order,
atom order, the choice of made-up values) were in the prototype before the
spec was ruled and were not examined at the ruling. Amendment 1, section A3,
asks that statements about today's behaviour be probed; it does not license
writing the change itself as the probe. No gate, test or record was altered
to hide this; record 015 lists it under "Deviations" without calling it a
breach, and this record does.

## Boundary

- No review ran on this record.
- The owner's ruling covers the three choices above and nothing else:
  publication, the push to origin, merging and certification each still
  need their own owner request.
- Local branch only. Nothing has been pushed.

## Open questions

| ID | Question | Owner |
|---|---|---|
| CP-Q1 | For the successor milestone: how a unit probes today's behaviour before its spec without writing the change (for example, probes limited to existing commands, or a spec ruled in two steps) | the owner, at the successor's plan |
