---
milestone: trace-audit
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "one pytest process per file, 9 at a time, over the 129 files of `scripts/test_affected.py --base 556b13c3 --list`, the project guard list, the transition, witness and temporal tests, tests/test_rf*.py and tests/test_trace_rules.py"
    exit: 1
    output: "7662 passed, 4 failed. Two in tests/test_rf1_session_pins.py and one in tests/test_rf2_instrument.py are known on main. The fourth, tests/test_v61_phase2_api.py, pins the parameters of api.transition; it was extended by max_work and passes."
  - command: "uv run python -m pytest -q --tb=short tests/test_development_scaffold.py tests/test_trace_audit.py tests/test_trace_rules.py"
    exit: 0
    output: "688 passed, 5 skipped, 1 deselected, in three processes"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. The same count as on main."
  - command: "python3.13 scripts/components_index.py changed --base 97c543ac --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "review_tool.py run notes/reviews/phase-2-r1 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (9 findings)"
  - command: "review_tool.py run notes/reviews/phase-2-r2 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (8 findings)"
  - command: "usage_capture.py check --completed <private>"
    exit: 1
    output: "driver run open. The check can pass only after this turn has ended. Phase 3 starts with it."
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Separate owner selection"
  reason: "The focused files cover every changed module"
evidence:
  - path: .gnd-planning/milestones/trace-audit/notes/trace-audit-plan.md
    sha256: 2674aff0c2cc13f6b3431ca55d2ebf2c89efcda6e81d5f3dad91ec791b34c510
  - path: .gnd-planning/milestones/trace-audit/002-phase-1.md
    sha256: eb774535437a2097e96ee80f3180ea19df43aa1662cb7aa89347bb8940409502
  - path: .gnd-planning/milestones/trace-audit/notes/phase-2-spec.md
    sha256: 0f48dfc1f853a466d99d0470cf1027e3bf881a4af0d87a43b33dc176a154a0f7
  - path: .gnd-planning/milestones/trace-audit/notes/phase-2-gate.md
    sha256: c17f975e8125a42f70fbc3a0b12df9fd89ac8ba4cb283798b7d87a69984ea1ae
  - path: .gnd-planning/milestones/trace-audit/notes/trace-interface.md
    sha256: ce713b17ab3cf2aaa5f725b8b70d0a7e6ebfcab4f52fe572adab24347ffa1738
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-2/source-successors.json
    sha256: 76126efbe76f98649524958210b06a724950efe2cd9c91fb2c55ef76bf697ad3
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-2/dynamic-query-successor.json
    sha256: 87701cd0ed6bfb674928b898d7dbde50c117e1a2b14ce973b4dd1cd079d47ca2
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-2/second-labels.json
    sha256: 38ee0c196c5c9dd4064d74a383d1e1b2873d8fdd0bbeaa9fe0e34277c6966ab4
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: 1c20d7910b84a41dfd408441b9673e5ba62a96fdbdf0e7d6c5b74e1532a92772
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-2-r2/FINDINGS.md
    sha256: 1470b999ac1d8ca9107e2175bba981d17819da87cb9d6c1df9e370c0998b951b
  - path: tests/fixtures/trace-audit/cases.json
    sha256: 650db91894ff055dd3752823b77bb252675a1d156fe1f4a373183eca9374f5bd
  - path: tests/fixtures/trace-audit/labels.json
    sha256: 7c293169a029e536e69a7805c4d24709771de7d7c4b0205fd4667352c681ce04
  - path: tests/test_trace_audit.py
    sha256: 324193f287d2397718c0022af8baf217ca21d26905e870994cb20033cf07f6d8
  - path: tests/test_trace_rules.py
    sha256: 8b41018f2ba9d645bfa77f148706d0192d98a78d49d3c59eb2bc7bd75f952874
  - path: tests/support/trace_worlds.py
    sha256: b8c76244c8fda1d3bfbb6679c04ac5d8440bd8921c44aa280ab9bc37ee8fd760
---

# Claim

