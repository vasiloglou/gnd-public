---
milestone: pyrel-derivations
station: phase-6
scope: phase-6
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "24 passed, 102 deselected in 33.12s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 2.52s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "201 passed, 78 deselected in 9.51s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 6.31s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "620 passed, 25 deselected in 83.03s (0:01:23)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 161.37s (0:02:41)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 209 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 01fbebf1ba797419d70ecb37183062af57f7ced2 --strict"
    exit: 0
    output: "changed against 01fbebf1ba797419d70ecb37183062af57f7ced2 (01fbebf): 14 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 53.59s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 7bb47ce8dc9133f7f2c01072185b02d8867ddd3dd7a54b9ef5506b987c2acad2
  - path: dev/components/modules/_root.md
    sha256: 0450bc57daa479c36e8f75fee2a12d923c090b8975aadf9199db3a49c864b4e6
  - path: dev/components/modules/tools.md
    sha256: d2ba49ed51df0056585add762d9af716b82355a1f576fa391e5d5284d8b087cf
  - path: docs/reference/pyrel-derivations.md
    sha256: aefed2f859d4366b90c62e0dda795bc44bb29ea25b9cf7b0d105bd6407c3563f
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: b1bf56933fb5ffe0db1b5f207a05e8bae4dee955e97563847db4e18104a6c82a
  - path: tests/fixtures/derivation_backends/pyrel/phase-6/dynamic-query-successor.json
    sha256: a8044d0bad516bf22bbc35a663ab41133958989c14c5e327316064c950a209cf
  - path: tests/support/pyrel_application_successors.py
    sha256: 743f1eaa69d773a6eba3b8a8e2a91c49f2079c3f8287576773bd6e982be69e55
  - path: tests/test_pyrel_derivations.py
    sha256: 6c2595721f2524c31bba39d923ea505dad43aff533ea9d09e65ce618d850de91
  - path: tools/measure_pyrel_derivations.py
    sha256: bb97954aa836f08deb5fe66d0d31d345f27e9006950e2e5f8b1ab6bf1b9c09e0
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 760d46e45fc2a1c88530b304c64a62a82d1e2b75ccb1343b9221414fcc87c219
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-6-gate.md
    sha256: ca7d83f146a5d4f95e7863a9900f303d04b98a7ddf97f62d5a506db5c94d63b5
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-6-spec.md
    sha256: df6e51c8d446a8fcd2e8b54016adb54e93a61697f8aa7686aaee607e4524d3c7
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/additional.txt
    sha256: 2dbe42cdfe131c2006a49e5df5f7682962f72b59f7db68f625442c1a34965e30
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/affected.txt
    sha256: 534d09c1253edc65a369c786c575ac3364d3d9d7453f315f447b1b9bebaca349
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/base.txt
    sha256: 0ac26bec07723b47499a6f6ccbdf9f6cccce4b7e0da328cac6e45eca45621f5d
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/catalog.txt
    sha256: 8204ce3a006c0eb454440735fe44cb52c910074f956c076866a7eebbc18125ce
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/consumers.txt
    sha256: 158d773240aae9292d2f16e44f83c854cd13b91a3c14041d21635915baaf2e11
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/cost.json
    sha256: 54bde46ab19c326ce1e24bd303a78b680a108f51407d00cc6f7e8b8fa80dc0a7
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/direct.txt
    sha256: df6aed8798abe1bc4518f28ee309d2ac8bb62ceb7de8b4c00f0bc68c36629bee
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/guards.txt
    sha256: 0d4ded1c1edb505abcaf04053948d82958f5884dbe500f65472c93a290ecaa2b
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/measurement.txt
    sha256: c1c7312ff886231de6e9e22ee95ff998247078501b6632912db3c8720ee2ae4e
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/native.txt
    sha256: 68e31bd386bcf20f40d5998b1919d1908c12f76b6f8c8d720848e5f471659810
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/large.json
    sha256: 11ea4988c86a17170607bbacce5125b50e839ef6cdd058f0ae835eaab1b9021c
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/results.md
    sha256: b7a97469ae91a6992668b880054f58cbd5c79aab83fd83467aea1a854a4821bd
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/small.json
    sha256: 3b76ffb909af760a84b2940a43bef1cacdbc42cd0eafbc2b6dba6ab39d4afadb
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/verification.json
    sha256: 475eca9e30088eb78a77bb874c079ffd4027ddbfe76c95a727d8d31e92ea6963
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/verification.json
    sha256: 5baccb557e8d5ec4b87e7f1ebd0bbc4482ef8fb3023f8a0e04293bce34f2b454
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/BRIEF.md
    sha256: db407e0c81cf4c45a80026aeb7af120bb600d55cb0107b235a4f6c3b74f736ad
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/FINDINGS.md
    sha256: 8c3c68268d2cc7e9bc221a4732c480f342aa412e198f865e31b2f03a1d97bf33
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/brief.json
    sha256: f8b418258ade9b8abbb3142254ba600d3d5bf271e5e19dc7baa4219932b95c36
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/diff.patch.gz
    sha256: 7785c6616149f422dd4c925344d6fe74c141016937885634b190eca15b791e1a
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/review.md
    sha256: 29f19e02d67930e11d182830451dc6ff2e99e0fec334c396efe9427863ebc14b
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/run.json
    sha256: a3c59ba0085168d0df5c52336fc5ad8430545f459c2498db30e99615e3b54e24
