---
milestone: derivation-backends
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development"
date: 2026-12-16
gates:
  - command: "uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short"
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
  - command: "python3 scripts/components_index.py changed --base a7d148c4 --strict"
    exit: 0
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run pytest -q tests/test_derivation_backend_api.py tests/test_v61_phase2_api.py tests/test_disclosure_docs.py tests/test_disclosure_mode.py tests/test_package_description.py --tb=short"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/request.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/panel-run .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/synthesis.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/PANEL-REVIEW.md"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/request.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/panel-run .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/synthesis.json --out .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/PANEL-REVIEW.md"
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection
  reason: No historical or native admission claim
evidence:
  - path: .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md
    sha256: 5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98
  - path: .gnd-planning/milestones/derivation-backends/notes/auto-intake.md
    sha256: 3090748ee1f7ce34db49fe4aacb90685bcff264014f91171b691721c72786edf
  - path: .gnd-planning/milestones/derivation-backends/notes/index.md
    sha256: b905959c2ca1123d6b5bff7dc023aa9d4c992527aa24ba8de9a1eb1e54ef65ef
  - path: .gnd-planning/milestones/derivation-backends/notes/close-sweep.md
    sha256: 1e68cdb120091e6eb4e9ca110aa7be74f5b7c4cfd766491952c53a83ae448c51
  - path: .gnd-planning/milestones/derivation-backends/notes/close-ruling.md
    sha256: f53ae4590ad5b0d05a7b145c03a9cc251fee290b882bb63ab54593b28f0e5354
  - path: .gnd-planning/milestones/derivation-backends/notes/close-delta.md
    sha256: 3cda952a1885e5d10bee68bc5d02a6d16f3dc16a261fc151f7e4a7847502e2ef
  - path: .gnd-planning/milestones/derivation-backends/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/additional.txt
    sha256: afb8b7df76bfb921c0d776856a5243d5661e568a3a072233afaeff91f91324b7
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/affected.txt
    sha256: c7c2be4d3033ecc6c2947d7e16fdd963af99556405f73346366d214884c5b17b
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/base.txt
    sha256: 85a041e3dfa006d6b34d094297e12e949a322e8da5c815bf182d757b64c3d130
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/catalog.txt
    sha256: 1448e1dfbe1eb7b24811a6a46df50e9df74ce517bdf4a15139c4215c2a0ea810
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/consumers.txt
    sha256: 50a1d3516f1b9446291085c3767a86056b2b749d949d0f81a856e41071a17b28
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/direct.txt
    sha256: 0de478fa1a29dc1d244baa16f4bcecc055f5c525b4f775c0be60427a14ea6f42
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/guards.txt
    sha256: 54582dc8b3fb916df31e99ced7d0c10a0a3276240f93e75e6b42411c578af65c
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md
    sha256: 1867ebdc0ec74092d7bb7f89b8d0e0640382eef0b002098fa3d0a1db02e349b2
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/results.md
    sha256: c802d72e6f74b7ff8aa264295384b1b8b9c2d1d7d0ef4b0258a5a496dbf96a3c
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/round-two-checks.md
    sha256: dad3238aa9a5084f5bc2bdd4f417240a044b77f5df1cec2a5a0169f5bb26c280
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/supplement.md
    sha256: 3a3e52bbd18aa9ac8df44647715d9dbd4a85df44e097f3a0010f81089f2b2432
  - path: .gnd-planning/milestones/derivation-backends/evidence/close/verification.json
    sha256: 5f4215e717333103eca94564e272235ebf5cb15e4c7740966d69fb33db02f3a5
  - path: .gnd-planning/milestones/derivation-backends/001-plan-gate.md
    sha256: 2838a12c85c50e35554f89f9b129ea9f4e610b41767559fa833a5d6d25716ae8
  - path: .gnd-planning/milestones/derivation-backends/002-phase-1.md
    sha256: befb8d46af90b8ef8659f9d32b7977e56682c7512d014c69cdeba64e7ed36468
  - path: .gnd-planning/milestones/derivation-backends/003-phase-2.md
    sha256: 57f3e72dda48f844f26a55111cc7eebaa3ae80d81b0a4b5630ce120e1ed9512c
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/BRIEF.md
    sha256: f335f24e8938ec69c62be51c7bbba4a73f51e8ac5c9b0b9dc58cd67382e1e8b4
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/FINDINGS.md
    sha256: 8f48d790cf225ad95e9d174713891f37304302a1c1da92e1b91a3d6c43ce3997
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/PANEL-REVIEW.md
    sha256: 67291d733470324da27ae0932ed87a480c07636902ffca3492add73294015dc6
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/brief.json
    sha256: c1d272ec034e3cd2edb1a6d57886185d2a3dcfbd23d2acbbb26e1ed3e4e60781
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/request.json
    sha256: 4b1b5c37ae31f5134981008f7cf4d53a55b2be005a094b2e59294c97392125e0
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/run-manifest.json
    sha256: 544e8fc389baaca1bf3dc1f49bb91b44d4759dd19e56f6c1bed4cf57566b7186
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/synthesis.json
    sha256: a1b23f5f767c2dc09b11730927fe8e9385eb353ecb21da4947eb89879479c276
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/responses/codex.json
    sha256: 23cefff9e98be6bec253b1687c52a850406bee29807ddc55d1d922f20fba5301
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/responses/kimi.json
    sha256: 9c4caaada52adfc81aee2afd654073f135fcdf7c701f77517af7f81b1b35e14a
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/responses/qwen.json
    sha256: bc0c0df35a74e972107aeda4ffad5414a066bccc6132444b0f40fd44ae8a578b
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/BRIEF.md
    sha256: 3e7fffd34f2348404a1c80149b7e801006553ed64be919fd9af209850df9946b
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/FINDINGS.md
    sha256: be240525e06813518c8399482818356b39929a45fa63a2328ff74d4ee80b8b66
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/PANEL-REVIEW.md
    sha256: e4b563d03fbc55d668d5488f8d3bbf42811b5ab3dd821d75fcb475fa853eab55
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/brief.json
    sha256: ebff68782a867740a8a49ea66cdb3bbc9d16bf86605500d7e70b97f67c3272eb
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/request.json
    sha256: bb7eb82f49ae005915e2e63f517f1a1fe2bd8815e269b97f97ad8282ea112422
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/run-manifest.json
    sha256: f8432499273dcb560107e02b6a07ec821567efb3ecb0d204e60105399344e3fb
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/scope.md
    sha256: 067592335c0b61dd75dc800937ee64ad5feffc7255e67f2c2fec26c2d3cbb980
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/synthesis.json
    sha256: 870212e99097094782e4e8cc9c15e544c701ac0e7dde9803f7469da35828ac1e
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/responses/codex.json
    sha256: ad5e1e5675a47c9cb6aafe7dd49fb1c3661dd36cfaf237b4c23e8ec286662f8b
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/responses/glm.json
    sha256: 3ff32151c17e4cdaf8fd2a01690b394d687a6d57947fa5a4c4b4443f46a17dee
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/responses/kimi.json
    sha256: 4ab88aef41fcd147e63cabbfbfd22f2a418c60e62890daa60375812ed72e8c03
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/responses/qwen.json
    sha256: 63e804d2b77eae3dc51024006af14fbecbfa434d7049ec284fd0d796633d2cf3
