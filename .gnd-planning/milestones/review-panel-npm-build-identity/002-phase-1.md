---
milestone: review-panel-npm-build-identity
station: phase-1
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: phase-1
date: '2026-12-13'
gates:
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 0
    output: 106 passed in 1.03s
  - command: uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short
    exit: 0
    output: 1 passed in 0.19s
  - command: uv run python scripts/test_affected.py
    exit: 0
    output: 259 passed in 1.97s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 256.45s (0:04:16)
  - command: uv run python scripts/components_index.py changed --base main --strict
    exit: 0
    output: 'changed against origin/main (c8223fc): 41 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: bash -c 'base=.gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt; echo "9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987  $base" | shasum -a 256 -c - || exit 1; uv run ruff check; rc=$?; echo "Repository Ruff exit $rc"; test "$rc" = 1 || exit 1; uv run ruff check --output-format concise | cmp - "$base"; test "${PIPESTATUS[*]}" = "1 0"'
    exit: 0
    output: Repository Ruff exit 1
  - command: uv run ruff check --output-format concise
    exit: 1
    output: '[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).'
  - command: cmp .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/ruff-concise.txt .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    exit: 0
    output: ''
  - command: uv run ruff check src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py tests/test_update_review_harnesses.py
    exit: 0
    output: All checks passed!
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/components/scripts/components_index.py" changed --base 1160a894766f686e706fe058829bb98aba2cbc94 --strict'
    exit: 0
    output: 'changed against 1160a894766f686e706fe058829bb98aba2cbc94 (1160a89): 23 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/install.py" --phase-readiness --root . --target main'
    exit: 1
    output: missing Git hook, phase-only exception
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 1
    output: 44 failed, 34 passed in 14.57s
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short (additional F1 cases against 85f9ab53)
    exit: 1
    output: 13 failed, 78 passed in 1.56s
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short (additional round 2 cases against 8084ced6)
    exit: 1
    output: 13 failed, 93 passed in 2.21s
  - command: dvt-python review_tool.py run .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1 --reviewer claude --wait
    exit: 0
    output: 'VERDICT: APPROVE'
  - command: dvt-python review_tool.py run .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2 --reviewer claude --wait
    exit: 0
    output: 'VERDICT: CHANGES_REQUESTED'
  - command: dvt-python review_tool.py run .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 --reviewer claude --wait
    exit: 0
    output: 'VERDICT: APPROVE'
  - command: dvt-python review_tool.py status .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews (at bd38793b)
    exit: 0
    output: 'reviewed: tools/review-panel-maintenance.md (.gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3)'
  - command: dvt-python review_tool.py status .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews (at bac7493b)
    exit: 1
    output: "unreviewed: dev/components/COMPONENTS.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 78c5febf9515)\nunreviewed: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 069c366cdc8d)"
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short (before bytecode cleanup)
    exit: 1
    output: 1 failed, 936 passed, 2 deselected in 279.44s (0:04:39)
  - command: uv run pytest -q tests/test_packaged_skills.py::test_skill_resource_tree_carries_every_file --tb=short
    exit: 0
    output: 1 passed in 0.11s
  - command: uv run ruff check
    exit: 1
    output: Repository Ruff exit 1
  - command: uv run pytest -q tests/test_rf6_query_policy.py::test_dynamic_candidate_inventory_is_complete_and_live tests/test_rf6_query_policy.py::test_dynamic_duplicate_inventory_row_is_refused --tb=short
    exit: 0
    output: 2 passed in 7.52s
  - command: dvt-python coders_tool.py check --base 1160a894766f686e706fe058829bb98aba2cbc94 --pending <message>
    exit: 0
    output: ''
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Only when separately selected by the owner
  reason: Offline updater checks cover this change. Historical replay and exhaustive inventory are separate.
