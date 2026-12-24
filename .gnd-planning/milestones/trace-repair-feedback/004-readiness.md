---
milestone: trace-repair-feedback
station: readiness
scope: readiness, the milestone stays open
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q --tb=short tests/test_repair_trial.py"
    exit: 0
    output: "133 passed in 103.36s (0:01:43)"
  - command: "uv run pytest -q --tb=short tests/test_repair_hints.py tests/test_incomplete_attempt.py"
    exit: 0
    output: "174 passed in 64.83s (0:01:04)"
  - command: "uv run pytest -q --tb=short tests/test_documentation_tutorials.py -k \"not runtime\""
    exit: 0
    output: "108 passed, 4 deselected in 174.67s (0:02:54)"
  - command: "uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py"
    exit: 0
    output: "9 passed in 21.92s"
  - command: "uv run pytest -q --tb=short tests/test_development_scaffold.py"
    exit: 0
    output: "159 passed, 1 deselected in 39.79s"
  - command: "uv run pytest -q --tb=short tests/test_checker_families.py tests/test_pull_request_policy.py tests/test_trace_policy_baseline.py tests/test_trace_tool_compatibility.py tests/test_pyrel_export_validation.py"
    exit: 0
    output: "436 passed in 70.52s (0:01:10)"
  - command: "uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py"
    exit: 0
    output: "276 passed in 47.78s"
  - command: "uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py"
    exit: 0
    output: "140 passed, 1 deselected in 103.22s (0:01:43)"
  - command: "python3.13 scripts/components_index.py changed --base e7549599 --strict"
    exit: 0
    output: "changed against e7549599 (e754959): 101 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Main has the same count; none is in a file of this phase."
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "22304 local links/assets/anchors checked"
  - command: "uv run python tools/repair_trial.py dry-run"
    exit: 0
    output: "The runner finished 18 of 18 scripted runs. No model was called. This is not evidence about agents or hints."
  - command: "uv run python tools/run_gnd_review_panel.py --light REQUEST --out RUN --effort high --reviewer-timeout 900 --overall-timeout 960"
    exit: 0
    output: "successful_reviewer_ids: claude, codex, qwen; codex approves, claude and qwen revise"
  - command: "gnd review finalize RUN SYNTHESIS --out PANEL-REVIEW.md"
    exit: 0
    output: "quorum-established"
  - command: "usage_capture.py check --milestone trace-repair-feedback --phase phase-2 --harness claude --session <private>"
    exit: 0
    output: "exit 0 before the implementation; the completed runs also exit 0 with observed usage"
  - command: "ontology_admission.py start --kind milestone --target trace-repair-feedback"
    exit: 2
    output: "ambiguous_scope. Not passed; the owner allowed all eight milestones to continue"
slow_cadence:
  command: "uv run pytest"
  trigger: "Integrated main CI or separately requested suite diagnosis"
  reason: "Focused and affected checks during development"
