---
milestone: ontology-from-questions
station: phase-OQ0-spec-gate
scope: phase-OQ0-spec-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner approved .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md sha256 decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8"
    exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md
    sha256: decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8
  - path: .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md
    sha256: 85f16bd1fd9ad1c08b2972a0f187c9c4bf9d5e9be6656f8c00d5d713cac218fc
---

# OQ0 spec gate

ruling: owner approved .gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md sha256 decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8

## Claim

The owner approved the OQ0 spec's r2 at the digest above, with decisions D7
to D10 as proposed. The phase may now be implemented. It has not been
started.

## Gate output (verbatim)

Asked on 2026-12-13: "Do you approve the OQ0 spec r2 with D7 to D10 as
proposed, want it reviewed first, or want changes?" The owner answered in
chat: "Approve spec r2". The source of authority is the owner's own message.
It was not delegated.

Ruled with the approval:

- **D7 (a).** Every run of capitalized words in a fixture string must be in
  the roster or in the allowlist of ordinary words kept in the names file; a
  planted unlisted name must fail the check.
- **D8 (a).** The grown model proposes four rules: the closed list, the
  measure rule, the period rule, and a wrong acquired-once rule.
- **D9 (a).** The unconstrained fact type kept with a reason is one of two
  name facts on the firm; the reason is held in the ledger.
- **D10 (a).** The DateTime instance is a publication time per report, on a
  document entity in the repaired model only.

The spec's bytes are unchanged by the approval. Its status line still reads
"awaiting the owner's spec gate"; this record is where the approval is held.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md`, sha256 `decc0908028c7889d942e22be36c37d2145600d0581bf3833d821493678a97b8` (r2, approved)

## Boundary

- No review ran on the spec before the approval.
- No test corpus exists yet, so this gate carries no red run; the phase's
  first step authors the corpus and its tests.
- Local branch only. Nothing has been pushed.

## Open questions

None for this gate. Starting the phase is the owner's call.
