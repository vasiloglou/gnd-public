---
milestone: pyrel-derivations
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development"
date: 2026-12-16
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/request.json --out .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/panel-run .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/synthesis.json --out .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/pyrel-derivations/notes/auto-intake.md
    sha256: dbe521373d7e369b6e7eaff86466a32056c6297d29279d7c1663625ff061a5fe
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/request.json
    sha256: 471e5e42ae61b145588adc357b9af8b799023dc4fe9d86256afde21dc4f0c6e2
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/run-manifest.json
    sha256: 5cf45f76de595087ac30d8c7f566832605a5d11c54762c5bbe5f3f3532d24e5a
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/synthesis.json
    sha256: 744eda7cf51d955ecf54156aa8af560f3a183765931511cd4458653bdadb37ff
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md
    sha256: 50742c584c09d4f86ae6bc7786246de9c2cb33b53d434a2d84f153422b7ffaea
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/FINDINGS.md
    sha256: 586e5d4518b39e2e28fdda3db0359ea70e4c8387dd60485c7d52c92b8997941d
---

# Plan decision for pyrel-derivations

Adopt [r3](notes/pyrel-derivations-plan.md) at 2c69ff65 for #29 under auto=true with the series gates and [intake](notes/auto-intake.md). Adopt local PyRel 1.30.1 with DuckDB 1.5.5 and one isolated process per batch. Defer reuse pending timings. Separate decisions remain for each spec and close. Keep #443 open.

The owner explicitly accepts three valid reviews for the #28, #29 and #30 plan gates only. Four remain mandatory at each close. Codex, Qwen and Kimi delivered complete reviews of 0ae090a0. Claude, Gemini and GLM exited nonzero. GND quorum is three. Vendor controls do not enforce read-only operation. [Classification](notes/reviews/plan-r1/FINDINGS.md) at 745ce347 precedes amendment and dispositions at 984cd7b3 for 12 findings. No reviewer assessed the amendments. No prior repairs or completeness majority.

Manual growth comparison for the linked tree. Initial b6a9f881 (694a945371b2e8e8e661b40c124b64fd49ce5aeb5b178ef3167d33dfffd9b6ed) had 1051 words, reviewed draft 1275, ruling 1678. Growth above 25% reflects the merged contract, explicit refusal controls and native measurements. No transfer or lost gate. First spec remains draft at 093aec4a1cb58ff4f290503191539c7cf5fc5599e6d80953279a28670c7baac4.

dvt-plan-delta {"reviewed": "c6d542bf5f28a9a02574893c90666b625d10f73946b6d02228256f657eab818f", "ruled": "7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91", "reason": "Pin typed clause use, native runtime, limits, negative controls and C4 measurements. Preserve all phase obligations."}

## Gate output

    {"advisory": true, "attempted_reviewer_ids": ["claude", "codex", "qwen", "gemini", "kimi", "glm"], "command": "review panel", "gnd_version": "0.7.4", "outcome": "quorum-established", "quorum_met": true, "request_kind": "plan", "request_sha256": "5286de46969102542a4c97f84f61a7531019c60c67be9e6cb4dcdb1d08da1a3f", "required_successes": 3, "reviewed_artifacts_unchanged": true, "reviewer_effort": "xhigh", "reviewer_statuses": [{"reviewer_id": "claude", "status": "nonzero"}, {"reviewer_id": "codex", "status": "success"}, {"reviewer_id": "qwen", "status": "success"}, {"reviewer_id": "gemini", "status": "nonzero"}, {"reviewer_id": "kimi", "status": "success"}, {"reviewer_id": "glm", "status": "nonzero"}], "run_directory": ".gnd-planning/milestones/pyrel-derivations/notes/reviews/plan-r1/panel-run", "run_sha256": "5cf45f76de595087ac30d8c7f566832605a5d11c54762c5bbe5f3f3532d24e5a", "schema_version": 1, "successful_reviewer_ids": ["codex", "qwen", "kimi"], "tool": "gnd"}
    GND review finalize returned quorum-established for run 5cf45f76de595087ac30d8c7f566832605a5d11c54762c5bbe5f3f3532d24e5a. See [panel report](notes/reviews/plan-r1/PANEL-REVIEW.md).

## Open questions

Record measured capabilities and omissions at close. Preserve the series open questions and the shared writer constraint.