evidence:
  - path: .gnd-planning/milestones/trace-repair-feedback/001-plan-gate.md
    sha256: 6dd7d831a5ff81a6b5c19d08f9f27c1f47e4eac662d9a761f6563f878a01ed98
  - path: .gnd-planning/milestones/trace-repair-feedback/002-phase-1.md
    sha256: 4967e2d6faee25d7adecbfdbf73b409ee07f2987b35d75a24e876f3f580d67dd
  - path: .gnd-planning/milestones/trace-repair-feedback/003-phase-2.md
    sha256: 0ba3cc04143bf67d4faf479b04d469d4470f2af2d829b91a7a6b15de5e78c6f2
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md
    sha256: 67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-spec.md
    sha256: 22b061440c03a2f1a40210b5db95423f428511e3e502f26e496673960f2f15c1
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-gate.md
    sha256: d8c88cb3e95cbcce3fcff48c059b8aa465032176372866b786bb49ce7fcaaa17
  - path: .gnd-planning/milestones/trace-repair-feedback/evidence/readiness/results-r1.md
    sha256: 3ba7b04f83b07c5626deb08bbc33652191975d2a896e94450e420a1b52de43b0
  - path: .gnd-planning/milestones/trace-repair-feedback/evidence/readiness/delta-r1.md
    sha256: 9c56a4ed80e0ee1ae735472d8af0e625605eae057292c9b4d4f6e1295d685017
  - path: .gnd-planning/milestones/trace-repair-feedback/evidence/readiness/dry-run-final.json
    sha256: dc2504dcb72be473a66deb06f1569ff70b8949cac2ac3f371c0a77fbdb8200de
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/readiness-r1/request.json
    sha256: aa7c8e2620ab6aa378987c7618084fc99abdac77d426581c504693c2843bf1af
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/readiness-r1/run-manifest.json
    sha256: c56c669f9d4e31d636db82f4e6c7fe70c58ced44fe7fbd1fac53320f7f6e4b52
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/readiness-r1/synthesis.json
    sha256: 498d3fb593e28f3757a27c925780c5ebd126320f61f9da94de516f5b42aadc92
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/readiness-r1/PANEL-REVIEW.md
    sha256: c1a0dac5c24a402ee07bf30a27d28438d2cc44a5d6da89cb1afb61bd732e4a62
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/readiness-r1/FINDINGS.md
    sha256: 01f1771ebb005e8dca6fee621c42a98b3df3aebb6e39abf779d3f67560b1dd12
  - path: src/gnd/exp/repair_hints.py
    sha256: 2373f4dd8be1ad4afea1eb6aa6bab627dc8e84f36ba3574791125115d9afe1e6
  - path: src/gnd/exp/incomplete_attempt.py
    sha256: 40b634734f03e818eff5a19e6d6bbdaff32fb143387e2bb6ffec373e8af826df
  - path: tests/test_repair_hints.py
    sha256: 59715fb6717729872422f5905dd81bf6917a21d799941a9afb0dce2d1bd18f59
  - path: tests/test_incomplete_attempt.py
    sha256: 0b6c09aee6095e34b8c69001b6e98997ab8abf8ab20680e85edee8e3ade1d91e
  - path: tools/repair_trial.json
    sha256: 3f39d0f55e55adf37bd2d4b58d1e1d9499560eb8c7cf2098227130fa50e8617b
  - path: tools/repair_trial.py
    sha256: c4e39d1755488dd39bd1a3f2d1abb892732d140a479ee6bbc9329832c1165a73
  - path: tests/test_repair_trial.py
    sha256: f38a284f5d54eaf09789e7a4e6915afb3c20211f3bce9ab0d267210397762caa
  - path: docs/how-to/repair-agent-policy-failures.md
    sha256: 2cc06af2a0660f3d7992dbad0fde074d853b5fba07c1f2aa25a3ee9d62e366b7
  - path: docs/reference/python-api.md
    sha256: d042ebf87412f2e6bee644c240454ad65b41e9c8c49b700ed9bd4bffe6819cb3
---

# Claim

C1 and C2 of issue 479 are met. **C3 is not met: no trial was run, and nobody knows whether repair hints help an agent.** This record is not a close. The plan keeps the milestone open until C3 has evidence or the owner personally rules on it, and the delegation does not cover that ruling.

| Criterion | State | Record |
|---|---|---|
| C2 · sourced hints, repeats, incomplete attempts | met | [phase 1](002-phase-1.md) |
| C1 · the trial is fixed before any run | met | [phase 2](003-phase-2.md), and the changes after the panel below |
| C3 · compare the three arms | open, spend $0 | none |

**Recommendation:** do not run the trial now. Keep the hints opt-in and experimental. The 153 independent tasks do not exist.

