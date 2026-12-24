---
milestone: trace-tool-integration
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short"
    exit: 0
    output: "332 passed in 78.88s (0:01:18)"
  - command: "uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short"
    exit: 0
    output: "114 passed in 186.55s (0:03:06)"
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "21883 local links/assets/anchors checked"
  - command: "uv run pytest -q (guard list, first half) --tb=short"
    exit: 0
    output: "416 passed, 1 deselected in 135.55s (0:02:15)"
  - command: "uv run pytest -q (guard list, second half, with tests/test_gate_guard_list.py) --tb=short (first run, at 47cf93b4)"
    exit: 1
    output: "1 failed, 526 passed, 1 deselected in 123.98s (0:02:03)"
  - command: "the same files in two commands, after the repair"
    exit: 0
    output: "337 passed, 1 deselected in 98.39s; 190 passed in 56.54s"
  - command: "uv run python scripts/test_affected.py --base e01a5120"
    exit: 0
    output: "462 passed in 185.90s (0:03:05)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. None names a file this phase added or changed."
  - command: "uv run python scripts/components_index.py changed --base e01a5120 --strict"
    exit: 0
    output: "changed against e01a5120 (e01a512): 38 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py"
    exit: 0
    output: "96 samples match the table"
  - command: "review_tool.py run notes/reviews/phase-2-r1 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (12 findings; blind labels agree on 9 of 9 cases)"
  - command: "review_tool.py run notes/reviews/phase-2-r2 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (7 findings)"
  - command: "usage_capture.py check --completed <private> (each finished turn)"
    exit: 0
    output: "3 finished turns, each exit 0"
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Separate owner selection"
  reason: "This phase changes no source"
evidence:
  - path: .gnd-planning/milestones/trace-tool-integration/notes/trace-tool-integration-plan.md
    sha256: cf598444909ec491f94ff4748024e4cd072e78965bbe925849c7e8b3d3c37a50
  - path: .gnd-planning/milestones/trace-tool-integration/002-phase-1.md
    sha256: f4d43270cfc4afd35b81ceb8ad36de79766f7628fbed77bdbeee07d357905fcd
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-2-spec.md
    sha256: a48accfc63e6ff8bb5705d955bb7a2ad118ba82174679ab91560d5820e524506
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-2-gate.md
    sha256: 78e3e7d017b927ea7f2409e253dd7bf7eeba9785643464acfb2f7d6793c60947
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-2-blind-cases.json
    sha256: c908aefef33cfdfaa8d5785c6dd2eab214172572aeaf4f10377045f3d9788897
  - path: .gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md
    sha256: dd295b7fd20a775297c99d2110876a27df73515f8638174fb591e6e69c363ae1
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    sha256: 33def5d871e78fa6b0522a6f1a1b72cdb6a12ae4307a937f580b73dba7d6adff
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json
    sha256: 0fcae93a74decdbff83dec0a448233c7a9a2877e9113f1391ca9454375b62b22
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/BRIEF.md
    sha256: 636e269d2670b3b7d1bf47519c5e46c2e6ea642ade29ea1a4ab526f90c93a44a
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/review.md
    sha256: d4be9f81990454b5f9ccd18be8767b99b50de304d7e15db4e1ed988708a64608
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: 533354fe13ef0e92d524cec529279533a2150ef61716a8b9baf8318e38365c27
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r2/BRIEF.md
    sha256: 50e5a17d0716dce841f302561865902b1179c007db65fbf6bef1462e8d24a4df
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r2/review.md
    sha256: 3421e8d1346a2747ffaf805874818f38b9743e8972ec7c762dabc4b89ad2d85f
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-2-r2/FINDINGS.md
    sha256: 525e4d4af18518a75f75096c4b8e1d91fe79d5101134c77c9f658a35c2db1b1c
  - path: tests/fixtures/trace-compatibility/consumers.json
    sha256: 847f16bcbc73fcf88f3ba43b897621f8fad90ba84b316a92e99a4a7eeeb340ee
  - path: tests/fixtures/trace-compatibility/v1/vectors.json
    sha256: fe4b3aa0104f1127f7bdb1d804e466756f322607e4bb55daa6ba40ef10a5c399
  - path: tests/fixtures/trace-compatibility/v1/pending.json
    sha256: 061426f8b81a21583f0f666324bc6a7a5a7a9fadae1ced373b3b54422b24272a
  - path: tests/fixtures/trace-compatibility/v1/legacy-report.json
    sha256: e179d4ff31d3225dfd35ca75bee6d4c3df9ed41a8616bcb2d25e6812401f41dc
  - path: tests/test_trace_vectors.py
    sha256: 48c25a4b8aa9fc370eee1b741303fb1c107b8c916fb5466d5617c2efb57f9667
  - path: tests/test_trace_tool_compatibility.py
    sha256: d78dccb1b66a915d210186c00fe49c42655e4257a06efd90c47064257b45f0eb
  - path: docs/reference/trace-compatibility.md
    sha256: be1269a3c2e94d0667d4009ddc3bd3b630863f435c8ec7fb069e84ccdfc14b6a
  - path: docs/assets/trace-evidence-flow.svg
    sha256: ee79fdfe90913062a1ef0279febfadee2791cbbd8902664143db011478cc2c44
