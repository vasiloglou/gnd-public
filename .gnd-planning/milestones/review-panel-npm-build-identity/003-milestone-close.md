---
milestone: review-panel-npm-build-identity
station: milestone-close
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: milestone-close
date: '2026-12-13'
gates:
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 0
    output: 106 passed in 0.95s
  - command: uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short
    exit: 0
    output: 1 passed in 0.21s
  - command: uv run python scripts/test_affected.py
    exit: 0
    output: 259 passed in 2.40s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 319.18s (0:05:19)
  - command: uv run python scripts/components_index.py changed --base main --strict
    exit: 0
    output: 'changed against origin/main (c8223fc): 52 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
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
  - command: python -B -m pytest -q -p no:cacheprovider tests/test_update_review_harnesses.py::test_npm_check_and_apply_build_identity --tb=short
    exit: 0
    output: 5 passed in 11.59s
  - command: uv run ruff check
    exit: 1
    output: Repository Ruff exit 1
  - command: dvt-python review_tool.py status .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews
    exit: 1
    output: "unreviewed: dev/components/COMPONENTS.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 78c5febf9515)\nunreviewed: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 069c366cdc8d)"
  - command: uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-request-r1.json --out .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close-review-r1 --reviewer-timeout 600 --overall-timeout 900
    exit: 0
    output: 5 valid responses
  - command: uv run gnd review finalize .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close-review-r1 .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-synthesis-r1.json --out .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-panel-r1.md
    exit: 0
    output: 3709046e68264d8a2231a67539da4b1e9ba3ed999b16ae68dadfc3f73b691038
  - command: 'ruling: delegated (auto=true) approved .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/verification.json sha256 91a8b017b8fb4414e17be4526565b5def34c64a83de19bfa335ac6715f0ed98b'
    exit: n/a -- ruling
    output: ''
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
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/affected.txt
    sha256: 1bf774a1801af4e5ba4d5b719c7e15bd69a936f0fa90b4aaf4000a550ee0b64d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/checks.json
    sha256: 40de6f78f47cab8609f1fab24f6db1c50b46253231ba984cf7458ff58a127a63
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/compat.txt
    sha256: 8989a153a4f265bdf8bf8abfcbf7ce96cf91c69ee66d543244ebf0fc2c9d041d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/direct.txt
    sha256: baba4d6cbcddf8d94896b18ce366a91d8a3708a832a7e452ab823fc909f1aa7d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/guards.txt
    sha256: 9145e832f15c8479d2b3a7a86a6276c84c75c2242a7bcabbbf1c3bc244f0bd6d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/index.txt
    sha256: fe88073238cf9440b8995a3121a108662edddcdd0c95853506c36b91a39544ad
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/lint.txt
    sha256: 29f5adc866c6e4b38fba126529e64e59dc4217c8bd36284375ff4d883483dc3e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/observations.json
    sha256: d561c9646d6f6671612c34d9f1bdbb83acfac9f812ab4bb3275b9209df8d8cc9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/pr431-run.txt
    sha256: d2e3e341d2b1e010484b79a9ba728c9ec9ac008e3a0768bce0c8e446e69cbaa1
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/ruff-concise.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/touched.txt
    sha256: 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/verification.json
    sha256: 91a8b017b8fb4414e17be4526565b5def34c64a83de19bfa335ac6715f0ed98b
  - path: .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md
    sha256: c359223cebc395e0e5782ed3fd28670a4844e129ea207c18624f6cffa7ad8d4c
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-delta.md
    sha256: 08ad56856d0aaec93f18477535076038729951c143c025261ac2a8c25883451a
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-disposition.md
    sha256: a1b4f173eca30f7255b94e8e00672448f237f5e4cf16eebfdd0422a6b8e32ce1
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-request-r1.json
    sha256: e5de9d235de2eca8bb5ff7482f90c7df2ebd1dbd049fbe477afba8cad899c2e0
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-synthesis-r1.json
    sha256: 7c7eb7af285faa6829d6bf0662216b238af229fe732c62dce17401827b2c8bff
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/close-panel-r1.md
    sha256: 3709046e68264d8a2231a67539da4b1e9ba3ed999b16ae68dadfc3f73b691038
