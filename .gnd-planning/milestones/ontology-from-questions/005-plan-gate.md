---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner chose to amend .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 50e81efc3d21e5c42ebee30700b4c7e64862ad42a7c05c17ca67eba1a98e7ea7 to r3 with fixes F01 to F13 of 004-plan-gate.md"
    exit: "n/a -- ruling"
---

# Plan amended to r3, awaiting the owner's gate

## Claim

The owner chose to amend plan draft r2 with the thirteen fixes of the r4
review (004-plan-gate.md). Draft r3 is written. **r3 is not approved.** The
owner's approval of r1 in 001-plan-gate.md still stands for r1's bytes only.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-13, answering "Amend to r3: I write
r3 with the 13 fixes and bring it back for your approval" (1) or "Approve r2
as is" (2): "1". The source of authority is the owner's own message. It was
not delegated. It authorizes writing r3; it does not approve r3.

## What r3 changes

r3's section 10 ends with a table mapping each fix to the sections it
changes. In short:

- OQ0 now authors every input a later gate reads: the repaired replies, the
  gap-declaring reply and its rerun, the nominations file, a root with a
  pinned include, a share-less acquisition, and reproductions of today's
  nomination refusal and of today's preview of the widening amendment.
- Findings 1 and 3 become ledger data: four strict `xfail` targets and
  eleven data. Finding 3's would pass early; finding 1's mechanism waits for
  OQ1b's spec.
- Published records are written under `published/` before the group's
  closure gate, and the scratch tree holds exactly the publication tree.
- OQ1b pins its change in both `covers` and the verbalization; the catalogue
  check exits 1 on a missing definition and 3 on a malformed catalogue.
- The gap report's kinds 1 and 5 are scoped so the repaired run reaches zero;
  the seven open questions stay listed with zero uncleared.
- OQ2b owns the policy change for widening a populated closed list from an
  amended document.
- OQ3b gates the families design check; OQ4a is gated over OQ3d's accepted
  view and gains a dependency on OQ3d; N08's two clauses are specified end
  to end.
- OQ0's document count is four plus one amendment, and every OQ0 gate item
  runs as a named test.

The graph stays acyclic and each group stays closed: the one new edge, OQ4a
on OQ3d, is within P4, and §4 runs OQ3d first.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `b91244aab277598999a6b36524fb725cb22084bf9663b464d9126b025490d657` (draft r3, awaiting the owner's gate)
- r2, sha256 `50e81efc3d21e5c42ebee30700b4c7e64862ad42a7c05c17ca67eba1a98e7ea7`, remains in history at commit a1c9eba8

## Boundary

- r3 has not been reviewed. Whether to review it before the gate is the
  owner's choice.
- The OQ0 spec is still r1 and ungated; r3 lists the changes its r2 must
  make. No phase code may be written before its spec gate.
- A scan of r3's added text found no proper name outside the fixture roster
  and no private term. The owner's private-name scan is still the authority.
- Local branch only. Nothing has been pushed.

## Open questions

1. Approve r3 at the digest above, ask for changes, or run a plan review on
   r3 first. Owner's call.
2. Questions 19 and 20, still open from r2.
