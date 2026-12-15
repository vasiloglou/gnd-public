---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/review-request.json --out .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/panel-run --reviewer-timeout 900 --overall-timeout 1200"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/panel-run .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/synthesis.json --out .gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/PANEL-REVIEW.md"
    exit: 0
---

# Plan review of draft r2 (r4 run)

## Claim

On 2026-12-13 the owner asked for another panel on plan draft r2 ("run another
one"), instead of approving r2 as written. The panel ran once on r2's bytes
(sha256 `50e81efc…a7ea7`): **six of six reviewers succeeded**, with every
concern anchored, which meets the four-reviewer plan-review bar. **All six
asked for revision.** r2 is not approved, and this record changes no plan
bytes.

An earlier attempt in the same session exited 66 before any reviewer ran,
because it was started from the evidence folder and the plan path in the
request is relative to the tree root. Its output was discarded, and the run
above was started from the tree root.

## Gate output (verbatim)

```
{"advisory":true,"agreed_concern_count":9,"command":"review finalize","divergent_concern_count":12,"gnd_version":"0.7.2","outcome":"quorum-established","prioritized_fix_count":13,"quorum_met":true,"report_path":".gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/PANEL-REVIEW.md","required_successes":3,"run_sha256":"066a87bb48eeb3dee2e337db9e92877bac25dd0e9cdfccc5ed66fb5925ec5e51","schema_version":1,"successful_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"synthesis_sha256":"db685643f4a94f536097f41c4a77c49f517e58ed49e8c6ae406189a9a5013f40","tool":"gnd"}
```

## What the reviewers confirmed

All six said the phase graph is acyclic, every group is closed under its
dependencies (including the three new edges), and fixes F01 to F15 of r3 are
applied where r2's table says. Five of them checked baseline claims against
the code and found them true: the Date aggregate refusal, the Integer-only
normative home, the entity-only nomination reader, `evolve:unattended-repin`,
and the strict vocabulary admitting confirmed alethic lists only. qwen read
the plan bytes only.

## Findings (r4) and proposed dispositions

| Fix | Supporters | Finding | Proposed disposition |
|---|---|---|---|
| F01 | claude, glm | The repaired replies, the gap-declaring round-4 reply and its rerun are gate inputs that no phase authors | r3: OQ0 authors them before any fix, with counts in the ledger |
| F02 | claude, gemini | Finding 3's strict `xfail` passes today on a hand-confirmed model; finding 1's target is written before question 6's mechanism is chosen | r3: finding 3 becomes a ledger datum (five strict `xfail`, ten data); settle the catalogue mechanism in OQ0 spec r2 or make finding 1 a datum |
| F03 | claude, gemini | Published records are written after the closure gate and share numbers with private records in the same folder; the published-file list is incomplete | r3: write the published records into the scratch tree before its gate, in their own location, and list every published file |
| F04 | qwen, gemini | OQ1b marks fixed tables in the verbalization but pins only a `covers` change | r3: pins change in `covers` and verbalization, both listed |
| F05 | codex, gemini | Gap-report kinds 1 and 5, and the open questions, cannot reach zero on the repaired run as worded | r3: zero *uncleared* questions with all seven kept; scope kinds 1 and 5 |
| F06 | qwen, gemini | The additive policy refuses the span update when an amended document widens a populated list; no OQ0 gate pins the admission | r3: name the phase that owns the policy change; pin today's behaviour in OQ0 |
| F07 | claude, gemini | OQ1a reads a nominations file nobody ships; the pinned-root check is vacuous on a model with no includes | r3: OQ0 ships both inputs |
| F08 | claude, codex, gemini, kimi, glm | OQ0's deliverable says two specification documents; the gates and spec say four | r3: four plus one amendment; G0.1 validates the repaired model and replays proposals; G0.5 states exit 1 |
| F09 | claude, qwen | Some gate items lack a command or exact count (G0.2, G0.4, OQ1a's "at most 3") | r3 |
| F10–F13 | single reviewers | Families check gated in OQ3b; N08's alternative clauses end to end; OQ4a on the accepted view with OQ3d as a dependency; the catalogue check's exit 3 against the convention | r3 |

The other single-reviewer views stay in PANEL-REVIEW.md: OQ3c's after-apply
binding, how B1 detects a proper name, the B2 guard's module list and
subprocess gap, acceptance and wrong-but-complete facts, DateTime gates,
OQ2c's packet and multi-checkpoint repin, OQ5's replay scope, and B9 over the
needs reader.

These dispositions are proposals. None has been applied.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `50e81efc3d21e5c42ebee30700b4c7e64862ad42a7c05c17ca67eba1a98e7ea7` (draft r2, reviewed, unchanged)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/review-request.json`, sha256 `803cdd5caec8de5b01624e7e2b5c53d559f5db72c8c0ff6ad2b1e9d9eb206322`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/panel-run/run.json`, sha256 `066a87bb48eeb3dee2e337db9e92877bac25dd0e9cdfccc5ed66fb5925ec5e51`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/synthesis.json`, sha256 `10a8759f39e0207523a4e9b931081d9262b1a17b0cc932680d5b9bbcfac5ede4` (file bytes; finalize reports `db685643…` over its canonical form)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r4/PANEL-REVIEW.md`, sha256 `fa8420af9c1777e65b1babef401a5b7f4aa5d196c63b8e02c5e0fdddfee5acdc`

## Boundary

- The panel is advisory. The claude and glm seats share one CLI codebase.
- The run ran from a throwaway tree: this branch at d291a724 merged with
  `review-panel-agy` (b5570a30), deleted afterwards.
- A grep of the run's outputs for the private project's terms found none.
- The OQ0 spec is still r1 and ungated. No phase code may be written.
- Local branch only. Nothing has been pushed.

## Open questions

1. Amend the plan to r3 with these fixes and gate it, approve r2 as is and
   carry the fixes into the phase specs, or another route. Owner's call.
