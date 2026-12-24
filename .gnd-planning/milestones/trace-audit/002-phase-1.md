---
milestone: trace-audit
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "one pytest process per file, 9 at a time, over the 105 files of `scripts/test_affected.py --base 556b13c3 --list`, the project guard list and the transition, witness and temporal tests"
    exit: 1
    output: "6503 passed, 5 failed. Four are the export-pyrel rows of tests/test_trace_tool_compatibility.py, owned by milestone 20. One was a machine path in the raw review file and passes after `review_tool.py sanitize`."
  - command: "uv run python -m pytest -q --tb=short tests/test_development_scaffold.py tests/test_trace_audit.py"
    exit: 0
    output: "410 passed, 1 deselected in 89.48s (0:01:29)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. The same count as on main."
  - command: "python3.13 scripts/components_index.py changed --base 556b13c3 --strict"
    exit: 0
    output: "77 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "review_tool.py run notes/reviews/phase-1-r1 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (8 findings)"
  - command: "review_tool.py run notes/reviews/phase-1-r2 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (10 findings)"
  - command: "usage_capture.py check --completed <private>"
    exit: 1
    output: "driver run open. The check can pass only after this turn has ended. Phase 2 starts with it."
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Separate owner selection"
  reason: "The focused files cover every changed module"
evidence:
  - path: .gnd-planning/milestones/trace-audit/notes/trace-audit-plan.md
    sha256: 2674aff0c2cc13f6b3431ca55d2ebf2c89efcda6e81d5f3dad91ec791b34c510
  - path: .gnd-planning/milestones/trace-audit/001-plan-gate.md
    sha256: e5096887bb6d985a113719a0457fc413e0b160df2798aaaecc5557f5a9d9c73f
  - path: .gnd-planning/milestones/trace-audit/notes/phase-1-spec.md
    sha256: d3c652a412f03bea5817282c21b32cb64a24439b2e3f26a031bd5cd270409cb8
  - path: .gnd-planning/milestones/trace-audit/notes/phase-1-gate.md
    sha256: ebb80aac9d4858a2b0d71cfb03a2ef250627d974ca56b1c4f1639534a0883a4b
  - path: .gnd-planning/milestones/trace-audit/notes/trace-interface.md
    sha256: 8696c66e76381de7c2f4b2942c4f965cf6c55a256542d2c245e1e98c67bb6d32
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-1/source-successors.json
    sha256: 6a4e03b5c210a610023785edff989d9c57b4539c95660e5130e153edd8bd434b
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-1/dynamic-query-successor.json
    sha256: c111a119b0ac1a2699906cf09672a026d3131e6b0a08cbfaa224d48ac90f1bb2
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-1/raw-view-successors.json
    sha256: 40695023ec4b893e50064aa29942480f442aa655302810d70386ed12257510e5
  - path: .gnd-planning/milestones/trace-audit/evidence/phase-1/definition-successors.json
    sha256: 807680bdcd94fb31831f8f2ad396b6edca0d308dc410c8c2bfce626678282854
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/BRIEF.md
    sha256: e9e2ec085126fbb88dcb99259819b2b92aa4a411814ba25f4d2c3e8fd66f45fc
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/review.md
    sha256: eda9d85143ed9976b5d72d214106b88f7858d9d713bf37d599557fdb41908a05
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 014e63abde315bae5b18ce6aa484063c689338bce96f9afbb8e810ad9720cf7e
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r2/BRIEF.md
    sha256: c3a34c3d0e46a62b14780714bbcbb502923c9ddb942f70286644f49483ae3c70
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r2/review.md
    sha256: 4e3aa5ebd47ff567c2c904534be86f8acea3afe7fb585b717b4aee358ee5a7fb
  - path: .gnd-planning/milestones/trace-audit/notes/reviews/phase-1-r2/FINDINGS.md
    sha256: 219a9d9a6a24435404f3d6f84618025a45d9747d2c6a7382942f69ba198afb66
  - path: tests/fixtures/trace-audit/cases.json
    sha256: 650db91894ff055dd3752823b77bb252675a1d156fe1f4a373183eca9374f5bd
  - path: tests/fixtures/trace-audit/labels.json
    sha256: 7c293169a029e536e69a7805c4d24709771de7d7c4b0205fd4667352c681ce04
  - path: tests/test_trace_audit.py
    sha256: a4bf9b726c3e0db8e5bc315efe207e308aa3e90c6147131790d00a3cafd0db20
---

# Claim

C1: `gnd check --pre --steps` reads a call log (`steps_schema: 2`), replays the state checks over it and writes report 18. All 78 labelled logs give the expected result.

C2: `gnd validate`, `gnd check` and `gnd.trace` accept a version 7 model. Every other listed reader refuses it with `trace:unsupported-reader`. `gnd exp run` refuses it too, by test. The refusal and the format are in one commit (ff702849).

Trace rules are not evaluated yet. A log for a model with trace rules is refused until phase 2.

