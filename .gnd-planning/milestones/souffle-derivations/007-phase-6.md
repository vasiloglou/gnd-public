---
milestone: souffle-derivations
station: phase-6
scope: phase-6
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-18
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "15 passed, 60 deselected in 12.60s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 3.15s"
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "121 passed, 74 deselected in 40.98s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 6.27s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "611 passed, 75 deselected in 91.31s (0:01:31)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 177.48s (0:02:57)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 252 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 7c7de0e904fcc38c69c61fbe5099311ab2a4305e --strict"
    exit: 0
    output: "changed against 7c7de0e904fcc38c69c61fbe5099311ab2a4305e (7c7de0e): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 58.10s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: f4de3e146631f8aa08dbd68f96d3b3555e043a832c787da6f2dfb73ac213a093
  - path: dev/components/graph.md
    sha256: fa53f17a053111de56b383f1bace292a64f6948dd89403f123aa2e407978fb5e
  - path: dev/components/modules/_root.md
    sha256: 4671953b4bcdfb042af1fe00f12f605b6ee06a539163603cfaa03dfcd93b4dcf
  - path: dev/components/modules/export.md
    sha256: 30c2dd886d49ed2c6adf9317e9063cc96edc855b7603dd8a3bff99114c395fc6
  - path: docs/reference/souffle-derivations.md
    sha256: 9cb0db21265ced295bbbf94c032200b17ce4215909e325f7a2a044051a35e508
  - path: src/gnd/derivation_backend_souffle.py
    sha256: a0a1c9ed385ed9b13c340c9789f7e5449102810037c70fecd02ea7f194d18457
  - path: src/gnd/derivation_backend_souffle_projection.py
    sha256: 78ca4b40c21027e8918034eb2e6d73788528b0b16c987ec54cb0271d6f1a9b26
  - path: src/gnd/export/souffle.py
    sha256: a44716c6e7e9e4a2438c385123d7540d984a4b0ddb0ce41b089b40b3cf4c33c7
  - path: src/gnd/export/souffle_integer.py
    sha256: 86521ab1ba1f0f6fe5971a449229506dd17b23574c42d3be2106eb7446c7a07b
  - path: tests/fixtures/derivation_backends/souffle/phase-6/dynamic-query-successor.json
    sha256: 6e2aaf0b582f7fa4029f2a3ec1a294c8b7f9f5249801fda52f9cbb61d6a8077e
  - path: tests/support/pyrel_application_successors.py
    sha256: c56ddb9cf3a8d62e6f7f9b6242558d08ca0ce023dbdf35715af31a2953aafbcf
  - path: tests/test_souffle_derivations.py
    sha256: 04919aef938f1c2f036ffc17a67bb7c77b0e6d2db61dd6dd97deeb5dad9d910c
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-6-gate.md
    sha256: c3aad1744c9e669fcd66cc5abfb727d27b8eafd58921a6f31d16fd411ea0d055
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-6-spec.md
    sha256: 9cf628b18591a93d525008fa46b2729491757dba93228c74bcf0ebf1d258c513
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/additional.txt
    sha256: 43dfc22b89c6a93a5d83bac9c9c9d1edecd80ed81a0a8ab449800f9b71e59464
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/affected.txt
    sha256: d924f743792600a0befcad318496b4596a13aadee4ef52058c7d0ba44bb8f996
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/base.txt
    sha256: 1636742ba8445f5172df6051baf6fee42eeff4b19a3b855bca26d3a0cb105c98
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/catalog.txt
    sha256: fd96b348e77747f66635344c44dc1460051fa10792c9a706dae060eaeb43ce71
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/consumers.txt
    sha256: 70b2152cab322955f85a5a57fc0cdf98e687d22c2e3176cf58fc6a90fe954abe
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/cost.json
    sha256: bbaa49a2145e6b1d44198b3555cf692c830faab861069972a33db870fd7bfdf0
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/direct.txt
    sha256: 0e25d3fe90a643dc05913f2fbe4b80ac6f3b9dc1aff75eb4743d194f208d14f4
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/guards.txt
    sha256: effa7c00f29c3ee68aebc32a2fd2e7573bc01024216005bec0463179c3ccee92
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/measurement.txt
    sha256: ffe943379f14a9ac88be327f365d8b2089191be01f1cd3033a27e9eacb4c28d2
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/native.txt
    sha256: 6ccb833b9af7fa28fd60286474dd27459081527bacf5c987fb18615504aafa51
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/large.json
    sha256: e342c9b826972ddd9bb9ff2761d88f446dc517ffd4690439dc8e2bcc50a8c3b7
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/results.md
    sha256: e11a297cdb3c79eeb622fdafc9cb0613d5106f8c4f623834645223a88cfbd0e9
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/small.json
    sha256: 91977457f830a9f2fd37ff3a2d3c3aec9f2a70d38a6338fa2c88edcc3085b58d
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/verification.json
    sha256: af54e300d37b663cb47adc309bd9420b8b1b098ca191f6a8eef3d13c2926a781
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-6/verification.json
    sha256: 22b909aa84ec14e7030fc2ef6a1424cf3be87c13a65be6660b9513896e84cd44
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/BRIEF.md
    sha256: a2d20adab86e573520d9f73be9dd7b6ed43a4246b4b4b1d1bb2d7390b8dc18f0
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/FINDINGS.md
    sha256: 4282393740eb9577f22fb4ff7db9379429ce4a5497c9cb23a82d6bf991d0ebbf
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/brief.json
    sha256: 9ef420ead31adbd0dbdf55b06eae8894f87d2e99c6ea025b464a4863c13ddb1f
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/compile-budget-controls.txt
    sha256: a3b72269f256f1378ad8cc9d3544d4b026d3934fc913919ef520b66a704ca1cb
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/component-edge.txt
    sha256: 2300c8b5fc4d6e7d4a0bcd39b06e633a507d36b90c1405d33885e6d3987f5e30
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/diff.patch.gz
    sha256: f86e29b1f920b3341f9b9463494ac368fb187bf3ec0a434541dda8dd929963ad
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/review.md
    sha256: 658b3945cc7d761b72f647e402daaf6dd81947386d62e139d1b50b1038e8ee22
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/role-controls.txt
    sha256: 860047a32b281f9a49420f6770af5249643649d861b0c44ee96e80a171493e67
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/run.json
    sha256: 6243fc4e1f48b071c5855dc8528a4fcabc697bac427c3814fefaab0e55324c7b
