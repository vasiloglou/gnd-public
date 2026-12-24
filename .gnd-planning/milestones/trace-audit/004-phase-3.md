---
milestone: trace-audit
station: phase-3
scope: phase-3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-24
gates:
  - command: "one pytest process per file, 9 at a time, over 136 files: the phase 2 list, the coverage, documentation and packaged skill tests, and `scripts/test_affected.py --base 5fea58b3 --list`"
    exit: 1
    output: "At 879ced3d: 7754 passed, 4 failed. Two in tests/test_rf1_session_pins.py and one in tests/test_rf2_instrument.py are known on main. The fourth, in tests/test_public_v71_witness_corpus.py, missed a 10 second limit on a busy machine; the file passes alone (263 passed)."
  - command: "uv run python tools/run_tutorials.py --group tool-audit; the same for trace-compatibility and tool-policy"
    exit: 0
    output: "6, 4 and 8 tutorial blocks passed"
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "No issues found. 22278 local links/assets/anchors checked"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. The same count as on main."
  - command: "python3.13 scripts/components_index.py changed --base 5fea58b3 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "usage_capture.py check"
    exit: 0
    output: "live capture confirmed before the first change"
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Separate owner selection"
  reason: "The focused files cover every changed module"
evidence:
  - path: .gnd-planning/milestones/trace-audit/notes/trace-audit-plan.md
    sha256: 4729228c69225df60ada4208edbbc244bd7b08aeafcff3f476ea0072ddc81b09
  - path: .gnd-planning/milestones/trace-audit/notes/trace-interface.md
    sha256: 6c49ce81e353e5786d89b836941c8399b4d1ca498edcc2322e8189b9291ef310
  - path: .gnd-planning/milestones/trace-audit/003-phase-2.md
    sha256: e4585993153faffc640e8526c1d696949bbc35e55ae86a3dcbf5b543c9c4defa
  - path: docs/how-to/audit-tool-calls.md
    sha256: 5f22619564b85d5407b71f23370c67e5c518621fe5728a54d1e5c9b8cbed6084
  - path: docs/reference/trace-compatibility.md
    sha256: 4cb8a2204c420b165fee389ded731a4e0426fb5be9e6bf053901867e7716408e
  - path: docs/reference/formats.md
    sha256: 827881fbec756840582162a309269ca3e04acea012c096a5a79f9613fb18ca83
  - path: src/gnd/coverage.py
    sha256: 7a6c7d301024f19640f528c6704c4229ae54edaba5fe25a6676997e5b25c58a3
  - path: tests/test_trace_audit.py
    sha256: 31ff56a3753acab6f8bf4821b9a55309d1ad0cd5b443687565bd2b29746895c0
  - path: tests/fixtures/trace-compatibility/consumers.json
    sha256: d949a168c4e5381907304912f063b9aca582f968d35f0c3e03dbcde2f39c62e7
---

# Claim

C5: every command in the guide and in the changed reference pages ran and printed what the page shows. The guide is `docs/how-to/audit-tool-calls.md`, with a packaged example in `src/gnd/examples/tool_audit`.

C6: `gnd coverage --transition` reads the walk reports that `gnd check` writes (versions 7, 8 and 9) and keeps their rule IDs. It compares the model that the report names. It refuses the report of a call log by name.

## Gate output

    $ one pytest process per file, 9 at a time, over 136 files: the phase 2 list, the coverage, documentation and packaged skill tests, and `scripts/test_affected.py --base 5fea58b3 --list`
    At 879ced3d: 7754 passed, 4 failed. Two in tests/test_rf1_session_pins.py and one in tests/test_rf2_instrument.py are known on main. The fourth, in tests/test_public_v71_witness_corpus.py, missed a 10 second limit on a busy machine; the file passes alone (263 passed).
    exit 1

    $ uv run python tools/run_tutorials.py --group tool-audit; the same for trace-compatibility and tool-policy
    6, 4 and 8 tutorial blocks passed
    exit 0

    $ uv run --group docs zensical build --strict && uv run python tools/check_docs.py site
    No issues found. 22278 local links/assets/anchors checked
    exit 0

    $ uv run ruff check
    Found 116 errors. The same count as on main.
    exit 1

    $ python3.13 scripts/components_index.py changed --base 5fea58b3 --strict
    0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ usage_capture.py check
    live capture confirmed before the first change
    exit 0

## Boundary -- what this result did NOT establish

- No separate review of this phase. The close panel read its diff.
- No written phase spec was committed and approved. The owner cut the process on December 23, 2026; the plan's sections 4 and 5 served as the spec.
- No reader outside this project has tried the guide.
- Coverage indexes what it indexed before: step, frame and grading verdicts. It does not index the verdicts of intermediate states.
- Exit code 4 for a compliant session: checked on the coordinator's request. A call log exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start (7afdfe70). Plain `gnd check` on one population still exits 4, and the owner decided to keep that.
- A plan report with redacted facts is refused by coverage, because the report schema does not know redacted facts in `computed_post`.
- Dropped, because no criterion or reader needs them: a page for the message texts, a separate upgrade page, and a second table of exit codes.

## Open questions

- None new. The close record lists those of phases 1 and 2.

## Refuted premises

- Contract X4, the plan and the phase 2 record said that a compliant call log with a computed relation exits 4. It does not. All three are corrected; the plan keeps its old wording beside the correction.
- Report version 11 is never written for a walk, so coverage does not accept it as one.

## Refactoring review

Nothing moved. The version check, the shape check and the model comparison are the ones that check reports already use.

## For the coordinating session

- Navigation, under How-to guides: `{ "Audit an agent's tool calls" = "how-to/audit-tool-calls.md" }`.
- The guide and the gate guide link to each other once both are on one branch. Until then the guide uses the address of the published site for `how-to/gate-tool-calls/`.
- Release note: "GND can judge the order of an agent's tool calls. A version 7 model may have `trace_rules`: this call needs that earlier call, needs that later call, or must return what the facts say. `gnd check --pre --steps` judges them over a log of calls, and says `unchecked` when the log leaves the answer open. Every other command refuses such a model. The idea follows Soteria by Mike He, Ankush Desai, Sharad Malik and Aarti Gupta (arXiv:2611.17880); the example policy is from τ²-bench by Sierra Research. `gnd coverage --transition` now reads the reports that `gnd check --steps` writes."