## Gate output

    $ one pytest process per file, 9 at a time, over the 105 files of `scripts/test_affected.py --base 556b13c3 --list`, the project guard list and the transition, witness and temporal tests
    6503 passed, 5 failed. Four are the export-pyrel rows of tests/test_trace_tool_compatibility.py, owned by milestone 20. One was a machine path in the raw review file and passes after `review_tool.py sanitize`.
    exit 1

    $ uv run python -m pytest -q --tb=short tests/test_development_scaffold.py tests/test_trace_audit.py
    410 passed, 1 deselected in 89.48s (0:01:29)
    exit 0

    $ uv run ruff check
    Found 116 errors. The same count as on main.
    exit 1

    $ python3.13 scripts/components_index.py changed --base 556b13c3 --strict
    77 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ review_tool.py run notes/reviews/phase-1-r1 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (8 findings)
    exit 0

    $ review_tool.py run notes/reviews/phase-1-r2 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (10 findings)
    exit 0

    $ usage_capture.py check --completed <private>
    driver run open. The check can pass only after this turn has ended. Phase 2 starts with it.
    exit 1

## Boundary -- what this result did NOT establish

- One reviewer is one reviewer. Codex asked for changes twice. No reviewer has read the repairs of the second round (7971a249), because no third round is authorized.
- Two review launches gave no result. The first failed after three minutes and left no reason. In the second, the provider's safety filter flagged the wording of the question. The question was rephrased once and named the same checks.
- One label of the answer key was wrong and was corrected after the reader existed: `precondition-not-covered-and-unused` gives exit 2, not 0. Codex checked the correction. All other labels are as committed in 8740e552.
- Schema 1 walks are unchanged except in one case that crashed: a walk without a declared post-state, over a population that does not cover a computed relation, gave exit 70 and now gives a judged report.
- The component admission check was not passed: it exits 2 with `ambiguous_scope`. The owner allowed the milestones to go on.
- Lean, Soufflé, PyRel and a live `gnd exp run` were not started. Their refusals were tested before any engine runs.
- `gnd why-not`, `gnd export souffle` and both `gnd export lean` modes print one reason code. They name the cause and not the rule.
- Token capture reports `duplicate_rows` and `unreadable_or_malformed_source` for this turn. The token count of phase 1 may be incomplete.

## Open questions

- The dynamic coverage gate of walks reads a `fact_type` inside provenance as a use and refuses the walk. Main does the same. Who fixes it?
- The report schema does not know redacted facts in `computed_post`. Schema 1 walks have the same gap. Who fixes it?
- X4: a compliant session with a snapshot rule over a computed relation still exits 4. The owner should confirm the deferral; phase 3 documents it. *Corrected December 24, 2026:* such a session exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start. See 004-phase-3.md.
- Size: 1,330 added lines of Python against an estimate of 500 to 1,100, and 4,376 fixture lines against 300 to 900. The fixture files are pretty-printed. Phase 2 writes one case per line.

## Refuted premises

- Spec section 6: the semantic checks do not live in `src/gnd/trace_model.py`. The loader package may not import upwards, so they are in `src/gnd/model/_trace.py`.
- Spec T9: argument values are not absent from all text output. The inner report keeps the messages of walks, which name the missing fact. Contract r6 says so.
- Spec section 6, State replay: leaving out the effects of a call is not enough. Frame grading and the coverage gates counted them as well.

## Refactoring review

`parse_steps_file` and `digest_issues` were split out of the walk reader and serve both formats. `coverage_issues` uses the shared `named_fact_types`; its own walker was removed. `_run_transition_raw` and `run_call_log` build a similar inner report. They stay separate, because the schema 1 path is pinned byte for byte.

## Amendment, December 23, 2026

After the record, at dad6e4f7:

- The integration branch is merged. The four `export-pyrel` failures are gone.
- Contract r7 adds `TraceModel.declared_operations` and `type` on `pending` entries, for milestone 22. No reviewer has read this addition.
- `usage_capture.py check --completed` exits 0 for all six finished turns. The duplicate and unreadable rows remain, so the token count may be incomplete.

    $ uv run python -m pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_audit.py tests/test_trace_policy_baseline.py tests/test_disclosure_docs.py tests/test_documentation_tutorials.py tests/test_development_scaffold.py tests/test_rf6_query_policy.py tests/test_schema_sync.py tests/test_packaged_skills.py
    821 passed, 1 deselected in 220.14s (0:03:40)
    exit 0

The front matter names the bytes of 89158706. Changed since then:

    6c69d7e168f4fdbb621bbb75e97447a7410fbe0549fc97ea4b43a7ec3770680e  notes/trace-interface.md
    ea51355d9b5c5c7eed2bf46f167741c75dca95f00581fee058ab38f08feb5d60  notes/phase-1-gate.md
    c111a119b0ac1a2699906cf09672a026d3131e6b0a08cbfaa224d48ac90f1bb2  evidence/phase-1/dynamic-query-successor.json
    fa1e961c4c733cfc9c9af8e6e02ca0b30d864f9dba9e5071f68cb7632b3126da  tests/test_trace_audit.py
