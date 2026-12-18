# Soufflé phase 6 · Filter admission and source kinds

Private application revision 4c40eb71ee7b0a4bc116a5afea69045a94fa43af. The [phase spec](../../notes/phase-6-spec.md) and [round nine findings](../../notes/reviews/close-r9/FINDINGS.md) bind the repair.

## Refusal order and source identity

The original grouped count probe at one and 9,000 archive rows now returned unsupported-feature through preparation and the prepared API. The positive addition control succeeded for one row and refused resource-limit for 9,000. The mixed Number/Integer model remained invalid. The forged kind tag control formerly passed and now refuses malformed-result. The first measured fixture omitted the shared binding and failed model validation. The second measured turn restored the shared binding and canonical YAML Integer subtype support, while excluding Boolean and out-of-range numbers. Both signed endpoint native tests passed. The scalar regression failed before the second turn and passed afterward. See [verification](../phase-6/repair/verification.json).

The first recovery ledger recorded 19 observations. The additional approved measured correction recorded 12, with no trace gaps reported. Both qualified and dispatched without further registration drift. Five prior inventory probes matched. The earlier two pre-dispatch refusals and requalification refusal remain in their respective private ledgers. No client settings changed. The supervisor regenerated the component index and the exact dynamic-query successor. The first guard and additional runs failed the inventory completeness and duplicate tests. The regenerated inventory includes seven new lookup occurrences and all final guard checks passed.

## How much of the workload fits the verified limits and what happens beyond them?

The [small](../phase-6/repair/small.json) and [large](../phase-6/repair/large.json) reports use the original 200 synthetic heads and fixed twenty-head timing subset. The 64-bit Soufflé 2.5 executable has the previously verified digest. Case statuses, refusal reasons, fit counts, row counts, projection sizes, and expected answer digests remain bound to the original generator and inputs. Median timings below pool individual eligible requests over five small and three large repetitions. Other checks overlapped the benchmark. All supported requests returned complete typed rows.

| Base rows | Fit | Unsupported | Resource refusal | Timed heads | Repetitions | Python seconds | Soufflé seconds |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 129 | 69 | 2 | 12 | 5 | 0.004907 | 0.449041 |
| 620,000 | 129 | 69 | 2 | 12 | 3 | 0.004336 | 1.037273 |

The fixed 20-head set contains 12 timed heads and eight excluded heads at both scales. Exclusions: q_join_00 (resource-limit), q_join_01 (resource-limit), q_join_03 (unsupported-feature), q_aggregate_00 (unsupported-feature), q_aggregate_01 (unsupported-feature), q_aggregate_02 (unsupported-feature), q_exact_00 (unsupported-feature), q_exact_01 (unsupported-feature). The projection identities and size/work counts match phase 5 for all fitting cases.

The measurements retain separate cumulative RSS high-water counters for the driver and direct children. No simultaneous process-tree peak or exact process census is established. The raw reports record this gap. Two archive joins refuse resource-limit at the approved conservative work ceiling. No performance advantage is claimed. The private adapter requires validated source inputs and safe refusal. No fallback. An unsupported translation stops the coding assistant, as described in [translation refusals](../../notes/translation-refusals.md).

## Focused checks and component decisions

The exact final commands and results are in the verification ledger. Native 15, measurement 1, consumers 78, direct 121, affected 611, guards 940 and layer and policy tests 204 passed. Counts overlap. Ruff retained the identical 116 historical findings. Strict components checks passed with the approved 0.2.45 workflow. Ownership remained advisory. The optional rules inventory was absent.

The checked lowering helpers own count and filter eligibility. The suggested literature admission helper serves a separate application and does not express the Soufflé fragment. The existing recovery verifier verifies rendered artifacts, not source-clause labels. Snapshot row projection returns rows rather than proving normalized clauses. The common compile budget bounds work rather than determining support. None of these suggestions replaces source-bound filter and kind eligibility. The existing artifact verifier and typed term analysis remain reused.

A distinct independent review and four valid close reviews are required. Public registration and shared supervisor hardening remain under #443.

## Scope of the comparison

The synthetic generator contains 200 named cases and 49 distinct rule definitions. Eight core relations together have 120 rows. Only two queries use the expanding archive tables. These counts establish synthetic coverage only. They do not predict downstream business coverage or production latency.

## Focused exit checks on beast-3

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    exit 0 · 15 passed, 60 deselected in 12.60s

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    exit 0 · 1 passed in 3.15s

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    exit 0 · 121 passed, 74 deselected in 40.98s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0 · 78 passed in 6.27s

    $ uv run python scripts/test_affected.py
    exit 0 · 611 passed, 75 deselected in 91.31s (0:01:31)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0 · 940 passed, 2 deselected in 177.48s (0:02:57)

    $ uv run ruff check
    exit 1 · Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0 · changed against main (b6a9f88): 252 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base 7c7de0e904fcc38c69c61fbe5099311ab2a4305e --strict
    exit 0 · changed against 7c7de0e904fcc38c69c61fbe5099311ab2a4305e (7c7de0e): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0 · (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0 · 204 passed, 1 deselected in 58.10s

## Evidence digests

- .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/large.json · e342c9b826972ddd9bb9ff2761d88f446dc517ffd4690439dc8e2bcc50a8c3b7
- .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/results.md · e11a297cdb3c79eeb622fdafc9cb0613d5106f8c4f623834645223a88cfbd0e9
- .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/small.json · 91977457f830a9f2fd37ff3a2d3c3aec9f2a70d38a6338fa2c88edcc3085b58d
- .gnd-planning/milestones/souffle-derivations/evidence/phase-6/repair/verification.json · af54e300d37b663cb47adc309bd9420b8b1b098ca191f6a8eef3d13c2926a781
- .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt · a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
- .gnd-planning/milestones/souffle-derivations/notes/phase-6-gate.md · c3aad1744c9e669fcd66cc5abfb727d27b8eafd58921a6f31d16fd411ea0d055
- .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/review.md · 658b3945cc7d761b72f647e402daaf6dd81947386d62e139d1b50b1038e8ee22
- .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-6-r1/FINDINGS.md · 4282393740eb9577f22fb4ff7db9379429ce4a5497c9cb23a82d6bf991d0ebbf
- .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r9/FINDINGS.md · 19c4ccb368295db02ad507109d16f10ee08e15535a08192401f3062a4253e6fb

## Record audit

- .gnd-planning/milestones/souffle-derivations/001-plan-gate.md at c8e0650d9ed4 · 8 references verified at recording, 0 superseded.
- .gnd-planning/milestones/souffle-derivations/002-phase-1.md at 7ea059b44240 · 36 references verified at recording, 10 superseded.
- .gnd-planning/milestones/souffle-derivations/003-phase-2.md at d4e0225de166 · 44 references verified at recording, 13 superseded.
- .gnd-planning/milestones/souffle-derivations/004-phase-3.md at e0decaa974ef · 51 references verified at recording, 10 superseded.
- .gnd-planning/milestones/souffle-derivations/005-phase-4.md at 16c25a2bbf26 · 39 references verified at recording, 9 superseded.
- .gnd-planning/milestones/souffle-derivations/006-phase-5.md at e99e6d21586e · 35 references verified at recording, 7 superseded.
- .gnd-planning/milestones/souffle-derivations/007-phase-6.md at 17e556fba07c · 41 references verified at recording, 0 superseded.
