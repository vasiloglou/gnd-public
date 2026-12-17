# PyRel phase 6 · Recursive inputs and Integer ranges

Application revision bab717c8567d6601f8d00e573e11e21fb3bf2c91 implements the [round six repairs](../../../notes/reviews/close-r6/FINDINGS.md) under the [phase decision](../../../notes/phase-6-gate.md). The [owner amendment](../../../notes/pyrel-derivations-plan.md) replaces the private target with relationalai 2.5.0 and DuckDB 1.5.6. The historic 1.30.1 and 1.5.5 tutorial environment is unchanged. Old misses, including the 5.0682-second attempt on the new pair, remain in the [earlier evidence](../../phase-5/repair/results.md).

## F1 · Edge provenance

The four-edge copy previously returned ten rows while its recursive bound was zero. At 50 edges the compiler charged 50 in total, even though the asserted-edge formula alone charges 130,050. These are bounds, independent of actual optimizer operations. The compiler now verifies asserted edge ownership using the selected plan and the model. The five-line benchmark driver adjustment supplies the same fact declarations to the revised bound calculation. The focused cases cover derived and semiderived copies, renamed operands, cycles and inconsistent plans. Both public copy probes returned unsupported-feature with no rows. The four-edge Python answer retained ten rows. Asserted linear closure remains supported.

The first turn passed all native tests. Ten new default tests intercepted the process supervisor ahead of compilation. The next turn checks that unsupported inputs never start native evaluation while allowing the serial compiler to refuse. The [verification record](verification.json) retains intermediate failures and actual measured turn counts.

## F4 · Empty Integer intersections

A disjoint join could feed an inverted interval into arithmetic. The two endpoint probes formerly produced an out-of-range lower or upper value, although the actual join was empty. The repaired proof rejects an empty intersection before arithmetic. The focused cases distinguish disjoint bounds from a valid shared endpoint and genuine overflow. This is a conservative private capability restriction.

## Measured workload on beast-3

[Small](small.json) and [large](large.json) each retain all 200 questions. The case statuses, refusal reasons and answer digests match phase 5. Each scale had 168 matches, 30 unsupported domain counts and two resource refusals. The predeclared 20 included five omitted heads. The 15 supported heads ran before coverage and in the later paired fresh runs. Median totals cover five small and three large repetitions. Times are in seconds.

| Base rows | First PyRel | Later PyRel median | Python median | Public calls | Compiler launches | Completed native batches | Deadline misses |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 1.6751 | 1.6853 | 0.2587 | 206 | 176 | 174 | 0 |
| 620,000 | 3.8225 | 3.8265 | 2.3592 | 204 | 174 | 172 | 0 |

All measured requests met both deadlines in this run. The five-second request clock covers startup, transfer, compilation, native evaluation and validation. End-to-end measurements include preparation and cleanup. The prior 8.86-second compatibility exercise ran during installation. Installed distribution checks run on each worker launch. Results cover lowercase JSON model paths on this host, with no cold installation, untagged JSON or YAML performance guarantee.

### Omitted timing heads

- q_join_00 · resource-limit
- q_join_01 · resource-limit
- q_aggregate_00 · unsupported-feature
- q_aggregate_01 · unsupported-feature
- q_aggregate_02 · unsupported-feature

### Supported timing heads

q_join_02, q_join_03, q_join_04, q_join_05, q_anti_00, q_anti_01, q_anti_02, q_anti_03, q_filter_00, q_filter_01, q_filter_02, q_filter_03, q_exact_00, q_exact_01, q_recursive_00

## Verification and decisions

Focused checks overlapped the small measurement on beast-3. The conformance payload builder found by the component search assembles reports and cannot prove edge provenance. Direct reads stayed at 304. The supervisor checked source hashes around both runs. Runtime paths are normalized. The verification file binds the raw and normalized ledger digests. Its focused command summaries overlap. Only byte-identical output to the [116 historical Ruff findings](../../ruff-baseline.txt) was authorized. Strict component checks passed and the optional rules inventory is absent. The distinct private PyRel emitter remains responsible for compilation. The measured phase changes neither public registration nor the tutorial runtime.

Independent review of this phase and four valid reviews on updated close evidence remain pending. Keep integration under #443.
