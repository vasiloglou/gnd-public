---
milestone: ci-performance
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gate:
  command: "ruling: owner approved .gnd-planning/milestones/ci-performance/notes/ci-performance-plan.md sha256 668f6b034d815841bffda507192cb623c32184614af1772371d54df1274819b6"
  exit: "n/a -- ruling"
evidence:
  - path: .gnd-planning/milestones/ci-performance/notes/ci-performance-plan.md
    sha256: 668f6b034d815841bffda507192cb623c32184614af1772371d54df1274819b6
  - path: .gnd-planning/milestones/ci-performance/notes/auto-intake.md
    sha256: 405c850bc437c0c5eadd8e54de745dc73add74492246a12ef56454c60302ccc6
  - path: .gnd-planning/milestones/ci-performance/notes/reviews/advisory-r1/ci-performance-plan.md
    sha256: 94ab57b80fe3420cac6d7dd26b3d3a208f2c5d3f2c5e0b0fd82bd5cf902d77d4
  - path: .gnd-planning/milestones/ci-performance/notes/reviews/advisory-r1/PANEL-REVIEW.md
    sha256: ec6cf7c918313d0b38a4f548a70281020432579523e58a2561c1e8d4ae7f68e7
---

# CI performance · plan ruling

## Claim

The owner approved [r2](notes/ci-performance-plan.md) and [one phase in auto](notes/auto-intake.md). This ruling supersedes the draft status. The agreed 10% target requires measurements on the specified workload.

## Gate output (verbatim)

> Address the valid findings in both ci-performance plans without overspecializing. Keep one phase each and preserve all test coverage.

> I approve both ci-performance r2 plans. Process both milestones in auto, keeping all dev-tools local CI on beast-3.

> Approve once for both milestones

> Use those limits with the approval above

> Use gpt-6-astra for both

## Review and disposition

The Full panel returned four valid opinions asking for changes. Claude hit its weekly limit and GLM supplied invalid identifiers. The 17 concerns cover elapsed time, selection, replay, refresh and the early demonstration. The [review](notes/reviews/advisory-r1/PANEL-REVIEW.md) covers [draft 1](notes/reviews/advisory-r1/ci-performance-plan.md) only. The owner approved retaining that round under the ordinary protocol. No reviewer evaluated r2.

dvt-plan-delta {"reviewed": "94ab57b80fe3420cac6d7dd26b3d3a208f2c5d3f2c5e0b0fd82bd5cf902d77d4", "ruled": "668f6b034d815841bffda507192cb623c32184614af1772371d54df1274819b6", "reason": "Bound elapsed time separately from replay, required complete timings and outcome parity, and strengthened the imbalance test."}

| Reviewer and item | Obligation | Section | Decision |
|---|---|---|---|
| GND codex · job-time-target | G1 | §9 | Use longest elapsed Linux job including overhead. |
| GND codex · outcome-parity | G2 | §6 | Compare outcomes per executed test. |
| GND qwen · ci-perf-r1-baseline-confound | G1 | §9 | Freeze the schedule and score both on identical independent data. |
| GND qwen · ci-perf-r1-overhead-proxy | G1 | §9 | Separate replay estimates and elapsed time. |
| GND qwen · ci-perf-r1-negative-controls-undefined | G1 | §6 | Reject partial updates and invalid times. |
| GND qwen · ci-perf-r1-relative-order-conflict | G2 | §0 | Clarify selection order. The existing implementation already retains order. |
| GND qwen · ci-perf-r1-unseen-module-policy | G1 | §2 | Reuse the deterministic fallback and ties. |
| GND gemini · ci-perf-exit-metric-mismatch | G1 | §9 | Count setup and collection in the hosted target. |
| GND gemini · ci-perf-outcome-and-fixture-equivalence | G2 | §6 | Check per-node outcomes and fixtures. |
| GND gemini · ci-perf-mvp-example-baseline-illusion | G2 | §4 | Use the same costs for both schedules and a control. |
| GND gemini · ci-perf-partial-refresh-and-capture-contract | G1 | §6 | Separate refresh completeness from runtime drift. |
| GND gemini · ci-perf-pr-and-main-acceptance-gaps | G3 | §9 | Bind all obligations and preserve the actual jobs. |
| GND gemini · ci-perf-filtered-and-grown-seen-module-weights | G1 | §2 | Handle partial and changed modules without double counting. |
| GND kimi · ci-perf-exit-gate-baseline-and-units | G1 | §9 | Identify actual baseline and units. |
| GND kimi · ci-perf-timing-refresh-completeness | G1 | §6 | Require all shards or complete unsharded timings. |
| GND kimi · ci-perf-outcome-parity-check | G2 | §6 | Require outcome equality. |
| GND kimi · ci-perf-mvp-example-discrimination | G2 | §4 | Require an imbalanced sample with more modules than workers. |

## Boundary

The sole phase has no predecessor. It owns §§0–10 including verification. No implementation or publication approval follows from the advisory opinions.

## Open questions

The qualifying traces and hosted outcomes remain due under §§9–10. The close record must distinguish measured outcomes from pending comparisons.

## Refuted premises

Partial timings and equal totals cannot prove an improvement at equal coverage.

## Refactoring review

Planning only. Review the implementation independently after testing.