---

# Milestone 18 · Review-panel npm build identity

## Delegated decision

I accept phase 1 of 1 for [issue 430](https://github.com/vasiloglou/gnd-public/issues/430)
under the [owner's delegation](notes/auto-intake.md) and the limits below.
This closes the development record. [PR 434](https://github.com/vasiloglou/gnd-public/pull/434)
remains a draft. The issue, GitHub milestone and merge decision stay with
the owner.

    ruling: delegated (auto=true) approved .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/verification.json sha256 91a8b017b8fb4414e17be4526565b5def34c64a83de19bfa335ac6715f0ed98b

The [plan](notes/review-panel-npm-build-identity-plan.md) has SHA-256
`2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7`. The [plan gate](001-plan-gate.md) and [phase ruling](notes/phase-1-ruling.md)
identify the approved bytes. The [phase record](002-phase-1.md) has SHA-256
`c359223cebc395e0e5782ed3fd28670a4844e129ea207c18624f6cffa7ad8d4c`. The later owner amendment added a single phase review.
The product criteria are unchanged. No phase premise requires a plan repair.

## Acceptance evidence

| Criterion | Observed result |
|---|---|
| C1 | Inspection retains all three versions and the reason. N01 reports `build-unverified`, leaves `current` false, performs no update and exits 0. |
| C2 | N05 installs Codex only. N09 installs Codex and Kimi in one call. N11 and N12 exercise both fresh outcomes. N16 and N17 stop after command failures and warn about partial updates. |
| C3 | N01–N04 cover omitted, equal and differing builds and a newer release. N06–N08 and N15 cover case and conflicts between local observations. |
| C4 | The [maintenance guide](../../../tools/review-panel-maintenance.md#1-check-and-update-the-harness-set) describes the decision. The packaged entry point, native installer safeguards and Qwen routing passed offline checks. |
| C5 | Record 002 retains the red and green results, three reviews by one independent reviewer, dispositions, the refactoring decision and its coverage limit. All seven checks ran again on the recorded phase. |

## Gate output (verbatim)

The [close verification](evidence/close/verification.json) binds the results
to `4bfd7c0462df0e77bf7d50790a6b51a15e70439c`. The five product files are identical to `bac7493b`.
Each linked log contains the full output. The selected tests overlap.
The [case table](notes/close-delta.md#offline-observations) and
[observations](evidence/close/observations.json) retain selected fields,
ordered npm arguments and exits from a separate offline replay.

- [DIRECT](evidence/close/direct.txt) exited 0. `106 passed in 0.95s`
- [COMPAT](evidence/close/compat.txt) exited 0. `1 passed in 0.21s`
- [AFFECTED](evidence/close/affected.txt) exited 0. `259 passed in 2.40s`
- [GUARDS](evidence/close/guards.txt) exited 0. `937 passed, 2 deselected in 319.18s (0:05:19)`
- [INDEX](evidence/close/index.txt) exited 0. `changed against origin/main (c8223fc): 52 file(s) differ; 0 to fix, 0 warning(s), 0 to reread`
- [LINT](evidence/close/lint.txt) exited 0. `Repository Ruff exit 1`
- [ruff-concise](evidence/close/ruff-concise.txt) exited 1. ``[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).``
The separate byte comparison exited 0 with no output.
- [TOUCHED](evidence/close/touched.txt) exited 0. `All checks passed!`

The LINT command exited 0 because the two repository Ruff invocations
exited 1 and the 116 inherited diagnostics matched the pinned bytes.
The separate comparison also exited 0. TOUCHED passed. The owner allowed
this exact baseline and manual staged checks in place of the missing
commit hook for phase 1. No hook or lint policy changed.

## Independent close review

[Round 1](notes/close-panel-r1.md) ran on the pinned packet at `4acf3992`.
Codex, Qwen and Kimi approved. Claude and GLM requested revisions.
Gemini returned a nonzero exit. There were no blocking concerns.
The panel command and finalization each exited 0.

I accepted Claude's request to [map the five cases](notes/close-disposition.md#claude--candidate-cases).
The unchanged tests from #431 also ran against the final updater and
exited 0. The [supplemental result](evidence/close/pr431-run.txt) was
collected after review. The earlier candidate comparison was exploratory.
I added the release-ordering limit and recorded GLM's coverage concern
and the two operator risks below. The close packet itself is unchanged.

- [Round 1](notes/close-panel-r1.md) had 5 valid responses. Canonical run SHA-256 `12cd284bcae8a48e29ca00acf95ce5541f3ea43aae00040ee86257683007c3a3`.

The full GND review used [the change summary](notes/close-delta.md),
the plan and record 002. The [disposition](notes/close-disposition.md)
explains each decision. The canonical raw responses remain local under
`evidence/close-review-r*/`. Only the holder can replay them.
The project requires four valid reviewers. The six-seat GND instrument
was selected for this milestone. No separate DVTM seven-seat review ran.

## Review coverage

The phase status command exited 1 again at close. After Claude Code
approved `bd38793b`, a computed pair of slices became one partition
in `bac7493b`. The component catalog records a reread. DVTM marks these
two files unreviewed. Under the milestone delegation, I accept this limited coverage given the unchanged
predicate, identical outputs on 15,288 sampled banners, successful RF6
tests and the full required rerun. The close review covers the supplied
materials and confers no additional phase diff coverage.

## Refactoring review

The only structural repair changed how the version reader separates
the matched token from the surrounding text. Record 002 documents the
behavior comparisons. There is no deferred refactor. Color handling
and cancellation are separate behavior decisions.

## Open-questions sweep

Record 001 raised no open question. The first three rows answer the
approved plan and the last carries the question from record 002.

### How does inspection identify an unverified npm build?

N01 and N05 keep all three original observations. An omitted advertised build qualifies only when both local sources agree, leaving current false. The inventory-only N15 stays a mismatch. See phase record 002, C1 and C3, and the direct CLI regressions.

### Which packages are installed and how does verification determine the exit?

The N05 mixed run updates only Codex. N09 batches both mismatches, N10 repairs only routing, N11 and N12 test fresh observations. Final unresolved verification exits 1 with both snapshots. N16 and N17 exercise early failures. See 002 C2 and the retained direct test summary.

### What evidence covers the behavior proposed in PR #431?

The compatible work from b5d35ff5 was adapted in 3faf1f89 after the red commit 1f6545ec. The expanded tests in 85f9ab53, punctuation repair in 8084ced6, boundary fix in bd38793b and single-line refactor in bac7493b supersede the earlier candidate. Both CLI modes passed for all 17 cases on the final updater. See 002 regression evidence, independent reviews and the retained check outputs.

### Should a keyboard interrupt during installation emit JSON as well as signal cancellation? The updater maintainer owns this separate CLI decision.

User cancellation keeps the existing KeyboardInterrupt behavior. A signal during installation can leave changes without a JSON warning. Check the installation again after cancellation. Responsibility rests with the review-panel updater maintainer at the next CLI signal-handling review.

## Boundary -- what this result did NOT establish

The updater compares versions for equality. Even a locally newer
release can be replaced by `@latest`. Version ordering is outside scope.

[430-COLOR](notes/close-disposition.md#430-color) and
[430-INTERRUPT](notes/close-disposition.md#430-interrupt) track follow-ups.
Avoid forced colors in executable banners. Escapes can lead to an
unnecessary reinstall. The updater maintainer owns that follow-up.
When a banner lacks build metadata and reports a different release,
compare the original fields for both differences. An advertised version
cannot prove artifact contents. The checks used offline stubs for
installations and did not update any live tool. The two guard deselections
and separate historical lanes provide no evidence here. This decision
does not authorize publication, certification or merge.

## Open questions

None.
