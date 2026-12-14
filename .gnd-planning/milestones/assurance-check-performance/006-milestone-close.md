---
milestone: assurance-check-performance
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-13
gates:
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/assurance-check-performance/notes/close-ruling.md sha256 a0f25f19b0ecf396a5da5d98523786383b12bb33e5e4ac43b26a59dc60ca3bf5"
    exit: "n/a -- ruling"
    output: "Delegated (auto=true) approved local closure of assurance-check-performance on 2026-12-13. The owner invoked @dvtm:process-milestone assurance-check-performance auto=true for #424. Section 11 governs. Both default routes beat their baseline ranges and removed all warm producer walks. Accept the measured 9.537 and 24.250 ms medians despite missing the 5\u20136 ms reference. Accept the risk of slower authenticated checks, including the original 33% direct and 24% session increases. The interleaved check did not reproduce a consistent penalty. Retain independent freshness checks and require further investigation before making a positive-evidence performance claim. Accept the documented standalone benchmark limits for this root-run comparison only. Keep hook and lint exceptions bounded to AP0\u2013AP2. No push, PR change, merge, certification or release."
  - command: "review_tool.py status .gnd-planning/milestones/assurance-check-performance/notes/reviews # interim"
    exit: 1
    output: "unreviewed: .gnd-planning/milestones/assurance-check-performance/evidence/.gitignore (changed since .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2 read aa9adb63213f)"
  - command: "review_tool.py status .gnd-planning/milestones/assurance-check-performance/notes/reviews"
    exit: 0
    output: ".gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1: phase review by claude (opus), done, 2 finding(s) in the ledger"
  - command: "git diff --exit-code 1898ea85 -- src/gnd"
    exit: 0
    output: ""
  - command: "git diff --exit-code 81bb99a6 -- uv.lock tests/support/public_release_fixture.py tools/measure_assurance_check.py .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py"
    exit: 0
    output: ""
  - command: "coders check --base d65e9b8f --pending 006-milestone-close-message"
    exit: 0
    output: "check: 7 commit(s) checked after d65e9b8f, 0 refused"
evidence:
  - path: .gnd-planning/milestones/assurance-check-performance/001-plan-gate.md
    sha256: e2b6bf58ec46822a949c4fdfc985d70e3bb4957bd6cabb4253e95dae9e91d2f7
  - path: .gnd-planning/milestones/assurance-check-performance/002-phase-AP0.md
    sha256: 197c8399f1fd5f97e876350ddc9f02f10b64d85dd6b7d6918f7a83d3967651b9
  - path: .gnd-planning/milestones/assurance-check-performance/003-phase-AP1.md
    sha256: 7d1eca718e3e174d4b0cc430fb47af3ffa6ef6cdc5563943dd224b011a61587f
  - path: .gnd-planning/milestones/assurance-check-performance/004-phase-AP2.md
    sha256: 43977b6d0f8eaa5d7113103d1e3eef66498312fb631a27ec18d8abce9c5e5aa7
  - path: .gnd-planning/milestones/assurance-check-performance/005-panel.md
    sha256: 10211f9b604cb5ccb69d13b26ca3425d07c77f5bf68985bd86cbe6079fd58880
  - path: .gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md
    sha256: 65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/close-ruling.md
    sha256: a0f25f19b0ecf396a5da5d98523786383b12bb33e5e4ac43b26a59dc60ca3bf5
  - path: .gnd-planning/milestones/assurance-check-performance/notes/auto-intake.md
    sha256: f6e3588483c3087fb7585d7ec6974741a9680664d3a7c7328270b7b4e1d3712d
  - path: .gnd-planning/milestones/assurance-check-performance/notes/AP2-results.md
    sha256: ebc34da641d9b77cd0eea1988f78d70055fcfa7fbd68e8063f7a70ec83d0cb95
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/close-r1-report.md
    sha256: f23bdceeb397ef6b74ceb32ceb0cf5a61b326e96053e55f4b9e1eae5beeb441f
  - path: .gnd-planning/milestones/assurance-check-performance/notes/close-diagnostic.md
    sha256: a5ad0d7a1bfa8fc319000aa3278d0b00dee6c49b6dd05f714409c66d60410f55
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/close-diagnostic.jsonl
    sha256: 30a0ca113251da7c334659b0052e237f91235e6a2473b79a35b8b9bd2cf16710
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl
    sha256: 0aac87b776819458d4d25887b4e53de074659d4cbfc19e79fa997e9209404e54
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
    sha256: 39de1aa85eb305e2de488abc9b5f4138c8df0e1bda01256567fc3b5e4ef20a4b
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/plan-r1-report.md
    sha256: ff4c5ec2c736bf45a2925e1408f92202dc929166ac45ecacb43ad63cb9c0c179
