---
milestone: derivation-backends
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development"
date: 2026-12-16
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/request.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/panel-run .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/synthesis.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/PANEL-REVIEW.md"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md
    sha256: 5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/derivation-backends/notes/auto-intake.md
    sha256: 3090748ee1f7ce34db49fe4aacb90685bcff264014f91171b691721c72786edf
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/request.json
    sha256: 21bcd7fc453b034fd8e7562aec497bfe34aa4e8be7f51ab3c80f58cceafcf7f1
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/run-manifest.json
    sha256: 81a0a159fe3efe33421207529b46808f94185cb56bd613eb6168083061f0f30d
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/synthesis.json
    sha256: ea1d7fc73ade6a48efbd717ebdd7593a15a29d7c646af1b4342d12a1d2c70116
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/PANEL-REVIEW.md
    sha256: 4425c2929296bc82ac1616e11dfe5735d3ca18552cfa9df3d555b0c38833c2f9
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/FINDINGS.md
    sha256: aed98ed660784851467b6f7dd36278ed21ae80d292b7539e3aa483bfa896c2a1
---

# Plan decision for derivation backends

Delegated approval under auto=true for #27. Adopt [r3](notes/derivation-backends-plan.md) at 04cc322c and the pinned series gates within [intake](notes/auto-intake.md). Each spec and close needs its own decision. Choose whole-request refusal for unsupported eligible closures and per-head semantic outcomes. Adopt the shared minimum with explicit version and combination evidence. Reject historical mismatches as admission evidence. Keep #443 open.

C1 must first distinguish two samples from three paths and one value. Verify typed roles before prepared_derivations.evaluate discards primitive tags. Test validation at model._validation and full versus selective observations independently. C2 retains the checking layer and exercises optional lifecycle failures without admitting any external engine.

Four complete GND reviews of 4c6ebb41, including three other tools. Claude and Gemini failed. The runtime threshold is three across six seats on five executables. The project threshold of four is met. Vendor controls do not enforce read-only operation. The reviewed bytes remained unchanged. See [classification](notes/reviews/plan-r1/FINDINGS.md) at 1742b5eb and dispositions at cfa79a40 for 15 concerns. No second review of the amendments. No prior repair or completeness majority.

Manual growth comparison for the linked planning tree. Initial abcd68de ca0ee9d23c27c987473b0134580b14ae34f86dbb0670d70bc9854044b8f99bcd had 1432 words. The review text had 1803 and the ruling 2016. Growth exceeds 25% against initial due to #26 compatibility, the example and explicit negative controls. No transfers or lost gates. Draft spec unchanged at 1281 words, ac9030660f1fccaa078d69faee894dc8ba365998383ea760f0dcb1ed25c11c9d.

dvt-plan-delta {"reviewed": "11d3819a4e0ed71148e355b3403d8e55a145cf3eba01f83119592cdaa6d724fa", "ruled": "5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98", "reason": "Define C1 typed observations and C2 precedence, deadlines and dependency direction. Retain both original obligations."}

## Gate output

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"quorum-established","quorum_met":true,"request_kind":"plan","request_sha256":"057ad476f08cc514a16212c4fca15c33704ee12bb21c33cd6ff8d2897a943c32","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"success"}],"run_directory":".gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/panel-run","run_sha256":"81a0a159fe3efe33421207529b46808f94185cb56bd613eb6168083061f0f30d","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi","glm"],"tool":"gnd"}
    {"advisory":true,"agreed_concern_count":4,"command":"review finalize","divergent_concern_count":7,"gnd_version":"0.7.4","outcome":"quorum-established","prioritized_fix_count":11,"quorum_met":true,"report_path":".gnd-planning/milestones/derivation-backends/notes/reviews/plan-r1/PANEL-REVIEW.md","required_successes":3,"run_sha256":"81a0a159fe3efe33421207529b46808f94185cb56bd613eb6168083061f0f30d","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi","glm"],"synthesis_sha256":"35f6bf52be2355e4e2261eb034b19f4c7b8ed9cfc522221c9fcbe6b37eb2bb16","tool":"gnd"}

## Open questions

Which cases and versions qualify an engine for each supported fragment? C1 freezes cases, C2 establishes the Python path and close records the limits. Preserve OQ-V52-CLOSE-CANONJSON-1.