evidence:
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/review-panel-npm-build-identity-plan.md
    sha256: 2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/001-plan-gate.md
    sha256: 3818ecfd289ee1d61b330ad4a3ba8c244afbf4d7ac032624755c3fe3a09166d8
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-ruling.md
    sha256: 32457e0ae14a0d1dc3adf2be6ea20111812d9ad4830e7e3f443c3cf3d1efaec4
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-spec.md
    sha256: 9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/auto-intake.md
    sha256: 4bd56dcb3dfae3a5d0ecf815a49e832efd41d85be6d8a5fba9a56c2aac808ee9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/affected.txt
    sha256: d762ddb5ecb57f93e7ed5bf079f8c4329117ff74a9f147dcbc774dcba0d3021f
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/checks.json
    sha256: 0f796dbb62e286f503983f23b6f15fd372d81504324917717e94810823d84333
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/compat.txt
    sha256: f69b41b567fe2583118441e8e8390afa756eecb8625fa01f5e10bcff2c1cef10
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/direct.txt
    sha256: 8a18fb3cf6fb2d818eece6d0f77af24bda9015bc69fc06727a7d1d17e2fd61a7
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/guards.txt
    sha256: 23f0bc76222f7a27c2056c1dd150e15c7d0d864402e33feaca689a1d0851aabb
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/index.txt
    sha256: 52a3c501e5fb7d7608e0513c4a1429eceb36e455f94870d5d7e80354902a1704
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/lint.txt
    sha256: 29f5adc866c6e4b38fba126529e64e59dc4217c8bd36284375ff4d883483dc3e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/phase-index.txt
    sha256: 7df607eb97f1ecc093798d05232bd9fa134d6c78edb11333b55dacc38b043d87
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/readiness.json
    sha256: 5942840cd76f851e903d39a57714cfa15e2b9f578dd711c928d7e72738560bd4
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/ruff-concise.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/phase-1/touched.txt
    sha256: 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18
  - path: .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-cases/README.md
    sha256: a9b679c8df0074f80c4b23cf4ce5cd0799dd939d69cce5a377d0ec483bbd8d2e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-cases/expected.json
    sha256: 8d701cf3eab1351e441d66371f9ac6988a512bafa8515259a1ec2d482c359d41
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/phase-1-cases/inputs.json
    sha256: d80097410337a050abb81592d185a961bcc1711059755ddeddc5b4c2e633529e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/BRIEF.md
    sha256: a46986d285fc8e4f2be573900abef6607467a9e637bc5b7c938481480e1cd03b
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 4d357b31626f7e5fc3232bf98bb670511d6d4df015e8d2ed0f70d87f93df3d68
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/brief.json
    sha256: 37e7d90f3701fbea36ac7a303771bb3ab5aca0b3479bdd1558d0fa8d18564dae
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/diff.patch
    sha256: 83101329eae213db2cc211381a41b781f596fd88c3ddc7af8935babe738de41b
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/review.md
    sha256: 048ad2182708b4a386ffbe503dc37837cd0e0b68c30ceb17477d8745515d0032
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r1/run.json
    sha256: f6799fc7c7326e277c794dbe441236ff29cab8b24da64c1eb1465ab016fd61c4
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/BRIEF.md
    sha256: 378ee2a55f890691711597f704ebb7803bf7a23b1721315b017a7b40d9a2fb74
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/FINDINGS.md
    sha256: fcd44f9e97a936a2da20748e44159c2a3ae84ffb9f9dca5292d8332dada7e834
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/brief.json
    sha256: ac896710211106449f3c2d592dcffd1bbf30922445940ec7df27e93d4f779353
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/diff.patch
    sha256: de6a40d9266e33fab367d015534ffa015d485688b228ad2d9702606776153c7f
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/review.md
    sha256: cd22fe096f267a904b70e5e15c4389720582327240e5513ed7a9dcc7373c9deb
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r2/run.json
    sha256: 621e38324542434091be6e4a0a6b0192a9ef52e0997dbadf6acc54e6049ea0f6
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/BRIEF.md
    sha256: c55359843562a59eb4432fe1d45109599d9604d5482f7b0bce50040f3da0e2c9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/FINDINGS.md
    sha256: 063ade0e191d361dff32a51d1603666d517499fe4aada99e83721dead2288c49
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/brief.json
    sha256: 876e6c4eca66f569d4f94fc4fbbe4a21353907cb14c76b998c402dc812b4174f
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/diff.patch
    sha256: 9db5d7e60bac5073f7c6f51045d39ab5a77eb001bc1fdfd2ee1b3f752d225471
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/review.md
    sha256: 2b47553fef245e0767468e49779bd1531c1c426e2fb4fd3d5e4dd9986a1819c2
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3/run.json
    sha256: c4f4d7909c6468101d2e232556f381bb45dffcf82c0b01f89a81128a6f03375b
  - path: dev/components/COMPONENTS.md
    sha256: 094b92f579bc17393ca3d1d5ec0bf6de07f55afcb06e38c2bb278380c34252bf
  - path: dev/components/modules/skills.md
    sha256: e69630590e2fda042da10c49e993bfa8b006e56adcf76d858379b25355ee6fe9
  - path: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py
    sha256: e8b98fd605860de7e1cd954dfa5bec33bb4ce2a7dd8aae8113f627a29844752c
  - path: tests/test_update_review_harnesses.py
    sha256: 77e0e0f70dd1f16e7da4108d89783ae42984be8bc9b1b68aa5444c99ec2814cf
  - path: tools/review-panel-maintenance.md
    sha256: 0e4bf53e54bc3adcd938c5441c0140ca2fccbf8bc97dad13ca0967e85c1f885d
