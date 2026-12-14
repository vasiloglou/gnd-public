---
milestone: review-panel-npm-build-identity
station: phase-1
skill: n/a -- repository development, not a gnd-solve station over a domain model
scope: phase-1
date: '2026-12-14'
gates:
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 0
    output: 183 passed in 4.37s
  - command: uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short
    exit: 0
    output: 1 passed in 0.69s
  - command: uv run python scripts/test_affected.py
    exit: 0
    output: 336 passed in 6.79s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 0
    output: 937 passed, 2 deselected in 609.02s (0:10:09)
  - command: uv run python scripts/components_index.py changed --base main --strict
    exit: 0
    output: 'changed against origin/main (e604e1e): 85 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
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
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/components/scripts/components_index.py" changed --base eb4af323dd0444d514f7f69de709895323037f3f --strict'
    exit: 0
    output: 'changed against eb4af323dd0444d514f7f69de709895323037f3f (eb4af32): 6 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/process-phase/scripts/review_tool.py" status .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews'
    exit: 1
    output: "unreviewed: dev/components/COMPONENTS.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 78c5febf9515)\nunreviewed: dev/components/modules/skills.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read e69630590e2f)\nunreviewed: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 069c366cdc8d)\nunreviewed: tests/test_update_review_harnesses.py (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 77e0e0f70dd1)\nunreviewed: tools/review-panel-maintenance.md (changed since .gnd-planning/milestones/review-panel-npm-build-identity/notes/reviews/phase-1-r3 read 0e4bf53e54bc)"
  - command: uv run pytest -q tests/test_update_review_harnesses.py --tb=short
    exit: 1
    output: 26 failed, 147 passed in 4.44s
  - command: '"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged'
    exit: 0
    output: component index exited 0
  - command: dvt-python coders_tool.py check --base eb4af323dd0444d514f7f69de709895323037f3f --pending <message>
    exit: 0
    output: ''
  - command: python -B -m pytest -q -p no:cacheprovider tests/test_update_review_harnesses.py::test_npm_check_and_apply_build_identity --tb=short
    exit: 0
    output: 5 passed in 0.41s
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
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/affected.txt
    sha256: 6a4088eecea5520913d55fe3786119069629c2797aae6eb1e0c2170c190db9a4
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/checks.json
    sha256: c2c98b5d6ab0ca3baea964bc672f1af9e61deecd29f3787dea458c7b69a320ef
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/compat.txt
    sha256: 3b48e0860dc023141693c4f77181cda5b340fb20a1a3707eedab872d4f8fa2ba
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/direct.txt
    sha256: 51340d6082ca57db4974777870d34b139abb5dd9626af2dc0f44b492be5e9d70
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/guards.txt
    sha256: 27e0d32ebc62151d44256ea0a403f2c1969b5b627f59b259df76f70fad85d6b9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-cli.jsonl
    sha256: de0ab38c738819c084368b69ca0ecc0cf316df5779900cf3d602c5391490f857
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-index.txt
    sha256: 1171bf542557678af4342f5dda735d3f44948e2628056f647e453db4330caaf6
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-matrix.txt
    sha256: cb047cb73890cf689d3b44737701f35472a5644a875fa5a5d63d5f7294f82515
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-pr431.txt
    sha256: aafdd4fbf582f887af753f3ae396405228740099c93acc8d543ced6660ae5671
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-review-status.txt
    sha256: 57599711f56f0a3e1613b2315fc3e638d6e5ee5b6034e296575e2c6e2350ff27
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/hard-variant-after.txt
    sha256: 98ff7bc8802b6a77e2ea0b1f7741b1b4bbec07652b6ea2b23a028b4dce9428fc
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/pr-434-hardening/index.txt
    sha256: 09d9257d5e5ff2a121809355929775a9b71d05dbccba5029a32a2117703f5848
  - path: .gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/notes/pr-434-hardening.md
    sha256: f0d2e2bbe178540081a78d445eeea16bd5ec28a2b831386d41479b6628d19b2b
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/002-phase-1.md
    sha256: c359223cebc395e0e5782ed3fd28670a4844e129ea207c18624f6cffa7ad8d4c
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/003-milestone-close.md
    sha256: f70d4c443a0199d31eef9cd18f81a0aa0d4c91dec885e54ea7c7cef8a636329d
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/004-phase-1-repair.md
    sha256: 93315845c9cfbb687f0d6fadd52744264015a57b047ed43aeaad2ba24b9ad7d9
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/lint.txt
    sha256: 29f5adc866c6e4b38fba126529e64e59dc4217c8bd36284375ff4d883483dc3e
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/ruff-concise.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/review-panel-npm-build-identity/evidence/close/touched.txt
    sha256: 82b3e6a6c090a57601d22943bd23fca9218d1031dbe5a7b754092f9a156b4f18
  - path: src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py
    sha256: 505d124f87c61f63be50f4088034ef28df195746f9aa83789dc1119f76469028
  - path: tests/test_update_review_harnesses.py
    sha256: 0905d1d602e948af2c988b489c1069d97357cbe6487590d4276f2e075f87780d
  - path: tools/review-panel-maintenance.md
    sha256: f9f378b44edbda80907451e889965f2551b8187daec93d08dc14ed6894057e85
  - path: dev/components/COMPONENTS.md
    sha256: 472aa324f1a3e59249411ebc526c3cf10347fb4db41ed9e60f128f3dc3e68709
  - path: dev/components/modules/skills.md
    sha256: d5a7702c1c8a86f3241876277c4c5e54405322918fc337868a0b51da2a04fb77
