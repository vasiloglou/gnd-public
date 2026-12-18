---
milestone: rule-backends
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "python tools/run_gnd_review_panel.py REQUEST --out PRIVATE_RUN --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "gnd review finalize PRIVATE_RUN SYNTHESIS --out PANEL-REVIEW.md"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/rule-backends/notes/rule-backends-plan.md
    sha256: 790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/rule-backends/notes/auto-intake.md
    sha256: 71fa081c70a88ff25eb253480264de57c78dd8c2e3d107113c6a9240cd13ec45
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/plan-r1/request.json
    sha256: b6cebeaa0a03ffd5071de0fdf89e758c8e26d30710f0e90b04ea88d7247efbc8
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/plan-r1/run-manifest.json
    sha256: e959f806281b64fa6c1f8a7284bba8c2606c641a1b7674700a32e04974432096
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/plan-r1/synthesis.json
    sha256: 7100e9c7a6b8e071fb5db32f28c6c4607fd671512df9def038b4039a92f144eb
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/plan-r1/PANEL-REVIEW.md
    sha256: b6362c11fcb6860dbef695b928020d224ebbcc54c1bfb88a71c23f97c91eb60b
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/plan-r1/FINDINGS.md
    sha256: 85749ee35c5d8d2f936a4e5e2ce23c4be5910f2d3f65858340b91c5a57d02392
---

# Plan decision for rule-backends

Adopt [r3](notes/rule-backends-plan.md) under the owner’s explicit auto=true for #31. This ruling binds the amended exact plan; [scope](notes/auto-intake.md) is local implementation and commits. Use the existing implementations, measured capture, three phases and four valid reviews at closure. The public API refuses unproved translations. No publication, merge, certification or additional compiler is selected.

GND full-panel round 1 reviewed the r2 plan against the merged code. Four valid reviews in a single run: Codex and Qwen approve, Gemini and GLM revise. Claude exited nonzero and Kimi timed out. The maintained panel finalized successfully; its internal quorum is three and the project quorum of four was separately met. [Findings](notes/reviews/plan-r1/FINDINGS.md) classified before amendment and dispositioned for all ten concerns. Two confirmed implementation-seam prerequisites are explicit, as are operation input, closure, disclosure and resource constraints. The panel did not review the amended bytes; test runtime facts at their phase. No further plan panel used.

dvt-plan-delta {"reviewed": "87174689f5d7e8f4d2661df0d68a59bf5356ec8f1aa4e9ba5f1cd49fa04eb641", "ruled": "790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f", "reason": "Name retained validated population and native worker seams, common API operation signature, refusal coverage, exact lint exception and disclosure. Preserve all phase obligations."}

## Gate output

    Four valid responses: codex, qwen, gemini, glm. Claude nonzero, Kimi timeout. Exact request and response artifacts retained. GND finalize returned quorum-established; run e959f806281b64fa6c1f8a7284bba8c2606c641a1b7674700a32e04974432096.

## Open questions

C1–C3 record qualified shapes and safe refusals against native runtime evidence. Close answers the plan question and records owners for remaining gaps.
