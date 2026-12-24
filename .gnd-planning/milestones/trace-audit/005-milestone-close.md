---
milestone: trace-audit
station: milestone-close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: milestone-close
date: 2026-12-24
gates:
  - command: "136 test files of the milestone's list, one process each, at 879ced3d"
    exit: 1
    output: "7754 passed, 4 failed. Three known on main: tests/test_rf1_session_pins.py twice, tests/test_rf2_instrument.py once. One 10 second limit missed on a busy machine; the file passes alone (263 passed)."
  - command: "the other 717 test files, on beast-3, at 9213e642"
    exit: 1
    output: "18932 passed, 3 failed, 2 errors, 49 skipped; 49 files hold no default test. Two failures were this milestone's and are repaired in b6486a1e. tests/test_popvalidate.py missed a timing ratio there and passes here (96 passed). The 2 errors in tests/test_public_optional.py need uv 0.10.10 exactly, on both machines."
  - command: "tests/test_public_api.py, tests/test_atom_bind.py, tests/test_mc3_source_observations.py and the 11 files that read successor rows, after the repairs"
    exit: 0
    output: "all pass"
  - command: "test_trace_audit, test_trace_rules, test_trace_tool_compatibility, test_rf6_query_policy, test_rf7_structure, test_development_scaffold, test_public_api, test_v61_phase2_api, at b6486a1e"
    exit: 0
    output: "876 passed, 5 skipped, 1 deselected"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. The same count as on main."
  - command: "python3.13 scripts/components_index.py changed --base 5fea58b3 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "tools/run_gnd_review_panel.py --light, effort high, at 879ced3d"
    exit: 0
    output: "quorum-established; codex, qwen, kimi valid"
  - command: "ontology_admission.py start --kind milestone --target trace-audit"
    exit: 2
    output: "ambiguous_scope. Not passed; the owner allowed the milestones to go on."
  - command: "ruling: delegated (auto=true) approved the close for local work"
    exit: n/a -- ruling
    output: "See Close ruling below"
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Integrated main CI or separate owner selection"
  reason: "Every default test file ran once"
evidence:
  - path: .gnd-planning/milestones/trace-audit/notes/trace-audit-plan.md
    sha256: 4729228c69225df60ada4208edbbc244bd7b08aeafcff3f476ea0072ddc81b09
  - path: .gnd-planning/milestones/trace-audit/notes/trace-interface.md
    sha256: 6c49ce81e353e5786d89b836941c8399b4d1ca498edcc2322e8189b9291ef310
  - path: .gnd-planning/milestones/trace-audit/001-plan-gate.md
    sha256: e5096887bb6d985a113719a0457fc413e0b160df2798aaaecc5557f5a9d9c73f
  - path: .gnd-planning/milestones/trace-audit/002-phase-1.md
    sha256: eb774535437a2097e96ee80f3180ea19df43aa1662cb7aa89347bb8940409502
  - path: .gnd-planning/milestones/trace-audit/003-phase-2.md
    sha256: e4585993153faffc640e8526c1d696949bbc35e55ae86a3dcbf5b543c9c4defa
  - path: .gnd-planning/milestones/trace-audit/004-phase-3.md
    sha256: 5abb6db7341a9f9c21410f615deb0146d72a0f2524fc4226c56cd0b6a1083ceb
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/close-r1/FINDINGS.md
    sha256: a95e28f2f06e459e02720bbaa09550bcfb896719f5204a81d402bca7084cc80f
  - path: src/gnd/trace_rules.py
    sha256: 0079793f9ac80aefdad6b642dfe14687f2c2476e1e4f425ead44ac168ac35a41
  - path: src/gnd/trace_log.py
    sha256: cd94b07b8a2671b986e5a3569555fae3300a0c03b9b605feffd136792b8e961d
  - path: src/gnd/trace_service.py
    sha256: ac7758941ffdba16f5039d8727e9ae111895540b5e712d2001ef74134b2dbcf4
  - path: src/gnd/model/_trace.py
    sha256: c9112beaf078cff90b2b459fbaa1fc069d329313161e8c6a743ec0aea58ffc26
  - path: docs/how-to/audit-tool-calls.md
    sha256: 5f22619564b85d5407b71f23370c67e5c518621fe5728a54d1e5c9b8cbed6084
---

# Claim

Milestone 21 is closed locally. GND reads a log of an agent's tool calls, replays its state checks, and judges three kinds of rule about the order of calls.

| Criterion | Evidence |
|---|---|
| C1, C2 call log and refusals | [002](002-phase-1.md) |
| C3, C4 trace rules, one evaluator, no contradicted verdict | [003](003-phase-2.md) |
| C5, C6 guide, reference, coverage | [004](004-phase-3.md) |