---

# Phase 6 · Asserted recursion and Integer intervals

The [amended plan](notes/pyrel-derivations-plan.md), [spec](notes/phase-6-spec.md) and [delegation](notes/phase-6-gate.md) apply to application revision bab717c8567d6601f8d00e573e11e21fb3bf2c91. The private interpreter uses relationalai 2.5.0 and DuckDB 1.5.6. The tutorial remains separate.

## Scope and decision

Accept the bounded repair under delegated authority. The compiler checks model metadata before charging recursive work. Empty signed intervals are refused conservatively even in plain joins. See [results](evidence/phase-6/repair/results.md) and [verification](evidence/phase-6/repair/verification.json). At each scale 168 synthetic cases matched, 30 domain counts were unsupported and two joins hit work limits. Only the 15 supported timing questions are covered. The first and subsequent measured batches met the deadline on this candidate. The earlier timing miss remains in the history.

## Independent review and refactoring

The owner authorized one GLM-5.4 [review](notes/reviews/phase-6-r1/review.md) from 01fbebf1ba797419d70ecb37183062af57f7ced2 to 02130b1d028f13b3d57a092d8c0f9821eba53f52. The reviewer approved based on static inspection. The [ledger](notes/reviews/phase-6-r1/FINDINGS.md) includes the supervisor's positive sibling case and disjoint interval probes. The archived patch decompresses to the exact reviewed bytes. The opinion is separate from the close panel.

Both measured implementation turns recorded 21 observations with no reported trace issues. The supervisor regenerated the dynamic inventory and component catalog, and ran manual staged checks. The existing compiler owns the proofs. The driver now supplies the same source declarations. No new dependency, registration or shared dispatch change. The previously approved 0.2.45 component workflow passed strict checks. Ownership is advisory. Focused beast-3 selections overlap. The owner allowed only the byte-identical 116 historical Ruff findings.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `01fbebf1ba797419d70ecb37183062af57f7ced2` and the measured application revision was `bab717c8567d6601f8d00e573e11e21fb3bf2c91`. The original and applicable spec digest was `df6e51c8d446a8fcd2e8b54016adb54e93a61697f8aa7686aaee607e4524d3c7`. The ruling digest was `ca7d83f146a5d4f95e7863a9900f303d04b98a7ddf97f62d5a506db5c94d63b5`. [Paths and counts](evidence/phase-6/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 32 | 0.03 |
| tests | 80–900 | 277 | 0.31 |
| fixtures | 0–180 | 47 | 0.26 |
| generated | 0–180 | 11 | 0.06 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    24 passed, 102 deselected in 33.12s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    1 passed in 2.52s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    201 passed, 78 deselected in 9.51s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 6.31s
    exit 0

    $ uv run python scripts/test_affected.py
    620 passed, 25 deselected in 83.03s (0:01:23)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 161.37s (0:02:41)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 209 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 01fbebf1ba797419d70ecb37183062af57f7ced2 --strict
    changed against 01fbebf1ba797419d70ecb37183062af57f7ced2 (01fbebf): 14 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 53.59s
    exit 0

## Open questions


The integration maintainer owns shared dispatch and registration under #443. Retain the timing limits and review the phase dispositions before close.