---

# Claim

This record replaces [003-phase-2.md](003-phase-2.md) (sha256 09f22f2c5852f0ea67e2dc5ea3cf69fb345a0269a93fdd7b7d901a1f2275ddbd), which is wrong in two places. It reported the second guard group as exit 0, and that run had one failure: shortened links in a saved review pointed nowhere. It also gave the fixture size as about 900 lines, and it is 1,993. The links are now plain text and the guards pass.

C2 and C3: the vector and documentation gates exited 0 at 47cf93b4. Nine walks run today with the ruled results. Nine future verdicts, 25 refusals and six gaps are pending with an owner and a proposed test. The public guide, diagram and reference updates are in `docs/`. No file under `src/gnd` changed in this phase.

## Gate output (verbatim)

    $ uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short
    332 passed in 78.88s (0:01:18)
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
    114 passed in 186.55s (0:03:06)
    exit 0

    $ uv run --group docs zensical build --strict && uv run python tools/check_docs.py site
    21883 local links/assets/anchors checked
    exit 0

    $ uv run pytest -q (guard list, first half) --tb=short
    416 passed, 1 deselected in 135.55s (0:02:15)
    exit 0

    $ uv run pytest -q (guard list, second half, with tests/test_gate_guard_list.py) --tb=short (first run, at 47cf93b4)
    1 failed, 526 passed, 1 deselected in 123.98s (0:02:03)
    FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
    exit 1

    $ the same files in two commands, after the repair
    337 passed, 1 deselected in 98.39s
    190 passed in 56.54s
    exit 0

    $ uv run python scripts/test_affected.py --base e01a5120
    462 passed in 185.90s (0:03:05)
    exit 0

    $ uv run ruff check
    Found 116 errors. None names a file this phase added or changed.
    exit 1

    $ uv run python scripts/components_index.py changed --base e01a5120 --strict
    changed against e01a5120 (e01a512): 38 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    96 samples match the table
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r1 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (12 findings; blind labels agree on 9 of 9 cases)
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r2 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (7 findings)
    exit 0

    $ usage_capture.py check --completed <private> (each finished turn)
    3 finished turns, each exit 0
    exit 0

The guard files are the ones listed in the project rules, run as two commands at the same time.

First useful result: `cancel-other-reservation-checked`. Expected and observed: exit 0 on the plain model, and exit 1 with a failed `pre_checked_current_flight` at step 2 on the model that records its checks.

## Boundary -- what this result did NOT establish

- One reviewer is one reviewer. Codex asked for changes twice. The repairs in d855d973 have no reviewer's opinion yet; the close panel reads them.
- No future verdict has run. The names of the target tests are proposals.
- In the bookkeeping models the caller types the result. GND checks a claim there and not an observation.
- H02 and H10 are left out. The strict label is not the policy decision: four cancellations without a confirmed check are allowed by the policy.
- `gnd evolve` and `gnd exp run` were not run on an unknown rule. Lean, Soufflé and PyRel were not run.
- The upgrade steps describe planned behaviour and were followed by nobody.
- The newer component admission check was not passed (`missing_reader`). The older checker that the commit hook runs exited 0.
- `002-phase-1.md` cites the bytes of its own commit. The contract, samples and phase 1 tests changed after it; this record cites the current ones.

## Open questions

- For the coordinator: add "Rules over several steps" at `reference/trace-compatibility.md` to the Reference section of `zensical.toml`, link it from `docs/index.md`, and update the milestone 20 row in `PROJECT.md`. The page is reachable through links but has no navigation entry.
- Skill texts that need a sentence when support ships: gnd-build, gnd-experiment, gnd-review, gnd-orm-core. Owner: the milestone that ships support.
- G1 and G4 have issue drafts in `notes/issue-drafts/`. The owner has not approved posting.
- Size: 1,993 added fixture lines against an estimate of 300 to 900, and 309 test lines against 120 to 260. Most of it is indented JSON for four small models. The fixtures are more than twice the estimate. A later milestone that adds vectors should share the models.

## Refuted premises

- The strict documentation build was assumed green on the base. It exited 1 there: two links in `python-api.md` and `release-notes.md` pointed outside the published folder. Both are fixed.
- `gnd export pyrel` accepts unknown rules on ordinary models only. Include roots and unattended models are refused.

## Refactoring review

Executed: the test's own reading renderer was replaced by `gnd.vocabulary.reading_text`, and the public table moved into the fixture so that the page and the tests share one source. Nothing else was needed, because the phase adds tests, data and documentation only.
