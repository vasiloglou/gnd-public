# Prepared derivations on one model

All 200 answers matched at both scales. For the fixed 20 questions, including preparation and teardown, batching reduced median elapsed time by a factor of 10.40 on the small corpus and 16.62 on the large corpus. Both met the preselected criterion of a lower median than repeated loading.

## Median elapsed seconds for the same 20 questions

| Asserted rows | Repetitions | Repeated loading | Combined full calculation | Prepared single calls | Prepared batch |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.5922 | 0.0982 | 0.0645 | 0.0570 |
| 620,000 | 3 | 51.7966 | 10.7298 | 2.7683 | 3.1160 |

Prepared single calls had the lowest median on the large corpus, while one prepared batch had the lowest on the small corpus. The threshold compares batching with repeated loading. The runs do not establish a general advantage for batching over prepared single calls.

The arm order alternates between repetitions. Repeated loading opens a single-question model and the entire population per question. The other arms open one 20-question model. Each model includes all 73 asserted types and only the derived rules its questions need. The full paths construct typed relations and apply a bounded projection. The prepared paths open one snapshot and make either 20 calls or one batch call. Timed arms omit conformance and claim checks. The clocks include loading and teardown, with input generation and answer verification outside the timed intervals.

These synthetic questions share a schema, stable identifiers and compatible coverage. The large population contains many rows unrelated to a typical question. Two joins read the larger archive relations. The rest mainly use small relations. These conditions favor reuse and selective execution. The 200-question run checks correctness only. The results leave open the cost of reconciling incompatible models and the speed of downstream workloads. No eight-process comparison was run.

## Input and correctness checks

| Corpus | Population bytes | Individual references | Timed answers per arm | Timed rows per arm | Timed refusals | Full run seconds |
|---|---:|---:|---:|---:|---:|---:|
| [small](small.json) | 316,364 | 200 | 20 | 241 | 0 | 9.13 |
| [large](large.json) | 31,761,809 | 200 | 20 | 241 | 0 | 474.78 |

Seed 443 determines archive order. Each subject has four link targets, archive identifiers match at most once and a five-edge chain exercises recursion. One group has 13 distinct readings. The mix is 60 joins and projections, 40 anti-joins, 40 ordered filters, 30 grouped counts, 20 arithmetic heads and 10 recursive questions. Timing uses the first 6, 4, 4, 3, 2 and 1 of these families. Several rule forms recur with different head names. There are fewer distinct rule shapes than questions.

Each scale compares an independent oracle over generated data with the individual models, combined calculation, full dispatch, prepared single calls and batches of 64, 64, 64 and 8. All comparisons check head order, status and typed row identity including multiplicity. All five answer digests agree. Expected empty answers count as complete. There were no skipped questions or timeouts. Separate tests exercise the zero-row budget and the term:float-overflow refusal.

## Latency and memory

Nearest-rank p95 uses the unit named in each row. Only total medians measure comparable end-to-end work. RSS is the cumulative high-water mark of the timing process at sampling, in MiB. It includes earlier arms and excludes the later reference workers.

| Corpus | Arm | Latency unit | Samples | p95 seconds | Peak RSS observed, MiB |
|---|---|---|---:|---:|---:|
| small | Repeated loading | One question including loads | 100 | 0.037182 | 86.6 |
| small | Combined full calculation | One combined 20-question run | 5 | 0.104121 | 86.6 |
| small | Prepared single calls | One single-head evaluate call | 100 | 0.002069 | 86.6 |
| small | Prepared batch | One 20-head evaluate call | 5 | 0.020468 | 86.6 |
| large | Repeated loading | One question including loads | 60 | 2.775815 | 1926.8 |
| large | Combined full calculation | One combined 20-question run | 3 | 11.265470 | 1926.8 |
| large | Prepared single calls | One single-head evaluate call | 60 | 0.125784 | 1926.8 |
| large | Prepared batch | One 20-head evaluate call | 3 | 0.642670 | 1926.8 |

## Stage medians in seconds

Each median is independent, so these columns need not sum to the median total. The full paths leave release and timer overhead unattributed. Prepared setup includes loading, validation and base construction. Evaluation includes result projection.

| Corpus | Arm | Model | Population | Base | Calculation | Projection | Unattributed | Setup | Evaluation | Close |
|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| small | Repeated loading | 0.147907 | 0.330424 | 0.045968 | 0.062769 | 0.000107 | 0.007066 | — | — | — |
| small | Combined full calculation | 0.021220 | 0.016093 | 0.001619 | 0.056633 | 0.000046 | 0.000488 | — | — | — |
| small | Prepared single calls | — | — | — | — | — | — | 0.043894 | 0.019737 | 0.000356 |
| small | Prepared batch | — | — | — | — | — | — | 0.043948 | 0.012545 | 0.000274 |
| large | Repeated loading | 0.161119 | 38.381855 | 4.036895 | 8.626079 | 0.000285 | 0.590002 | — | — | — |
| large | Combined full calculation | 0.021901 | 1.824958 | 0.222404 | 8.630754 | 0.000067 | 0.029003 | — | — | — |
| large | Prepared single calls | — | — | — | — | — | — | 2.428633 | 0.307434 | 0.019269 |
| large | Prepared batch | — | — | — | — | — | — | 2.471135 | 0.625626 | 0.018384 |

## Reproduction

The [frozen specification](../../notes/phase-4-spec.md) fixes both scales. The machine was beast-3, an arm64 Apple M5 Pro with 18 cores and 64 GiB running macOS 27.0.1, CPython 3.14.10, uv 0.13.7 and the locked GND source. Timing used a single process. After timing, four spawned workers checked the individual references. A four-hour external deadline covered the large run. Both inputs used the same explicit 64 MiB allowance.

Run these commands from the repository root in an isolated checkout. Each JSON file contains the raw samples, tool and input hashes, platform and separate correctness results.

    uv sync --locked --group dev
    uv run python tools/measure_prepared_derivations.py --scale small --out small.json
    uv run python tools/measure_prepared_derivations.py --scale large --out large.json

| Artifact | SHA-256 |
|---|---|
| measure_prepared_derivations.py | 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34 |
| uv.lock | 471e95849bd89db61e95aa161e7a193f17883df736603a4cf83211d00a185961 |
| small.json | 9f1412ca6a46d098e15a4a7cae50b4c84811d26c4b2fb27a7546b59a95bd9a4a |
| large.json | 2d1f506f18c02ad7ae6b4914321591bc845abd9ceee1c1be58facd5c6804c087 |
