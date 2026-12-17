---
milestone: pyrel-derivations
station: phase-5
scope: phase-5
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "21 passed, 82 deselected in 30.69s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 2.66s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "181 passed, 75 deselected in 7.66s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 6.49s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "600 passed, 22 deselected in 87.38s (0:01:27)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 176.28s (0:02:56)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 129 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base ab695d332ae0f57e668d8db707d2c45f41e10779 --strict"
    exit: 0
    output: "changed against ab695d332ae0f57e668d8db707d2c45f41e10779 (ab695d3): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 60.45s (0:01:00)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: c27de8f3bb762602f612c6a6ead1ce5a86ce31402533ca3319ea42d61a72eee5
  - path: dev/components/modules/_root.md
    sha256: 85ef8507e47f0ef513f7ca3022cb2e6c4fd931260bfddc77ec27a319d187312c
  - path: docs/reference/pyrel-derivations.md
    sha256: 0c60b45cdb647610945cbeebd397af7f0a00736c0d39e63a4e54b84b317f02a7
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: 8c2314539ff0c9aaaac57bfb99f525f6c88c94dd1170590923e8ef65a6c70a95
  - path: src/gnd/derivation_backend_pyrel_worker.py
    sha256: 0f53736ada28674ada57351350e4a696569e24f1addf96acf9fd211f26043df1
  - path: tests/fixtures/derivation_backends/pyrel/phase-5/dynamic-query-successor.json
    sha256: 49bdf86ec7fe6f50464bd0b55cbf689a2a94f2a6518ac4c4d5e98e9c0c08b2f4
  - path: tests/support/pyrel_application_successors.py
    sha256: 07c3d961e013f45c4a473857ee6857145b634973ef051d67bae707947bf79c7c
  - path: tests/test_pyrel_derivations.py
    sha256: 8add58b8a20db0a7f4174864583a1d30d226faebe8891f7d0c2fb7c8893ba325
  - path: tools/measure_pyrel_derivations.py
    sha256: 27991141254e0fa67800a7e7752a72ad3d9418f6d812d755b49a13341813b347
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-5-gate.md
    sha256: 99e686ce66ac72005ec1741c9e4d942521f4a32b7e4ed7c46f79a2b7abcd73fa
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-5-spec.md
    sha256: 44f7ae423a6fee099368a2adb5fece259560c0ae665f86e2c2adf6a15be30bca
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/additional.txt
    sha256: fb14ee482114942ce26a2861c7373085f1847ee71a7fb050f181a94d670d9c6b
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/affected.txt
    sha256: c3debc0386bbccc4502c72bf69a03e309e7053cea4728a2408ae7991af1c7947
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/base.txt
    sha256: b7369bb4729dd316fda234ec1271fb1f45f863a48c95047c83860a0c3a7af7fe
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/catalog.txt
    sha256: 81c46c7f0a2eaec764fb23ebb7cec237f316211f964f5267e272578559b7fbf3
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/consumers.txt
    sha256: ad5a038cf8725fc37126b264fbac7a92dd69a48d6d11c5a503933e54898b455b
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/cost.json
    sha256: 779c9ed59b25699f1605e3985ee4c53f00559069fd9a24e5070100bb5c16b7db
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/direct.txt
    sha256: 3220d39370b0d31e4f9960b7a2346e26166e126c8efb5828ce4464808cf67f6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/guards.txt
    sha256: 0c2228c296fd5ab3afaf7e5218e2d5b4e7990f1fed98c976134c3585b5e0b9e6
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/measurement.txt
    sha256: abaa02d0af59522a94e9c68fee16185fc153819a4e925dadd8dd376c844cde3d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/native.txt
    sha256: 3cf1b1f8bcb055a94951da0bf127b55d9f1535e6648b98f5cfbd56d5344c0113
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/large.json
    sha256: c7b4d94fff0324842eb5596f6e4868c86f6a833a3a288ef6bfb8ae2f9b4baa29
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/results.md
    sha256: 4826d75ca9f8aca9a116de8c8b78d41229fe5d8fa1887483f358cd32be098c7d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/small.json
    sha256: 6e5c9d9eb6ed7a5497217ef6bb8d0fa9a629c990001e7e8df438b2d9f7d0031d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/repair/verification.json
    sha256: 39202175539a3a829b717a4068270c8bd363c8a1192a688f357cb0327999322b
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-5/verification.json
    sha256: d7b34e23d8835fb99d9995b0c52d04260a804a018d2119a743373fb663b3fd06
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/BRIEF.md
    sha256: 3160e018a278625a3e14f222cc1e2b8175d15d375a4cc8db2d842773e8dd10df
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/FINDINGS.md
    sha256: 378df9920fb59d76a5e638dd81b455c66fba9d4f09a4469ffb8ddd023e105df1
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/brief.json
    sha256: ec41f6d1d0284d42c86f8727cd7f02d5bf8f03c5916f51ae6377e454853db532
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/diff.patch.gz
    sha256: a25a1cb59f0038f4c56a513225c80d6e76f8aea7058517cf1b48e7a23be988fd
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/review.md
    sha256: 0c8f44e23c7bfc75b143d5c95aaf08498fc43b2b6246068a466ea9b85581c6f6
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-5-r1/run.json
    sha256: 8de42b908b0c48bbcd3cfed64e55187b18b4533918c5a05953d84c194ededc8c
