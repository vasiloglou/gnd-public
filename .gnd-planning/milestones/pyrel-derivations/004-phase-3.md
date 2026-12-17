---
milestone: pyrel-derivations
station: phase-3
scope: phase-3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "16 passed, 65 deselected in 42.01s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 4.60s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "164 passed, 70 deselected in 7.03s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 11.43s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "583 passed, 17 deselected in 163.86s (0:02:43)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 307.18s (0:05:07)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 115 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base abff120d50c24674b75c4f5d5eff228cfd5fcc1a --strict"
    exit: 0
    output: "changed against abff120d50c24674b75c4f5d5eff228cfd5fcc1a (abff120): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 111.42s (0:01:51)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: c27de8f3bb762602f612c6a6ead1ce5a86ce31402533ca3319ea42d61a72eee5
  - path: dev/components/modules/_root.md
    sha256: 85ef8507e47f0ef513f7ca3022cb2e6c4fd931260bfddc77ec27a319d187312c
  - path: dev/components/modules/tools.md
    sha256: f1baee08fc1b7e946de216e4eb0a2bb189dc1f337dce6ef3854a9f1b422f2460
  - path: docs/reference/pyrel-derivations.md
    sha256: 0c60b45cdb647610945cbeebd397af7f0a00736c0d39e63a4e54b84b317f02a7
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: 8c2314539ff0c9aaaac57bfb99f525f6c88c94dd1170590923e8ef65a6c70a95
  - path: src/gnd/derivation_backend_pyrel_worker.py
    sha256: 0f53736ada28674ada57351350e4a696569e24f1addf96acf9fd211f26043df1
  - path: tests/fixtures/derivation_backends/pyrel/phase-3/dynamic-query-successor.json
    sha256: 935e0766762488d6c4aa587282dd405af851b989169f3b04adaf234294d03020
  - path: tests/support/pyrel_application_successors.py
    sha256: 07c3d961e013f45c4a473857ee6857145b634973ef051d67bae707947bf79c7c
  - path: tests/test_pyrel_derivations.py
    sha256: 8add58b8a20db0a7f4174864583a1d30d226faebe8891f7d0c2fb7c8893ba325
  - path: tools/measure_pyrel_derivations.py
    sha256: 27991141254e0fa67800a7e7752a72ad3d9418f6d812d755b49a13341813b347
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-3-gate.md
    sha256: 24c9b1825ec7e873219da1314d745d0028c67805ba267e7115c315323630a1e3
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-3-spec.md
    sha256: a23dd3a1b2b48dc635c45774e11c678b3eb756c0f78da73918849cbe43d17aae
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/additional.txt
    sha256: 6ffaf26a9a5d0e911d6dd5f41bb50c9683319b29cd9ef646118c57dbeb4af797
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/affected.txt
    sha256: cba45634f9dbc4bc5c55c884e3c70563368b8de9962b35700141b0f88d8f73b8
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/base.txt
    sha256: a5765389bf9116b979311454249216639555cf1c71d1394c2ee8ea58a9e6550a
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/catalog.txt
    sha256: e570b87e001a8d82970edd391d6f4212a5e763bbe4f0225f21511c2c593dce66
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/consumers.txt
    sha256: f97691c05088c25631ada34fcdc6fe99c3b59717371b2f5c361ee999db837b0a
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/cost.json
    sha256: 8fdc3ef68198bd0a21fe0f8fdc5f58c54513e8c813b9fcfcbe0098127a2d3689
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/direct.txt
    sha256: 09d5aa0a2fef30c21b034691d7d5a4d87c85adee7f5320bb8452a00d6e524330
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/guards.txt
    sha256: 27b78245dd2aa6cfdfac82a89960cfd251304d1e5c63a0b6abaef261e5b167c9
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/measurement.txt
    sha256: a4a1d212cb0a733bde4e737ba63efdac8c245732cff9459f1baa3a9cc0002947
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/native.txt
    sha256: eaa221c6b789c7494531ce94e130235545d3873be17c60ca6c8ddf5406c36553
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/large.json
    sha256: d31c9c3135f4dfdf37f4c7a953aa66474b4a78ba780525bf84b9535188372046
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/results.md
    sha256: ca77768beba247f42fa032484dbd6e0795b5eec2bb88611bf7a74c17f8d8385d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/small.json
    sha256: 384149e32a7af26d4568bd3730e8f4eafdc5820c9f0081a8d123aa1c0080a4d0
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/repair/verification.json
    sha256: 52be1f902d4701bcac88798b7d2f76a32b2528f2819cc34944f18768ec4da5cc
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-3/verification.json
    sha256: b57fb6753185f89c87cda9df17e54ecb461821bcfeb3ba321db316f6ad558cd2
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/BRIEF.md
    sha256: d424e4ab5d8054bf9762f78e64517a4991d16092d21a2789425e291017c08d19
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/FINDINGS.md
    sha256: c1fa6e1f94ae825e53a3418554419b96370ba73e17ff79d0bb8494589263cf36
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/brief.json
    sha256: 71a6ad0fadf27c24fc2faca17dad30317f6e1ff8df0ce0989476b5f42f5de251
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/diff.patch.gz
    sha256: 7ccbaa30e5721ae5eab84eb671cf49e1fcdda68fb330b3e056d107ab1894eca6
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/review.md
    sha256: 7dc972045babff02221fba7edc5a352c829ce4fb93abec3d9abf0bde461f64b9
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-3-r1/run.json
    sha256: a4d68f0b6c2d82d6320d524176219333f28a9e88c4f37e1f7111d9369f91282e
