---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/review-request.json --out .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/panel-run --reviewer-timeout 900 --overall-timeout 1200"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/panel-run .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/synthesis.json --out .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/PANEL-REVIEW.md"
    exit: 0
---

# Plan review of draft r3 (r5 run)

## Claim

On 2026-12-13 the owner asked for a review of plan draft r3 before its gate
("Review r3 first"). The panel ran once on r3's bytes (sha256
`b91244aa…d657`). **Five of six reviewers succeeded**; kimi timed out at the
900-second limit. Five successes meet the four-reviewer plan-review bar.
claude, codex, gemini and glm asked for revision; qwen asked to block, over
the wording of OQ1b's `covers` end state. r3 is not approved, and this record
changes no plan bytes.

## Gate output (verbatim)

```
{"advisory":true,"agreed_concern_count":9,"command":"review finalize","divergent_concern_count":12,"gnd_version":"0.7.2","outcome":"quorum-established","prioritized_fix_count":14,"quorum_met":true,"report_path":".gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/PANEL-REVIEW.md","required_successes":3,"run_sha256":"3cd37884aa1be100055195068c977602704c3f854c10e0f12dda3e966abce83d","schema_version":1,"successful_reviewer_ids":["claude","codex","qwen","gemini","glm"],"synthesis_sha256":"7145a191629c82622464c5aca39687698eb14f095d6a7d969eb774df1f0e1cd0","tool":"gnd"}
```

## What the reviewers confirmed

All five said the graph is acyclic, each group is closed under its
dependencies (including OQ4a on OQ3d), every finding has an owner and a gate,
and F01 to F13 of r4 are applied where r3's table says. claude, codex, gemini
and glm checked baseline claims against the code and found them true. qwen's
harness barred file reads, so it reviewed the plan bytes only.

## Findings (r5) and proposed dispositions

| Fix | Supporters | Finding | Proposed disposition |
|---|---|---|---|
| F01 | claude, gemini, glm | The list of required OQ0 spec r2 changes omits deltas r3 relies on: findings 1 and 3 as data, R13's expected result, the test module's name, a grown case-2 population, the deontic rules OQ3d reads | r4: complete the list |
| F02 | claude, codex, qwen | OQ0 claims every gate input, but OQ3c, OQ2c and OQ2d author their own, and the repaired run's decisions and open-question resolutions have no author | r4: move them into OQ0, or scope the claim and name each author |
| F03 | claude, gemini | N08's two clauses both match an acquisition with a share and an amount; the gold facts now hold three acquisitions, not two | r4: negation in the amount clause; gate 2 plus 1 rows |
| F04 | claude, gemini, glm | Published records still share numbers with private ones; copying them up a level breaks relative links; "this folder" is ambiguous | r4: collision-free names, link depth kept, exact paths |
| F05 | claude, gemini | OQ5's replay starts at checkpoint, names no source for its rules or decisions, and credits acceptance with catching wrong facts | r4 |
| F06 | claude, codex, glm | Two new targets are neither strict `xfail` nor data; B5 does not cover finding 2; the widening change may target behaviour already admitted | r4 |
| F07 | claude, gemini | OQ2c's packet extension and second-checkpoint repin are ungated | r4 |
| F08 | claude, qwen | Some gate items still lack a command or exit code | r4 |
| F09 | claude, qwen, glm | Stale or two-way text: the `covers` end state, §2 and §5 rows, the header's review label | r4 |
| F10–F14 | single reviewers | The families outcome has no owner and may need OQ3c before OQ3b; OQ2c's deontic breach shares a population that forces exit 1; OQ2d's direct forms are ungated; a reasoned unconstrained fact type should not be flagged; DateTime `min` and `max` are ungated | r4 |

The other single-reviewer views stay in PANEL-REVIEW.md: the closure replay
against later phases' intended changes, the B2 guard's self-reference, OQ4a's
two populations, the gap report's parameter-role marker, OQ4b's readiness
fields, the component-index check at group close, and the baseline count of
test modules.

These dispositions are proposals. None has been applied.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `b91244aab277598999a6b36524fb725cb22084bf9663b464d9126b025490d657` (draft r3, reviewed, unchanged)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/review-request.json`, sha256 `27a10a0b13849f3fed70dae75c442f5c661b27490520671840a0904d2916fa20`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/panel-run/run.json`, sha256 `3cd37884aa1be100055195068c977602704c3f854c10e0f12dda3e966abce83d`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/synthesis.json`, sha256 `c03a8f2f19e7b5349e1ea5052c91322373b57bd765138503af93a751ed2b4f08` (file bytes; finalize reports `7145a191…` over its canonical form)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r5/PANEL-REVIEW.md`, sha256 `23f34aed75f404bbe77a87ad6bb6f4b07ed2cff37aac5ecf881649515fe2c8e2`

## Boundary

- The panel is advisory. The claude and glm seats share one CLI codebase.
- The run ran from a throwaway tree: this branch at 76874efa merged with
  `review-panel-agy` (b5570a30), deleted afterwards.
- A grep of the run's outputs for the private project's terms found none.
- The OQ0 spec is still r1 and ungated. No phase code may be written.
- Local branch only. Nothing has been pushed.

## Open questions

1. Amend to r4 with these fixes, approve r3 and carry the fixes into the
   phase specs, or another route. Owner's call.
