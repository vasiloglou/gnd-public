---
milestone: souffle-derivations
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development"
date: 2026-12-16
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/request.json --out .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/panel-run .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/synthesis.json --out .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/souffle-derivations/notes/auto-intake.md
    sha256: babec23d0a4d27a65d8fbd6902c28165297c821d9cdd17b1cbc49801b0c6ef5c
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/request.json
    sha256: 6d6b26f796dcf61de4d7d0996ac25181a89198205a26cb1f795637b1f7882c77
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/run-manifest.json
    sha256: 56f5d1b8f7bf0b2287f1668f4b5118458b1be2de0996eae1b6fd5091454ca073
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/synthesis.json
    sha256: 5f5dfa57069f712d8d8412b02c481e294f5705d008f3c33ec3a08479130409ac
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md
    sha256: 0990f7014882e2fd98401040d685cc477ff9dee8a7c6e63796bd72c67d4654f1
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/FINDINGS.md
    sha256: 85f524b2b8adf9a4f5b5fe17cf5b5778e8e4640b788e3e6c6b18e1e4bd28bacd
---

# Plan decision for souffle-derivations

Adopt [r3](notes/souffle-derivations-plan.md) at acf1828b for #30 under auto=true with the series gates and [intake](notes/auto-intake.md). Adopt the verified whole-model path first and a dependency-closed projection in C2. Preserve guarded constraints and existing ceilings. Separate decisions remain for each spec and close. Keep #443 open.

The owner explicitly accepts three valid reviews for the #28, #29 and #30 plan gates only. Four remain mandatory at each close. Codex, Qwen and Kimi delivered complete reviews of 0d7eb3b2. Claude, Gemini and GLM exited nonzero. GND quorum is three. Vendor controls do not enforce read-only operation. [Classification](notes/reviews/plan-r1/FINDINGS.md) at 841867b7 precedes amendment and dispositions at 91476505 for 14 findings. No reviewer assessed the amendments. No prior repairs or completeness majority.

Manual growth comparison for the linked tree. Initial b6a9f881 (45689da7ab21b5886ef01b93c9ce8271d958f228f221db321e6adf61e0325859) had 1115 words, reviewed draft 1343, ruling 1814. Growth above 25% reflects the merged contract, explicit refusal controls and native measurements. No transfer or lost gate. First spec remains draft at 355e489d01e429cfc02d8a6c327dfc554cc5e9f139c4565e84c2e79344e1ef7d.

dvt-plan-delta {"reviewed": "6b1f331092d3dc3c78b83dab82b059b3ad03814c64df6c3c7bda422b5491edfe", "ruled": "d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33", "reason": "Pin typed clause use, native runtime, limits, negative controls and C4 measurements. Preserve all phase obligations."}

## Gate output

    {"advisory": true, "attempted_reviewer_ids": ["claude", "codex", "qwen", "gemini", "kimi", "glm"], "command": "review panel", "gnd_version": "0.7.4", "outcome": "quorum-established", "quorum_met": true, "request_kind": "plan", "request_sha256": "ff28c82b99cb7fb9ee15ce8c3ac7b96452610046e67cc20d00ee4b2da836f747", "required_successes": 3, "reviewed_artifacts_unchanged": true, "reviewer_effort": "xhigh", "reviewer_statuses": [{"reviewer_id": "claude", "status": "nonzero"}, {"reviewer_id": "codex", "status": "success"}, {"reviewer_id": "qwen", "status": "success"}, {"reviewer_id": "gemini", "status": "nonzero"}, {"reviewer_id": "kimi", "status": "success"}, {"reviewer_id": "glm", "status": "nonzero"}], "run_directory": ".gnd-planning/milestones/souffle-derivations/notes/reviews/plan-r1/panel-run", "run_sha256": "56f5d1b8f7bf0b2287f1668f4b5118458b1be2de0996eae1b6fd5091454ca073", "schema_version": 1, "successful_reviewer_ids": ["codex", "qwen", "kimi"], "tool": "gnd"}
    GND review finalize returned quorum-established for run 56f5d1b8f7bf0b2287f1668f4b5118458b1be2de0996eae1b6fd5091454ca073. See [panel report](notes/reviews/plan-r1/PANEL-REVIEW.md).

## Open questions

Record measured capabilities and omissions at close. Preserve the series open questions and the shared writer constraint.
