# Phase 7 · Range and role admission

The private application revision fe3d238031e06ee6a37bcf9da8da003c78f9d5fe implements the [round ten repair scope](../../notes/reviews/close-r10/FINDINGS.md). The approved [phase spec](../../notes/phase-7-spec.md) requires source-bound roles and safe refusals before conflicting join or typed compile-budget limits. The [verification ledger](../phase-7/repair/verification.json) binds commands and hashes to the candidate.

## F1 and F2 · Supported fragment and refusal order

All eight unsupported forms at 9,000 archive rows previously returned resource-limit, including negative and absolute signed minimum, positive signed maximum plus one, signed-minimum subtraction, nested unsupported constant intermediates, data-bound Integer overflow, fractional Number and retained guarded disjunction. The legal one-row inputs already refused unsupported-feature. The first measured turn made all 16 cases refuse unsupported-feature and preserved supported signed endpoints and legitimate high-work refusals. A legal 1,025-clause request with a variable-to-variable String comparison previously hit the public compile budget. Typed preflight now refuses unsupported-feature. Supported over-budget inputs still refuse resource-limit. The range proof runs in bounded renderer admission before the join estimate once the input and compile budgets admit rendering. No native launch occurs in these checks.

## F3 · Role schema proof

A forged empty source role or derived head role raised KeyError before the first repair. Both now refuse malformed-result. An extra independent probe identified a distinct forged duplicate base entry for a derived head after the first turn. The new regression failed before the second turn and passed after it. The two possible copies of each selected role schema are checked separately against the original declarations, using the strict primitive resolver. Normal empty validated requests still complete.

## Verification

The two measured implementation turns completed with 17 and 9 observations and no trace gaps reported. The first red selection failed 11 cases and the green selection passed all 89 default cases. The additional duplicate-head regression failed once and then passed. The generated inventory records exactly the new source lookups. Strict components checks passed. The only allowed nonzero required check is Ruff with exactly the historical 116 findings. The unused rules inventory remains absent. Counts in the verification ledger overlap. All tests ran on beast-3.

The new typed plan preflight uses the existing shared driver seam before the compile budget. The separate example application does not offer source-bound eligibility. The common budget check remains a resource ceiling; the bounded renderer and shared term proof own native support. The projection helper verifies the original source rather than relying on a generic row projection. The generated import graph samples up to three imports per component relation; full facts retain all imports.

## How much of the workload fits the verified limits and what happens beyond them?

The [small](../phase-7/repair/small.json) and [large](../phase-7/repair/large.json) reports retain all 200 synthetic cases, the original generator, inputs, hand answer identity, 64-bit Soufflé 2.5 binary digest, result counts, refusal reasons, projection identities and measured fit sizes. No runtime, model generator or benchmark-driver change. The timing values are individual-head medians pooled across successful samples, **with the external process-tree observer running and after focused checks ended**. No acceleration or universal latency guarantee.

| Base rows | Fit | Unsupported | Resource refusal | Timed heads | Repetitions | Observed Python seconds | Observed Soufflé seconds |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 129 | 69 | 2 | 12 | 5 | 0.004527 | 0.401156 |
| 620,000 | 129 | 69 | 2 | 12 | 3 | 0.005075 | 1.208838 |

Omitted from the 20-head timing subset at both scales: q_join_00 (resource-limit), q_join_01 (resource-limit), q_join_03 (unsupported-feature), q_aggregate_00 (unsupported-feature), q_aggregate_01 (unsupported-feature), q_aggregate_02 (unsupported-feature), q_exact_00 (unsupported-feature), q_exact_01 (unsupported-feature). These remain in the denominator.

## Observed process counts and memory

The external Darwin [observer](../phase-7/memory/observe.c.txt) follows parentage across worker process groups from driver startup through the driver lifetime. It polls resident size and physical footprint independently and excludes itself. The maximum sampled sum is the observed peak for each metric. Distinct sampled PID count measures observed identifiers, not an exact lifetime process census, and PIDs can be reused. Maximum concurrent readable processes includes the driver and visible descendants. Native engine and version subprocesses are counted when sampled. A failed read is excluded. The observer can miss short-lived, reparented or exited processes and between-poll peaks; sequential reads are not atomic. RSS may double-count shared pages. Wait4 high-water is retained separately and can reflect descendants on this host. No guaranteed total memory cap. Values are bytes and longest gap is nanoseconds. The earlier driver/direct-children cumulative counters remain in the report.

| Scale | Polls | Distinct observed PIDs | Max concurrent processes read | Peak sampled tree RSS | Peak sampled tree footprint | Wait4 RSS high-water | Longest gap | Failed reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| small | 61335 | 831 | 4 | 189743104 | 144918616 | 86720512 | 3827000 | 163 |
| large | 240428 | 759 | 4 | 1385709568 | 1381845536 | 1238630400 | 10197000 | 161 |

The [summary](../phase-7/memory/summary.py.txt) preserves sampling intervals, peak-contribution values and child lifetime maxima. Normalized per-read traces and statistics are archived in the adjacent memory directory. Original and normalized digests appear in the verification ledger. Historical round-ten memory observations are recorded separately there. The sampler was deployed on the same verified source and runtime at each scale.

The adapter is qualified only for the tested private path on validated inputs. Unsupported cases refuse without rows, preserving the caller exception procedure. Public registration, integration parity and shared supervisor hardening stay under #443.

## Scope of the comparison

The synthetic generator contains 200 named cases and 49 distinct rule definitions. Eight core relations together have 120 rows. Only two queries use the expanding archive tables. These counts establish synthetic coverage only. They do not predict downstream business coverage or production latency.

