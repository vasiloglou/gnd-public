# Memory during the 20-question comparison

Read the [comparison](../phase-4/comparison.md) with one peak resident memory measurement per corpus. Each run timed all four methods in a single process. Each sample observed the highest resident memory reached by that process up to that point. The repeated values in the latency table cannot measure how much memory any individual method needs.

| Corpus | Samples | Peak bytes | Peak MiB | First sample at that peak |
|---|---:|---:|---:|---|
| [small](../phase-4/small.json) | 20 | 90,767,360 | 86.6 | cold, repetition 2 |
| [large](../phase-4/large.json) | 12 | 2,020,442,112 | 1926.8 | cold, repetition 1 |

Repetitions start at 1 in this table. The small run reached its final high-water mark during the second repetition. The large run had already reached its maximum by the first sample, after repeated loading. Every later sample inherited that value. This includes any earlier setup in the same process. The later correctness workers are excluded.

To reproduce, take the maximum of rss_process_high_water_bytes across all samples in each raw file and divide by 1,048,576 for MiB. The samples increase or stay flat throughout each run. The time comparison stands independently. Comparing memory by method would require a separate experiment with isolated processes.
