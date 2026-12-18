# Workload and memory audit after round eight

This supplement was prepared after the panel. The reviewer opinions apply to the original three artifacts.

## Fit and timing subset

- [small](../../../evidence/phase-6/repair/small.json) · 6,200 rows. Complete 200, unsupported 0, other refusals 0, omitted 0. All 20 timed heads complete. SHA-256 314f11c4586087095933f41d910e3bba288eaef56ce3432d7469f47c7d1677da.
- [large](../../../evidence/phase-6/repair/large.json) · 620,000 rows. Complete 200, unsupported 0, other refusals 0, omitted 0. All 20 timed heads complete. SHA-256 56b10a9b4c426c4b50f1de1e2aa83b890e69c277a937adb76496f242a945c27f.

The predeclared order is identical at both scales. No refused head contributes to timing.

- q_join_00
- q_join_01
- q_join_02
- q_join_03
- q_join_04
- q_join_05
- q_anti_00
- q_anti_01
- q_anti_02
- q_anti_03
- q_filter_00
- q_filter_01
- q_filter_02
- q_filter_03
- q_aggregate_00
- q_aggregate_01
- q_aggregate_02
- q_exact_00
- q_exact_01
- q_recursive_00

## Observed variation

The following paired evaluation times exclude setup and close. Both arms run on prepared snapshots. Times are in seconds. Repetitions shared beast-3 with other work. Within-run variation cannot isolate the effect of contention.

| Scale | Repetition | DuckDB | Python |
|---|---:|---:|---:|
| small | 1 | 0.030296 | 0.015758 |
| small | 2 | 0.033162 | 0.015695 |
| small | 3 | 0.029964 | 0.016079 |
| small | 4 | 0.029129 | 0.024681 |
| small | 5 | 0.029283 | 0.024417 |
| large | 1 | 0.040315 | 0.592358 |
| large | 2 | 0.040912 | 0.610088 |
| large | 3 | 0.040629 | 0.612528 |

## Memory evidence

| Scale | Highest driver high-water mark in bytes | Largest post-evaluation sum of live RSS in bytes |
|---|---:|---:|
| small | 127,107,072 | 238,944,256 |
| large | 3,054,862,336 | 2,876,964,864 |

The driver records its own high-water mark and one combined RSS sample per evaluation. DuckDB observations include two processes and Python observations one. A synchronized process-tree peak is unknown. The configuration restricts the engine buffer manager. It does not cap total RSS. Leave the process-tree peak criterion open.

A fresh private session on beast-3 with DuckDB 1.5.5 reported 244.1 MiB for memory_limit, one thread and zero bytes of temporary space. Summing 0 through 999,999 returned 499999500000. The native configuration test checks the 256MB argument and disabled spill. The separate pressure test uses a reduced 1MB limit to provoke OutOfMemoryException. Neither test measures the worker peak at 256MB.

## Lint exception

The [owner decision](../../phase-6-gate.md) has SHA-256 6f9392cf61f66ea1476c501657d800909f67a0fc835c8d341679b93d579c62ff. Only the byte-identical historical 116 findings are allowed. The [baseline](../../../evidence/ruff-baseline.txt) and the final close lint output have SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The first close verification script looked for p3.ruff after copying the baseline as p2.ruff. A separate run with the matching filename completed every check. No source change or additional panel was involved.