---

# Phase 5 · Repair evidence and review

The [approved plan](001-plan-gate.md), [spec](notes/phase-5-spec.md) and [delegation](notes/phase-5-gate.md) apply to application revision 678877167af469257f71a3b3954daddf9213f98e. See the [measurements](evidence/phase-5/repair/results.md), [source and verification hashes](evidence/phase-5/repair/verification.json), [small ledger](evidence/phase-5/repair/small.json) and [large ledger](evidence/phase-5/repair/large.json).

## Scope and decision

The isolated derivation interpreter uses PyRel 2.5.0 with DuckDB 1.5.6. Both versions are checked and the historical tutorial interpreter stays separate. The compiler uses strict JSON for tagged models and retains bounded exporter parsing for YAML. The two earlier completed turns recorded 15 and 10 observations. An interrupted write was rejected before the candidate changed. A fresh authorized qualification and one measured turn supplied the reader change. The gap remains in the prior ledger.

The first large attempt exceeded five seconds. All final comparable attempts met the timing target. At each scale 168 of 200 questions matched Python, with 30 unsupported and two resource refusals. The comparison does not establish acceleration or blanket qualification. Reuse of the checked reader preserves duplicate and numeric restrictions. The operation compiler suggested by component search handles a different model operation. The generated dynamic inventory counts one type annotation without changing direct query counts.

## Review and implementation

The owner authorized an independent GLM-5.4 [review](notes/reviews/phase-5-r1/review.md) and a separate close panel. The reviewer received the cumulative implementation diff from ab695d332ae0f57e668d8db707d2c45f41e10779 to 99cc06a52b036135aefd1a0144b96adb84858bc6, source, tests, specs and results summaries. The [findings ledger](notes/reviews/phase-5-r1/FINDINGS.md) records the disposition. The single opinion contributes no vote to the close panel. The archived diff decompresses to the exact reviewed patch.

The completed implementation turns in this phase's final ledger recorded 10 observations, with zero reported trace issues for those turns. The supervisor regenerated inventories and ran staged checks manually. Tests ran on beast-3. The owner allowed only the byte-identical 116-finding Ruff baseline. The focused selections overlap. No publication or registration decision follows.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `ab695d332ae0f57e668d8db707d2c45f41e10779` and the measured application revision was `678877167af469257f71a3b3954daddf9213f98e`. The original and applicable spec digest was `44f7ae423a6fee099368a2adb5fece259560c0ae665f86e2c2adf6a15be30bca`. The ruling digest was `99e686ce66ac72005ec1741c9e4d942521f4a32b7e4ed7c46f79a2b7abcd73fa`. [Paths and counts](evidence/phase-5/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 74 | 0.07 |
| tests | 80–900 | 185 | 0.21 |
| fixtures | 0–180 | 17 | 0.09 |
| generated | 0–180 | 9 | 0.05 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    21 passed, 82 deselected in 30.69s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    1 passed in 2.66s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    181 passed, 75 deselected in 7.66s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 6.49s
    exit 0

    $ uv run python scripts/test_affected.py
    600 passed, 22 deselected in 87.38s (0:01:27)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 176.28s (0:02:56)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 129 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base ab695d332ae0f57e668d8db707d2c45f41e10779 --strict
    changed against ab695d332ae0f57e668d8db707d2c45f41e10779 (ab695d3): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 60.45s (0:01:00)
    exit 0

## Open questions


The milestone maintainer retains integrated parity and private registration under #443. Reconcile the phase evidence and reviewer dispositions before the separate close decision.
