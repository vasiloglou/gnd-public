---
milestone: formal-verification
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development"
date: 2026-12-23
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/formal-verification/notes/formal-verification-plan.md sha256 7bff64e2bc3c4c7a06296658ba501c4c1a6ce9babd9fc0d1eb6b82543ec0bf49"
    exit: n/a -- ruling
  - command: "uv run python tools/run_gnd_review_panel.py --light REQUEST --out PRIVATE_RUN --effort high --reviewer-timeout 600 --overall-timeout 900 (round 1)"
    exit: 16
  - command: "uv run python tools/run_gnd_review_panel.py --light REQUEST --out PRIVATE_RUN --effort high --reviewer-timeout 600 --overall-timeout 900 (round 2)"
    exit: 0
  - command: "uv run gnd review finalize PRIVATE_RUN SYNTHESIS --out PANEL-REVIEW.md (round 2)"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/formal-verification/notes/formal-verification-plan.md
    sha256: 7bff64e2bc3c4c7a06296658ba501c4c1a6ce9babd9fc0d1eb6b82543ec0bf49
  - path: .gnd-planning/milestones/formal-verification/notes/auto-intake.md
    sha256: ac30518c1a7423f6064dd448fc82cee01a83ccafac4e7a064ebdcb330572d8bd
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r1/FINDINGS.md
    sha256: a277c48d8835dd15c9a9d75dd390dcdbf74279d983343684ac172b5cff4991cb
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r1/run-manifest.json
    sha256: 5101089bb336f047e39553e8b439c35d3be220152be02489d399d314a34857c4
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r2/request.json
    sha256: ee4d9c8228b92f774c3a37f49dbfc3d7be6d5db24400f92cd480ec845afd4598
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r2/run-manifest.json
    sha256: 36f53871ecc49255b0ee08ec597c65978744e5cfa4deb628875c3ed9e6094a69
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r2/synthesis.json
    sha256: 78552ffee1af5c54fc4403a86dacc66ff06751760d0833f7eb529ab8be16696c
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r2/PANEL-REVIEW.md
    sha256: b927f79126c7ecc11eff3e4835f16251f56b60fd231c2d14ff3152f0444c1257
  - path: .gnd-planning/milestones/formal-verification/notes/reviews/plan-r2/FINDINGS.md
    sha256: 803e55abaa7d22e2269c90215d300a9ae262eaafcdc9a9cdc419c92242d52767
---

# Claim

Plan r3 is approved for one phase under the owner's delegation, with three valid reviews accepted by the owner in place of the project's four.

Round 1 exited 16 with two valid responses. Round 2 exited 0 with three: Claude and Codex asked for revision and Qwen approved. The owner was told that three is below the project bar and that no reviewer had read the repairs, and answered "yes" to accepting three for this gate. All six round 2 findings were reproduced, classified before amendment and repaired in r3.

dvt-plan-delta {"reviewed":"88b2e53cb43a473c37cf0c69f09a48d925687f62d6e46b8527418b01d1014467","ruled":"7bff64e2bc3c4c7a06296658ba501c4c1a6ce9babd9fc0d1eb6b82543ec0bf49","reason":"Repair the six round 2 findings: one named and audited witness, full kernel replay closure, manifest binding, both test sets, no toolchain proxy. Then record the ruling link."}

The repository planning folder is a link, so the installed planning reader refuses it and growth was not measured by tool. No obligation was added, removed or moved between r2 and r3.

## Gate output (verbatim)

    owner, December 23, 2026, in answer to "Are three valid reviews enough for this plan gate?": yes
    round 1: "outcome":"inconclusive-below-quorum","quorum_met":false,"successful_reviewer_ids":["codex","qwen"]
    round 2: "outcome":"quorum-established","quorum_met":true,"successful_reviewer_ids":["claude","codex","qwen"]

## Boundary -- what this result did NOT establish

- A panel is advisory. No reviewer read r3.
- Round 1 is not a panel result.
- The ruling covers no phase diff review, close, push, merge or publication.
- Raw reviewer transcripts are kept outside Git, so claims about failed seats can be checked only by whoever holds them.

## Open questions

Who owns running the proved function in an application?
May Codex review the phase diff?
Does the close panel need four valid responses, given that one seat cannot run on this account?

## Refactoring review

None needed. This record changes planning files only.
