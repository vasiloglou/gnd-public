# NJ1 A/A calibration failed

212 replicas, 2120 cold comparator invocations. Run outcomes: {'complete': 2120}.

| Replica class | Passed | Failed | Statistic unavailable |
|---|---:|---:|---:|
| narrow | 74 | 6 | 0 |
| wide | 68 | 12 | 0 |
| decision | 37 | 3 | 0 |
| descriptive | 11 | 1 | 0 |

The largest normalized lane difference was 4.080 on `descriptive-grid-12-10000-0`. Its A and B medians were 2576.073 ms and 3101.573 ms. The inclusive threshold is 1.000.

## Above-threshold replicas

| Replica | A median (ms) | B median (ms) | Difference / allowance |
|---|---:|---:|---:|
| descriptive-grid-12-10000-0 | 2576.073 | 3101.573 | 4.080 |
| narrow-fit-4-100-6 | 526.933 | 626.154 | 3.766 |
| decision-C2-12-10000-9 | 2591.275 | 2240.818 | 3.128 |
| narrow-fit-4-1000-9 | 643.543 | 575.520 | 2.364 |
| wide-inconsistent-12-1000-0 | 828.034 | 922.241 | 2.275 |
| wide-fit-8-10000-9 | 3316.499 | 3021.212 | 1.955 |
| wide-fit-12-1000-6 | 974.178 | 890.188 | 1.887 |
| narrow-fit-4-100-7 | 569.809 | 524.336 | 1.735 |
| wide-fit-8-10000-1 | 2149.601 | 1989.984 | 1.604 |
| decision-C2-12-10000-2 | 2509.158 | 2327.130 | 1.564 |
| wide-inconsistent-12-1000-1 | 900.438 | 839.316 | 1.456 |
| wide-fit-8-1000-4 | 614.582 | 658.974 | 1.445 |
| wide-inconsistent-12-1000-3 | 825.489 | 879.943 | 1.319 |
| narrow-inconsistent-2-1000-5 | 528.044 | 561.407 | 1.264 |
| wide-inconsistent-12-1000-2 | 793.813 | 843.826 | 1.260 |
| narrow-inconsistent-2-1000-1 | 478.856 | 510.290 | 1.257 |
| wide-inconsistent-8-10000-9 | 2941.169 | 3119.828 | 1.215 |
| narrow-fit-4-100-2 | 532.545 | 563.512 | 1.163 |
| decision-S2-12-1000-5 | 567.215 | 536.401 | 1.149 |
| wide-inconsistent-8-10000-4 | 2760.635 | 2621.306 | 1.063 |
| wide-inconsistent-8-10000-6 | 2951.858 | 2806.985 | 1.032 |
| wide-fit-12-1000-7 | 935.449 | 890.668 | 1.006 |

## Decision workloads

| Cell | Completed runs | Median cold wall time (s) | Median sparse search including reduction and verification (ms) |
|---|---:|---:|---:|
| S1 | 100 | 0.520 | 1.8 |
| S2 | 100 | 0.536 | 3.1 |
| C1 | 100 | 0.479 | 12.8 |
| C2 | 100 | 2.250 | 13.3 |

The largest observed process-tree peak was 309.44 MiB. The raw records retain stage timings, selected search paths and checker verdicts. [Manifest](manifest.json) · [Independent certificates](certificates.json) · [Raw cold runs](attempts.jsonl) · [Per-replica decisions](scores.json)

