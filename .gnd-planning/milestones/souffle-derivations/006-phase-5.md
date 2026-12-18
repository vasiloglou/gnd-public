---
milestone: souffle-derivations
station: phase-5
scope: phase-5
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short"
    exit: 0
    output: "15 passed, 54 deselected in 14.01s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 3.48s"
  - command: "uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short"
    exit: 0
    output: "115 passed, 74 deselected in 45.41s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 8.16s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "603 passed, 75 deselected in 115.32s (0:01:55)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 203.45s (0:03:23)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 196 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base fc6f1e40f710cca6c31d4d66a368cd478eced2ba --strict"
    exit: 0
    output: "changed against fc6f1e40f710cca6c31d4d66a368cd478eced2ba (fc6f1e4): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short"
    exit: 0
    output: "238 passed, 60 deselected in 75.40s (0:01:15)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 29b5ef42a470d5ab240d0a30c3dabc9cfe4e83248d321cd41f2e9c82b916f670
  - path: dev/components/graph.md
    sha256: 1d0297e14052d6962f3fa4a363f8cf33ebfb74422ac94338e5f137c3ba0df4c1
  - path: dev/components/modules/_root.md
    sha256: d87e87f1db57463fd1d4b4b8deefef7386013e5186ee9cbd70b4bd8027e56160
  - path: docs/reference/souffle-derivations.md
    sha256: 5d6f58aed0f3d18ddcc3121f2a5da5d4a1b80a0ce4c7f426998b12640fdfdb29
  - path: src/gnd/derivation_backend_process.py
    sha256: 2eee339375eb3c0f0b45a27ade1837a35488d7a043e095a9d00aeb46dd4a6f52
  - path: src/gnd/derivation_backend_souffle_projection.py
    sha256: 8c12362843f14019aab471bf5bac56af1acfebdedfbbd968341d22e390a45243
  - path: tests/fixtures/derivation_backends/souffle/phase-5/dynamic-query-successor.json
    sha256: 20c9fd4515ddbf319390d62e3c53340ad2b9056a475c96383f816bf5a0ce89b7
  - path: tests/support/pyrel_application_successors.py
    sha256: c646010a5ec9a53d38e28c3639967caefc2fb13a892daa89ae6b37acd4ca8502
  - path: tests/test_souffle_derivations.py
    sha256: bb06b8d8697c4023960cf4a3c99c7f9f0368ab873149bd3e12934a2ca1d149c0
  - path: .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    sha256: d50553431157f9a78df782716a92c38dfaa69312f9c13425a47868ce70ff3c33
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-5-gate.md
    sha256: c587d0cfe7896e36d1984f8e552e2926e16677f9c684e2d3c4959baefe374afe
  - path: .gnd-planning/milestones/souffle-derivations/notes/phase-5-spec.md
    sha256: 76d910df97499aff5bd12aa5f5408be8808de4d0d5ea2ed14de40fbef5825962
  - path: .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/additional.txt
    sha256: 64cc61454c7534d68d999f5d605a9cfb91f92d7b0ea0cb48ba7d1db39cc65643
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/affected.txt
    sha256: cbc0620e60dea58900e1ab0847f7f167dc74c4dcba069371c9c0be6a834e90d0
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/base.txt
    sha256: 1b8cb1a20fb2a690126acba07f614885cdc4445ee21ad4fb6c60c8ce750bb0e4
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/catalog.txt
    sha256: 3fc9622b3d94327eaa9d4e3a55b57bd80aaf83d70038735a7fc9f642c1a18a28
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/consumers.txt
    sha256: 4325dd05cd713527b4b7642d7a04ca454400e77850ff552fa0a8a7abb6c3d5a0
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/cost.json
    sha256: d18ba991d82a75418e4fdde8e7116cab368898ee08a0d5a208c47c25ad077254
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/direct.txt
    sha256: 2dff384993e9c176f64508f24b9fa59bda996886b2ae751447b8ec528beff355
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/guards.txt
    sha256: f4645691e1c9025bced0a82452715d591b5ea634e6acadfcbb9485b4df4c747d
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/measurement.txt
    sha256: b8621050beebbaab6e72981be8e6011cdf8ff809633661c011fa4414109ee35a
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/native.txt
    sha256: f37626872e15550f2d3a31e28d85f742387d034537bbc7ece7451534b6592099
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/large.json
    sha256: dc3947e3c7a5e900c18362f867cb66036698d9ec0068c63a9a2289d771ac9451
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/results.md
    sha256: 8506a1e252b30d7e53daecbcd1ebf544c809cd5ca9327ac2a4add18292c87e12
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/small.json
    sha256: 61e8cdc456b4742eca670909d74d456601f340292521eeb11f4922f3f86acdaf
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/repair/verification.json
    sha256: 08d6000265ad13d81c9b0a8a1d259750acffaf260ac5547bd92c8321f127d1fe
  - path: .gnd-planning/milestones/souffle-derivations/evidence/phase-5/verification.json
    sha256: e9e2c90ed75b337046568b63f672980133091ac5befc9bd2a17d29dfac0a12a3
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/BRIEF.md
    sha256: 0cf4d36120032a7519eb0595932ac5ccc12944beaa5ac6e056677a1041c71e2c
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/FINDINGS.md
    sha256: 2a2e67fb4ce09fc3c39a19dd89fd3ff35019ff27a69f60d26939cdd98aa58ae2
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/brief.json
    sha256: 654bd11c52e9394c7f222ebffdba218b75bc48ff9f146bf2b92b11e1ec5db5e6
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/diff.patch.gz
    sha256: 09ad9a6d6008b2f4468fc1c02fb8b073dca53ab41212cb742a1285a9ea91450d
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/review.md
    sha256: 3504b8ed32cfe64c9f9d39544e50397c95e0f5c0da3d9b06f5f77027df693209
  - path: .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-5-r1/run.json
    sha256: 16987294329414bc9570756c58a9a0cb2c2644a88fd3891c800d45f1305ec891