---

# Derivation backends · local close

Both phases are accepted under [the delegated ruling](notes/close-ruling.md). [Plan 001](001-plan-gate.md) remains unchanged. The integrated test revision was b1e177fd. Later changes are review evidence and records only.

## Criteria

- [C1](002-phase-1.md) established a two-sample count despite three proofs and one shared value. The full and selective Python routes each matched 12 positive cases and six negative controls, including the shared intake refusal. [Round two results](evidence/close/results-r2.md) include the reversed declarations and exact manifest check.
- [C2](003-phase-2.md) retained list compatibility and added explicit selection and structured results. The installed wheel passed. A spy refused an exact aggregate and handled mixed opaque and semiderived heads without Python fallback. [Additional checks](evidence/close/round-two-checks.md) show a complete first head and a limited second head in both orders through both APIs.

## Review and decision

[Round one](notes/reviews/close-r1/FINDINGS.md) returned three valid responses. [Round two](notes/reviews/close-r2/PANEL-REVIEW.md) used the separately approved retry on 8f63a5ae. The maintained GND panel attempts six seats through five executables and requires three schema-valid successes. The project requires four. Codex, Qwen, Kimi and GLM succeeded in round two. Claude and Gemini exited nonzero. The panel requests xhigh where supported. Capability probes fail closed and vendor controls do not enforce read-only behavior. Reviewed digests were unchanged. All five concerns were anchored. Kimi's two preamble lines made its opinion incomplete. Both concerns were retained. Qwen approved and the others requested revisions.