---

# Phase 1 · Explain npm build identity

The updater now distinguishes an npm build that the registry cannot confirm
from an exact match and a mismatch. The seven approved checks exited 0 at
`bac7493b`. Repository Ruff itself exited 1 with exactly the 116 inherited
diagnostics accepted for this milestone.

## What shipped

- **C1 and C3.** The [updater](../../../src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py)
  retains the inventory string, raw banner and advertised version. The same
  complete token must appear in both local sources before an omitted build
  qualifies as `build-unverified`. Exact equality includes case, prerelease
  and build. Missing local confirmation remains a repairable mismatch.
- **C2.** Apply consumes that classification once per package in roster order.
  Only mismatches go into the npm batch. Qwen selection is independent and a
  native installer still requires a verified pin before any update. A fresh
  supported snapshot controls the exit. An unresolved result retains both
  snapshots and names each affected reviewer. A failed command or read after
  attempted changes warns the operator to check again.
- **C4.** The [guide](../../../tools/review-panel-maintenance.md#1-check-and-update-the-harness-set)
  explains what to do when a banner never identifies the build. The
  `skills.harness_update` catalog and its generated module page changed together.
  The packaged entry point and flags are unchanged.
- **C5.** The [test suite](../../../tests/test_update_review_harnesses.py)
  runs offline with temporary executables and settings. It exercises both CLI
  modes for all 17 inputs, controls for native Kimi and Qwen, failure paths,
  and a 64 KiB build with a five-second subprocess limit. There is no runtime
  dependency on planning records.

## Regression evidence

The original 35 direct tests exited 0. The first test-only commit
`1f6545ec` retained the updater from `1160a894`. Its direct command exited 1.

    44 failed, 34 passed in 14.57s

The implementation in `3faf1f89` adapted the three-file candidate from
#431 at `b5d35ff5`. An independent offline replay matched 30 of 34 mode
runs on that candidate. The missing cases were the local explanation in
N15 in both modes and the interrupted update warnings in N16 and N17.
The new updater matched all 34. The direct suite then had 78 passing tests.

While checking the working change, a final npm result with a list in
`dependencies` raised an attribute error. A route activated after preflight
could also go unreported if inventory refresh failed. The reader now checks
the mapping and the actual route-selection result distinguishes a completed
no-op. The five additional tests in `85f9ab53` cover these paths, loss
of source ownership, a failed route step after npm and unresolved Qwen
build identity after successful selection. A temporary copy of the expanded
suite against the original script exited 1.

    49 failed, 34 passed in 2.14s

The independent review then found that a period at the end of a
sentence could become part of the extracted version. The extended tests
against `85f9ab53` exited 1 before the F1 repair.

    13 failed, 78 passed in 1.56s

The shared version reader in `8084ced6` required nonempty identifiers and
kept punctuation outside a banner version. A native endpoint still has
to supply the entire version without trailing punctuation. The direct
CLI regression verifies the original banner and zero npm installs.

The second review exposed the opposite risk. The banner `1.2.3.4`
could falsely confirm `1.2.3`. A build followed by `_dirty` could skip
a needed installation. The added tests on `8084ced6` exited 1.

    13 failed, 93 passed in 2.21s

The final reader checks the first candidate against its entire surrounding
word. An unsupported continuation prevents confirmation. The CLI tests
assert the repair argument and a fresh read for both examples. Conflicting
builds now identify the inventory and executable in the reason. Warnings
preserve the original command error on its own line.

A separate offline cross-check enumerated 1,728 triples drawn from four
release strings and three build variants. All matched the expected classes
with 12 exact, eight unverified and 1,708 mismatched results. These exploratory
runs used temporary stubs. The committed regressions are the replayable
acceptance checks.

## Driver and authorization

The [intake](notes/auto-intake.md) retains the delegated scope. The
[phase ruling](notes/phase-1-ruling.md) binds the original intake at
`cfdf7dfb`. Later entries are append-only. The first chat was rooted in
another checkout. Its entry check exited 1. No product edits were made
under that binding. The owner authorized one saved Codex driver in the
linked worktree for implementation and repairs.

Using the same private journal, the following commands each exited 0.
The live and completed checks ran for each of the six driver turns. All six
completed with observed implementation usage and none needed gap
recovery. Private identifiers and counts stay outside Git. The owner
granted a phase-only exception for the missing Git commit hook. Each
staged check ran manually.

    usage_capture.py arm --repo . --milestone review-panel-npm-build-identity --phase phase-1 --role implementation
    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted>
    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted> --completed <redacted>
    "$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged

## Gate output (verbatim)

The [verification log](evidence/phase-1/checks.json) pairs each exact command
and exit with its output digest. The linked files retain the full output.
The [initial readiness check](evidence/phase-1/readiness.json) exited 1.

- [DIRECT](evidence/phase-1/direct.txt) exited 0. `106 passed in 1.03s`
- [COMPAT](evidence/phase-1/compat.txt) exited 0. `1 passed in 0.19s`
- [AFFECTED](evidence/phase-1/affected.txt) exited 0. `259 passed in 1.97s`
- [GUARDS](evidence/phase-1/guards.txt) exited 0. `937 passed, 2 deselected in 256.45s (0:04:16)`
- [INDEX](evidence/phase-1/index.txt) exited 0. `changed against origin/main (c8223fc): 41 file(s) differ; 0 to fix, 0 warning(s), 0 to reread`
- [LINT](evidence/phase-1/lint.txt) exited 0. `Repository Ruff exit 1`
- [ruff-concise](evidence/phase-1/ruff-concise.txt) exited 1. `[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).`
The separate byte comparison exited 0 with no output.
- [TOUCHED](evidence/phase-1/touched.txt) exited 0. `All checks passed!`
- [Phase index](evidence/phase-1/phase-index.txt) exited 0. `changed against 1160a894766f686e706fe058829bb98aba2cbc94 (1160a89): 23 file(s) differ; 0 to fix, 0 warning(s), 0 to reread`

Two earlier guard runs were interrupted. The run on `8084ced6` was
superseded after 747 passes and two deselections. On `bd38793b` two RF6
inventory assertions failed. That run stopped after 349 passes and two
deselections. Neither supplies a passing result. A subsequent GUARDS run at `bac7493b` exited 1
because an ignored bytecode file created during development appeared
in the packaged skills inventory.

    1 failed, 936 passed, 2 deselected in 279.44s (0:04:39)

Moving that generated file outside the checkout restored the pinned
inventory. The isolated test exited 0. The final seven-command run used
a fresh temporary directory with the same selection and source bytes.

The [inherited lint output](../review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt)
and a clean Git export of `1160a894` reproduced the same concise diagnostics
with SHA-256 `9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987`.
Ruff exited 1 on both base and head. The touched Python files lint cleanly.
A check during implementation caught stale component lines before
regeneration. Both final index checks found zero outstanding entries.

## Independent review

Claude Code reviewed three successive diffs against `1160a894`, each
with a 600-second deadline. The owner approved one extra round after
round 2. The budget is exhausted.

| Round | Revision | Verdict | Findings and action |
|---|---|---|---|
| [1](notes/reviews/phase-1-r1/FINDINGS.md) | `85f9ab53` | Approve | Three findings. Fixed the terminal period case in `8084ced6`. |
| [2](notes/reviews/phase-1-r2/FINDINGS.md) | `8084ced6` | Changes requested | Four findings. Rejected partial tokens, clarified the conflicting observations and preserved the original error line in `bd38793b`. |
| [3](notes/reviews/phase-1-r3/FINDINGS.md) | `bd38793b` | Approve | Three low-severity observations. Forced terminal colors can cause false mismatches. Cancellation may produce no JSON. A missing-build explanation can omit a second difference visible in the report. |

The updater maintainer owns terminal-color and cancellation handling in
future CLI work. Keep colors disabled for machine-readable version output
and run a fresh check after an interruption. The existing wording still
identifies the missing confirmation and retains the raw observations.

DVTM review status exited 0 on `bd38793b`. It exited 1 after the RF6
repair in `bac7493b`. The final updater and catalog are marked unreviewed.
Only the tests, operator guide and generated module page in the five-file
product diff remain covered by that status. No fourth review was requested.
C5 records the independent review, its coverage limit and the checks below.

## Refactoring review

### Refactors executed

The two computed slices in `_normalized_version` triggered the repository's
dynamic query inventory. In `bac7493b`, `token.partition(match.group())`
separates the same matched word into prefix, match and suffix without
computed slices. The predicate is unchanged. The two failing inventory
tests passed on rerun. The first staged check required a reread of the
component description. The maintainer note records that it remains
accurate and the staged check then passed. No policy exception was added.

A comparison against `bd38793b` checked the single source-line change and
found identical outputs for 15,288 combinations of prefixes, version
tokens, suffixes and following words. These comparisons sampled a finite set of inputs. The 1,728 comparison cases also passed again.

### Remaining structure

The snapshot uses the existing token
reader and owns the comparison. The installer consumes its result directly.
The route selector already reports whether it changed settings. Its return
value distinguishes a real change from a no-op without a second policy
walk. The offline fixture exercises the real inventory reader. No refactor was deferred. The test
diff exceeded the estimate because it also covers post-install read and
routing failures. The final diff spans 89 updater lines, 425 test lines, 28 guide lines and 13 catalog and index lines, counting additions and deletions.

## Boundary -- what this result did NOT establish

Three rounds with the same reviewer supply one independent opinion. The offline tests ran no live installers.
A registry string without build metadata cannot prove artifact identity. Two guard
cases were deselected. Historical suites, certification, release, and
merge were outside scope.

The phase's pending attribution check used
`dvt-python coders_tool.py check --base 1160a894766f686e706fe058829bb98aba2cbc94 --pending <message>`
and exited 0. The named commits and measured outputs can be checked
independently of the private driver journal.

## Open questions

- Should a keyboard interrupt during installation emit JSON as well as signal cancellation? The updater maintainer owns this separate CLI decision.
