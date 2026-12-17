---
milestone: souffle-derivations
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "9 passed, 26 deselected in 49.52s"
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "87 passed, 68 deselected in 159.07s (0:02:39)"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 32.02s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "575 passed, 69 deselected in 386.14s (0:06:26)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 789.01s (0:13:09)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 70 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9 --strict"
    exit: 0
    output: "changed against 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9 (7ea059b): 30 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 276.43s (0:04:36)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 12153dc34c51b89e4ebc15445c2496b4c621ff9ec0c63b1d046c159d299d06cb
  - path: dev/components/graph.md
    sha256: 7061fca2a80c71d7f575ec84e773b6737f48b5ce571c81f3827ede1f3917fbfc
  - path: dev/components/modules/_root.md
    sha256: dce3e1b77f0badfd074fc20a8e664f52fff58d67caf1bf2207d0e3a05f7616f6
  - path: dev/components/modules/export.md
    sha256: 12f7626f625f27ac79e15fc5a0dee7143d18ed69ef2d0b89f4a98e9244f880c0
  - path: dev/components/modules/tools.md
    sha256: 6f13dae055349e9326076e11aa1a5f53164e31d286bfb1f13fd6beb0faf9fd4a
  - path: docs/reference/souffle-derivations.md
    sha256: 23ea6fd686e3eaac46380f89755900da7b57a75e4311729057c5b7b2917967aa
  - path: src/gnd/derivation_backend_process.py
    sha256: 966f5d4ead3de056b4eab67859fbe03ca8c7abd77ae92d648b395f05ef57a184
  - path: src/gnd/derivation_backend_souffle.py
    sha256: 91fb543cc17b46f588bcdde4ac1ade299f68ec93a27777fd3c127d1a6ff44d9d
  - path: src/gnd/derivation_backend_souffle_projection.py
    sha256: 9cfc0db841869c783b83e10c24187659ada3a33d15a62eaeded891b237a9de72
  - path: src/gnd/export/souffle_runtime.py
    sha256: 8531f3492f13b4f17d73db737d5a21f95a7b2c4d3518e79b5a70c4a33670166e
  - path: tests/fixtures/derivation_backends/souffle/phase-2/dynamic-query-successor.json
    sha256: 4adb80498a5631ed685a42ff780adc85e0d60eb19b23648878b1a2f326c376a9
  - path: tests/fixtures/derivation_backends/souffle/phase-2/query-successor.json
    sha256: d0efd8137cea0aba33c9d6fb9e55c1073806a7bf290fac1fc0c2ec6d4f325b54
  - path: tests/support/pyrel_application_successors.py
    sha256: b504fbce5e94570512e0d66e759be1a9bab5d71ff1795307eaad99b11459c1c8
  - path: tests/test_souffle_derivations.py
    sha256: a96169b4c580f9c17baa5e94b486e129a67be8cf18bea38fa2f8a4df548408da
  - path: tools/gnd_layers.json
    sha256: c68db2a69969b41f90d81f5234271defb4fbaeeeecba5f2a8ec8a762ccd62656
  - path: tools/measure_souffle_derivations.py
    sha256: 43e4c7ddd4cfe3973c515a4db1fe9943da9c465199929d78c7bab868b6d6c100
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-2-gate.md
    sha256: fb3011132ff9b127093442e93cbff8bf2fd7f85224a88b95cf9a035e355395a5
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-2-spec.md
    sha256: 81e1329abd525038640fd4c99470758de28ac5db9cfb8edcd14546b7880230a5
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/additional.txt
    sha256: 5af95fc87455544f5a82a20a40978b4ae6c50ab88abf5d37109d0a307b67ed52
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/affected.txt
    sha256: 05654d2f6ffe08cd95bb5081aac98bdd5f2a7d8a8970022154c5206fe9cc9ae1
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/base.txt
    sha256: a8d3d517f62ccb3c77bf7a7e9ccd512c5828784f5bf59ee97195a3eeea020f09
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/catalog.txt
    sha256: ee15afef250375ba391c011323da831264e8e635ed1bddfda4f69c154dd30bcc
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/consumers.txt
    sha256: 3bda00b53b94559b65fd500e632c70f9944d1904cbb6aecfe5b8d24930b89472
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/cost.json
    sha256: a88927ea9cc8ce997842936e0441584a72cd403ed65b10c1f1b0d626699dfdd2
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/direct.txt
    sha256: a09acd253168143662db93470bc356124c5ff0f1213b0de29caba3bc3b58f801
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/guards.txt
    sha256: 4804a49abf7a9a4772fe5f0b3e4a8a153765dfe633c4d0adeebf03064c290696
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/large.json
    sha256: f8fef895518e1675baa3fd01cc04a8a5db4a352961a66b29a738f96611136116
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/measurement.json
    sha256: 8e373668611b5a3be570f99fabeff4dfb12eb5965ae89a6bfdc04a40f12bc641
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/measurement.txt
    sha256: b933323e4d10a39a4cd88ae0caffd2b2d3451b2febbfcbd5072973270c80d93d
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/native.txt
    sha256: 83cf56bb70a0224fbd4c66edb7ba47ad7d5bd12676c223b85f1c166e1079017f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/small.json
    sha256: f60a41b3eadb0e072fce3e8df56d1a9c29ef7cca4b90d2f02565e7bbac6deff9
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/sources.sha256
    sha256: fa088f7683d7a1ef2163ef9c1c3db8e2e6d36e4ec8a66c961f3577af2ac63cf2
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/verification.json
    sha256: 7ebde53fbffd95e9fafbe83057c7a890c9a7f41256da59fff2d4cc10ee102880
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-2/workload.json
    sha256: 38e8ca51759214759f6bb291cfb26240176c80d028695df645c8262064590c41
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-2-refactoring.md
    sha256: 7c0228d021886540b635970b0c2a2c3167224cd5389cf3949d61d50546d32943
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/BRIEF.md
    sha256: ffebc147932b82b533d3890924a6750d87450acf245037bd39933f51648ded1b
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: f7c58f5622bd121f4ed4f0447b5216f1f6036d2b9a7d268c3e3c1d1a951f679e
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/brief.json
    sha256: 481bdc257d5ff03d06819d34b4e792e0d7a10ddefdde8f4ba7eb38197c78f821
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: eaa9c260e327b2ce0289ce37b7062776910132fb712592c12243f6d8c5db147f
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/review.md
    sha256: 7d339cd67d96cff3cf188ab5a97a6ea1d8c7cd0556e0424ac4eb8c0a5d191fdd
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-2-r1/run.json
    sha256: 230d5783be12b74100a32f7a61d36c3f64e0a6a4ecf2b47c1978d1e322bb9381
