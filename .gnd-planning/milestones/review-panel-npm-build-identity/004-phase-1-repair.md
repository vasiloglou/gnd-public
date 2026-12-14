---
milestone: review-panel-npm-build-identity
station: phase-1
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: phase-1
date: '2026-12-13'
gates:
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 0
    output: 137 passed in 1.95s
  - command: uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short
    exit: 0
    output: 1 passed in 0.31s
  - command: uv run python scripts/test_affected.py
    exit: 0
    output: 290 passed in 4.50s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 440.97s (0:07:20)
  - command: uv run python scripts/components_index.py changed --base main --strict
    exit: 0
    output: 'changed against origin/main (e604e1e): 71 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: bash -c 'base=.gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt; echo "9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987  $base" | shasum -a 256 -c - || exit 1; uv run ruff check; rc=$?; echo "Repository Ruff exit $rc"; test "$rc" = 1 || exit 1; uv run ruff check --output-format concise | cmp - "$base"; test "${PIPESTATUS[*]}" = "1 0"'
    exit: 0
    output: Repository Ruff exit 1
  - command: uv run ruff check --output-format concise
    exit: 1
    output: '[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).'
  - command: cmp .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/ruff-concise.txt .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    exit: 0
    output: ''
  - command: uv run ruff check src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py tests/test_update_review_harnesses.py
    exit: 0
    output: All checks passed!
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/components/scripts/components_index.py" changed --base ccbbc2d4f68703bc4c259042653f31869b13fb38 --strict'
    exit: 0
    output: 'changed against ccbbc2d4f68703bc4c259042653f31869b13fb38 (ccbbc2d): 6 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/process-phase/scripts/review_tool.py" status .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews'
    exit: 1
    output: "unreviewed: dev/components/COMPONENTS.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 78c5febf9515)\nunreviewed: dev/components/modules/skills.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read e69630590e2f)\nunreviewed: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 069c366cdc8d)\nunreviewed: tests/test_update_review_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 77e0e0f70dd1)\nunreviewed: tools/review-panel-maintenance.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 0e4bf53e54bc)"
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 1
    output: 27 failed, 107 passed in 2.51s
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged'
    exit: 0
    output: component index exited 0
  - command: dvt-python coders_tool.py check --base ccbbc2d4f68703bc4c259042653f31869b13fb38 --pending <message>
    exit: 0
    output: ''
  - command: python -B -m pytest -q -p no:cacheprovider tests/test_update_review_harnesses.py::test_npm_check_and_apply_build_identity --tb=short
    exit: 0
    output: 5 passed in 129.04s (0:02:09)
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 1
    output: 1 failed, 936 passed, 2 deselected in 529.83s (0:08:49)
  - command: uv run pytest -q tests/test_packaged_skills.py::test_skill_resource_tree_carries_every_file --tb=short
    exit: 1
    output: 1 failed in 0.19s
  - command: uv run pytest -q tests/test_packaged_skills.py::test_skill_resource_tree_carries_every_file --tb=short
    exit: 0
    output: 1 passed in 0.17s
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
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/affected.txt
    sha256: 139951a7d8bd46461e22268d8499c988668426ac64cb271332e312b610cc8169
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/after-repair.jsonl
    sha256: 26a4645cc4a3d9d2d98e8a12692ce9af7528a5eb026ff668761e948e72bdaa87
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/checks.json
    sha256: f1773303c57b64281e1a29248d6b533e3f18acb57efdabc15ef520b68388663a
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/compat.txt
    sha256: 7d42ef5504b9f8dea803cd978f146b4a7a910815a154ed9e4e59883957d8862e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/direct.txt
    sha256: 3bb6b1ce88b42833d0a97b461078598f5572ba78d6fe8f240f33cf30f25dc738
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/extra-repair.txt
    sha256: bedc7f0046d239cd0aad2c719ffbc5a51e569749769284de73dd3b1c5f725236
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/guards.txt
    sha256: 9a4970026bf538f859f952967c9af8c6f4d690bc22693e7a09f402dfc65e9e2e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/index.txt
    sha256: 01b831c2480decb75b66c39a1750664e568ddce66a03af9987de53b48a8d899a
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/pr-repair-matrix.txt
    sha256: cb047cb73890cf689d3b44737701f35472a5644a875fa5a5d63d5f7294f82515
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/repair-index.txt
    sha256: b03ba29850e4ccc4c612484e1df360e03db5fbe4f10a3c0dceb3f665ea2b3ba9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/repair-pr431.txt
    sha256: c0f746fa894a39550c164154f7bf017e40bcb625507c7a08e3b248f5e1e0147b
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-repair/repaired-review-status.txt
    sha256: 57599711f56f0a3e1613b2315fc3e638d6e5ee5b6034e296575e2c6e2350ff27
  - path: .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/pr-434-repair.md
    sha256: bcc52808e621a6887028912f52f23659298e01aa50b842811aa5b5198a257d8a
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md
    sha256: c359223cebc395e0e5782ed3fd28670a4844e129ea207c18624f6cffa7ad8d4c
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/003-milestone-close.md
    sha256: f70d4c443a0199d31eef9cd18f81a0aa0d4c91dec885e54ea7c7cef8a636329d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/lint.txt
    sha256: 29f5adc866c6e4b38fba126529e64e59dc4217c8bd36284375ff4d883483dc3e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/ruff-concise.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/touched.txt
    sha256: 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18
  - path: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py
    sha256: eb15e6ea5eda5cd9702ce9953e3e4e70f15e721f70989d4ccb9e469a10681bd6
  - path: tests/test_update_review_harnesses.py
    sha256: e9fa6bcb20af8cb54dd52399dbdebc5e08793d9b8c383889a9a2291fa6005d5e
  - path: tools/review-panel-maintenance.md
    sha256: 1cd5faf90d69597fb26aef235de596ae6a3cf6333505466ca4e0a641548165a2
  - path: dev/components/COMPONENTS.md
    sha256: 895afe644cf488308c322be5e85b77ff22ded8ff4bfaa725f636d9c310a31e10
  - path: dev/components/modules/skills.md
    sha256: 4817f8ae79b5e33602237cf9fc92a76864370612e884e47f0071bd831934d3a2
