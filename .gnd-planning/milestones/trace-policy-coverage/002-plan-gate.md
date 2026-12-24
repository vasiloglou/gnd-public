---
milestone: trace-policy-coverage
station: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: plan-gate
date: 2026-12-23
gate:
  command: "ruling: delegated (auto=true) amended .gnd-planning/milestones/trace-policy-coverage/notes/trace-policy-coverage-plan.md sha256 1800ba206acefaf619b9125a2599451ca83a86f54c4dd5cea9ef8fb574094f28"
  exit: n/a -- ruling
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/trace-policy-coverage-plan.md
    sha256: 1800ba206acefaf619b9125a2599451ca83a86f54c4dd5cea9ef8fb574094f28
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/formula-rules.tsv
    sha256: 4028bf45d36fdd1b99879a2dc616fda9c0a64e4e65eca034fbc55c94590a064a
  - path: .gnd-planning/milestones/trace-policy-coverage/001-plan.md
    sha256: fa9f295a0c13ae82cd5fe0f700c58245bcb8dcd52f54555076c92f483d2fa545
---

# Claim

The plan the owner approved in [001-plan](001-plan.md) is amended in two places under the owner's delegation: public documentation is required for close, and the 24 published Airline formulas are mapped to the 29 rules in Soteria's code.

## Gate output (verbatim)

Delegated approval (auto=true), December 23, 2026. The owner's choices were relayed by the coordinating session for all eight milestones: approvals "All eight, auto=true", reviews "Light panel" for every plan and close, documentation "Full user docs". This is a delegated ruling, not the owner's own reading of these bytes.

dvt-plan-delta {"reviewed":"84955d92d4863b6a05a69d6e2c2f02284ec8912894fd93a13de5b48a467f71c5","ruled":"1800ba206acefaf619b9125a2599451ca83a86f54c4dd5cea9ef8fb574094f28","reason":"Beyond the three amendments in 001-plan: the owner requires public documentation for close, and archived 29-rule results may be cited for a printed formula only through the rule map."}

## Changes and prior wording

- Section 5 began: "Publish an encoding guide and the unsupported-clause list with phase 2. Record user-visible changes in their canonical homes." It now lists the guide, the runnable example, the unsupported clauses and the reference updates as conditions of close.
- Section 2 gains the rule-count mapping.
- Section 4, C2 gains "Ship the §5 documentation and run its commands."
- Section 8 said "Keep auto=false. Use the maintained four-reviewer plan and close bar when selected." It now states the delegation, its limits and the light panel at close.

## Boundary -- what this result did NOT establish

- No panel read the amended bytes. The coordinating session directed that the plan panel not be repeated, because the owner had already ruled on the plan.
- The component-index admission check still exits 2 for this milestone (`ambiguous_scope`). The owner approved the plan and started phase 1 on December 21, so this is a resumed milestone; the hold is reported here, not resolved or waived.
- It approves no phase spec and no publication.

## Open questions

- Should cancellation eligibility use original or current cabin after an upgrade? Both readings stay as separate cases, outside every denominator, for the owner.

## Refactoring review

None needed. This gate changed planning text only.