---

# Phase 2 · Verified selective projection and fit

[Plan](001-plan-gate.md), [spec](notes/phase-2-spec.md), [decision](notes/phase-2-gate.md) and [refactoring](notes/phase-2-refactoring.md) bind the private Soufflé 2.5 64-bit bridge. Keep #443 open. The adapter remains private pending integrated parity and the separate close ruling.

## Measured results

On beast-3 each scale yielded 129 matched questions, 69 unsupported features and two resource refusals. No answer mismatches. The timed subset contained 12 supported questions out of the frozen 20. The table reports medians of paired repetition totals in seconds, summing the 12 separate prepared requests per arm. These totals include native worker and verification costs. Memory samples are cumulative process high-water marks. No acceleration claim.

| Rows | Repeats | Python | Soufflé | Arm samples |
|---|---:|---:|---:|---:|
| 6,200 | 5 | 0.0975 | 6.5407 | 120 |
| 620,000 | 3 | 0.0932 | 19.9359 | 72 |

See the [small](evidence/phase-2/small.json) and [large](evidence/phase-2/large.json) reports and [workload](evidence/phase-2/workload.json). The executable field is reduced to its portable name. The initial large run returned 200 malformed results because the bridge raised a fixed witness ceiling while reading the original. The repaired path preserves native limits. Both scales ran again on the candidate.

[GLM-5.4](notes/reviews/phase-2-r1/review.md) reviewed the earlier candidate only. The [ledger](notes/reviews/phase-2-r1/FINDINGS.md) records dispositions. The retained patch is gzip compressed.

## Controller reconciliation

Implementation returned 59 observations. The first repair was interrupted before edits. Verified the stopped driver, charge and file inventory, retained the gap and used the owner's final authorized recovery. The recovery returned 25 observations without trace issues. The owner approved a direct unmeasured test-only correction after the final reservation. The YAML dumper had preserved shared object identities as forbidden aliases. Decoding the validated JSON bytes before dumping gives independent objects. No production or parser change. Manual staged checks and only the identical historical Ruff failure apply.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `9519f9510aacfec09024df20d836bcb47e69ba04` and the tested candidate was `82072c6e5ef27adf9ed6b5471e12fc65b19607cf`. The original and applicable spec digest was `81e1329abd525038640fd4c99470758de28ac5db9cfb8edcd14546b7880230a5`. The ruling digest was `fb3011132ff9b127093442e93cbff8bf2fd7f85224a88b95cf9a035e355395a5`. [Paths and counts](evidence/phase-2/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 200–1000 | 478 | 0.48 |
| tests | 180–800 | 332 | 0.41 |
| fixtures | separate | 60 | n/a |
| generated | 0–180 | 44 | 0.24 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    9 passed, 26 deselected in 49.52s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    87 passed, 68 deselected in 159.07s (0:02:39)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 32.02s
    exit 0

    $ uv run python scripts/test_affected.py
    575 passed, 69 deselected in 386.14s (0:06:26)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 789.01s (0:13:09)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 70 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9 --strict
    changed against 7ea059b44240dca5058fb4bd860b8c50e9ed6bf9 (7ea059b): 30 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 276.43s (0:04:36)
    exit 0

## Open questions


Retain the existing resource limits and guarded-constraint refusals. No acceleration claim. Four valid close reviews remain mandatory.