## Complete changed paths

The reviewed application and inventory comparison changes the following paths. The delta below shows implementation and tests; generated component pages are included in the strict inventory check. No benchmark driver or generator changed.

- .gnd-planning/milestones/souffle-derivations/notes/phase-7-gate.md
- .gnd-planning/milestones/souffle-derivations/notes/phase-7-spec.md
- dev/components/COMPONENTS.md
- dev/components/modules/_root.md
- dev/components/modules/export.md
- src/gnd/derivation_backend_souffle.py
- src/gnd/derivation_backend_souffle_projection.py
- src/gnd/export/souffle_integer.py
- src/gnd/prepared_derivations.py
- tests/fixtures/derivation_backends/souffle/phase-7/dynamic-query-successor.json
- tests/support/pyrel_application_successors.py
- tests/test_souffle_derivations.py

## Focused exit checks on beast-3

    $ uv run pytest -q -m derivation_oracle -rs tests/test_souffle_derivations.py --tb=short
    exit 0 · 15 passed, 90 deselected in 14.75s

    $ uv run pytest -q -s -m derivation_oracle tests/test_souffle_derivations.py::test_benchmark --tb=short
    exit 0 · 1 passed in 3.78s

    $ uv run pytest -q tests/test_souffle_derivations.py tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_disjunction.py --tb=short
    exit 0 · 151 passed, 74 deselected in 62.86s (0:01:02)

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0 · 78 passed in 7.86s

    $ uv run python scripts/test_affected.py
    exit 0 · 641 passed, 75 deselected in 114.66s (0:01:54)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0 · 940 passed, 2 deselected in 182.80s (0:03:02)

    $ uv run ruff check
    exit 1 · Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0 · changed against main (b6a9f88): 302 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base d30e348ec4de445abbb2d5791dbed2165d3ab731 --strict
    exit 0 · changed against d30e348ec4de445abbb2d5791dbed2165d3ab731 (d30e348): 12 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0 · (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0 · 204 passed, 1 deselected in 72.10s (0:01:12)

## Evidence digests

- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/large.json · f1d84eff169b7b45c692e328c2d703c4019e53cea84751062c6cc968e79732f1
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/results.md · d075c54733f590420a070c59c0370c421013955cd910968b11cb179c76b6c4fd
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/small.json · 5e8b6cb4a6d0224386d89a736c3797272fdf141f5cb4f88433c03f2e71b4f884
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/repair/verification.json · 08a27f5233e0ba20876263264386ba28788a4b82c6b6ed6d4f0f2c128be54995
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/observe.c.txt · 36dfc7106a42174a1e38f14218b0fad5e24238f4c465a9f6594c80d0181ce913
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/peak-large.csv.gz · 9b8acee03eda80494957f78f729aab63eab59dd7171ccce44da0150331ed6981
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/peak-small.csv.gz · 21a11bfac69b13dbb8a4dc5a9ad03aeda49de71267c91f2e66f2a8d4297e1778
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/stats-large.json · 1314b25f666a27b08ea5a6c9be0cd2ecf8dd74c830970703545e96a4d9686dee
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/stats-small.json · 8931e77b028ee07da1f084579ed11c84e8e75d5ae23116225f1af6d0cf8ad6cf
- .gnd-planning/milestones/souffle-derivations/evidence/phase-7/memory/summary.py.txt · 42ee48a5bbecea3261bd0b1121575b73ef87c129ec0ed3fa245c0a938e16d2e9
- .gnd-planning/milestones/souffle-derivations/evidence/ruff-baseline.txt · a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
- .gnd-planning/milestones/souffle-derivations/notes/phase-7-gate.md · 9b21c285e1f1203cb14aa340d4bf2a579a47b8d2a30d07a2bfe67fd1fe7806a9
- .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/review.md · 605d88cd646100ea347509ebcb0f547c3903a4fab18b83ec84829904ce92c9d9
- .gnd-planning/milestones/souffle-derivations/notes/reviews/phase-7-r1/FINDINGS.md · d6e756548a56e3916069fafd575414ec94004deb5cb7724f0af6185164143923
- .gnd-planning/milestones/souffle-derivations/notes/reviews/close-r10/FINDINGS.md · 9d64ced05db51d0b0b4c9f5832ec0ae2a16b2ca905887a25d9009f712caad1ee

## Record audit

- .gnd-planning/milestones/souffle-derivations/001-plan-gate.md at c8e0650d9ed4 · 8 references verified at recording, 0 superseded.
- .gnd-planning/milestones/souffle-derivations/002-phase-1.md at 7ea059b44240 · 36 references verified at recording, 10 superseded.
- .gnd-planning/milestones/souffle-derivations/003-phase-2.md at d4e0225de166 · 44 references verified at recording, 13 superseded.
- .gnd-planning/milestones/souffle-derivations/004-phase-3.md at e0decaa974ef · 51 references verified at recording, 10 superseded.
- .gnd-planning/milestones/souffle-derivations/005-phase-4.md at 16c25a2bbf26 · 39 references verified at recording, 9 superseded.
- .gnd-planning/milestones/souffle-derivations/006-phase-5.md at e99e6d21586e · 35 references verified at recording, 7 superseded.
- .gnd-planning/milestones/souffle-derivations/007-phase-6.md at 17e556fba07c · 41 references verified at recording, 8 superseded.
- .gnd-planning/milestones/souffle-derivations/008-phase-7.md at 657d9f4e82b4 · 42 references verified at recording, 0 superseded.
