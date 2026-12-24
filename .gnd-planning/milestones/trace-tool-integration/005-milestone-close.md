---
milestone: trace-tool-integration
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py"
    exit: 0
    output: "342 passed in 44.09s"
  - command: "uv run pytest -q --tb=short tests/test_documentation_tutorials.py tests/test_release_docs.py"
    exit: 0
    output: "114 passed in 121.57s (0:02:01)"
  - command: "uv run --group docs zensical build --strict && uv run python tools/check_docs.py site"
    exit: 0
    output: "21883 local links/assets/anchors checked"
  - command: "uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py"
    exit: 0
    output: "416 passed, 1 deselected in 75.81s (0:01:15)"
  - command: "uv run pytest -q --tb=short tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py"
    exit: 0
    output: "527 passed, 1 deselected in 233.88s (0:03:53)"
  - command: "uv run python scripts/test_affected.py --base e01a5120"
    exit: 0
    output: "472 passed in 272.08s (0:04:32)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. None names a file this milestone added or changed."
  - command: "uv run python tools/run_gnd_review_panel.py --light REQUEST --out RUN --effort high --reviewer-timeout 900 --overall-timeout 1200"
    exit: 0
    output: "successful_reviewer_ids: claude, codex, glm; all three revise"
  - command: "gnd review finalize RUN SYNTHESIS --out PANEL-REVIEW.md"
    exit: 0
    output: "quorum-established"
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/trace-tool-integration/notes/close-ruling.md sha256 0845d4689e3e27d71a29ea2706bfa70d46ff69a4591934b024db5b410ae43754"
    exit: "n/a -- ruling"
slow_cadence:
  command: "uv run pytest"
  trigger: "Integrated main CI or separately requested suite diagnosis"
  reason: "The milestone changes no source"
evidence:
  - path: .gnd-planning/milestones/trace-tool-integration/notes/trace-tool-integration-plan.md
    sha256: cf598444909ec491f94ff4748024e4cd072e78965bbe925849c7e8b3d3c37a50
  - path: .gnd-planning/milestones/trace-tool-integration/001-plan-gate.md
    sha256: 4ccd562ff7e736765d2eb598efbaccd5e9c74c87824222d373d7dc198abfed76
  - path: .gnd-planning/milestones/trace-tool-integration/002-phase-1.md
    sha256: f4d43270cfc4afd35b81ceb8ad36de79766f7628fbed77bdbeee07d357905fcd
  - path: .gnd-planning/milestones/trace-tool-integration/003-phase-2.md
    sha256: 09f22f2c5852f0ea67e2dc5ea3cf69fb345a0269a93fdd7b7d901a1f2275ddbd
  - path: .gnd-planning/milestones/trace-tool-integration/004-phase-2.md
    sha256: 37d377b94b8c60c5dd265b93c2a47d40d6dd4abea45f54e8b7d96a1446c55280
  - path: .gnd-planning/milestones/trace-tool-integration/notes/close-ruling.md
    sha256: 0845d4689e3e27d71a29ea2706bfa70d46ff69a4591934b024db5b410ae43754
  - path: .gnd-planning/milestones/trace-tool-integration/notes/auto-intake.md
    sha256: 3d6a31b2ff49dd40d9b802cb17e43c99acc3395f9a74bad0dbf94a1c18ba1432
  - path: .gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md
    sha256: 1ba396e36732e899bc8fb7080595079adb058a4647b900082dc49ee03bd0f522
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/close/results-r1.md
    sha256: 859a9eef5bbfd16bdb0ee174dfca95d5f02d0c9d0a2c743fec61b1e1b9cccbaf
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/close/delta-r1.md
    sha256: fc45ac761b0c9f7598e1e1c114e65fd38005e75ae2e0d86e0f5fcd00688de9a4
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/close/gates-r1.md
    sha256: 51c9cc755dd9eecb12eb9fae6ad481baac38f0e0d350f91f0a8c1d2910827e19
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/close/gates-r2.md
    sha256: 9013742507b9f570744f2160f8f6a1328a124814a58198ce60b07618875e4014
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/close-r1/request.json
    sha256: 54cc588ec9358423cd1101e241ad86031c8c0e6ea1f0fe4f8b33aa8c754c0f3c
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/close-r1/run-manifest.json
    sha256: eae8a75194995a6ad352aeec5ca7bfb69c48dabe429f0cc3bcc95ab940f05c3c
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/close-r1/synthesis.json
    sha256: 883961f35896292f75513638b9739598ec549c5be8e32f839f9f9b9008cf1ad3
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/close-r1/PANEL-REVIEW.md
    sha256: 1046a8d091dd6d4a7911e634b865478c4acb765aec8eb3ccfbdc23fc9d5e2aa4
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/close-r1/FINDINGS.md
    sha256: f381e62211e681bca22563713b9c81f34d0aa579ee9431098e211d25d6996dbf
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    sha256: 33def5d871e78fa6b0522a6f1a1b72cdb6a12ae4307a937f580b73dba7d6adff
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json
    sha256: bd25abcd3de9642b87e5a37a73a455d9bbdd689fb7d7519f959cb0cfe13943d1
  - path: tests/fixtures/trace-compatibility/consumers.json
    sha256: cac45863d03783babb7c72978fc67f874480d09ba7952b6046d3e82f4e3f4cc0
  - path: tests/fixtures/trace-compatibility/v1/vectors.json
    sha256: fe4b3aa0104f1127f7bdb1d804e466756f322607e4bb55daa6ba40ef10a5c399
  - path: tests/fixtures/trace-compatibility/v1/pending.json
    sha256: c4bb7815487be05beef16a91002279e3d0664b6e1297c4dd3cd16efdd04d0a0f
  - path: tests/fixtures/trace-compatibility/v1/legacy-report.json
    sha256: e179d4ff31d3225dfd35ca75bee6d4c3df9ed41a8616bcb2d25e6812401f41dc
  - path: tests/test_trace_tool_compatibility.py
    sha256: 7decb6e346d2d65b2548aad2bdc7baed387352f2580d9f8384c05325984f5b0d
  - path: tests/test_trace_vectors.py
    sha256: 48c25a4b8aa9fc370eee1b741303fb1c107b8c916fb5466d5617c2efb57f9667
  - path: docs/reference/trace-compatibility.md
    sha256: f8edab0cd41a639923cad00595d2b0cb7182c137af639f75700084d6fd213ab2
  - path: docs/assets/trace-evidence-flow.svg
    sha256: ee79fdfe90913062a1ef0279febfadee2791cbbd8902664143db011478cc2c44