---

# Phase 3 · Repair evidence and review

The [approved plan](001-plan-gate.md), [spec](notes/phase-3-spec.md) and [delegation](notes/phase-3-gate.md) apply to application revision 97224f2ded2fdd8bdc3cd964d6a74719433ac8ed. See the [measurements](evidence/phase-3/repair/results.md), [source and verification hashes](evidence/phase-3/repair/verification.json), [small ledger](evidence/phase-3/repair/small.json) and [large ledger](evidence/phase-3/repair/large.json).

## Scope and decision

This historical repair established the distinct grouping control, aligned recursive preflight with supported execution, and measured comparable fresh batches before coverage. Both timing drivers exited 1. The timing target remained open for phases 4 and 5. The focused checks below belong to this phase. Its independent review assesses the cumulative repair on the latest source. No later reviewer opinion is attributed to the old bytes.

## Review and implementation

The owner authorized an independent GLM-5.4 [review](notes/reviews/phase-3-r1/review.md) and a separate close panel. The reviewer received the cumulative implementation diff from abff120d50c24674b75c4f5d5eff228cfd5fcc1a to 99cc06a52b036135aefd1a0144b96adb84858bc6, source, tests, specs and results summaries. The [findings ledger](notes/reviews/phase-3-r1/FINDINGS.md) records the disposition. The single opinion contributes no vote to the close panel. The archived diff decompresses to the exact reviewed patch.

The completed implementation turns in this phase's final ledger recorded 33, 52, 16 observations, with zero reported trace issues for those turns. The supervisor regenerated inventories and ran staged checks manually. Tests ran on beast-3. The owner allowed only the byte-identical 116-finding Ruff baseline. The focused selections overlap. No publication or registration decision follows.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `abff120d50c24674b75c4f5d5eff228cfd5fcc1a` and the measured application revision was `97224f2ded2fdd8bdc3cd964d6a74719433ac8ed`. The original and applicable spec digest was `a23dd3a1b2b48dc635c45774e11c678b3eb756c0f78da73918849cbe43d17aae`. The ruling digest was `24c9b1825ec7e873219da1314d745d0028c67805ba267e7115c315323630a1e3`. [Paths and counts](evidence/phase-3/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 474 | 0.47 |
| tests | 80–900 | 318 | 0.35 |
| fixtures | 0–180 | 36 | 0.20 |
| generated | 0–180 | 16 | 0.09 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    16 passed, 65 deselected in 42.01s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    1 passed in 4.60s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    164 passed, 70 deselected in 7.03s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.43s
    exit 0

    $ uv run python scripts/test_affected.py
    583 passed, 17 deselected in 163.86s (0:02:43)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 307.18s (0:05:07)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 115 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base abff120d50c24674b75c4f5d5eff228cfd5fcc1a --strict
    changed against abff120d50c24674b75c4f5d5eff228cfd5fcc1a (abff120): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 111.42s (0:01:51)
    exit 0

## Open questions


The milestone maintainer retains integrated parity and private registration under #443. Reconcile the phase evidence and reviewer dispositions before the separate close decision.
