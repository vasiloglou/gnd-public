---
milestone: souffle-derivations
station: phase-4
scope: phase-4
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "15 passed, 43 deselected in 13.57s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 3.39s"
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "104 passed, 74 deselected in 40.65s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 7.19s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "592 passed, 75 deselected in 92.51s (0:01:32)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 202.83s (0:03:22)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 141 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base bc455b603db27c455375b266fbe89ee2cb15f377 --strict"
    exit: 0
    output: "changed against bc455b603db27c455375b266fbe89ee2cb15f377 (bc455b6): 15 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short"
    exit: 0
    output: "238 passed, 60 deselected in 78.57s (0:01:18)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 52967824450b258d9508d9be817ba955da829b76d2eda98a65c710a0aa429af4
  - path: dev/components/modules/_root.md
    sha256: a1b297edbc282612605918d4f30d1c987fc9f2f69d395bf8722509bbd46d3d12
  - path: dev/components/modules/export.md
    sha256: b6abec424b7785eabde5085dc00c7ad2fb906cb5b03a4a33bb4b5e83ed7d4a06
  - path: dev/components/modules/tools.md
    sha256: 461d9c92e341f7619f1915b34370c2394364e01b5f0092d100a3b3f75a719f83
  - path: docs/reference/souffle-derivations.md
    sha256: d13e53fb52a1deab2514880247daef9101d9a75d91426f9e845296c1906553a0
  - path: src/gnd/derivation_backend_process.py
    sha256: edff5a38d3dd6f4ec1f5b049a0a2b8c200783318ff1ad4891ef6470d2e8bff26
  - path: src/gnd/derivation_backend_souffle.py
    sha256: 1b80f47a45fa9f9b94570341be62dca3dd4a94a3aef34c05259145da685952e2
  - path: src/gnd/derivation_backend_souffle_projection.py
    sha256: d3e14847004b458d94f5e44a89ce71c80a142654ccdd28a92d4968e02468cefc
  - path: src/gnd/export/souffle_runtime.py
    sha256: a78d93e01c111030c5073664079837384a5d5e63565ca83aa15a6cf56364ed8f
  - path: tests/fixtures/derivation_backends/souffle/phase-4/dynamic-query-successor.json
    sha256: f2d51c0260f567c340ffe1b9f7772e30428413faaa74186aa28bb4b9d3c478b7
  - path: tests/support/pyrel_application_successors.py
    sha256: 5af1d7827403dd43fd88143b9a4edd8472b6a30f60080801e546872a1edfb7a4
  - path: tests/test_souffle_derivations.py
    sha256: 1b142d55bf6a40c2b1d502bad129acf541f4f92c001ce4dc318c2ff731da3632
  - path: tools/measure_souffle_derivations.py
    sha256: 295819d9fcd86f2bedeeaaef4cdf662662e60b38bb15d1cac577fb12c3bf7fab
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-4-gate.md
    sha256: ff1523f81ab1af9a0d19fc06faafe5809f79942a6d3c153367e7e8d001d1bbb0
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-4-spec.md
    sha256: 7828da6a242d5e0fc996e176f1ba1f2943dab3307b17cc7bb81be8d961e1fe75
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/additional.txt
    sha256: b3d1e2953d0f13b07b8d274faeb5e2ad965763b5f1e335016942b5cd60ed601b
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/affected.txt
    sha256: 98418f1f3820bc687ce1ffe0196a26b6dee3af7ecfc7ce2ac6210c5954a0ae57
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/base.txt
    sha256: dcdfd3b398158803ea5d145346eeac3626a9b20939a60a7f2ccbf4763fc7545c
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/catalog.txt
    sha256: 860182a352b0ccb765be57290afb0efd28160cacb2861578d82585038d0af30a
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/consumers.txt
    sha256: d6743f4269e98c62335f02fd63a2be41c75417ad5aed044fc9c6a7d89ac6b405
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/cost.json
    sha256: bae0b1d3241380d6001a30025b67a47e3edfc63cecc81828181149b7b654717e
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/direct.txt
    sha256: 0c9495f21eba6b930629ea368ab3f4f4a5de5efcab72eb11b11f6b9465cfabff
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/guards.txt
    sha256: 719de61f1d04018be4d30f809ad6f3af34f89d8773af98ff6f18c6f73e908870
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/measurement.txt
    sha256: 2f190545d93e11e0433b1c218b880498f4e5fa379eaf22f59d5b32d0b0c5ac1b
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/native.txt
    sha256: 1880c46c7ed02b0f1a374c8f3944d4f7559c1b41fa18cb45903bda3b0df5e96a
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/large.json
    sha256: b287ab74d6e7827d2b74e4da9c2f39f31b5d5143cfd92759d59e87f3407ced9e
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/results.md
    sha256: d4dcee0f2337e2fae70138c557856fa384d6ea502a1bc00f4b3e06f5f9f7d3d7
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/small.json
    sha256: ac72739828a9f75dc4ffa94976867090b76da21345343babbf17c4a8476d0a0e
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/repair/verification.json
    sha256: a33b913c7c87d04224f19af9b9c1c1b071d72e726dd621e6d97563fdd905d588
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-4/verification.json
    sha256: 90d77dfb754922d81b50b8c71f1965ef91e6882f652f9e691383668e6b7d3b76
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/BRIEF.md
    sha256: bbd9fe87ad963812cf60fb4c9d247f8403f5f4242dd7f143361077c68e22f490
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/FINDINGS.md
    sha256: ff82e61974707922e8efdb855df5db793d02eac1d5ed25e80c393fb4f26c5581
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/brief.json
    sha256: 949d928c77a5bd945b5df52447b34af6294691e81e2ce65827a56b3a48bcb32d
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/diff.patch.gz
    sha256: 693c7a3c2cdaba212a829d0c1450ea1184b0fa8e91bfd6e48ae7c4f1f3fdd4dd
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/review.md
    sha256: bee2a38977dae5be06d44bb92582281eec44f026eea39e7694152054ed904797
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-4-r2/run.json
    sha256: 61e61de127c47e1a71beac47e3301cdd38b1909303f885af21f486a9f73f117b