---

# Phase 5 · Repair evidence and review

The [approved plan](001-plan-gate.md), [spec](notes/phase-5-spec.md) and [delegation](notes/phase-5-gate.md) apply to application revision 7b0461342e5984b152b14d6094529822bfe81cf7. See the [measurements](evidence/phase-5/repair/results.md), [source and verification hashes](evidence/phase-5/repair/verification.json), [small ledger](evidence/phase-5/repair/small.json) and [large ledger](evidence/phase-5/repair/large.json).

## Scope and decision

This repair verifies that the work bound uses every selected source clause once, with matching semantics and group ownership. The earlier partial two-branch plan understated its bound. That plan now refuses and the complete plan still returns four rows. Using semantic scalar types keeps validated YAML integer wrappers equivalent to the original integers. The shared supervisor waits for process group disappearance within its existing allowance and preserves an earlier refusal. All twelve controlled exit probes reported execution-failure and observed no descendant at directory cleanup.

The private projection reuses source clause normalization. The snapshot projection helper projects covered facts and does not prove derivation clause ownership. The optional rules inventory remains absent. The post-repair controls are distinct from any earlier reviews. Keep the integration decision under #443.

## Review and implementation

The owner authorized an independent GLM-5.4 [review](notes/reviews/phase-5-r1/review.md) and a separate close panel. The reviewer received the cumulative implementation diff from fc6f1e40f710cca6c31d4d66a368cd478eced2ba to c3f2373d6c8c36fe60e7784aaa8f667d3bb0af6b, source, tests, specs and results summaries. The [findings ledger](notes/reviews/phase-5-r1/FINDINGS.md) records the disposition. The single opinion contributes no vote to the close panel. The archived diff decompresses to the exact reviewed patch.

The completed implementation turns in this phase's final ledger recorded 26, 22 observations, with zero reported trace issues for those turns. The supervisor regenerated inventories and ran staged checks manually. Tests ran on beast-3. The owner allowed only the byte-identical 116-finding Ruff baseline. The focused selections overlap. No publication or registration decision follows.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `fc6f1e40f710cca6c31d4d66a368cd478eced2ba` and the measured application revision was `7b0461342e5984b152b14d6094529822bfe81cf7`. The original and applicable spec digest was `76d910df97499aff5bd12aa5f5408be8808de4d0d5ea2ed14de40fbef5825962`. The ruling digest was `c587d0cfe7896e36d1984f8e552e2926e16677f9c684e2d3c4959baefe374afe`. [Paths and counts](evidence/phase-5/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 146 | 0.15 |
| tests | 80–900 | 400 | 0.44 |
| fixtures | 0–180 | 35 | 0.19 |
| generated | 0–180 | 5 | 0.03 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    15 passed, 54 deselected in 14.01s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    1 passed in 3.48s
    exit 0

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    115 passed, 74 deselected in 45.41s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 8.16s
    exit 0

    $ uv run python scripts/test_affected.py
    603 passed, 75 deselected in 115.32s (0:01:55)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 203.45s (0:03:23)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 196 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base fc6f1e40f710cca6c31d4d66a368cd478eced2ba --strict
    changed against fc6f1e40f710cca6c31d4d66a368cd478eced2ba (fc6f1e4): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_souffle_integer_filters.py --tb=short
    238 passed, 60 deselected in 75.40s (0:01:15)
    exit 0

## Open questions


The milestone maintainer retains integrated parity and private registration under #443. Reconcile the phase evidence and reviewer dispositions before the separate close decision.