The [ledger](notes/reviews/close-r2/FINDINGS.md) resolves four findings against e94713bc and rejects suspected timing duplication after byte comparison. The follow-up had no further panel review. The 180-line fixture was necessary to preserve the existing RF6 inventory under C2 and is accepted under delegation. Ruff exited 1 with the exact 116-finding baseline approved in [intake](notes/auto-intake.md), SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.

## Open questions

The [sweep](notes/close-sweep.md) limits qualification to the frozen Python cases on CPython 3.14.7. #443 and the canonical JSON question remain open. Engine maintainers own future admission and independent internal resource enforcement. No push, PR, merge or release follows from local acceptance.

## Gate output

Counts overlap. The main push workflow owns the full default suite.

### Gate 1 · exit 0

    74 passed in 33.94s

### Gate 2 · exit 0

    78 passed in 33.94s

### Gate 3 · exit 0

    485 passed in 112.59s (0:01:52)

### Gate 4 · exit 0

    937 passed, 2 deselected in 170.88s (0:02:50)

### Gate 5 · exit 1

    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

### Gate 6 · exit 0

    changed against origin/main (a7d148c): 82 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

### Gate 7 · exit 0

    changed against a7d148c4 (a7d148c): 82 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

### Gate 8 · exit 0

    (no output)

### Gate 9 · exit 0

    127 passed in 30.06s

### Gate 10 · exit 0

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"quorum-established","quorum_met":true,"request_kind":"spec-results-delta","request_sha256":"6574953857c95a4ab91e1475ee88dd49508963d878c7c20418f4455961a81a50","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"nonzero"}],"run_directory":".gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/panel-run","run_sha256":"544e8fc389baaca1bf3dc1f49bb91b44d4759dd19e56f6c1bed4cf57566b7186","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi"],"tool":"gnd"}

### Gate 11 · exit 0

    {"advisory":true,"agreed_concern_count":0,"command":"review finalize","divergent_concern_count":3,"gnd_version":"0.7.4","outcome":"quorum-established","prioritized_fix_count":3,"quorum_met":true,"report_path":".gnd-planning/milestones/derivation-backends/notes/reviews/close-r1/PANEL-REVIEW.md","required_successes":3,"run_sha256":"544e8fc389baaca1bf3dc1f49bb91b44d4759dd19e56f6c1bed4cf57566b7186","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi"],"synthesis_sha256":"d5a3122c28aff6107b83670541f044bcd8f66d81b49239c2ab6887520e6886ac","tool":"gnd"}

### Gate 12 · exit 0

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"quorum-established","quorum_met":true,"request_kind":"spec-results-delta","request_sha256":"5b5dc8e6aa3b4b89a4941dc3ec365da382cd91ba5e1d57fd31f24bdd800ae37f","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"success"}],"run_directory":".gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/panel-run","run_sha256":"f8432499273dcb560107e02b6a07ec821567efb3ecb0d204e60105399344e3fb","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi","glm"],"tool":"gnd"}

### Gate 13 · exit 0

    {"advisory":true,"agreed_concern_count":1,"command":"review finalize","divergent_concern_count":3,"gnd_version":"0.7.4","outcome":"quorum-established","prioritized_fix_count":4,"quorum_met":true,"report_path":".gnd-planning/milestones/derivation-backends/notes/reviews/close-r2/PANEL-REVIEW.md","required_successes":3,"run_sha256":"f8432499273dcb560107e02b6a07ec821567efb3ecb0d204e60105399344e3fb","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi","glm"],"synthesis_sha256":"b58accf7863476479fff72b702b5fb93aa9ee0051cb1ed0c74519f6d347fcdf8","tool":"gnd"}
