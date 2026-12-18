---
milestone: souffle-derivations
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
  - command: "python3 scripts/components_index.py changed --base d30e348ec4de445abbb2d5791dbed2165d3ab731 --strict"
    exit: 0
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/request.json --out \"$RUN\" --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize \"$RUN\" .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/synthesis.json --out .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/PANEL-REVIEW.md"
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: Focused checks cover this private scope
evidence:
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/translation-refusals.md
    sha256: 8dcbdd722786ba040d78a8b15e4667b70a132e0bd1a7e64e01bcf99ddc7bae59
  - path: .gnd-planning/milestones/souffle-derivations/001-plan-gate.md
    sha256: c43724e04dabe9d7fb23ee50e28612a052113dfcf13121dea64e2e12aacd2382
  - path: .gnd-planning/milestones/souffle-derivations/002-phase-1.md
    sha256: 0f79302c12aff8b75debfece84dbeb488d69e4f84bad2bbd26647fb69baf86ce
  - path: .gnd-planning/milestones/souffle-derivations/003-phase-2.md
    sha256: f8f5a95a6f6ffc47f81c032976a2aa3bd030db8bf8c28a3a85411c7c180bff1c
  - path: .gnd-planning/milestones/souffle-derivations/004-phase-3.md
    sha256: fb6561996ce01e8db2c886f2287c42a59957dbbc37a23075854e5e137ffa2d03
  - path: .gnd-planning/milestones/souffle-derivations/005-phase-4.md
    sha256: 8a2533ae68b656a01de4549313ee497e8fc7b32f15e81f74bcd65a383a799f04
  - path: .gnd-planning/milestones/souffle-derivations/006-phase-5.md
    sha256: 3f99f9f5fc73f6492205439e9b6a81447984ae14aab57c6e9e4186e6d8eb105a
  - path: .gnd-planning/milestones/souffle-derivations/007-phase-6.md
    sha256: aba291f11fa037b30921e84d9acdeea02573420bfde8857710ad1ffc357048cb
  - path: .gnd-planning/milestones/souffle-derivations/008-phase-7.md
    sha256: 0a875ea7f598818147192acb002223bc7417fceb4d2c9695d02123646100e8c4
  - path: .gnd-planning/milestones/souffle-derivations/notes/auto-intake.md
    sha256: babec23d0a4d27a65d8fbd6902c28165297c821d9cdd17b1cbc49801b0c6ef5c
  - path: .gnd-planning/milestones/souffle-derivations/notes/index.md
    sha256: 7c597170d1e5feed102a014a7fd8c4fd39491f6f6892c0623decf9257a86ca1d
  - path: .gnd-planning/milestones/souffle-derivations/notes/close-sweep.md
    sha256: b3a3374dacfaad8bfe739520ae3bdb8aa004db56aec1d62c1d9a30d19f1eedcb
  - path: .gnd-planning/milestones/souffle-derivations/notes/close-ruling.md
    sha256: 4fcc83eff2625d21a8b72ffbf00d00888ba2600d6d3368001f273cc7407861fd
  - path: .gnd-planning/milestones/souffle-derivations/notes/close-delta-r11.md
    sha256: ab41b14601767960c2605c87057a8e14901739d9addd065103610636be5caf45
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/close/record-audit-r11.json
    sha256: c331e4d5cb0bbdedddefb20c23190f76c9a6f355539f3a7592bb9584576b43ae
  - path: .gnd-planning/milestones/souffle-derivations/evidence/close/results-r11.md
    sha256: 0bc920261b1c91852cf249ccd1b2a0d3c37f213012a413797b3ee766c3aaddbf
  - path: .gnd-planning/milestones/souffle-derivations/evidence/close/verification-r11.json
    sha256: 45f60971b02e74d0e2646faf7907fe4291a0ea97d664e93c1e9745537e3d5949
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/FINDINGS.md
    sha256: 86d02564f11709a4546b311e140378d5b433ef020d9dcb62e8d1d0e573f00d58
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/PANEL-REVIEW.md
    sha256: f03e4291975886fded1b13a971e93776a59e4c7503f2898d2fffe82d0208d280
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/execution-counts.json
    sha256: 7aa0b8e74aa6ec7cf831135ca2af2d8b91a4bf95544ea681c4708f35314b3c65
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/request.json
    sha256: d3be877e010986cbc265f71b48345fffbd7bf4a3b15f705081f7a033f211287d
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/responses/codex.json
    sha256: 5df5090dbb25fcd13b94d8c2daece5c4ad6b6d395fb46a08a7f05d1b5d40853e
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/responses/gemini.json
    sha256: a0cd474bd5894dbf895f5a2419090ede29e0ac1b9fe28987786b220e2a8e32ec
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/responses/glm.json
    sha256: fff23f2707a6a1e853b1bc0df04ed332624c580c365a7441df6f008e17356560
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/responses/kimi.json
    sha256: bb14fb4cceb61638fb602ee47f2379b5ccb4d9ead7979417e48ca0acb71afe9a
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/responses/qwen.json
    sha256: db7f41fdae46487817618d4f4a337822e7a5e81929d86f7b129ba4285b7f63c9
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/run-manifest.json
    sha256: b8aeaaa68f9228eee92f53d87b7f511d60033731b888ee60a0ad656a385ab936
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/scope.md
    sha256: a919c3e06cee8951e89dd9709a305e5e0e4dd236c1fab9ef38c6fe839ad8df22
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/synthesis.json
    sha256: ec11ee8b13f7c168a6228f8ce1f90bc0dbd477c98b5d27fe879ea5009b533727
