---
milestone: rule-backends
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "C1, C2, C3 phase verification (retained exact commands and outputs in phase records)"
    exit: 0
    output: "All selected functional, native, consumer and structural gates passed; authorized Ruff baseline recorded separately."
  - command: "uv run ruff check (retained base and candidate comparisons)"
    exit: 1
    output: "116 byte-identical pre-existing findings; owner-approved baseline, zero new findings."
  - command: "tools/run_gnd_review_panel.py close-r1/request.json --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
    output: "Five valid responses in one round, four approve, one revise, no blocking defects."
  - command: "gnd review finalize close-r1-run close-r1/synthesis.json --out close-r1/PANEL-REVIEW.md"
    exit: 0
    output: "Quorum established, three findings dispositioned."
  - command: "Delegated close ruling"
    exit: "n/a -- ruling"
slow_cadence:
  command: "Historical/census/200-case PyRel or full CI"
  trigger: "Separate owner selection"
  reason: "Owner selected focused final verification."
evidence:
  - path: .gnd-planning/milestones/rule-backends/notes/rule-backends-plan.md
    sha256: 790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f
  - path: .gnd-planning/milestones/rule-backends/notes/auto-intake.md
    sha256: 71fa081c70a88ff25eb253480264de57c78dd8c2e3d107113c6a9240cd13ec45
  - path: .gnd-planning/milestones/rule-backends/002-phase-1.md
    sha256: 110b93191ad66f71db5663adcfcb69e72b7fadbc39a0dcf323ccb2d7c98ed5ab
  - path: .gnd-planning/milestones/rule-backends/003-phase-2.md
    sha256: 0fed0079e247f569a7162233e3ab3734897e156bd44629d2393c8d0976962f6c
  - path: .gnd-planning/milestones/rule-backends/004-phase-3.md
    sha256: 5c58ce1240ff637505e0d81646b713ee8e9e864b4ab6b91c792a3ddaa7e5c6fc
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/verification.json
    sha256: 98b100ff02c78a812be3491d036557f2a2e83ff6368bdd67e129fa12162fd098
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/verification.json
    sha256: 07abbfb8bd723d2b25e140fd2951a0a576a0bba6d6e0ae9d0c7691bc1e4f43c1
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/verification.json
    sha256: 1031c5e9a9bb196df0f87dcade6796ff9dfbdeefda9ec66419634c9f2c243886
  - path: .gnd-planning/milestones/rule-backends/001-plan-gate.md
    sha256: e9516197c9ccf385bf0fe657e4e8e1bcb39bf9732ddf79363fb2254fa3654a01
  - path: .gnd-planning/milestones/rule-backends/evidence/close/results-r1.md
    sha256: df3ecde6d3f75556681b731cbcae1ebd0e812f2beaf052808cba21db1ad5dd91
  - path: .gnd-planning/milestones/rule-backends/notes/close-delta-r1.md
    sha256: e4b7c5cc765da3d5d65cc19939e07c892eb9a3f0b0a892e58303e32f89e34292
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/request.json
    sha256: 3edaa36a7e629473bb3a3778720698f98eb02f92e3bbc891c6de126b62e14f6a
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/run-manifest.json
    sha256: d867c84e9171e7b02a85e5ac6dea910b1ff878e337d09e0b28804dc516670f15
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/synthesis.json
    sha256: 1288f9031354235dc17270c264dcbae078a9c00d3e2e730ff5d3f684c9c3c025
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/PANEL-REVIEW.md
    sha256: 9555b1b16dbc3d4b055657db150cd97a1814645b6c9d0ba5badb48ddecc1c5bf
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/FINDINGS.md
    sha256: 9da396d393adee6099f776c40ed633d466f5abe29afc3fe625743d5d408cbb31
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/responses/codex.json
    sha256: 48ff79550d2f9dafe37b3917b4b1f5f565416dfcc60af2eae89295f6f4735e46
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/responses/gemini.json
    sha256: 9f11effd6a7456d6d5aa535641dcbadaf52794c25edd9f2b3329e050a8cf2802
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/responses/glm.json
    sha256: d3c9fa8fe17041390a630349b766ce39c1a02620681bef7df2fcab8e59f0e4a0
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/responses/kimi.json
    sha256: 80c34ef99754f7128d132ad4c15c9125d7248e9ba6a3cc24c0475538c53d1ac6
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/close-r1/responses/qwen.json
    sha256: 1566468320b60de660fa200ce13cf3ef3d28fab10164fd5081b881d93b510512
  - path: .gnd-planning/milestones/rule-backends/notes/close-sweep.md
    sha256: 4430102107ace35b944cb12b7fa372bcf7960bce604578b49c3926d9f09c262d
  - path: .gnd-planning/milestones/rule-backends/evidence/close/verification.json
    sha256: ec7d151f8f0d4c52e49fd1290980faca80de9726b46a86415f71d2dbe023fab3
  - path: .gnd-planning/milestones/rule-backends/notes/close-delegation.md
    sha256: abb6879a98bd4beaf8193bb4bd0b7b71b080f38192e1453252032d9fe4f621f3
  - path: .gnd-planning/milestones/rule-backends/notes/close-ruling.md
    sha256: 37bec13d33cfee658470bf7da2583ee71ee75aa18d52f7f85ce4a21b4cde9501
  - path: tests/fixtures/rule_backends/operation-capabilities.json
    sha256: e486d6e4e689c6b83b456fa937c0a38f4209f54edcdb7ed50c494066699474f5
  - path: tests/fixtures/rule_backends/capabilities.json
    sha256: 43ccc9182cc193273384b7e06489eb967619b3c60bf953028b9e89bfc19a1a85
  - path: docs/reference/python-api.md
    sha256: a3fbb7adfabb9f54dbbd0e637226b7f087883c61be171638c23a396df7312c07
  - path: tests/test_rule_backends.py
    sha256: 6cef2eeddd950d8507f33ec39ccc6553f1a3e2c9af0a0d76a0f95c4573ad33fe
---

# Milestone #31 local close

All three phases have completed: [C1](002-phase-1.md), [C2](003-phase-2.md), [C3](004-phase-3.md). The actual public constraint and operation APIs reuse the existing checker, direct DuckDB query path, isolated PyRel oracle and generated operation rules. Supported shapes have actual native and authoritative reference outcomes; unproved selections refuse. The two capability matrices enumerate all 64 and 28 cells with owners. PyRel isolated runtime is relationalai 2.5.0 / DuckDB 1.5.6. C1 and C2 had full designated structural checks; C3 focused checks meet the owner’s latest selection. Actual native and default results, independent phase approvals, executed mixed example and operation guide are bound above. Eight of nine authorized measured work turns were used.

## Review and decision

The full [close panel](notes/reviews/close-r1/PANEL-REVIEW.md) returned five valid responses in a single round. Four approve; Kimi requested three low-severity changes. [Findings](notes/reviews/close-r1/FINDINGS.md) resolve the stale summary and mixed example/guide evidence and carry test hardening. There are no blocking findings or unaddressed exit predicates. The owner’s four-review requirement is met. No additional review or project test was run after the reviewed candidate. The [delegated ruling](notes/close-ruling.md) records acceptance separately from the advisory panel.

## Open questions and boundary

[Close sweep](notes/close-sweep.md) disposes inherited questions, scope limitations, refuted premises and remaining hardening with owners. Existing broader standalone paths retain their supported semantics. New common-API scope uses the explicit matrix boundaries and conservative whole-request refusals. Local completion on `codex/rule-backends`; branch publication, PR, merge and GitHub milestone closure remain pending separate authorization. #443 remains closed.
