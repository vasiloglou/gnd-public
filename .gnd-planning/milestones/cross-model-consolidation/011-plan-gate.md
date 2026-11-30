---
milestone: cross-model-consolidation
station: phase-CC3-spec
scope: plan-gate
date: 2026-11-30
skill: "n/a -- repository development"
gates:
  - command: "gnd validate MODEL --document TEXT --require-documents (seven new destination control sources)"
    exit: 0
  - command: "gnd validate MODEL (two reviewed asymmetric constraint inputs)"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/cross-model-consolidation/010-phase-CC2.md
    sha256: eed09f84d90c75969a489667d63f15a44bfdee297e69df5be00ccdb088484894
  - path: .gnd-planning/milestones/cross-model-consolidation/notes/phase-CC3-spec.md
    sha256: f9d95e8f73d53e03bb88a002d1fd8a24e0db5ecd93dc0900dfaf044c7536b431
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/README.md
    sha256: 6b7803a8d84bb574b396bbd32ac16491fffd7e3697bc221712589115bba6bd8e
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/equal-percentage/expected.json
    sha256: b240221c7dc0b5efabf6bb30eb5fc0ac566be5c28145a8e951383ee77810c566
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/inverse/expected.json
    sha256: a81a093afc6b77414ea6ff461d71aaed5babfc1132c4484091b0329f7950b9b6
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/scoped-constraints/expected.json
    sha256: 132f721841f63b3e66671bb19012efc075aeb43a5062159f4831082e3ac9ebf3
  - path: .gnd-planning/milestones/cross-model-consolidation/evidence/CC3/settings/expected.json
    sha256: cefb22d2c55bff321dc6ccd03628acfffa757097ee19f9eaeccb28e7a67848be
---

# Delegated CC3 spec approval

**Delegated approval (auto=true).** Under the named milestone delegation, approve the [publication specification](notes/phase-CC3-spec.md) after the [CC2 close](010-phase-CC2.md). Independent source answers, role proposals, occurrence counts and qualifier expectations exist before migration implementation. The [additional controls](evidence/CC3/README.md) cover equal values, inverse roles and repeated result contexts. Local implementation and fixture publication use the existing scope. A destination approval binds its named actor, inputs, receipt authority and preview digest. The independent Fable phase review and the full close panel remain separate gates.