---

# Claim

The delegated ruling accepts local completion of AP0, AP1 and AP2 for
[issue #424](https://github.com/vasiloglou/gnd-public/issues/424). The plan's
ordinary report predicate is satisfied on both routes. The separate GND panel
is advisory. No release, issue closure, remote update or merge is authorized.

## What changed

[AP0](002-phase-AP0.md) reproduced the installed-file reads, tested their
attribution and established the report oracle. [AP1](003-phase-AP1.md)
removed unused producer reads inside Python report projection only. The
installed evidence loader still runs each time. Model, population, result,
trace, scope and semantic decisions remain per-call. Execution consumers
and authenticated reports still check the producer. [AP2](004-phase-AP2.md)
replayed both routes, tested the documented generator and recorded
[all paired observations](notes/AP2-results.md).

| Warm absent-evidence check | Median before → after, ms | Baseline / candidate | Slowest candidate < fastest baseline, ms |
|---|---|---|---|
| api.check | 37.045 → 9.537 | 3.884× | 9.850493 < 30.514083 |
| EvaluationSession.check | 53.827 → 24.250 | 2.220× | 24.645190 < 35.435049 |

The candidate eliminated 200 of 200 warm producer walks per route. All 61
uncovered IDs and the complete absent-evidence report hash survived. Positive
controls retained both walks. Only the changed production roster digest
distinguishes the paired authenticated original-state reports. The three
recorded gates include the manual hook inspections and byte-identical full
Ruff exit 1 authorized for 116 inherited diagnostics. Component ownership
remains unverified under the approved advisory policy. Strict inventory
checks exited 0. Four single-reviewer rounds across three phases provide
no substitute for the separate close review.

## Independent close evidence

[The full maintained GND panel](005-panel.md) returned four complete
reviews out of six attempts. Gemini exited 1 and Kimi's response failed
validation. Finalization verified one agreement group, four divergent
views and five cited actions. The [report](notes/reviews/close-r1-report.md)
is advisory. The repository selects the maintained GND launcher and
finalizer for this existing plan. No shared coordinator run is claimed.

Claude, Qwen and GLM raised the authenticated slowdown. The original direct
ranges were disjoint and the session ranges overlapped. The interleaved
[follow-up](evidence/close-diagnostic.jsonl) found 73.427 → 71.685 ms
direct and 80.465 → 77.468 ms session. This does not explain away the
first series. The [ruling](notes/close-ruling.md) accepts the risk and
assigns investigation before any authenticated performance claim.

Claude also raised baseline variability, remaining default cost and the
historical draft header. Fastest baseline divided by slowest candidate
was 3.10× direct and 1.44× session in these samples, compared to median
ratios of 3.88× and 2.22×. The additional profiles show checker work
dominating after elision, including session reuse. Assurance took less
than 0.5 ms per profiled call on both routes. Profile times are nested.
The [milestone navigation](README.md) explains the old draft header and
the independent four-response light plan panel. GLM asked for an explicit
decision on the 5–6 ms reference. That decision follows.

## Gate output (verbatim)

Delegated (auto=true) approved local closure of assurance-check-performance on 2026-12-13. The owner invoked @dvtm:process-milestone assurance-check-performance auto=true for #424. Section 11 governs. Both default routes beat their baseline ranges and removed all warm producer walks. Accept the measured 9.537 and 24.250 ms medians despite missing the 5–6 ms reference. Accept the risk of slower authenticated checks, including the original 33% direct and 24% session increases. The interleaved check did not reproduce a consistent penalty. Retain independent freshness checks and require further investigation before making a positive-evidence performance claim. Accept the documented standalone benchmark limits for this root-run comparison only. Keep hook and lint exceptions bounded to AP0–AP2. No push, PR change, merge, certification or release.

```text
$ review_tool.py status .gnd-planning/milestones/assurance-check-performance/notes/reviews
.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1: phase review by claude (opus), done, 6 finding(s) in the ledger
.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2: phase review by claude (opus), done, 4 finding(s) in the ledger
.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP1-r1: phase review by claude (opus), done, 1 finding(s) in the ledger
.gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1: phase review by claude (opus), done, 2 finding(s) in the ledger
exit 0
```

Selected status lines above. An interim status exited 1 when the panel
exclusion changed the earlier reviewed evidence/.gitignore. Restoring its
exact bytes and scoping the new exclusion to the milestone kept the
private run out of Git and restored the reviewed inventory. The later
status exited 0. Reviewed raw diff patches preserve blank context lines.

The three phase records and panel record bind exact commands, exits,
output summaries and files. The final affected selection reported
`604 passed in 506.11s (0:08:26)`. The guard selection reported
`937 passed, 2 deselected in 556.93s (0:09:16)`. All 12 tutorial
blocks passed. Phase evidence was verified against the commits that
created each record, including 30 AP0, 24 AP1 and 29 AP2 digests.

## Open-questions sweep

| Origin | Disposition |
|---|---|
| 001 and plan §§2, 10, 11 | Settled by AP0 and AP1. Avoid the unused producer read. No snapshot API or timestamp heuristic. Keep independent checks for usable evidence and all execution consumers. |
| AP0 r1 F1, F2, F4, F5 and r2 F3 | Closed in AP0. Frozen-reader, missing samples, broken counters, external wheel and same-name caller controls are covered. AP2 uses the reverified run exclusively. Both older datasets remain historical. |
| AP0 r1 F3 and F6 | AP1 verifies explicit receipt, CLI, transition and feedback boundaries. AP2 reports cold calls, excluded warm-ups, all warm means and distinct profiles. §11 supplied the timing rule. |
| AP0 r2 F1, F2 and F4 | Manual cleanliness and origin checks covered these runs. Keep both positive scans. Future standalone benchmark maintenance owns automated refusal on dirty inputs and stricter path reduction outside the repository. No unrestricted invocation guarantee. |
| AP1 report parity and documentation | Closed by AP2, including different populations, real positive to dirty to restored evidence, the runnable example and Unreleased entry. Producer opt-out and producer failure both withhold assurance when binding is absent. |
| AP2 residual cost | Accept the observed default improvement under §11 despite exceeding the reporter's 5–6 ms estimate. No universal latency target. Authenticated median warm checks rose from 215.823 to 286.993 ms direct and 210.618 to 260.840 ms session. Retain both checks. Any future optimization of positive evidence belongs to the assurance maintainers under a fresh design and measurement gate. |
| AP2 independent review | The heading has no subtitle. Tests verify release state. Both slower diagnostic pairs ran report-only second. No causal inference is warranted. |
| Inherited checks | The advisory ownership policy needs source scope and exclusions for verified ownership. Repository tooling maintainers own that and the inherited Ruff backlog. The exceptions here end with the named scope. |

No threshold was relaxed, no plan premise needs amendment and no deferred
item is presented as a completed fix.

## Refactoring review

AP0 centralized validation for measurement and replay. AP1 kept the existing
evidence, identity and scope homes. AP2 reused the existing Markdown reader
and benchmark. No phase deferred a production refactor. The two standalone
harness hardening items remain explicitly assigned above.

## Boundary

The sample uses the bundled approvals workload on a shared Mac with one
Python 3.14.7 development environment. The 0.7.1 wheel on Python 3.13 was a
separate workload probe. No timing comparison across those installations.
No certification or stronger concurrent filesystem guarantee. Full-suite,
historical and excluded lanes were outside this selection. Raw panel
streams and private usage records stay on the review host. The owner retains
the decision to publish, approve a PR, merge or close issue #424.