---

# Phase 4 · Repair review and verification

The [approved plan](001-plan-gate.md), [additional requirements](notes/phase-4-spec.md) and [owner delegation](notes/phase-4-gate.md) apply. The owner subsequently approved the independent review and a separate close panel. This phase binds application revision 021163c3df34064e1154a94daad7d8f96ca4e8b1 with [controlled measurements and regression history](evidence/phase-4/repair/results.md), [source hashes](evidence/phase-4/repair/verification.json) and the [small](evidence/phase-4/repair/small.json) and [large](evidence/phase-4/repair/large.json) runs.

## What the measurements cover

The private Soufflé 2.5 bridge projects the selected closure and checks the retained source and constraint boundary. Projected inputs retain limits of 10 MiB per document, 100,000 rows and 400,000 cells. The admitted original population may be larger. It checks a conservative 100,000 intermediate row limit across joins, counts and recursion, a limit of 100,000 returned cells and 8 MiB of encoded output. The default prepared API row cap is 1,000. A five-second request budget includes startup and decoding with a separate second for cleanup. The exporter's own 30-second ceiling cannot extend that budget.

Coverage includes supported joins, disjunction, stratified negation, positive recursion, grouped count without an explicit domain and bounded integer comparisons. It excludes general Decimal and Rational arithmetic, explicit count domains and membership. Two 500-group clauses with swapped count positions can supply 1,000 rows to a cross product with 500 codes, requiring refusal before execution. Numeric controls exercise signed endpoints, overflow and distinct proof counting. Projection tests include edited source and a crossing constraint. The earlier owner-approved test fixture edit eliminated YAML aliases. Parser restrictions remained unchanged.

Each completed ledger covers 200 questions. Timing summarizes only supported questions in the fixed timing subset. These are separate calls. The medians cannot support a speedup. Direct-child RSS excludes native grandchildren. The engine identity was checked on both sides of each run. There is no claim about process tree peaks, total process counts or admission to the default registry. The one-shot supervisor still needs integrated tests alongside changes on the other two branches.

## Phase 3 follow-up

Before the phase 4 repair, an adapter exiting with code 7 before a response frame raised PermissionError on Darwin. The new probe returned execution-failure in ten of ten trials and left no unreaped direct children. The driver and bridge now agree on version spacing. These checks address the two independently reported phase 3 failures. The owner approved an unmeasured test setup correction to register the adapter temporarily in the oversized source regression. Public availability remains unchanged.

## Review and implementation

GLM-5.4 returned the [phase diff review](notes/reviews/phase-4-r2/review.md). See the [dispositions](notes/reviews/phase-4-r2/FINDINGS.md). The packet included source and test changes, results and checks. The full raw measurement documents were excluded from the diff and retained separately. One reviewer is one reviewer. The phase opinion contributes no vote to the four required at close.

The scoped controller qualified and completed 3 measured work turns with 12, 23, 28 observations respectively and zero reported trace gaps. The owner authorized requalification and an extra measured turn after a refused reservation. The standalone test registration edit was unmeasured and approved. The supervisor updated generated inventories, checked the component catalog, preserved the approved byte-identical Ruff baseline and used manual staged checks. The repair uses existing private backend boundaries. No production registration, cross-engine refactoring, release or certification is included.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `bc455b603db27c455375b266fbe89ee2cb15f377` and the evidence revision with the same tested source was `e0decaa974ef81fd7391e9c40e0ebd5208cb8c02`. The original and applicable spec digest was `7828da6a242d5e0fc996e176f1ba1f2943dab3307b17cc7bb81be8d961e1fe75`. The ruling digest was `ff1523f81ab1af9a0d19fc06faafe5809f79942a6d3c153367e7e8d001d1bbb0`. [Paths and counts](evidence/phase-4/cost.json) use Git numstat with rename detection.  Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 262 | 0.26 |
| tests | 80–900 | 553 | 0.61 |
| fixtures | 0–180 | 59 | 0.33 |
| generated | 0–180 | 29 | 0.16 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 43 deselected in 13.57s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.39s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    104 passed, 74 deselected in 40.65s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.19s
    exit 0

    $ uv run python scripts/test_affected.py
    592 passed, 75 deselected in 92.51s (0:01:32)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 202.83s (0:03:22)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 141 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base bc455b603db27c455375b266fbe89ee2cb15f377 --strict
    changed against bc455b603db27c455375b266fbe89ee2cb15f377 (bc455b6): 15 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short
    238 passed, 60 deselected in 78.57s (0:01:18)
    exit 0

## Open questions


Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.
