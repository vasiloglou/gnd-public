---
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "uv run python tools/run_gnd_review_panel.py review-request.json --out panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py review-request.json --out panel-run --reviewer-timeout 900 --overall-timeout 1200"
    exit: 0
  - command: "uv run gnd review finalize panel-run synthesis.json --out PANEL-REVIEW.md"
    exit: 0
---

# Plan review at the four-reviewer bar

## Claim

The plan the owner approved in 001-plan-gate.md was reviewed again, on the
same bytes (sha256 59673b12…1c86), after two repairs the owner asked for on
2026-12-13: "use agy not Gemini and fix the claude issue first".

- **r2** had four successes (claude, codex, qwen, kimi). That meets the
  four-reviewer bar, but r2 is superseded by r3. The gemini seat ran `agy`
  and was recorded `malformed`, because headless `agy` soft-denied a shell
  command and printed nothing. glm timed out at the 600-second reviewer limit.
- **r3**, the review of record, had **six of six successes**, all complete,
  with every concern anchored. It meets this repository's four-reviewer
  plan-review bar.

This record adds review evidence only. It does not change the owner's
approval in 001, and it does not approve any change to the plan.

## Gate output (verbatim)

r3 finalize:

```
{"advisory":true,"agreed_concern_count":10,"command":"review finalize","divergent_concern_count":12,"gnd_version":"0.7.2","outcome":"quorum-established","prioritized_fix_count":15,"quorum_met":true,"report_path":"PANEL-REVIEW.md","required_successes":3,"run_sha256":"27bbb8aa0d3faded7ed64a106733d9953efb4cb057346611f019b57fcf163b91","schema_version":1,"successful_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"synthesis_sha256":"95e24b20228139113894e2d769131ee4d3bc992266c5ad65678e996937f24fff","tool":"gnd"}
```

## What changed so that six seats could run

- **claude and glm.** A `~/.local/bin/claude` wrapper now runs the newest
  Claude Code binary bundled with the Claude desktop app (2.1.335). This is
  a machine change, not a repository change.
- **gemini.** The seat now runs Antigravity's `agy` 1.5.30 with
  `gemini-4-carbon-high`, `--mode plan --sandbox`, and a session-only setting
  that denies every shell command. Its help is read from stderr and its prompt
  travels in argv. The change is committed on the separate local branch
  `review-panel-agy` (12f45745, b5570a30), cut from main; it is not part of
  this milestone.
- **Run tree.** Both reruns ran from a throwaway detached tree: this branch at
  b5283c96 merged with `review-panel-agy`. The panel sources were equal to
  that tree's HEAD, and `gnd` resolved inside the tree.

## Findings (r3) and proposed dispositions

All six reviewers asked for revision. Each confirmed that the phase graph is
acyclic and that every group is closed under its stated dependencies.

| Fix | Supporters | Finding | Proposed disposition |
|---|---|---|---|
| F01 | claude, codex, gemini, kimi | OQ2b's gate omits C4 item kinds and the ruled document-link item | Plan amendment: gate all six kinds plus the document link, with ledger counts |
| F02 | all six | Gates defer exit codes and counts; question 6 is open in OQ1b | Plan amendment: missing definition exits 3; every gate gets command, exit code and count |
| F03 | codex, kimi | OQ2d omits how many and exact answers | Plan amendment |
| F04 | gemini, kimi | Date max cannot evaluate String quarters | OQ0 spec r2: quarters carry a quarter-end Date; plan text follows |
| F05 | claude, qwen, gemini, glm | Dependency edges missing (OQ3c and OQ2b need OQ2a, OQ2c needs OQ1d, OQ3d uses rules) | Plan amendment; groups stay closed |
| F06 | claude, gemini, kimi | Fact-level nominations have no discriminating gate, and the consolidation-driver extension has no owner | Plan amendment |
| F07 | claude, gemini, kimi | B1 and B2 guards are narrower than their rules | OQ0 spec r2 |
| F08 | claude, gemini, kimi | Published record set ambiguous; B4 checked on a tree with private files | Plan amendment: a published-tree closure gate |
| F09 | claude, gemini, kimi | OQ2c's gate does not prove the confirmation path | Plan amendment |
| F10 | codex, gemini | OQ0 may not reproduce all of findings 7 and 8 | OQ0 spec r2 |
| F11–F15 | single reviewers | OQ5 gate over kept fixtures; disconnected join; readiness owner; findings 11 and 14 gates; covers versus blind bundles | Plan amendment (F11, F13, F14, F15); OQ0 spec r2 (F12) |

The other single-reviewer views remain in PANEL-REVIEW.md and are not dropped:
OQ1c's target can pass today through negation, OQ4a's escape hatch, G0.3's
counts, disjunctive needs, and G0.4 against quote_occurrence.

These dispositions are **proposals**. Most of them change the approved plan's
bytes, so they need an amended plan r2 and a fresh owner gate (the next
plan-gate record). None has been applied.

## Artifacts

- `.gnd-planning/milestones/ontology-from-questions/notes/ontology-from-questions-plan.md`, sha256 `59673b12c6114e9d43efecb0b04e9d05d75b66a8790aabcc7d2f21bc5fc11c86` (reviewed, unchanged)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r3/review-request.json`, sha256 `e388141932f32ae157b21b3935e1b60a1ebee810c680034dc05958c76cf12141`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r3/panel-run/run.json`, sha256 `27bbb8aa0d3faded7ed64a106733d9953efb4cb057346611f019b57fcf163b91`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r3/synthesis.json`, sha256 `0c07488350931a640a91d642f81869059d1ee458186b5fcc04d4d2cad3e42933` (file bytes; finalize reports `95e24b20…` over its canonical form)
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r3/PANEL-REVIEW.md`, sha256 `fc7208148586d808d57b37d5ea484c43ba3e452fd9fc4584363f61e0ea17b5f3`
- `.gnd-planning/milestones/ontology-from-questions/evidence/plan-review-r2/panel-run/run.json`, sha256 `4595e322299cb3f831a8c24dd97557b061133b70a9d71045fbcb3ca48a08870a` (r2, superseded, no synthesis)

## Boundary

- A panel result is advisory: six language models agreeing is not a
  verdict. The claude and glm seats share one CLI codebase.
- The run shows that the plan was offered to the reviewers and did not
  change while the run lasted. It does not show what each reviewer read.
- The OQ0 spec is still not gated, and no phase code may be written before
  its spec gate.
- Everything here stays private. It is on local branches only, nothing has
  been pushed, and `review-panel-agy` is not published.

## Open questions

1. Whether to amend the plan to r2 with F01–F15 and gate it again. Owner's call.
2. Whether `review-panel-agy` later becomes its own pull request, and whether
   the harness updater script should learn `agy` and the desktop-bundled
   `claude` before then.
