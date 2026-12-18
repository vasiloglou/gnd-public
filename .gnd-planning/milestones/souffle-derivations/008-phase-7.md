---
milestone: souffle-derivations
station: phase-7
scope: phase-7
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-18
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "15 passed, 90 deselected in 14.75s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 3.78s"
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "151 passed, 74 deselected in 62.86s (0:01:02)"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 7.86s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "641 passed, 75 deselected in 114.66s (0:01:54)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 182.80s (0:03:02)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 302 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base d30e348ec4de445abbb2d5791dbed2165d3ab731 --strict"
    exit: 0
    output: "changed against d30e348ec4de445abbb2d5791dbed2165d3ab731 (d30e348): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 72.10s (0:01:12)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 46e8c35bedfa851e9a407e55781c68f5e5a0ec45e3dd706a1bd1e577439270f2
  - path: dev/components/modules/_root.md
    sha256: 7986394486484b5335261a714ac8fad80bc1833312b7fd00578e8e8d257d2d99
  - path: dev/components/modules/export.md
    sha256: b821b6d714c22e2585b0271b915bbddbfeb3790d581261176534b949b4ffbd70
  - path: src/gnd/derivation_backend_souffle.py
    sha256: 1ee1b3fb66af3414eef463221c4a5ea96720157b544dc7a046b31e18fd21a632
  - path: src/gnd/derivation_backend_souffle_projection.py
    sha256: b91067de0782974cfb57c1c9dc0350350eda42985725de7b86a4237442a69fb1
  - path: src/gnd/export/souffle_integer.py
    sha256: 725d4b5188c4365c048ba8348fd89a7e37ef2e71fde7716b64d2a09bab40c4b1
  - path: src/gnd/prepared_derivations.py
    sha256: df73c17ea7afd1676008066e0f99b2485b3cb49ca9bd113a3bc86d87cbb210c8
  - path: tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json
    sha256: e27fb1f9e8704521fa0b7aa79c5b2dbb09e881cfae4cd49991bee85cb776ef58
  - path: tests/support/pyrel_application_successors.py
    sha256: 04bee1ebbb0109d50bbf7d3334784e3829eb73b7dd70a32cfc27294b56d44dc3
  - path: tests/test_souffle_derivations.py
    sha256: ce15069d7bbba59025f33eae9b6477198c74b79795e1a2be2bbd1f9d81b56a01
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-7-gate.md
    sha256: 9b21c285e1f1203cb14aa340d4bf2a579a47b8d2a30d07a2bfe67fd1fe7806a9
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-7-spec.md
    sha256: d326c883e1b124e9a89c3860e04ba673849778ab598f8a8c5443c7d83e4d87d3
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/additional.txt
    sha256: f93ddd1c675cfce90e83919af5c6e17e7a348a6f3d104a0cc882d2eda373fb40
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/affected.txt
    sha256: df5ba5647644e0e78f1e2c375e605289983362857103e473f4067338de1d5532
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/base.txt
    sha256: aa014b7a9d74cf44d0b3365de8dae7488fd9120ddde8d6121cbd004d5ac4352f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/catalog.txt
    sha256: 17c3e88d573d3f5865960f34e77e7161a7f536a76fc09b840b68b48e3c8a135b
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/consumers.txt
    sha256: 06bb5bb671f5207db59a4a6419a5ceb4cac796bb19c14ed000af89a79c496ce9
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/cost.json
    sha256: bd8fbb9034427d49fbddc0cb6783139d4bcf58fc837a800a8962871a167ad619
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/direct.txt
    sha256: 3610e2b14fd6c3358d71a70fec396ddf1bf999dcdfefa41763ac94252c5c60a8
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/guards.txt
    sha256: b777ecdc8b9f21e01cd51b54619a21e4133191f1877c99063e5cc3f54303b55e
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/measurement.txt
    sha256: cb604709db50b41a52d1291ebbf957463495cc121d98c000c20455affc4e525e
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/observe.c.txt
    sha256: 36dfc7106a42174a1e38f14218b0fad5e24238f4c465a9f6594c80d0181ce913
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/peak-large.csv.gz
    sha256: 9b8acee03eda80494957f78f729aab63eab59dd7171ccce44da0150331ed6981
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/peak-small.csv.gz
    sha256: 21a11bfac69b13dbb8a4dc5a9ad03aeda49de71267c91f2e66f2a8d4297e1778
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/stats-large.json
    sha256: 1314b25f666a27b08ea5a6c9be0cd2ecf8dd74c830970703545e96a4d9686dee
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/stats-small.json
    sha256: 8931e77b028ee07da1f084579ed11c84e8e75d5ae23116225f1af6d0cf8ad6cf
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/summary.py.txt
    sha256: 42ee48a5bbecea3261bd0b1121575b73ef87c129ec0ed3fa245c0a938e16d2e9
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/native.txt
    sha256: f2df6c97536cb01479457887c7a37fc5411703135257f425fe5ea0c73b0cafe8
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/large.json
    sha256: f1d84eff169b7b45c692e328c2d703c4019e53cea84751062c6cc968e79732f1
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/results.md
    sha256: d075c54733f590420a070c59c0370c421013955cd910968b11cb179c76b6c4fd
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/small.json
    sha256: 5e8b6cb4a6d0224386d89a736c3797272fdf141f5cb4f88433c03f2e71b4f884
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/verification.json
    sha256: 08a27f5233e0ba20876263264386ba28788a4b82c6b6ed6d4f0f2c128be54995
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-7/verification.json
    sha256: 9af8e05766a38f7e37d16b9853de4b66153e952a7c30a8142d8b76a92b322471
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/BRIEF.md
    sha256: fce40ee9d633584506a141e46ae6a64418a1b5575a3dceba4adbf18896514f03
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/FINDINGS.md
    sha256: d6e756548a56e3916069fafd575414ec94004deb5cb7724f0af6185164143923
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/brief.json
    sha256: 57e82d4f8469cf344e1ad365f25c16c46624dbc9593689515100403111601ac1
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/diff.patch.gz
    sha256: d3f78266152e4d57bfa4d80955e88ad144892bf4af77929bb518f7cb8ea83559
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/review.md
    sha256: 605d88cd646100ea347509ebcb0f547c3903a4fab18b83ec84829904ce92c9d9
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/run.json
    sha256: 0949858fbb5cde807a374c1c5317947f87aa0c575403b088842cf9247e3246e8
