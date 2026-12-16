---
milestone: prepared-derivations
station: phase-3
scope: phase-3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short"
    exit: 0
    output: "178 passed in 17.03s"
  - command: "uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "184 passed in 51.78s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "858 passed in 116.06s (0:01:56)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 173.58s (0:02:53)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6e27ec): 89 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 44ff7197 --strict"
    exit: 0
    output: "changed against 44ff7197 (44ff719): 20 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_v70_phase4_fixpoint.py tests/test_v70_phase4_runtime.py tests/test_v70_phase3_opaque.py tests/test_v70_phase3_redaction.py tests/test_incremental_extensions_review.py tests/test_m3_extension_preparation.py tests/test_derivation_rule.py tests/test_exact_numeric_aggregates_phase1.py --tb=short"
    exit: 0
    output: "231 passed in 5.68s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 0581d589cef80acf477278f98162187fca4296428a0d2dfecfc63d96feb9da4d
  - path: dev/components/modules/_root.md
    sha256: c3920d9d759fd630ed36cd1d597382f87c18292157237f46d365c69bd6898864
  - path: docs/reference/python-api.md
    sha256: 35f8d70656f6a70536b011e7d01815c4a6c0e821e0a52c4c61dc06011925b5a5
  - path: src/gnd/extensions.py
    sha256: 3f855d3031989797e91484240da0b73d3f6dd9771caaf644f60b051f5a46ada7
  - path: src/gnd/prepared_derivations.py
    sha256: df68662e32006d8931891dff1c010a3bfd81fecee04c8550180bcd9a90ac7b23
  - path: tests/fixtures/prepared_derivations/phase-3/dynamic-query-successor.json
    sha256: 66483a3340544c2e88598e3fbef54118ad9246a053e7af591fc6bb90daf8ca37
  - path: tests/support/pyrel_application_successors.py
    sha256: 121f60dc19dc559317711fa23841b3bd5bf894537baf25b053223b4599d69beb
  - path: tests/test_prepared_derivations.py
    sha256: 5e0e0917780940af7d42ea9b6ab53c018f3657edad0c4453f364c1510df38148
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-3-gate.md
    sha256: 8d910de1dd39dd84584b7760bc7ed22db4dba9a7a9c1db520b887fa5ae627600
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-3-spec.md
    sha256: e08eba5b028e2cf572aed408761769499b8bbe31205b916c188e611a6f95c32d
  - path: .gnd-planning/milestones/prepared-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/additional.txt
    sha256: 8d8c4603d618bb6531b6bea510bd2f21718738c3af89ad5c71864e95f60055b5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/affected.txt
    sha256: c8eccfa5b5e4008c080e0d7095bb33509aaed51c355120b4fa6c2065dce99756
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/base.txt
    sha256: ba7f53f0bf6f63434c361f5ac292311ea6db48788c0655851cbbeea0dab94771
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/baseline.txt
    sha256: 7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/catalog.txt
    sha256: b5ecefa6bbda75fa645d0408548ab02d476a8f558e84651b5affbbf6d0efbce0
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/consumers.txt
    sha256: 65e66b6654c646abf3354e061e45b1e393943dd04b2b301674a7366788b862e9
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/cost.json
    sha256: 7669298c1bffad8c9af58a118a9e85bcbcdf3e4de91e4c7f59ac480693518a1a
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/direct.txt
    sha256: be029561b0c0e62033bb0239c846bd3b1a61c9e9e5494b37c40f34c77d803ca4
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/domain-refusal.txt
    sha256: 0b942275014c653a9b7ed075900729186e6fcf670cce3f3de28d9f9402a75219
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/guards.txt
    sha256: 958cc7ef2c55afaa0249646ba73fb029bccdf32fa54bd7fffbbeb48b7c2d86b2
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-3/verification.json
    sha256: c18190ab6e27426b6bc5919f73799b5b67cbf7b181d5d22b99de930b681d19db
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-3-refactoring.md
    sha256: 3e112a8a1236d15e23db814477d196541b28775e60f4f728f8b4bdd4200a21d3
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-3-domain.md
    sha256: 25d8049099e950f25abee950b65b56dc39f55638d7982a372f35cf54389abf8e
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/BRIEF.md
    sha256: 39cf7b508a230a2a908f410d22dc506474ad51386bb3a1ae2f5951f8c9d02b41
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/FINDINGS.md
    sha256: 0c7eece8983e27f2d93bb41d6ee1e24145e325c06ba85251727e8115c1490bdc
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/brief.json
    sha256: 2690952c386fb5efb5a26abf88de234e4594fbe4a0b61b8257bf0baa5dbc09b7
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/diff.patch.gz
    sha256: 0cc4b2a1f80694797e75ee24483824e62dfee66932a89644cbd3c5cee5ca79cc
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/review.md
    sha256: ea1cd3805c789810597d7fd33ff6a0c8abb28b37264e95723fbb461e065c42ec
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-3-r1/run.json
    sha256: 7a95ac61d8ae4ab794b9de4e5321f615cd1706cd7ea018da8927eaa5cc9eae34