---

# Phase 1 · PR 434 repair

The owner requested a repair of the [reviewed PR](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7687285618).
The [repair scope](notes/pr-434-repair.md) adds cases to the original
phase. The [phase](002-phase-1.md) and [close](003-milestone-close.md)
records still describe their original revisions. This entry covers the
changes from `ccbbc2d4` through `f987c7220196f348f76bcb56ee257ef22a0d5cb7`.

## What shipped

| Finding | Disposition at `f987c722` | Evidence |
|---|---|---|
| R1 · colored suffix | Fixed. Compare the complete token after removing SGR styling and normalizing CRLF. Keep the original banner in JSON. Reject other control sequences that could hide text. | `test_banner_styling_and_delimiters_preserve_complete_identity` compares both modes. A colored extra `+build.5` or `.7` causes a mismatch and a single repair attempt. A match stays current. |
| F1 · tool names | Fixed. Allow tool labels separated by hyphens or underscores. Give a reason for unreadable output. | The same test covers `gemini-1.0.0` and `kimi_1.2.3`. The parser tests retain rejection of `1.2.3.4`, `release1.2.3` and `bad_v1.2.3`. |
| F3 · incomplete reason | Fixed. Report a different release alongside missing executable build confirmation when both apply. | `test_missing_build_confirmation_does_not_hide_a_release_mismatch` covers the differing and matching release cases. |
| R2 · Qwen write | Fixed. Preserve escaped unpaired surrogates. Route serialization errors through temporary-file cleanup and the partial-change warning. | `test_qwen_rewrite_preserves_an_unrelated_escaped_surrogate_after_install` and `test_qwen_serialization_failure_after_install_preserves_settings_and_warns` verify success and rollback of the settings write. |
| F2 · route attempt warning | Rejected in the review ledger. Retain the conservative warning when a route attempt fails. | The warning describes possible changes and makes no claim that a write succeeded. |

## Regression evidence

The original 106 direct tests passed on the reviewed updater. The first
28 additional tests at `e4918938` produced 27 failures and 107 passes.
The updater then passed all 134. Three further cases exposed a CRLF
regression (one failed, 136 passed). All 137 passed after allowing CRLF
as a line ending. A bare carriage return still prevents confirmation.

- **C1–C3.** All 17 [original cases](notes/phase-1-cases/expected.json)
  matched in both modes. Styling preserved outcomes for each pair.
  The [additional checks](evidence/pr-434-repair/pr-repair-matrix.txt)
  covered 32,181 styled banners, 294 malformed variants and 1,728
  inventory, banner and registry combinations.
