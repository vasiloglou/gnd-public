---
milestone: pyrel-derivations
station: phase-4
scope: phase-4
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "19 passed, 73 deselected in 47.02s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 4.39s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "172 passed, 73 deselected in 10.13s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 11.31s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "591 passed, 20 deselected in 125.96s (0:02:05)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 224.78s (0:03:44)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 122 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base f59634ca237da46306cc9759f716f8a2a2360000 --strict"
    exit: 0
    output: "changed against f59634ca237da46306cc9759f716f8a2a2360000 (f59634c): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 69.22s (0:01:09)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: c27de8f3bb762602f612c6a6ead1ce5a86ce31402533ca3319ea42d61a72eee5
  - path: dev/components/graph.md
    sha256: 5a70f7a260bdef5b9a0eb1f3b212f342f96d5ba6b2f302e8547c556173337338
  - path: dev/components/modules/_root.md
    sha256: 85ef8507e47f0ef513f7ca3022cb2e6c4fd931260bfddc77ec27a319d187312c
  - path: docs/reference/pyrel-derivations.md
    sha256: 0c60b45cdb647610945cbeebd397af7f0a00736c0d39e63a4e54b84b317f02a7
  - path: src/gnd/derivation_backend_process.py
    sha256: d31e17c5d7e42d20478a4fd3de485184e3592cd26f1d35c723066c6f33f6eec7
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: 8c2314539ff0c9aaaac57bfb99f525f6c88c94dd1170590923e8ef65a6c70a95
  - path: tests/fixtures/derivation_backends/pyrel/phase-4/dynamic-query-successor.json
    sha256: a86c3adce2a5fabb2c1292c5bd9b41ea12b342da0275fd90b104f99c73718085
  - path: tests/support/pyrel_application_successors.py
    sha256: 07c3d961e013f45c4a473857ee6857145b634973ef051d67bae707947bf79c7c
  - path: tests/test_pyrel_derivations.py
    sha256: 8add58b8a20db0a7f4174864583a1d30d226faebe8891f7d0c2fb7c8893ba325
  - path: tools/measure_pyrel_derivations.py
    sha256: 27991141254e0fa67800a7e7752a72ad3d9418f6d812d755b49a13341813b347
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-4-gate.md
    sha256: d93ff759470fac0ceaa1adb504a354d5482f432cfeb5dcc269cdf58e3e206fbc
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-4-spec.md
    sha256: 82db046546f3513c25fa5f5977f8837b788e21e432334b95a0110df8d4b38007
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/additional.txt
    sha256: 8ddd04757a5ccac59f48fce3b99b89bda977cb1a45d0332f301468c933d70eaf
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/affected.txt
    sha256: 0e9212334b79ae154c172e461928c9ebb1b366a05052b8fabfbb51436a7ef0b4
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/base.txt
    sha256: 7b146b9514c67cf686415718acc3455985da075492b6fa732fe347456e0606f9
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/catalog.txt
    sha256: 783305b470805a4f8bd87b1be2af33703b36c82799067ae0b6c984bd4cbb1626
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/consumers.txt
    sha256: 6127dcfc99debcc707fe80911794859bef2a5d583259b6fc7453b2c57a5c6b85
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/cost.json
    sha256: 4661a50560a88234dc499bb7b57cbeb0a914a38e82f76f6ace0a18a34bfe3cd3
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/direct.txt
    sha256: 64cb3556eef71debf891911f0704ea073a7950a8591135f860154f2022cb7f19
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/guards.txt
    sha256: 80511e8f1844f2f76b65e53dcf570e9bffba4d189c77867b993c013b7e80068d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/measurement.txt
    sha256: 7dec59aad6a41ac9aeca63c014b2c9778a2e23037c9e746943851ed1ee5c3736
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/native.txt
    sha256: 4c0b0ec5f2cc5dca7b65b76bf792431da1b78df2ab371a79b12d8f668d134699
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/large.json
    sha256: 2c8286b20da8d3bae2a4b1c39ca95bb83c0dd76e5e2216a63dbf4ae4d8f378c8
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/results.md
    sha256: f7680990494e2775c8129cea5c1d76ffdfb16d50be740032913ace53d89efe46
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/small.json
    sha256: c747cf96db32709d184a5623e871b1fe9726ae15ddce09ce9d8dfc81d1850ff7
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/repair/verification.json
    sha256: d65024744a9f86e9c16a6b9b945ac50521b46366263f92accbdde89a81bacb85
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-4/verification.json
    sha256: 86205ba6ec615f897bad2111cb79586f6a0ae75b75ef6c999ff4ecbf453d3539
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/BRIEF.md
    sha256: de7e172722337aed5a1cce7a4be87541cf839f4d392276aa504e87d4eb452f55
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/FINDINGS.md
    sha256: 51e479b4666de53dad875be7e3847db2fcbee80253095a94ab6a748a076192de
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/brief.json
    sha256: 38ba7bb1f60815595cbb029ee75a7bbc3e8f4d649766321e6f0c4b478d608e08
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/diff.patch.gz
    sha256: ecee9a3bb2c6fe267bc86548da4dd4a722d251ed30d19f0521924ce70b01ae6f
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/review.md
    sha256: e54e1677520ec1bab3c2f9548651feb7bd7ed8d0fd5ab99178c8a1f49954c60a
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-4-r1/run.json
    sha256: 653a00be3b923a70edbfe0b837ccac2a55f7bcfe760e9c1566fb0c6e4abc1d30