---

# Soufflé · local milestone close

Seven phases completed under the [delegated acceptance](notes/close-ruling.md). Accept the verified private adapter using 64-bit Soufflé 2.5 within the source-bound projection and resource limits.

## Exit criteria

C1 executed a full verified bundle and rejected changes to retained program identity. C2 verified selected source projections, exact typed answers, bounded work, negation, counts, Integer filters and recursion. At both scales the [results](evidence/close/results-r11.md) retain 129 matching results, 69 unsupported cases and two resource refusals. The 12 supported timing questions completed. Soufflé was slower than Python on these samples.

## Review and decision

The [final panel](notes/reviews/close-r11/PANEL-REVIEW.md) met the project's four-valid-review requirement on the reviewed candidate. Its [dispositions](notes/reviews/close-r11/FINDINGS.md) and the [independent phase review](notes/reviews/phase-7-r1/FINDINGS.md) establish the evidence and limits for the separate decision. The phase-seven reviewer approved. All final focused checks passed on beast-3, including 15 native, 151 direct, 641 affected, 940 guards and 204 additional checks. The only nonzero required check was the byte-identical approved 116-finding Ruff baseline. Verification counts overlap.

## Open questions

The [sweep](notes/close-sweep.md) records the supported fragment and the integration maintainer's responsibilities under #443. The [translation failure procedure](notes/translation-refusals.md) preserves safe refusal and requires help from the running coding assistant when the translation cannot be proved. Public registration and remote closure remain pending.

## Gate output

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 90 deselected in 14.75s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.78s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    151 passed, 74 deselected in 62.86s (0:01:02)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.86s
    exit 0

    $ uv run python scripts/test_affected.py
    641 passed, 75 deselected in 114.66s (0:01:54)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 182.80s (0:03:02)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 302 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base d30e348ec4de445abbb2d5791dbed2165d3ab731 --strict
    changed against d30e348ec4de445abbb2d5791dbed2165d3ab731 (d30e348): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 72.10s (0:01:12)
    exit 0

    $ uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/request.json --out "$RUN" --reviewer-timeout 600 --overall-timeout 900
    Valid seats codex, qwen, gemini, kimi, glm · manifest b8aeaaa68f9228eee92f53d87b7f511d60033731b888ee60a0ad656a385ab936
    exit 0

    $ uv run gnd review finalize "$RUN" .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/synthesis.json --out .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/PANEL-REVIEW.md
    {"advisory": true, "agreed_concern_count": 0, "command": "review finalize", "divergent_concern_count": 1, "gnd_version": "0.7.4", "outcome": "quorum-established", "prioritized_fix_count": 1, "quorum_met": true, "report_path": ".gnd-planning/milestones/souffle-derivations/notes/reviews/close-r11/PANEL-REVIEW.md", "required_successes": 3, "run_sha256": "b8aeaaa68f9228eee92f53d87b7f511d60033731b888ee60a0ad656a385ab936", "schema_version": 1, "successful_reviewer_ids": ["codex", "qwen", "gemini", "kimi", "glm"], "synthesis_sha256": "e349062f90ff8c66c2f5435b3ce9d14bcdb6f08640b1bf73aae33d718bf01242", "tool": "gnd"}
    exit 0
