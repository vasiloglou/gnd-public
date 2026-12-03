---
milestone: cross-model-consolidation
station: phase-CC2-spec
scope: plan-gate
date: 2026-11-30
skill: "n/a -- repository development"
gates:
  - command: "gnd consolidate candidates A.json B.json (preimplementation issue-365 fixture)"
    exit: 64
  - command: "gnd consolidate candidates union-inline.json (preimplementation issue-365 fixture)"
    exit: 3
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC2-spec.md
    sha256: 5ec1a3c7a87b154bad95aa17e3bc10adc2cb2210e9aa3456cd39bb7020aee47f
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/issue-365/origin-table.json
    sha256: 28baa97afc4da89dc63ff518d27fd30595d3000505f9a634f861bcdd1d3c910e
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC2/issue-365/expected-source-answers.json
    sha256: 15c4fd7a7eb20526212d7f30242cdb0ed4d266256a8e867844b4ceb7bed63633
---

# Delegated CC2 spec approval

**Delegated approval (auto=true)** under the owner's whole-milestone instruction and direction to continue after CC1. The [CC2 spec](notes/phase-CC2-spec.md) and [frozen controls](evidence/CC2/issue-365/README.md) govern the separate, reference and inline forms. Each source validates with its own text. The two frozen envelopes contain the same complete origin table. One validated source reader and one discovery path can consume these forms. Source-dependent inputs must be bound before reuse of a reviewed decision. The spec gives separate bounds for transport, logical bytes and discovery. Preserve all three recorded baseline exceptions and require zero new findings. Use the authorized Claude Code blind runs and Fable high-effort independent phase review. Approval covers local implementation and verification of CC2.