- **C2–C4.** In [14 isolated CLI runs](evidence/pr-434-repair/after-repair.jsonl),
  temporary executables recorded npm calls and left installed versions
  unchanged. Plain and styled results agreed. The inactive Qwen route
  was selected without losing an escaped surrogate. All runs emitted JSON
  and left no temporary settings file. The five [unchanged #431 cases](evidence/pr-434-repair/repair-pr431.txt)
  also passed using the test file from `b5d35ff5` and this updater.
  [Additional CLI replays](evidence/pr-434-repair/extra-repair.txt) checked
  both labels, CRLF and the dual mismatch reason. Repeating apply for
  each matching label made zero npm install calls.
- **C4–C5.** Updated the [operator guide](../../../tools/review-panel-maintenance.md#1-check-and-update-the-harness-set)
  and the `skills.harness_update` description and search terms. Regenerated
  the module index. Source ownership, native preflight and CLI flags are
  unchanged. The packaged path and both strict index checks passed.

## Gate output (verbatim)

The [command log](evidence/pr-434-repair/checks.json) identifies the
tested commit and binds each output by digest. A link to an earlier log
means the new run produced byte-identical output. The selections overlap.

The first guard run reported one failure. The pinned inventory found a
local, ignored `update_harnesses.cpython-314.pyc` under the packaged skill.
The focused test reproduced the failure and passed after moving the cache
out of the checkout. All seven checks were then rerun on the same commit.
The inventory assertion and expected paths are unchanged.

- [DIRECT](evidence/pr-434-repair/direct.txt) exited 0. `137 passed in 1.95s`
- [COMPAT](evidence/pr-434-repair/compat.txt) exited 0. `1 passed in 0.31s`
- [AFFECTED](evidence/pr-434-repair/affected.txt) exited 0. `290 passed in 4.50s`
- [GUARDS](evidence/pr-434-repair/guards.txt) exited 0. `937 passed, 2 deselected in 440.97s (0:07:20)`
- [INDEX](evidence/pr-434-repair/index.txt) exited 0. `changed against origin/main (e604e1e): 71 file(s) differ; 0 to fix, 0 warning(s), 0 to reread`
- [LINT](evidence/close/lint.txt) exited 0. `Repository Ruff exit 1`
- [ruff-concise](evidence/close/ruff-concise.txt) exited 1. ``[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).``
  The separate byte comparison exited 0 with no output.
- [TOUCHED](evidence/close/touched.txt) exited 0. `All checks passed!`

The [DVTM index check](evidence/pr-434-repair/repair-index.txt) against the
reviewed head exited 0. Repository Ruff exited 1. The 116 concise diagnostics
matched the approved baseline byte for byte. The comparison exited 0.
Touched-file lint passed.

## Independent review

Claude Code reviewed `ccbbc2d4`. The [review ledger](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7687285618)
records F1–F3 and the coordinator's separate observations. Two of three
reviewer findings were about completeness. The owner requested the open
fixes, including F3. Under the convergence rule no additional paid round
was run. [DVTM review status](evidence/pr-434-repair/repaired-review-status.txt)
exited 1. The updater, tests, guide and two catalog files changed since
the previous phase review. There is no independent approval of the repair.

## Driver and authorization

The same authorized implementation driver completed three repair turns.
The following live and completed checks each exited 0 for each turn.
All three had measured observations without gaps. Identifiers remain private.

    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted>
    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted> --completed <redacted>

The owner-authorized hook exception remains limited to phase 1. The
manual staged check and pending attribution check for each implementation
commit exited 0. The project rules gate is unconfigured and the phase
branch checker is absent. Both were skipped.

    "$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged
    dvt-python coders_tool.py check --base ccbbc2d4f68703bc4c259042653f31869b13fb38 --pending <message>

## Refactoring review

None needed. The existing version reader handles presentation for both
sources. The snapshot already owns the comparison and the explanation.
The Qwen writer has one atomic replacement and cleanup path. Extending
that path keeps the failure handling together.

## Boundary -- what this result did NOT establish

The checks used offline stubs. They do not establish what each vendor
prints or which build a registry with missing metadata serves. No live
install, release, certification or merge was performed.

## Open questions

The [existing question about cancellation](002-phase-1.md#open-questions)
remains with the updater maintainer. This repair adds no new questions.