---

# Phase 6 · Prove eligibility before work

The [plan](notes/souffle-derivations-plan.md), [spec](notes/phase-6-spec.md) and [gate](notes/phase-6-gate.md) govern application revision 4c40eb71ee7b0a4bc116a5afea69045a94fa43af. Accept this private repair under the owner's delegation. The [results](evidence/phase-6/repair/results.md) and [verification](evidence/phase-6/repair/verification.json) retain the two measured turns and final focused checks.

## Decision and refactoring review

Shared count and typed Integer filter checks precede estimated work. The projection validates source clause kinds. The original large unsupported operand now refuses unsupported-feature, and supported excessive work refuses resource-limit. Existing YAML reading, signed endpoints, and Boolean and overflow controls passed. Use the existing renderer and type analysis. The component suggestions were assessed and the exact dynamic-query inventory regenerated.

The earlier controller ledger stopped before dispatch. Five read-only inventory probes matched under 0.2.92, and the owner authorized a fresh measured recovery and the additional signed Integer correction. Completed turns recorded 19 and 12 observations. The supervisor kept the earlier failure history and regenerated inventories. Manual staged checks and only the identical 116 Ruff findings were allowed. Ownership remains advisory.

## Independent review

The independent GLM-5.4 [review](notes/reviews/phase-6-r1/review.md) from 7c7de0e904fcc38c69c61fbe5099311ab2a4305e through 4c40eb71ee7b0a4bc116a5afea69045a94fa43af requested changes. The required missing-edge finding is refuted by the complete component facts. The actual import is retained; the generated Markdown samples three edges per component relation. A private forged role and the compile-budget boundary were tested after review. The [ledger](notes/reviews/phase-6-r1/FINDINGS.md) records all dispositions. There is no unresolved blocking finding and the implementation bytes are unchanged after review.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `7c7de0e904fcc38c69c61fbe5099311ab2a4305e` and the measured application revision was `4c40eb71ee7b0a4bc116a5afea69045a94fa43af`. The original and applicable spec digest was `9cf628b18591a93d525008fa46b2729491757dba93228c74bcf0ebf1d258c513`. The ruling digest was `c3aad1744c9e669fcd66cc5abfb727d27b8eafd58921a6f31d16fd411ea0d055`. [Paths and counts](evidence/phase-6/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 103 | 0.10 |
| tests | 80–900 | 116 | 0.13 |
| fixtures | 0–180 | 53 | 0.29 |
| generated | 0–180 | 21 | 0.12 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 60 deselected in 12.60s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.15s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    121 passed, 74 deselected in 40.98s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 6.27s
    exit 0

    $ uv run python scripts/test_affected.py
    611 passed, 75 deselected in 91.31s (0:01:31)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 177.48s (0:02:57)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 252 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 7c7de0e904fcc38c69c61fbe5099311ab2a4305e --strict
    changed against 7c7de0e904fcc38c69c61fbe5099311ab2a4305e (7c7de0e): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 58.10s
    exit 0

## Open questions


Four valid independent close opinions remain required. The integration maintainer owns public registration, arbitrary private plan validation, shared supervisor and integrated parity under #443. Unsupported translations must raise a safe exception and stop the affected task.
