---
milestone: derivation-backends
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short"
    exit: 0
    output: "74 passed in 6.04s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 8.59s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "242 passed in 6.65s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 165.00s (0:02:44)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (a7d148c): 32 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base f50e2591 --strict"
    exit: 0
    output: "changed against f50e2591 (f50e259): 18 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_derivation_backend.py::test_two_sample_count --tb=short"
    exit: 0
    output: "1 passed in 0.12s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: tests/fixtures/derivation_backends/private.json
    sha256: c760a410e0b45332e1a2e2363411d314741fb165316e17e986b766db353bfab1
  - path: tests/support/derivation_backend_cases.py
    sha256: 37fe9f6c653dc2a64ec54337ccbf02e4f1b796babb7b9cbb02896f1abaaaa27f
  - path: tests/support/derivation_backend_comparison.py
    sha256: ac71215d6006f4987ebeb4c067dcd449f04a53953ae0f0ea2adc384655f1df03
  - path: tests/support/derivation_backend_models.py
    sha256: 0cdf03565f34f90425a4d12624eba3725b6cb189fdd01b3f997a628e0eea4f3a
  - path: tests/test_derivation_backend.py
    sha256: 202f57cb1b19dd1910b02ed84ebf63be08a4c6febd080ff8c1de0d90ff0b438b
  - path: .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md
    sha256: 5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-1-gate.md
    sha256: fb48b083c16fadbfa4f50b9352d7963982f3bcf39bcf09d69f4308dc9f6dd214
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-1-spec.md
    sha256: c5062b99a01271df7730268ca492178abc6863c031d28b7bbd8ec58316b4381d
  - path: .gnd-planning/milestones/derivation-backends/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/affected.txt
    sha256: 01d286cee16e5ee420e9db8c47cd98f8347436c7854febfb9674deda3e9d7e41
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/base.txt
    sha256: df1d11a22d4cba5deb1dff57074238490c57bc0c096eeac1ec28d311475add83
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/catalog.txt
    sha256: 6f4dcfd2164fa74f19d4ed5cc73840b870b946609404d367c448816c3fb1dffa
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/consumers.txt
    sha256: 3f397c81b854eb58a30cc196ad78423d70ab6d5f40ac91886b2f2cf9e6dc442e
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/core.txt
    sha256: 3be6ffcaecf85b5bd3eef3693ab214b0e7c9eb4e36d117fcf1825652de5eb298
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/corpus.txt
    sha256: 9fbfe27cf9562e06e4b4856edab2f26f120942d8106430899be8ce777eb7b4ce
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/cost.json
    sha256: d4b372bc0ba074ab67fb960604786b561c5cc74bfeac6fd63525f793091e0ac7
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/direct.txt
    sha256: f5b0693875ca20d80d52adf1895ee8e0c55f840715cb810e3f41cfa9cf505631
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/guards.txt
    sha256: a5aa538a0675c218c7ae4e0e3562e6fa39e53e23b981425bcaa5f0a11fb94d8b
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/regressions.txt
    sha256: ca515a29db7a105ad0ff69f97d316e5cc525c90b2ac33aacfd031e7b64cdd781
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-1/verification.json
    sha256: 90c3c01b52aef1542b6eaae2d426831da11f5eae12dd425de7d0cbaa63ab69fd
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-1-refactoring.md
    sha256: 37da6d7abf3f3789f18be146c15447a79d005b22021ff05a1309e572239a44ca
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/BRIEF.md
    sha256: 86eb7394bde178066b51c5cc217655ec3491679317df9d23bc9b33dd44d4b654
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: fcc612b0a8585b72b0ba18bc4a9d02ed884cbe78af79c041043954c5af634ea3
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/brief.json
    sha256: 95c3d80e436f25f517159fb869e40c2aa47d88b8ed4b00c3f8cdcf1b0e5808b9
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: 781ec6dbd5531a2548ae441644f2b7664acafa5ea49e147379bcbfb6d899c4c3
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/review.md
    sha256: 7d0b2a776d23c88efc4647fa494e85c768274d4020c661b9fa614fa13171ba9e
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/run.json
    sha256: b519bf6891698afcc1cd7f2f74729139284da864d8f89157c10efcac9006beb7
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-1-r1/supplement.md
    sha256: cace5bcbfdc15c360f995988360390c0501777810feb22fe89312a5363afda54
---

# Independent Python comparison

C1 complete for the [approved plan](notes/derivation-backends-plan.md) and [decision](notes/phase-1-gate.md). The 18 hand-labelled cases ran against CPython 3.14.7. Each route recorded 12 complete matches and six expected refusals, including one validation refusal counted separately from dispatch. The two-sample subject survived the count-two filter. Replacing two with one or three failed comparison. No external engine or other runtime version qualifies from this evidence.

The [GLM-5.4 review](notes/reviews/phase-1-r1/review.md) requested changes by inspection. Its packet included the four complete new modules separately from the patch. See [dispositions](notes/reviews/phase-1-r1/FINDINGS.md). The reviewer had no execution environment. The driver reproduced stale identity, malformed identity, raw unavailable rows, incorrect summaries and projection masking. The repaired files have no new reviewer opinion. The next brief must stage new modules first. Preserve private differences as [recorded](notes/reviews/phase-1-r1/supplement.md). No unresolved product finding.

See [measured cases](evidence/phase-1/corpus.txt) and [refactoring review](notes/phase-1-refactoring.md). The initial tests passed before the driver injected stale input and malformed projections. The affected rerun caught a wrong-width mutation and five lint findings. A further measured correction fixed those. All three controller work turns passed fresh entry and completed checks with observations. Private counters and thread identifiers stay outside Git. Manual staged checks apply because readiness returned 1. The only allowed nonzero result is byte-identical Ruff output against f50e2591 and the intake digest. No historical lanes selected.


## Added lines

The base was `e558c43e5ef5e9408b8a0a960897981b44a3474e` and the tested candidate was `9440ac64d9512410575591e2806c61b0a472753d`. The original and applicable spec digest was `c5062b99a01271df7730268ca492178abc6863c031d28b7bbd8ec58316b4381d`. The ruling digest was `fb48b083c16fadbfa4f50b9352d7963982f3bcf39bcf09d69f4308dc9f6dd214`. [Paths and counts](evidence/phase-1/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 0–0 | 0 | undefined |
| tests | 330–1200 | 1039 | 0.87 |
| fixtures | separate | 42 | n/a |
| generated | 0–0 | 0 | undefined |

The original helper and test estimate was 330–500 lines. The approved revision allowed up to 1200 to cover materialization and mutations. Fixtures were separately counted. The cost file uses zero as a placeholder for unestimated fixtures.

## Verification


    $ uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short
    74 passed in 6.04s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 8.59s
    exit 0

    $ uv run python scripts/test_affected.py
    242 passed in 6.65s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 165.00s (0:02:44)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (a7d148c): 32 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base f50e2591 --strict
    changed against f50e2591 (f50e259): 18 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_derivation_backend.py::test_two_sample_count --tb=short
    1 passed in 0.12s
    exit 0

## Open questions

F8 packaging belongs to phase 2. The milestone maintainer retains the canonical JSON question and the case/version decision for close.


## Controller reconciliation

The installed walk paused at record because its repair proof preceded the additional measured correction. All three work hashes matched their completed reservations. Rechecking the latest proof against the controller ledger, project and observed journal succeeded. The host reconciled the record and receipt before resuming the same milestone. No gap or repeated launch.
