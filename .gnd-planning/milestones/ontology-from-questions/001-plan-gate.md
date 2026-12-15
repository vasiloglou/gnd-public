---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-12
gates:
  - command: "uv run python tools/run_gnd_review_panel.py review-request.json --out panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize panel-run synthesis.json --out PANEL-REVIEW.md"
    exit: 0
  - command: "ruling: owner approved .gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md sha256 59673b12c6114e9d43efecb0b04e9d05d75b66a8790aabcc7d2f21bc5fc11c86"
    exit: "n/a -- ruling"
---

# Plan gate: ontology from questions

## Claim

The owner approved plan draft r1 at the digest above, accepted every proposed
answer to its eighteen open questions and to decisions D1 to D6 of the OQ0
spec, and asked for a plan review. The review ran once on the same bytes. It
met the runtime quorum of three, but it **did not meet this repository's
four-reviewer plan-review bar** (project.md, "Plan-review bar"). The owner's
ruling stands on its own wording. The review is advisory and is recorded
beside the ruling, not merged into it.

## Gate output (verbatim)

Ruling, from the owner in chat on 2026-12-12, answering the question "approve
the plan, take the proposed answers, or run a plan review": "approve all 3".
The source of authority is the owner's own message. It was not delegated, and
auto=false.

Panel finalize (one line, verbatim):

```
{"advisory":true,"agreed_concern_count":2,"command":"review finalize","divergent_concern_count":6,"gnd_version":"0.7.2","outcome":"quorum-established","prioritized_fix_count":7,"quorum_met":true,"report_path":"PANEL-REVIEW.md","required_successes":3,"run_sha256":"6ed48ddcf080175b25e7d657433fc3a5c4ae9737f75854b1176df70d803a1fb1","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi"],"synthesis_sha256":"0a55399b85aa6488ab738a52c3a579786f09928146f2faa60b5f74eac8a982b5","tool":"gnd"}
```

## The plan review

- **Instrument.** The maintained six-seat panel (gnd review panel, xhigh),
  run from a disposable detached worktree at a5d848b6. The panel sources there
  were equal to HEAD, and gnd resolved inside that tree.
- **Reviewed bytes.** The plan, sha256 59673b12…1c86. The OQ0 spec was offered
  as context in the rubric only.
- **Seats.**
  - **codex:** success, complete, 6 of 7 concerns anchored.
  - **qwen:** success, complete, 3 of 3 anchored.
  - **kimi:** success, but `response_salvage.complete` is false (one preamble
    line), 1 of 1 anchored.
  - **claude and glm:** status `missing`, because no claude executable is on
    PATH on this machine.
  - **gemini:** status `nonzero`. The CLI reported that its client is no longer
    supported for individual accounts.
- **Bar.** Three successes is below the four-reviewer bar. Meeting it needs the
  claude CLI installed, which would add two seats. That is not done here.
- **Disposition.** All three seats asked for revision. Each confirmed that the
  dependency graph is acyclic, that every publication group is closed under its
  dependencies, and that each of findings 1 to 15 has an owning phase.

| Fix | Supporters | Finding | Disposition |
|---|---|---|---|
| F1 | codex, qwen (agreed) | Question 17's document-link item has no OQ2b deliverable or gate | Carried: OQ2b's spec adds the item to its report and gate, with an exact count before repair and zero after |
| F2 | codex, qwen, kimi (agreed) | OQ1b's catalogue check defers its exit code; the OQ3c, OQ2d, OQ3d and OQ4b gates state no exit code or count | Carried: each named phase's spec fixes the exit code and exact counts from the OQ0 ledger before its spec gate |
| F3 | codex | OQ2b's gate omits two C4 item kinds | Carried to OQ2b's spec; OQ0's world plants both kinds |
| F4 | codex, qwen | OQ2c does not prove advisory and reject decisions, proposal ties, the pin, or a hostile decision file (B9) | Carried to OQ2c's spec |
| F5 | codex | No disconnected-join case for OQ2a | Carried: OQ0's needs file gains one planted disconnected join |
| F6 | codex | OQ1b's gate checks definitions only | Carried to OQ1b's spec |
| F7 | codex | OQ1c's gate leaves Date min and the DateTime pairs untested | Carried to OQ1c's spec |

All seven tighten phase gates. None changes a phase's scope, its order, or a
group boundary. They are carried to the named phase specs rather than written
into the plan, so the approved plan bytes stay what the owner approved. F5 and
F3 touch OQ0's planted errors, and the OQ0 spec takes them as its next revision
before its own gate.

## Artifacts

- **Plan:** `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `59673b12c6114e9d43efecb0b04e9d05d75b66a8790aabcc7d2f21bc5fc11c86`.
- **OQ0 spec, draft r1:** `.gnd-planning/milestones/ontology-from-questions/notes/phase-OQ0-spec.md`, sha256 `9d050503426f1a7c972d3edf9d1588d8b55f4fe2dc664db9a4c453b09ac6d5eb`. Not yet gated.
- **Review request:** `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r1/review-request.json`, sha256 `e388141932f32ae157b21b3935e1b60a1ebee810c680034dc05958c76cf12141`.
- **Run manifest:** `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r1/panel-run/run.json`, sha256 `6ed48ddcf080175b25e7d657433fc3a5c4ae9737f75854b1176df70d803a1fb1`.
- **Synthesis, file bytes:** `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r1/synthesis.json`, sha256 `5f00c5b1e36d0b6e3f428b2e72b6f993d392a1912693399a749a6ae2d6de2d2d`. Finalize reports `0a55399b…` over its canonical form.
- **Report:** `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r1/PANEL-REVIEW.md`, sha256 `5e00ff39b6ff86c9d8ca3916f82e0d2e2592c0e2cec3c51f48dc7f7183d3877c`.

## Boundary

- A panel result is advisory: three language models agreeing, not a verdict.
- The run shows what was offered to the reviewers and that the plan did not
  change while it ran. It does not show what any reviewer read.
- This record approves the plan only. It does not approve the OQ0 spec, which
  still awaits its own owner gate after the F3 and F5 revision. No code may be
  written for any phase before that phase's spec gate.
- All of this stays private planning material. It is on a local branch, not
  pushed.

## Open questions

1. Whether to rerun the plan review with the claude CLI installed so that the
   four-reviewer bar is met, or to accept this ruling under the three-seat run.
   Owner's call.
2. Whether the evidence copied under evidence/plan-review-r1 is kept in
   history. Its size is 436 KiB.
