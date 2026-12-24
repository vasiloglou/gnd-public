---
milestone: trace-repair-feedback
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q --tb=short tests/test_repair_trial.py"
    exit: 0
    output: "127 passed in 65.94s (0:01:05)"
  - command: "uv run pytest -q --tb=short tests/test_repair_hints.py tests/test_incomplete_attempt.py"
    exit: 0
    output: "174 passed in 40.81s"
  - command: "uv run pytest -q --tb=short tests/test_documentation_tutorials.py -k \"not runtime\""
    exit: 0
    output: "108 passed, 4 deselected in 123.81s (0:02:03)"
  - command: "uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py"
    exit: 0
    output: "9 passed in 0.35s"
  - command: "uv run pytest -q --tb=short tests/test_development_scaffold.py"
    exit: 0
    output: "159 passed, 1 deselected in 47.43s"
  - command: "uv run pytest -q --tb=short tests/test_checker_families.py tests/test_pull_request_policy.py tests/test_trace_policy_baseline.py tests/test_trace_tool_compatibility.py tests/test_pyrel_export_validation.py"
    exit: 0
    output: "436 passed in 44.31s"
  - command: "uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py"
    exit: 0
    output: "276 passed in 30.23s"
  - command: "uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py"
    exit: 0
    output: "140 passed, 1 deselected in 65.90s (0:01:05)"
  - command: "python3.13 scripts/components_index.py changed --base d44db9b8 --strict"
    exit: 0
    output: "changed against d44db9b8 (d44db9b): 51 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Main has the same count; none is in a file of this phase."
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "22304 local links/assets/anchors checked"
  - command: "uv run python tools/repair_trial.py dry-run"
    exit: 0
    output: "The runner finished 18 of 18 scripted runs. No model was called. This is not evidence about agents or hints."
  - command: "review_tool.py run notes/reviews/phase-2-r1"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (11 findings)"
  - command: "review_tool.py run notes/reviews/phase-2-r2"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (10 findings)"
  - command: "usage_capture.py check --milestone trace-repair-feedback --phase phase-2 --harness claude --session <private>"
    exit: 0
    output: "exit 0 before the implementation; the three completed runs also exit 0 with observed usage"
  - command: "ontology_admission.py start --kind milestone --target trace-repair-feedback"
    exit: 2
    output: "ambiguous_scope. Not passed; the owner allowed all eight milestones to continue"
slow_cadence:
  command: "uv run pytest"
  trigger: "Integrated main CI or separately requested suite diagnosis"
  reason: "Focused and affected checks during development"
evidence:
  - path: .gnd-planning/milestones/trace-repair-feedback/002-phase-1.md
    sha256: 4967e2d6faee25d7adecbfdbf73b409ee07f2987b35d75a24e876f3f580d67dd
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md
    sha256: 67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-spec.md
    sha256: 56ed02232ed5824dac4320cda4733accfbd91ba2ddb15e50a7b135cae3f51c32
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-gate.md
    sha256: 0b7befcda623482e79ce40e88c6b1d0c0c084dda5a9984239f98a5ebb3fe8bd4
  - path: .gnd-planning/milestones/trace-repair-feedback/evidence/readiness/dry-run.json
    sha256: 4a9de14934c500ec5d0f26e15398c47459de94f8a0d160e292a2169edb0a0a2b
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/BRIEF.md
    sha256: 02b83a8057202a02487fad5221802daf7e26dda23d80f5a688164f27aada99d1
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/review.md
    sha256: a34d285c3256a03bcba0673e6013e927c365087de566c4fb80edd0b2952b269d
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: 77519eeed269bbdc65d79dc7ba51f17761cf7377ad77590691f6ae477bd6bd60
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r2/BRIEF.md
    sha256: 3d245aad225fa758e2db788bc6e0b470ea8072c98cc18df0e6e6479d515a263c
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r2/review.md
    sha256: 6c154b0d5291c40f61fc775ccbc9130f16f57edcb50e06a8c6d15b9c4920c738
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-2-r2/FINDINGS.md
    sha256: 39bef21b604bed4b60184300a6a9a321300f9fc10c82d1246f0078c48c004a4a
  - path: tools/repair_trial.json
    sha256: ed5f519d80c18fb9f81e20b348ef34db3926a00de2422da9a5f0f659e113cfed
  - path: tools/repair_trial.py
    sha256: 7b87ccd2092d8c1a6d9caf20a8e8c1097f465ca480ab58456ee95b10e9fb8d8f
  - path: tests/test_repair_trial.py
    sha256: 090ec532df2679f50c111565c2b357532dc2e3b9943d88b12408455a4703b6e4
  - path: docs/how-to/repair-agent-policy-failures.md
    sha256: 187c17abc9c8721b65b4bb18208f735dc9eeb7dc6884479113223735e7c88a8a
  - path: docs/reference/python-api.md
    sha256: 590cda3e31ff4990dbb78ccd5bb27ca9ac69e884a1ed373cad62caad279dc0fe
