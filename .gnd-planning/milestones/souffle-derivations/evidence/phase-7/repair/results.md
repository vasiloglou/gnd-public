# Phase 7 · Range and role admission

The private application revision fe3d238031e06ee6a37bcf9da8da003c78f9d5fe implements the [round ten repair scope](../../../notes/reviews/close-r10/FINDINGS.md). The approved [phase spec](../../../notes/phase-7-spec.md) requires source-bound roles and safe refusals before conflicting join or typed compile-budget limits. The [verification ledger](verification.json) binds commands and hashes to the candidate.

## F1 and F2 · Supported fragment and refusal order

All eight unsupported forms at 9,000 archive rows previously returned resource-limit, including negative and absolute signed minimum, positive signed maximum plus one, signed-minimum subtraction, nested unsupported constant intermediates, data-bound Integer overflow, fractional Number and retained guarded disjunction. The legal one-row inputs already refused unsupported-feature. The first measured turn made all 16 cases refuse unsupported-feature and preserved supported signed endpoints and legitimate high-work refusals. A legal 1,025-clause request with a variable-to-variable String comparison previously hit the public compile budget. Typed preflight now refuses unsupported-feature. Supported over-budget inputs still refuse resource-limit. The range proof runs in bounded renderer admission before the join estimate once the input and compile budgets admit rendering. No native launch occurs in these checks.

## F3 · Role schema proof

A forged empty source role or derived head role raised KeyError before the first repair. Both now refuse malformed-result. An extra independent probe identified a distinct forged duplicate base entry for a derived head after the first turn. The new regression failed before the second turn and passed after it. The two possible copies of each selected role schema are checked separately against the original declarations, using the strict primitive resolver. Normal empty validated requests still complete.

## Verification

The two measured implementation turns completed with 17 and 9 observations and no trace gaps reported. The first red selection failed 11 cases and the green selection passed all 89 default cases. The additional duplicate-head regression failed once and then passed. The generated inventory records exactly the new source lookups. Strict components checks passed. The only allowed nonzero required check is Ruff with exactly the historical 116 findings. The unused rules inventory remains absent. Counts in the verification ledger overlap. All tests ran on beast-3.

The new typed plan preflight uses the existing shared driver seam before the compile budget. The separate example application does not offer source-bound eligibility. The common budget check remains a resource ceiling; the bounded renderer and shared term proof own native support. The projection helper verifies the original source rather than relying on a generic row projection. The generated import graph samples up to three imports per component relation; full facts retain all imports.

## How much of the workload fits the verified limits and what happens beyond them?

The [small](small.json) and [large](large.json) reports retain all 200 synthetic cases, the original generator, inputs, hand answer identity, 64-bit Soufflé 2.5 binary digest, result counts, refusal reasons, projection identities and measured fit sizes. No runtime, model generator or benchmark-driver change. The timing values are individual-head medians pooled across successful samples, **with the external process-tree observer running and after focused checks ended**. No acceleration or universal latency guarantee.

| Base rows | Fit | Unsupported | Resource refusal | Timed heads | Repetitions | Observed Python seconds | Observed Soufflé seconds |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 129 | 69 | 2 | 12 | 5 | 0.004527 | 0.401156 |
| 620,000 | 129 | 69 | 2 | 12 | 3 | 0.005075 | 1.208838 |

Omitted from the 20-head timing subset at both scales: q_join_00 (resource-limit), q_join_01 (resource-limit), q_join_03 (unsupported-feature), q_aggregate_00 (unsupported-feature), q_aggregate_01 (unsupported-feature), q_aggregate_02 (unsupported-feature), q_exact_00 (unsupported-feature), q_exact_01 (unsupported-feature). These remain in the denominator.

## Observed process counts and memory

The external Darwin [observer](../memory/observe.c.txt) follows parentage across worker process groups from driver startup through the driver lifetime. It polls resident size and physical footprint independently and excludes itself. The maximum sampled sum is the observed peak for each metric. Distinct sampled PID count measures observed identifiers, not an exact lifetime process census, and PIDs can be reused. Maximum concurrent readable processes includes the driver and visible descendants. Native engine and version subprocesses are counted when sampled. A failed read is excluded. The observer can miss short-lived, reparented or exited processes and between-poll peaks; sequential reads are not atomic. RSS may double-count shared pages. Wait4 high-water is retained separately and can reflect descendants on this host. No guaranteed total memory cap. Values are bytes and longest gap is nanoseconds. The earlier driver/direct-children cumulative counters remain in the report.

| Scale | Polls | Distinct observed PIDs | Max concurrent processes read | Peak sampled tree RSS | Peak sampled tree footprint | Wait4 RSS high-water | Longest gap | Failed reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| small | 61335 | 831 | 4 | 189743104 | 144918616 | 86720512 | 3827000 | 163 |
| large | 240428 | 759 | 4 | 1385709568 | 1381845536 | 1238630400 | 10197000 | 161 |

The [summary](../memory/summary.py.txt) preserves sampling intervals, peak-contribution values and child lifetime maxima. Normalized per-read traces and statistics are archived in the adjacent memory directory. Original and normalized digests appear in the verification ledger. Historical round-ten memory observations are recorded separately there. The sampler was deployed on the same verified source and runtime at each scale.

The adapter is qualified only for the tested private path on validated inputs. Unsupported cases refuse without rows, preserving the caller exception procedure. Public registration, integration parity and shared supervisor hardening stay under #443.