---

# C3 · Selective evaluation

The final direct and affected commands exited 0. Repository Ruff exited 1, byte-identical to the owner-approved baseline reproduced on a separate detached checkout at 44ff7197.

## What shipped

Store dependencies with the snapshot. Traverse the union iteratively, select complete reachable components and pass their typed inputs and head set to the ordinary, exact or stratified calculator. Keep global dispatch. Gather opaque sources before dropping claimed rows. In the version 2 claim case the affected head is unavailable with opaque-value and the independent sibling still returns its complete rows. This resolves C3-opaque.

The first test run against the earlier implementation gave `5 failed, 79 passed in 1.45s`. The first candidate returned `1 failed, 177 passed in 3.44s` on the direct selection. A single instrumentation error affected both this and the impact selector.

## Review and measured criteria

The [independent Kimi review](notes/reviews/phase-3-r1/review.md) requested a change to the visit counter. [PD3-01](notes/reviews/phase-3-r1/FINDINGS.md) reproduced with five full visits plus one selected visit. Resetting the counter after the reference isolates the single in_mod execution. Both results carried term:mod-zero. The diamond executes its shared prerequisite once per batch, omits the unrelated 200-row input and includes the alternative c. Removing the extra edge loses c. Restoring the metadata restores equality. Covered negative, domain and recursive queries retained their expected rows. The duplicate asserted a remains in the base. A globally exact model still invokes exact calculation when the selected head is ordinary.

Decompress diff.patch.gz in the round folder to verify the original review packet. The later test corrections and generated catalog received local checks without another external opinion. Measured implementation and repair checks reported 42 and 19 usage observations and no trace issues. Readiness exited 1. The owner granted the phase-3 exception with manual staged checks. Reachability was disabled.

## Gate output (verbatim)

See the [verification ledger](evidence/phase-3/verification.json), logs beside it and [Ruff](evidence/ruff-baseline.txt).

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short
    178 passed in 17.03s
    exit 0

    $ uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short
    184 passed in 51.78s
    exit 0

    $ uv run python scripts/test_affected.py
    858 passed in 116.06s (0:01:56)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 173.58s (0:02:53)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6e27ec): 89 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 44ff7197 --strict
    changed against 44ff7197 (44ff719): 20 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_v70_phase4_fixpoint.py tests/test_v70_phase4_runtime.py tests/test_v70_phase3_opaque.py tests/test_v70_phase3_redaction.py tests/test_incremental_extensions_review.py tests/test_m3_extension_preparation.py tests/test_derivation_rule.py tests/test_exact_numeric_aggregates_phase1.py --tb=short
    231 passed in 5.68s
    exit 0

## Refactoring review

[Recorded decisions](notes/phase-3-refactoring.md). Shared source detection preserves the full dispatch treatment of claimed opaque data. Ordinary selection reuses existing strata.

## Added lines

The base was `94c19632aa01729979fe111a124964f869e40a08` and the tested candidate was `8615eba2c78660fdc9684f6f74bcc39bbebbfb41`. The original and applicable spec digest was `e08eba5b028e2cf572aed408761769499b8bbe31205b916c188e611a6f95c32d`. The ruling digest was `8d910de1dd39dd84584b7760bc7ed22db4dba9a7a9c1db520b887fa5ae627600`. [Paths and counts](evidence/phase-3/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 70–240 | 52 | 0.22 |
| tests | 250–530 | 286 | 0.54 |
| fixtures | 15–170 | 35 | 0.21 |
| generated | 0–120 | 11 | 0.09 |

## Refuted premises

[Domain amendment](notes/phase-3-domain.md). Model admission rejected the proposed derived aggregate domain. The [refusal](evidence/phase-3/domain-refusal.txt) occurred before execution. Retain the asserted catalogue and the original zero and two expected counts.

## Boundary

Global validation, metadata walks and dispatch selection remain. No cache of answers across calls, general performance improvement, production timing or downstream result is established. Body counts cover the named examples. Additional native backends remain outside this milestone.

## Open questions

- C4 must compare all answers at both fixed scales and report the separate 20-question timing.
