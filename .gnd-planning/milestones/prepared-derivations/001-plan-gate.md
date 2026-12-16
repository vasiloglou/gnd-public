---
milestone: prepared-derivations
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/request.json --out .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/panel-run .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/synthesis.json --out .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md"
    exit: 0
evidence:
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/prepared-derivations/notes/auto-intake.md
    sha256: 30f108efbe3e384b97b5929579c721ac2b870890a7788b04880b178fef8c6865
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/request.json
    sha256: ccc2376d16e41a5dfd63de68491834926f86ee7e03f0bc676f2d2f3599285b26
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/run-manifest.json
    sha256: e2f991232b6fae4b0365a02ef59468e62d3c3419de758894b3d4ed69ca43a161
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/synthesis.json
    sha256: 1901a7174c610578eb0e4a7d1e55957cf28e83db9fcd8da6e247db08f46dd9f2
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/PANEL-REVIEW.md
    sha256: b7aa521cce4c79234d97e1b156f6d178461caa5e3393f66216df30e87ffb83ed
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/FINDINGS.md
    sha256: c64ffc8d192dc77ce2622910a51137c439e54c0b481a47abd9571c2a3264820e
---

# Prepared Python derivations · plan decision

**Delegated approval (auto=true), December 15, 2026.** The named owner instruction and one-time selections are recorded in [intake](notes/auto-intake.md). Approve [revision 2](notes/prepared-derivations-plan.md) at cb2e7276, SHA-256 `1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e`, with the series gates in the pinned README. This is the driver's ruling under delegation. Each spec and the close require separate rulings.

1. Start with one privately loaded model containing many structured questions. Independent models remain comparison controls. Sharing a validation marker across models would invalidate the premise.
2. Require complete asserted coverage. Retain 1–64 distinct names per request and 0–10,000 total rows, default 1,000. Omit an entire over-budget relation. Resolve disclosure at each request before exposing availability or cardinality.
3. Use the proposed four-hour large-run ceiling on beast-3. Require a lower median total for prepared batches versus repeated loading on the fixed 20 at both scales and parity on all 200. No absolute performance claim. A timeout leaves the missing criterion open.

## Implementability and evidence

The existing byte validator admits 1 through 268435456. The reader and decoder have separate limits today. The first checkpoint is the plan's test_raised_json_limit command with a valid 10485761-byte document. Require default refusal, explicit success and unchanged default refusal before advancing. The existing distinct-name and row checks live in extension_selection. The relation calculators accept a typed base. The dependency walk includes negated and aggregate-domain atoms, and the strata function groups recursive components. Test legacy, exact and fixpoint paths independently. The 20-question mix is 6, 4, 4, 3, 2 and 1 in plan order. Equal outputs and comparable work are both required.

The maintained GND full panel reviewed a93ba742, SHA-256 `ffe0afcb6e0bfd9f83d979c2777abcb462c553152339ab7bc7bc583612325891`. The [ledger](notes/reviews/plan-r1/FINDINGS.md) classifies ten concerns at 53dd769d and closes them at 4739e500 against cb2e7276. The revised text has no new opinion. One round per plan and close, 600 seconds per seat and 900 overall, plus one 600-second Claude diff review per phase. No further round selected.

The installed growth reader refused the tracked .planning link. Manual comparison against abcd68de and first-parent b6e27ecb gives 1665 words (6c32c98eb6a45a9e32c3db9d620292c6b26bb264616f7bc02ae7ce4584f820ab), then 1667 reviewed and 2016 ruled. No phase transfers or lost criteria. The draft spec remained 1603 words, SHA-256 27dd289a623d5c4201623224adfaec44c11405d187c49df0578c0f6f1f83c257.

dvt-plan-delta {"reviewed": "ffe0afcb6e0bfd9f83d979c2777abcb462c553152339ab7bc7bc583612325891", "ruled": "1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e", "reason": "Define C2 isolation, C3 reason precedence, C4 equivalent timing arms and the C1 example under the existing obligations."}

## Gate output (verbatim)

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"quorum-established","quorum_met":true,"request_kind":"plan","request_sha256":"036f47ce0304fc91818a3ab225e8a5a4712843b8fae7427442e6aa7d7f92443f","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"success"}],"run_directory":".gnd-planning/milestones/prepared-derivations/notes/reviews/plan-r1/panel-run","run_sha256":"e2f991232b6fae4b0365a02ef59468e62d3c3419de758894b3d4ed69ca43a161","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi","glm"],"tool":"gnd"}

    4 complete reviews, 10 dispositions, 0 open

## Boundary

The project specifies its own GND panel. Four complete responses meet that bar, including three other tools. Claude and Gemini exited nonzero. The full panel requests xhigh where available. Vendor controls and digest checks do not enforce read-only execution. The GND runtime needs three valid responses across six seats on five executables. Raw streams are private. There is no shared dvtm coordinator or native progress claim. No phase, speedup, publication or merge is established here.

## Open questions

Which workloads fit one validated model and what speed did they achieve? C4 and the close sweep own this question.