---

# Claim

C1, C2 and C3 are met at 73b1253a, and the milestone is closed under delegation with an owner exception on the number of reviews. Every gate exited 0 except `ruff`, which exited 1 on the 116 known findings.

| Criterion | Evidence |
|---|---|
| C1 inventory | [Contract](notes/tool-compatibility.md): 24 command rows, each run on a control. All 24 also ran on model A and 22 on model B; the other two controls have no operation to hold the key. `evidence/close/results-r1.md` says that all ran on both, which is wrong |
| C2 vectors | Nine cases with 18 runs today, nine pending verdicts, 25 pending refusals and 6 gaps, each with an owner and a proposed test |
| C3 documentation | `docs/reference/trace-compatibility.md`, its diagram, the linked reference pages, a strict build and a link check |

## Gate output (verbatim)

    $ uv run pytest -q --tb=short tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py
    342 passed in 44.09s
    exit 0

    $ uv run pytest -q --tb=short tests/test_documentation_tutorials.py tests/test_release_docs.py
    114 passed in 121.57s (0:02:01)
    exit 0

    $ uv run --group docs zensical build --strict && uv run python tools/check_docs.py site
    21883 local links/assets/anchors checked
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py
    416 passed, 1 deselected in 75.81s (0:01:15)
    exit 0

    $ uv run pytest -q --tb=short tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py
    527 passed, 1 deselected in 233.88s (0:03:53)
    exit 0

    $ uv run python scripts/test_affected.py --base e01a5120
    472 passed in 272.08s (0:04:32)
    exit 0

    $ uv run ruff check
    Found 116 errors. None names a file this milestone added or changed.
    exit 1

    $ uv run python tools/run_gnd_review_panel.py --light REQUEST --out RUN --effort high --reviewer-timeout 900 --overall-timeout 1200
    successful_reviewer_ids: claude, codex, glm; all three revise
    exit 0

    $ gnd review finalize RUN SYNTHESIS --out PANEL-REVIEW.md
    quorum-established
    exit 0

The affected gate exited 1 once, at f2c89321. `gnd synth` drew the word "operation" with a random seed, and a test looks for that word. The seed is pinned since 49022b41 ([first run](evidence/close/gates-r1.md)).

## Boundary -- what this result did NOT establish

- **No reviewer has read the final fixes.** The close panel read 83850fd9. Its findings were repaired in 64cb7f7f, 49022b41 and 73b1253a.
- Three close reviews were valid, and all three asked for changes. Gemini cannot run on this account; Kimi and Qwen exited nonzero.
- No GND tool supports trace rules. No future verdict, refusal or target test has run.
- Lean, Soufflé and PyRel engines were not run.
- In the bookkeeping models the caller types the observed result. GND checks a claim there.
- Nobody has followed the upgrade and rollback steps, because the version they describe does not exist.
- The newer component admission check was not passed (`missing_reader`). The older checker in the commit hook exited 0, as the owner allowed.
- Token capture counts input and cache tokens. Output tokens are unknown on every row.
- Work is committed on a local branch. Nothing was pushed, merged, certified or released.

## Open questions

| Question | Raised in | Disposition |
|---|---|---|
| Which consumers must support the first release and which may refuse trace rules explicitly? | plan section 10, 001, 002 | Resolved by delegation: `gnd check`, `gnd validate` and the Python API must support them, all others refuse with a named cause. Listed for the owner's review |
| Can the close reach four valid responses? | 001 | It did not. The owner accepted three for this and later gates |
| G1, `export pyrel` accepts invalid models | 002 | Carried to vasiloglou/gnd-public#489, on its own branch. The contract lists what must change with it |
| G4, `gnd diff` ignores operations | 002 | Carried to vasiloglou/gnd-public#490. Milestone 21 is proposed; the owner has not decided |
| G2 and G6 | 002 | Carried to milestone 21, which has not confirmed them |
| G3 | 002 | Carried to milestone 22 |
| G5 | 002 | Carried to milestone 24 |
| Navigation entry, docs index link and `PROJECT.md` row | 003, 004 | Carried to the coordinating session |
| Skill texts: gnd-build, gnd-experiment, gnd-review, gnd-orm-core | 003, 004 | Deferred to the milestone that ships support |
| Size above estimate | 002, 004 | Retired. Later vectors should share the models in `vectors.json` |

## Refuted premises

- `notes/phase-1-premises.md`: Soufflé exports the expense model, and `codegen` lists operations. Disposition: the contract holds the corrected statements; the note stays as history.
- The strict documentation build was red on the base. Two links are repaired.
- Plan section 6 lists a silent export as a risk. It is the present behaviour of several tools. No plan text needs a repair, because the plan asked for exactly this finding.

## Refactoring review

Each phase record answers for itself: none needed in phase 1, and two small ones in phase 2 (one shared reading renderer, one source for the public table). The close added a helper that builds the test session once. No refactoring is deferred.