## Gate output

    $ 136 test files of the milestone's list, one process each, at 879ced3d
    7754 passed, 4 failed. Three known on main: tests/test_rf1_session_pins.py twice, tests/test_rf2_instrument.py once. One 10 second limit missed on a busy machine; the file passes alone (263 passed).
    exit 1

    $ the other 717 test files, on beast-3, at 9213e642
    18932 passed, 3 failed, 2 errors, 49 skipped; 49 files hold no default test. Two failures were this milestone's and are repaired in b6486a1e. tests/test_popvalidate.py missed a timing ratio there and passes here (96 passed). The 2 errors in tests/test_public_optional.py need uv 0.10.10 exactly, on both machines.
    exit 1

    $ tests/test_public_api.py, tests/test_atom_bind.py, tests/test_mc3_source_observations.py and the 11 files that read successor rows, after the repairs
    all pass
    exit 0

    $ test_trace_audit, test_trace_rules, test_trace_tool_compatibility, test_rf6_query_policy, test_rf7_structure, test_development_scaffold, test_public_api, test_v61_phase2_api, at b6486a1e
    876 passed, 5 skipped, 1 deselected
    exit 0

    $ uv run ruff check
    Found 116 errors. The same count as on main.
    exit 1

    $ python3.13 scripts/components_index.py changed --base 5fea58b3 --strict
    0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ tools/run_gnd_review_panel.py --light, effort high, at 879ced3d
    quorum-established; codex, qwen, kimi valid
    exit 0

    $ ontology_admission.py start --kind milestone --target trace-audit
    ambiguous_scope. Not passed; the owner allowed the milestones to go on.
    exit 2

    $ ruling: delegated (auto=true) approved the close for local work
    See Close ruling below
    exit n/a -- ruling

## Close review

One round, three valid reviews. A first launch, at 813304dc, was stopped before any review came back, because the exit code question changed the guide. [Findings](notes/reviews/close-r1/FINDINGS.md). No reviewer showed a wrong verdict. Kimi found a red test that the milestone's list had missed since phase 1. Running the 717 files outside the list then found two more red guards from phase 1. All three are repaired (fc44d0d8, b6486a1e): two pins, and one direct read that now goes through the shared reader.

## Boundary -- what this result did NOT establish

- No reviewer has read fc44d0d8 and b6486a1e.
- No single run of all test files at the last commit. The 717 other files ran before b6486a1e, which changes one line of source, two test lists and one evidence row.
- Claude, Gemini and GLM gave no review.
- The phase records gave test results for a list that was not complete. Those results are true for the list, not for the repository.
- Milestone 22 has not been tested together with this branch's last commits.

## For the owner: open, not fixed

| Point | State |
|---|---|
| Older walks (`steps_schema: 1`) compare a decimal argument by its text | Same on main. The guide states it |
| The dynamic coverage gate reads a `fact_type` inside provenance as a use and refuses the walk | Same on main |
| The report schema does not know redacted facts in `computed_post` | Same on main. Coverage refuses such a report |

## Decided by the owner

Plain `gnd check` on one population exits 4 when a computed relation is not under `covers`. This is documented behaviour and it stays. The owner ruled on December 24, 2026: "Yes, leave it". An opt-in flag (option B) and a change to the shared exit rule (option C) are not wanted.

## Question sweep

| Question | Result |
|---|---|
| Which later calls end the evidence? | Resolved: the rule lists them under `invalidated_by`, and an empty list must be written out |
| Should a compliant session exit 0 when a state rule uses a computed relation? | Resolved for call logs: yes, if the relation and its inputs are covered at the start. Plain checks: no change, decided by the owner |
| Decimals by text, provenance as a use, redacted `computed_post` | Deferred to the owner, above |
| Size over the estimate in phases 1 and 2 | Accepted. The reviews account for most of it |

## Refuted premises

- `scripts/test_affected.py` and the guard list do not find every guard. Three were missed. A milestone that adds a module or changes a public signature should run all test files once before its first close.

## Refactoring review

`atom_bind` is the one reader of `bind` in the model package again.

## Close ruling

December 24, 2026. Delegated (auto=true) approved the close of milestone 21, trace-audit, for local work only. The owner delegated plan, spec and close approvals and set the close bar at three valid reviews. This is not the owner's own reading of these results. It does not cover a merge, a push, a pull request or a release.

## For the coordinating session

The navigation entry, the link to the gate guide and the release note are in [004](004-phase-3.md).