## Gate output (verbatim)


    $ uv run pytest -q --tb=short tests/test_repair_trial.py
    133 passed in 103.36s (0:01:43)
    exit 0

    $ uv run pytest -q --tb=short tests/test_repair_hints.py tests/test_incomplete_attempt.py
    174 passed in 64.83s (0:01:04)
    exit 0

    $ uv run pytest -q --tb=short tests/test_documentation_tutorials.py -k "not runtime"
    108 passed, 4 deselected in 174.67s (0:02:54)
    exit 0

    $ uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py
    9 passed in 21.92s
    exit 0

    $ uv run pytest -q --tb=short tests/test_development_scaffold.py
    159 passed, 1 deselected in 39.79s
    exit 0

    $ uv run pytest -q --tb=short tests/test_checker_families.py tests/test_pull_request_policy.py tests/test_trace_policy_baseline.py tests/test_trace_tool_compatibility.py tests/test_pyrel_export_validation.py
    436 passed in 70.52s (0:01:10)
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py
    276 passed in 47.78s
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py
    140 passed, 1 deselected in 103.22s (0:01:43)
    exit 0

    $ python3.13 scripts/components_index.py changed --base e7549599 --strict
    changed against e7549599 (e754959): 101 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors. Main has the same count; none is in a file of this phase.
    exit 1

    $ uv run --group docs zensical build --strict && uv run python tools/check_docs.py site
    22304 local links/assets/anchors checked
    exit 0

    $ uv run python tools/repair_trial.py dry-run
    The runner finished 18 of 18 scripted runs. No model was called. This is not evidence about agents or hints.
    exit 0

    $ uv run python tools/run_gnd_review_panel.py --light REQUEST --out RUN --effort high --reviewer-timeout 900 --overall-timeout 960
    successful_reviewer_ids: claude, codex, qwen; codex approves, claude and qwen revise
    exit 0

    $ gnd review finalize RUN SYNTHESIS --out PANEL-REVIEW.md
    quorum-established
    exit 0

    $ usage_capture.py check --milestone trace-repair-feedback --phase phase-2 --harness claude --session <private>
    exit 0 before the implementation; the completed runs also exit 0 with observed usage
    exit 0

    $ ontology_admission.py start --kind milestone --target trace-repair-feedback
    ambiguous_scope. Not passed; the owner allowed all eight milestones to continue
    exit 2

All gates ran on eff335ee. The scaffold file failed once in the parallel run, because a temporary documentation build was deleted while a test copied the tree. It passed when run again alone, on the same commit; that result is shown.

## What changed after the panel

[Seven concerns](notes/reviews/readiness-r1/FINDINGS.md), all handled in e01ceeed. An approval now pays for one run and keeps what a broken run had. The way the model is called is part of the protocol. The first prompt says that results come back and how many attempts there are. The secondary outcomes have a measure and an interval. Two sentences of the guide and one table of the reference were corrected.

One concern was a misreading that our wording invited. For 153 tasks, 35% of them changing outcome, and a true gain of 15 points:

| Question | Chance |
|---|---|
| Does the test detect a difference? | 80% |
| Does it also observe a gain of at least 15 points, as the plan requires before calling hints useful? | 53% |

## Boundary -- what this result did NOT establish

- No benefit is measured. The dry run uses a script that ignores its prompt.
- No reviewer has read the last repairs: 7f7443b6 (phase 1), 180983da (phase 2) and e01ceeed (after the panel). The approved review rounds are used up.
- The code that computes the intervals of the secondary outcomes is not written.
- The first attempt of a run mostly finds out the flights, so about three attempts are left for repair. This is the same in all arms.
- The approval digest covers all of GND's code. Any later change to GND makes a new trial that needs a new approval.
- The component admission check was **not passed**: it exits 2 with `ambiguous_scope`.
- Paste-ready entries for navigation, release notes, the tutorial and `PROJECT.md` are in [the results](evidence/readiness/results-r1.md). The coordinating session owns those files.

## Open questions

- Close with the benefit unmeasured, or keep the milestone open until a trial is funded? Owner: Nikolaos Vasiloglou. Conservative answer used: keep it open.
- What improvement, sample size and spend would justify enabling hints? Conservative answer used: 15 points, 153 independent tasks, no spend.
- Must the observed gain also reach 15 points, which leaves a 53% chance at a true gain of 15? Conservative answer used: yes, unchanged.
- Is effort medium without a system prompt the right way to call the model? Conservative answer used: yes.
- Should reports themselves carry source, status and quote? Conservative answer used: no.
- May a candidate see hints for operation walks? Conservative answer used: no.
- Should the model declare that one rule comes before another? Conservative answer used: no, the caller declares it.

## Refuted premises

- "The protocol leaves nothing open." The panel found the call settings, the reuse of an approval and the secondary measures open. They are fixed now.
- Plan section 6 says "80% power for a 15-point gain". That is the chance to detect a difference, not to call hints useful. The plan text is repaired when the milestone closes.

## Refactoring review

No change under `src/gnd` after phase 1. The result file and the approval belong to the same class of facts and are handled in one place in `run_trial`.