---

# Phase 1 · Harden mixed version banners on PR 434

The owner requested the three open repairs in [round 2](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7688419911)
and no merge. This entry covers the [scope](notes/pr-434-hardening.md)
from `eb4af323dd0444d514f7f69de709895323037f3f` through `c9665b7228566d1f2d1d1de518f7e67e48d8cfee`.
The original records remain historical.

## Findings and dispositions

| Id | Result | Evidence |
|---|---|---|
| F1 | Fixed. Both npm and native snapshots pass the command name to the reader. Tool labels determine which version to use regardless of order or agreement with npm. Conflicting or missing target versions prevent confirmation. | `Node v20.1.0 kimi 1.2.3` compares as `1.2.3`. With both npm sources at `20.1.0`, apply now tries one repair and exits 1 if the banner stays unchanged. Matching sources at `1.2.3` give no repair and exit 0. |
| C-A | Fixed. The comparison copy excludes SGR and normalizes CRLF. Unhandled control or format characters make the banner unreadable. | U+2060 before a build or within a longer build prevents false `current` and `build-unverified` results. The report preserves the original banner. |
| C-B | Fixed. Hyphens and underscores can follow dotted executable labels. | Matching `kimi.exe-1.2.3` skips npm on two consecutive applies. A four-part version or missing delimiter still fails. |

Round 2 F2 and F3 remain rejected as change requests. This repair leaves
the build comparison, source ownership, native installer pin and Qwen
route policy intact.

## Regression evidence

Before changes the 137 direct tests passed. The added tests at
`a9cf4bb3` reproduced 26 failures, with 147 passes. All 173 passed on
the first implementation. Ten further cases exposed two failures in check and apply when a
runtime number preceded an unavailable target. Clearing the earlier
candidate when the tool is named brought the suite to 183 passes,
including a version-first banner with a parenthesized tool name.

- **C1–C3.** The [comparison results](evidence/pr-434-hardening/hard-matrix.txt)
  cover 17 original cases in two modes, 1,728 inventory, executable and
  registry combinations, 32,181 styled banners and 294 malformed variants.
  The [five-harness comparison](evidence/pr-434-hardening/hard-variant-after.txt)
  had zero disagreements across 3,030 synthetic inputs. The same inputs
  yielded 1,630 disagreements on the reviewed revision.