---

# Claim

C1: the trial's splits, outcomes, budgets, stopping rules and smallest useful gain are fixed before any run and bound by a digest, which also covers the tasks, the policy model, the runner and GND's code. The sample size is calculated and published with the recommendation not to run the trial now. The runner refuses every run without a matching approval, and the approved spend is $0. The guide is public documentation, and its commands run in tests. **No model was called and no benefit is measured. C3 is open.**

## Gate output (verbatim)


    $ uv run pytest -q --tb=short tests/test_repair_trial.py
    127 passed in 65.94s (0:01:05)
    exit 0

    $ uv run pytest -q --tb=short tests/test_repair_hints.py tests/test_incomplete_attempt.py
    174 passed in 40.81s
    exit 0

    $ uv run pytest -q --tb=short tests/test_documentation_tutorials.py -k "not runtime"
    108 passed, 4 deselected in 123.81s (0:02:03)
    exit 0

    $ uv run pytest -q --tb=short tests/test_release_docs.py tests/test_disclosure_docs.py
    9 passed in 0.35s
    exit 0

    $ uv run pytest -q --tb=short tests/test_development_scaffold.py
    159 passed, 1 deselected in 47.43s
    exit 0

    $ uv run pytest -q --tb=short tests/test_checker_families.py tests/test_pull_request_policy.py tests/test_trace_policy_baseline.py tests/test_trace_tool_compatibility.py tests/test_pyrel_export_validation.py
    436 passed in 44.31s
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py
    276 passed in 30.23s
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py
    140 passed, 1 deselected in 65.90s (0:01:05)
    exit 0

    $ python3.13 scripts/components_index.py changed --base d44db9b8 --strict
    changed against d44db9b8 (d44db9b): 51 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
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

    $ review_tool.py run notes/reviews/phase-2-r1
    VERDICT: CHANGES_REQUESTED (11 findings)
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r2
    VERDICT: CHANGES_REQUESTED (10 findings)
    exit 0

    $ usage_capture.py check --milestone trace-repair-feedback --phase phase-2 --harness claude --session <private>
    exit 0 before the implementation; the three completed runs also exit 0 with observed usage
    exit 0

    $ ontology_admission.py start --kind milestone --target trace-repair-feedback
    ambiguous_scope. Not passed; the owner allowed all eight milestones to continue
    exit 2

All gates ran on b6d2a5f9, after the local merge of `claude/trace-integration` (3414273e). 60 deliberate faults were planted across the three versions of the runner. Four survived at first: three led to a stricter test, and the fourth showed a redundant condition, which was removed.

## Boundary -- what this result did NOT establish

- **Whether hints help.** The dry run uses a script that ignores its prompt.
- No reviewer has read the repairs of the second review (180983da). Two rounds were authorized. Both asked for changes, with 11 and 10 findings, and several findings of round 2 were about repairs of round 1. More defects of this kind may remain in the runner.
- The runner cannot make a provider keep its limits. A model client that ignores them is noticed after the call, and the trial then stops.
- A forged result file, a forged approval or a client called outside the runner cannot be detected.
- The runner finds exact copies of a task. A person must judge whether 153 tasks are independent.
- The 35% share of tasks that change outcome is an assumption.
- The component admission check was **not passed**: it exits 2 with `ambiguous_scope`.
- Token capture knows input and cache tokens only. The run that wrote this record is checked after it ends.

## Open questions

- With 153 tasks and a true gain of exactly 15 points, the trial calls the hints useful with a chance of only 53%, because the observed gain must also reach 15. The rule is unchanged. The owner may prefer to require only a detected difference, or to plan for a larger true gain.
- Close with the benefit unmeasured, or keep the milestone open? Only the owner can rule on this.

## Refuted premises

- "The most a run can cost is four full outputs plus input." Retried calls also cost money. The ceilings are $314.09, $157.05 and $7.86, not $193.76, $96.88 and $4.84 as the phase 1 report said.
- "Every goal requires an action, so a refusing session fails." A blind transfer completed two of six tasks until round 1.
- "80% power means an 80% chance to call hints useful." See the first open question.
- "Text matching can recognise a renamed copy of a task." It cannot do so reliably. The attempt was removed.

## Refactoring review

The approval check and the budget are now one class, so a budget cannot exist without an approval. The cached digest and the renaming of tasks were removed. The runner is 662 lines and its tests 571. It stays one file under `tools/` and is not in the package. This phase changed no file under `src/gnd`; the merge did.
