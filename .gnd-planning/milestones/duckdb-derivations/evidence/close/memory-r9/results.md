# DuckDB · Memory and repeated timing measurements

The [prior round](../../../notes/reviews/close-r8/FINDINGS.md) identified missing peak evidence and timing interference. The supervisor repeated the original workload on beast-3 for the same DuckDB 1.5.5 candidate. Source and tools manifest SHA-256 3aaebec65fe0471e9b85e2655528b541fd53333fc902bd2a93c6565152196360. Each run checked the manifest before use and again on completion. All four runs completed all 200 heads, with zero refusals, unsupported cases or omissions. Every per-head answer digest, the Python reference digest and the input and generator digests matched phase 6. All 20 predeclared heads ran at both scales.

## Whole-run memory

The observer launches the unchanged driver in its own process group. From startup through teardown, it enumerates the group and reads resident bytes and physical footprint from Darwin for each member. Report the largest sum at one polling instant for each metric independently. The observation includes the driver, coexisting DuckDB workers, multiprocessing helpers and any visible sampling subprocesses. The observer stays outside the group. Memory columns use bytes.

| Scale | Polls | Most readable processes | Peak observed group RSS | Peak observed group footprint | Driver RSS high-water via wait4 | Largest child kernel footprint high-water observed |
|---|---:|---:|---:|---:|---:|---:|
| small | 7,160 | 5 | 372,031,488 | 262,687,504 | 127,746,048 | 80,888,432 |
| large | 80,356 | 5 | 2,886,729,728 | 2,795,999,096 | 2,727,772,160 | 104,530,544 |

- small · [trace](peak-small.csv.gz) and [statistics](stats-small.json). Median gap 1.517 ms, p99 1.551 ms, largest 3.028 ms. 19 process reads failed. At the highest combined RSS sample, the individual contributions in bytes were 126,894,080, 21,708,800, 109,838,336, 1,687,552, 111,902,720.
- large · [trace](peak-large.csv.gz) and [statistics](stats-large.json). Median gap 1.517 ms, p99 1.557 ms, largest 6.372 ms. 15 process reads failed. At the highest combined RSS sample, the individual contributions in bytes were 2,727,755,776, 21,626,880, 137,347,072.

RSS can double-count shared pages. The physical footprint is a separate kernel metric. Reads within one poll are consecutive. Short-lived processes and spikes between polls can be missed. The observer requests a 1 ms sleep and tracks actual gaps. Failed reads are excluded. Kernel lifetime maxima for children are recorded up to each last successful read. The sum of separate maxima need not occur at one instant. The group maxima above measure observed concurrent use. No exact continuous-time maximum or total RSS ceiling is claimed.

The requested DuckDB memory_limit is 256MB per connection with one thread and no spill. A separate private session reported 244.1 MiB, one thread and zero bytes of temporary storage. The native pressure test forces an allocation failure under a test-only 1MB setting. These checks establish the setting and failure behavior. The engine setting does not constrain all driver and process memory.

## Timing without the external observer

The two timing runs followed the observed runs sequentially. The coordinator withheld other project test and benchmark runs during timing. Host caches may be warm and unrelated host activity was uncontrolled. The warm columns compare batch evaluation alone on prepared snapshots. Fresh totals include setup, evaluation and close. Times are in seconds.

| Scale | Pairs | DuckDB warm median | DuckDB range | Python warm median | Python range | DuckDB fresh median | Python fresh batch median |
|---|---:|---:|---:|---:|---:|---:|---:|
| small | 5 | 0.030318 | 0.030197–0.031085 | 0.015869 | 0.015638–0.026761 | 0.607827 | 0.274009 |
| large | 3 | 0.037195 | 0.037067–0.037424 | 0.538886 | 0.534933–0.540292 | 2.754104 | 2.893025 |

The timed runs use all of the following heads, in this order.

q_join_00, q_join_01, q_join_02, q_join_03, q_join_04, q_join_05, q_anti_00, q_anti_01, q_anti_02, q_anti_03, q_filter_00, q_filter_01, q_filter_02, q_filter_03, q_aggregate_00, q_aggregate_01, q_aggregate_02, q_exact_00, q_exact_01, q_recursive_00

## Reproduction and provenance

[Observer](observe.c.txt) and [summarizer](summary.py.txt) are supervisor evidence. Use a Darwin SDK with libproc. Restore the two filenames without .txt. Run in the benchmark environment with the checked source root on PYTHONPATH. Repeat the following for each scale, followed by the unmonitored commands. The raw trace replaces OS process identifiers with ordinals for retention. The [verification record](verification.json) includes original and normalized digests. In the driver records $RUN and $RUNTIME stand for the run and interpreter roots.

```sh
clang -O2 -Wall -Werror observe.c -o observe
for scale in small large
do
  ./observe peak-$scale.csv python -m tools.measure_duckdb_derivations --scale "$scale" --out peak-$scale.json
  gzip peak-$scale.csv
done
for scale in small large
do
  python -m tools.measure_duckdb_derivations --scale "$scale" --out quiet-$scale.json
done
python summary.py
```

- [peak-small](peak-small.json) · 9eaab03b5149e95b3eb0625edcb6ef02eb7f57848e7ac88dc3735824ce4b9507
- [quiet-small](quiet-small.json) · d1d2d48918cba58935648cd9735911aa262842d95abdf3f0b995c943f8eb1d0d
- [peak-large](peak-large.json) · d7ed9e770a4eef82c6714e065f750c1946737670521607ea81db636a0e569279
- [quiet-large](quiet-large.json) · 28e76b2859fcc844bd1ff88e5b4c495290ada5c904f055d96543dc2524c5590a