---

# Phase 7 · Range admission and source role identity

The [plan](notes/souffle-derivations-plan.md), [spec](notes/phase-7-spec.md) and [gate](notes/phase-7-gate.md) govern the private application at fe3d238031e06ee6a37bcf9da8da003c78f9d5fe. Accept the bounded repair under delegated authority. The [results](evidence/phase-7/repair/results.md) and [verification](evidence/phase-7/repair/verification.json) preserve the same 200-question denominators, input digests, fit count and refusal counts.

## Decision and refactoring review

The renderer's bounded proof precedes the join estimate after typed and compile admission and the projected input envelope. Constant intermediate overflow, data-bound overflow, fractional Number inputs and retained unsupported guarded constraints now retain their appropriate refusal on the reproduced small and large controls. The optional typed plan preflight runs before the common compile budget. Both copies of each selected source role tuple are independently checked against the original declarations. No unproved rows or Python fallback. Reuse the ordered source role resolver, typed term analysis and existing renderer. The example PyRel application and recovery verifier cannot provide that proof. The supervisor regenerated the component catalog and exact dynamic-query inventory.

The first turn recorded 17 observations and the second nine. The first red selection reproduced 11 failures. All 89 default cases passed after its repair. The next independent private duplicate-schema regression failed before the second repair and passed after. No trace gaps were reported. The scheduled intermediate memory run stopped before driver launch. The final benchmark ran under an external process-tree observer after the focused tests. Observed peak RSS and physical footprint, process identifiers and concurrent counts, sampling gaps and cumulative driver and child counters are retained. The final direct selection passed 151, affected 641, native 15, guards 940 and additional checks 204. Only the identical 116-finding Ruff baseline remains. Manual staged checks were approved. Ownership remains advisory.

## Independent review

The GLM-5.4 [review](notes/reviews/phase-7-r1/review.md) from d30e348ec4de445abbb2d5791dbed2165d3ab731 to fe3d238031e06ee6a37bcf9da8da003c78f9d5fe approved after static inspection. Its [ledger](notes/reviews/phase-7-r1/FINDINGS.md) retains a private caller hardening item and explains the shared strict primitive resolver. The implementation remains the reviewed candidate. The close panel receives the final measurements and all dispositions.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `d30e348ec4de445abbb2d5791dbed2165d3ab731` and the measured application revision was `fe3d238031e06ee6a37bcf9da8da003c78f9d5fe`. The original and applicable spec digest was `d326c883e1b124e9a89c3860e04ba673849778ab598f8a8c5443c7d83e4d87d3`. The ruling digest was `9b21c285e1f1203cb14aa340d4bf2a579a47b8d2a30d07a2bfe67fd1fe7806a9`. [Paths and counts](evidence/phase-7/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 63 | 0.06 |
| tests | 80–900 | 203 | 0.23 |
| fixtures | 0–180 | 29 | 0.16 |
| generated | 0–180 | 19 | 0.11 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 90 deselected in 14.75s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.78s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    151 passed, 74 deselected in 62.86s (0:01:02)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.86s
    exit 0

    $ uv run python scripts/test_affected.py
    641 passed, 75 deselected in 114.66s (0:01:54)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 182.80s (0:03:02)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 302 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base d30e348ec4de445abbb2d5791dbed2165d3ab731 --strict
    changed against d30e348ec4de445abbb2d5791dbed2165d3ab731 (d30e348): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 72.10s (0:01:12)
    exit 0

## Open questions


Four valid opinions from a new full close panel remain required. The integration maintainer owns public registration, shared dispatch and supervisor hardening under #443. Continue the explicit exception and coding assistant handoff procedure for unsupported translations.
