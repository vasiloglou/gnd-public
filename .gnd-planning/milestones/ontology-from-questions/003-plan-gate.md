---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: owner chose to amend .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 59673b12c6114e9d43efecb0b04e9d05d75b66a8790aabcc7d2f21bc5fc11c86 to r2 with fixes F01 to F15"
    exit: "n/a -- ruling"
---

# Plan amended to r2, awaiting the owner's gate

## Claim

The owner chose to amend the approved plan r1 with the fifteen fixes of the r3
review (002-plan-gate.md) rather than carry them into the phase specs. Draft
r2 is written. **r2 is not approved.** The owner's approval of r1 in
001-plan-gate.md still stands for r1's bytes, and the next plan-gate record
carries the owner's ruling on r2.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-13, answering "Amend the plan: I
write r2 with all 15 fixes and bring it back for your approval" (1) or "Keep
r1" (2): "1". The source of authority is the owner's own message. It was not
delegated. It authorizes writing r2; it does not approve r2.

## What r2 changes

r2's section 10 ends with a table that maps each fix to the sections it
changes. In short:

- Every gate now names a command, an exit code and an exact count or keyed
  value; counts the plan cannot yet know are copied from OQ0's ledger at OQ0's
  gate. Question 6's failure mode is settled: a missing definition exits 3.
- The gap report has seven item kinds, the seventh being figures with no
  document link (question 17), and OQ2b's gate lists all seven.
- Three dependency edges are added (OQ2b on OQ2a, OQ2c on OQ1d, OQ3c on OQ2a).
  Every group stays closed and the graph stays acyclic.
- OQ1a owns the nomination reader's fact-level nominations; OQ3c owns the
  consolidation-driver extension for restructurings. Both have gates that
  today's code fails.
- OQ2c's gate proves the decisions-file path, the pin and the hostile input.
- Quarters carry a quarter-end Date, so OQ1c's `max` target runs on the
  regression population and cannot pass today.
- The published record set is defined (six published files, numbered apart
  from the private records), and each group gets a closure gate on a
  published-only scratch tree.
- OQ3b is the one owner of the readiness report and of finding 11; OQ1d's run
  record and packet are gated (finding 14).
- OQ5's gate is one command over kept fixtures named by digest.
- Reference-owned fact types leave `covers` in every bundle; the blind-bundle
  byte-identity pin is scoped to models without a reference population.

Four single-reviewer views are also taken up, as listed in r2. Two new open
questions are proposed: 19 (OQ5's growth replies come from the same live run)
and 20 (the group record's name).

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `50e81efc3d21e5c42ebee30700b4c7e64862ad42a7c05c17ca67eba1a98e7ea7` (draft r2, awaiting the owner's gate)
- r1, sha256 `59673b12c6114e9d43efecb0b04e9d05d75b66a8790aabcc7d2f21bc5fc11c86`, remains in history at commit d0a91ea2

## Boundary

- r2 has not been reviewed. Whether to run another panel on r2 before the
  gate is the owner's choice; this record does not assume one.
- The OQ0 spec is still r1. r2 of the plan requires it to move to r2 (fixes
  F04, F07, F10 and F12, and at least four proposed rules for OQ2c), and it
  stays ungated. No phase code may be written before its spec gate.
- A scan of r2's added text found no proper name outside the fixture roster.
  The owner's private-name scan is still the authority (B1).
- Local branch only. Nothing has been pushed.

## Open questions

1. Approve r2 at the digest above, ask for changes, or run a plan review on
   r2 first. Owner's call.
2. Questions 19 and 20 of r2.