- **C2–C4.** In [37 CLI runs](evidence/pr-434-hardening/hard-cli.jsonl)
  with stub executables, check never installed anything. Apply installed
  Kimi once per mismatch and never for current or unverified entries.
  Stub installs preserved the discrepancy for the final snapshot. Each
  run produced JSON without a traceback or leftover settings file. All
  [five original #431 cases](evidence/pr-434-hardening/hard-pr431.txt)
  passed against this updater with the test file from `b5d35ff5`.
- **C4–C5.** Updated the [maintenance guide](../../../tools/review-panel-maintenance.md#1-check-and-update-the-harness-set)
  and the description and search terms for `skills.harness_update`.
  Regenerated the symbol index. Both strict index checks passed.

## Gate output (verbatim)

The [command log](evidence/pr-434-hardening/checks.json) identifies the
tested commit. Links to earlier logs mean the new run produced identical
bytes. Test selections overlap.

- [DIRECT](evidence/pr-434-hardening/direct.txt) exited 0. ``183 passed in 4.37s``
- [COMPAT](evidence/pr-434-hardening/compat.txt) exited 0. ``1 passed in 0.69s``
- [AFFECTED](evidence/pr-434-hardening/affected.txt) exited 0. ``336 passed in 6.79s``
- [GUARDS](evidence/pr-434-hardening/guards.txt) exited 0. ``937 passed, 2 deselected in 609.02s (0:10:09)``
- [INDEX](evidence/pr-434-hardening/index.txt) exited 0. ``changed against origin/main (e604e1e): 85 file(s) differ; 0 to fix, 0 warning(s), 0 to reread``
- [LINT](evidence/close/lint.txt) exited 0. ``Repository Ruff exit 1``
- [ruff-concise](evidence/close/ruff-concise.txt) exited 1. ``[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).``
  The separate byte comparison exited 0 with no output.
- [TOUCHED](evidence/close/touched.txt) exited 0. ``All checks passed!``

The [released DVTM index](evidence/pr-434-hardening/hard-index.txt)
against the reviewed PR revision exited 0. Repository Ruff exited 1.
Its 116 concise diagnostics matched the approved baseline byte for byte.
The comparison and touched-file lint exited 0.

## Independent review

Claude Code's [second PR opinion](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7688419911)
covers `eb4af323`. No new external review was run for the repairs.
[DVTM status](evidence/pr-434-hardening/hard-review-status.txt) exited 1.
The updater, tests, guide and two catalog files changed after review.
The owner selected Gemini 4 Neon for future independent reviews.
DVTM 0.2.14 resolves the Antigravity reviewer to `gemini-4-neon-high`
in an isolated settings check. No shared reviewer settings changed.

## Driver and authorization

The owner-authorized phase 1 implementation driver was reused. On the
first attempt a session conflict prevented startup. A subsequent entry
check exited 1 without an open run. No implementation was done on that
turn. Re-arming the existing scope and starting a fresh turn restored
capture. The three measured repair turns each had observed usage.
The arm, live and completed checks below exited 0. No private identifiers
or transcripts are retained here.

    usage_capture.py arm --repo . --milestone review-panel-npm-build-identity --phase phase-1 --role implementation
    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted>
    usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted> --completed <redacted>

Under the phase-only hook exception, the manual staged check and the
pending attribution check for both implementation commits exited 0.
Project rules and the phase branch checker were unconfigured and skipped.

    "$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged
    dvt-python coders_tool.py check --base eb4af323dd0444d514f7f69de709895323037f3f --pending <message>

## Refactoring review

None needed beyond the reader change. The snapshot already knows the
command name. Keeping parsing in one place lets both sources use it
without introducing separate install rules or matching against the
expected npm version.

## Boundary -- what this result did NOT establish

The offline cases show decisions on the specified inputs. They do not
establish which formats real vendors use or prove the identity of a build
omitted by the registry. No live install, release, certification or merge.

## Open questions

The [existing cancellation question](002-phase-1.md#open-questions)
remains with the updater maintainer.
