# NJ1 A/A calibration failed

212 replicas, 2120 cold comparator invocations. Run outcomes: {'complete': 2120}.

| Replica class | Passed | Failed | Statistic unavailable |
|---|---:|---:|---:|
| narrow | 78 | 2 | 0 |
| wide | 69 | 11 | 0 |
| decision | 38 | 2 | 0 |
| descriptive | 11 | 1 | 0 |

The largest normalized lane difference was 2.134 on `wide-inconsistent-8-1000-3`. Its A and B medians were 507.714 ms and 454.362 ms. The inclusive threshold is 1.000.

## Above-threshold replicas

| Replica | A median (ms) | B median (ms) | Difference / allowance |
|---|---:|---:|---:|
| wide-inconsistent-8-1000-3 | 507.714 | 454.362 | 2.134 |
| wide-fit-8-10000-9 | 1975.194 | 1790.096 | 2.068 |
| wide-fit-8-10000-8 | 2098.685 | 2310.028 | 2.014 |
| wide-inconsistent-8-10000-3 | 1563.276 | 1422.310 | 1.982 |
| wide-inconsistent-8-10000-9 | 1605.634 | 1757.049 | 1.886 |
| decision-C2-12-10000-0 | 2273.618 | 2485.860 | 1.867 |
| wide-fit-8-1000-0 | 345.679 | 391.181 | 1.820 |
| wide-fit-8-10000-7 | 2319.691 | 2530.252 | 1.815 |
| wide-fit-8-1000-8 | 419.582 | 375.191 | 1.776 |
| wide-inconsistent-8-10000-8 | 1421.546 | 1531.543 | 1.548 |
| decision-C2-12-10000-4 | 2805.261 | 2608.693 | 1.507 |
| descriptive-grid-4-10000-0 | 1329.965 | 1422.343 | 1.389 |
| narrow-inconsistent-2-1000-2 | 369.353 | 335.322 | 1.361 |
| narrow-fit-2-1000-1 | 461.881 | 430.925 | 1.238 |
| wide-fit-8-10000-3 | 3723.764 | 3930.857 | 1.112 |
| wide-fit-12-1000-1 | 507.893 | 482.413 | 1.019 |

## Decision workloads

| Cell | Completed runs | Median cold wall time (s) | Median sparse search including reduction and verification (ms) |
|---|---:|---:|---:|
| S1 | 100 | 0.325 | 1.2 |
| S2 | 100 | 0.370 | 2.2 |
| C1 | 100 | 0.415 | 10.9 |
| C2 | 100 | 2.570 | 15.7 |

The largest observed process-tree peak was 306.58 MiB. The raw records retain stage timings, selected search paths and checker verdicts. [Manifest](manifest.json) · [Independent certificates](certificates.json) · [Raw cold runs](attempts.jsonl) · [Per-replica decisions](scores.json)