---

# Phase 4 · Repair evidence and review

The [approved plan](001-plan-gate.md), [spec](notes/phase-4-spec.md) and [delegation](notes/phase-4-gate.md) apply to application revision e7c7a5af63f43145ba0fb8eb01982973560ab5dc. See the [measurements](evidence/phase-4/repair/results.md), [source and verification hashes](evidence/phase-4/repair/verification.json), [small ledger](evidence/phase-4/repair/small.json) and [large ledger](evidence/phase-4/repair/large.json).

## Scope and decision

This repair grouped compatible native queries and changed supervision of isolated interpreters. The old 1.30.1 and 1.5.5 pair missed the end-to-end deadline. The owner separately authorized a formatting-only edit after the measured turns. The check of identical syntax trees and the reruns are recorded in the repair evidence. Phase 5 retained that environment separately and tested the updated pair. The independent review covers the cumulative repair, while the checks below describe this historical revision.

## Review and implementation

The owner authorized an independent GLM-5.4 [review](notes/reviews/phase-4-r1/review.md) and a separate close panel. The reviewer received the cumulative implementation diff from f59634ca237da46306cc9759f716f8a2a2360000 to 99cc06a52b036135aefd1a0144b96adb84858bc6, source, tests, specs and results summaries. The [findings ledger](notes/reviews/phase-4-r1/FINDINGS.md) records the disposition. The single opinion contributes no vote to the close panel. The archived diff decompresses to the exact reviewed patch.

The completed implementation turns in this phase's final ledger recorded 41, 17, 28 observations, with zero reported trace issues for those turns. The supervisor regenerated inventories and ran staged checks manually. Tests ran on beast-3. The owner allowed only the byte-identical 116-finding Ruff baseline. The focused selections overlap. No publication or registration decision follows.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `f59634ca237da46306cc9759f716f8a2a2360000` and the measured application revision was `e7c7a5af63f43145ba0fb8eb01982973560ab5dc`. The original and applicable spec digest was `82db046546f3513c25fa5f5977f8837b788e21e432334b95a0110df8d4b38007`. The ruling digest was `d93ff759470fac0ceaa1adb504a354d5482f432cfeb5dcc269cdf58e3e206fbc`. [Paths and counts](evidence/phase-4/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 336 | 0.34 |
| tests | 80–900 | 270 | 0.30 |
| fixtures | 0–180 | 53 | 0.29 |
| generated | 0–180 | 13 | 0.07 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    19 passed, 73 deselected in 47.02s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    1 passed in 4.39s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    172 passed, 73 deselected in 10.13s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.31s
    exit 0

    $ uv run python scripts/test_affected.py
    591 passed, 20 deselected in 125.96s (0:02:05)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 224.78s (0:03:44)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 122 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base f59634ca237da46306cc9759f716f8a2a2360000 --strict
    changed against f59634ca237da46306cc9759f716f8a2a2360000 (f59634c): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 69.22s (0:01:09)
    exit 0

## Open questions


The milestone maintainer retains integrated parity and private registration under #443. Reconcile the phase evidence and reviewer dispositions before the separate close decision.