C3: GND judges the three kinds of trace rule. All 79 labelled cases and the nine shared vectors give the expected finding in the command, `api.transition`, `check_trace` and `TraceSession`. The labels were committed (8477e9f7) before the evaluator (114ce5b9), and all of them matched on the first run.

C4: a `pass` or `fail` never contradicts a history that the log allows, as far as tested. A second evaluator lists every possible order, outcome and missing value. It disagreed with no `pass` or `fail` in about 80,000 random logs before the first review and 6,000 after the first repairs and 4,600 after the second. All 12 seeded mistakes in the evaluator were caught by the tests at ba37765d.

## Gate output

    $ one pytest process per file, 9 at a time, over the 129 files of `scripts/test_affected.py --base 556b13c3 --list`, the project guard list, the transition, witness and temporal tests, tests/test_rf*.py and tests/test_trace_rules.py
    7662 passed, 4 failed. Two in tests/test_rf1_session_pins.py and one in tests/test_rf2_instrument.py are known on main. The fourth, tests/test_v61_phase2_api.py, pins the parameters of api.transition; it was extended by max_work and passes.
    exit 1

    $ uv run python -m pytest -q --tb=short tests/test_development_scaffold.py tests/test_trace_audit.py tests/test_trace_rules.py
    688 passed, 5 skipped, 1 deselected, in three processes
    exit 0

    $ uv run ruff check
    Found 116 errors. The same count as on main.
    exit 1

    $ python3.13 scripts/components_index.py changed --base 97c543ac --strict
    0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r1 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (9 findings)
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r2 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (8 findings)
    exit 0

    $ usage_capture.py check --completed <private>
    driver run open. The check can pass only after this turn has ended. Phase 3 starts with it.
    exit 1

## Boundary -- what this result did NOT establish

- One reviewer is one reviewer. Codex asked for changes twice. No reviewer has read the repairs of the second round (0fd57477), because no third round is authorized. The raw log of the second round is not committed, by the owner's ruling.
- The first review found two wrong verdicts that 80,000 random logs had not: two spellings of one decimal counted as different values. The test model has no decimals. The random logs prove little about value types; separate tests cover those.
- The second evaluator was written by the same author. The second reader of the labels was the same model; it agreed on 78 of 79 cases, and the difference was the order of a list.
- `unchecked` can be more cautious than necessary. Each call and each fact is judged alone. Contract r9 gives an example.
- `check_trace` and `TraceSession` judge trace rules only. Preconditions and coverage gates are left to `api.transition` and the command.
- `max_work` limits the trace rules and not the state checks.
- `tests/test_rf1_semantic_pins.py` had failed since phase 1. The phase 1 file list did not contain it. It passes now and is in the list.
- A first draft of the evaluator was written before phase 2 token capture was armed. The token count of phase 2 is too low by that part.
- The component admission check was not passed: it exits 2 with `ambiguous_scope`. The owner allowed the milestones to go on.

## Open questions

- Schema 1 walks compare a decimal argument by its text, so `"+01.00"` does not match a population fact `"1"`. Main does the same. Who fixes it?
- X4: a compliant session with a snapshot rule over a computed relation still exits 4. The owner should confirm the deferral; phase 3 documents it. *Corrected December 24, 2026:* such a session exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start. See 004-phase-3.md.
- Size: 957 added lines of source against an estimate of 450 to 800, and 918 of tests against 400 to 800. The two reviews account for the difference.
- The dynamic coverage gate of walks reads a `fact_type` inside provenance as a use. The report schema does not know redacted facts in `computed_post`. Both are open since phase 1.

## Refuted premises

- Contract r7 as built: identity by text is enough to compare values. It is not for decimals and rationals. Contract r8 and later compare them as numbers.
- Contract r5 to r7: a missing field always leaves the verdict open. It does not when no value of the field could satisfy the rule.

## Refactoring review

The evaluator is one class behind all four entry points, so there is no second place that decides a verdict. `normalized` in `exact_numbers.py` replaces the inline copy in the population loader. `_print_trace` prints the rules through `rule_sentence`, which lives beside the checks of the rule format.
