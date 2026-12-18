# DuckDB phase 6 · Set semantics and bounded filters

The candidate at 57214a601362d01da72adda7603615327ef83030 repairs the [round-seven findings](../../../notes/reviews/close-r7/FINDINGS.md). This is private implementation evidence. Independent repair review and a fresh close panel with four valid reviews remain pending. Leave registration inactive and #443 open.

## Public reproductions

On beast-3 with DuckDB 1.5.5, project the pair (1,1) from distinct Integer proofs after a Decimal equality filter. Each qualifying binding consumes one unit. The temporary relation passed to later strata now contains one tuple. Both a self-join and a grouped sum returned the same single pair as Python at 1, 315, 316 and 10,001 proofs. The [earlier results](../../../notes/reviews/close-r7/strata.txt) show the previous false refusal at 316 and the false unavailable sum at 10,001. The native regression also checks multiple distinct tuples after an aggregate projection.

| Public evaluation, seconds | DuckDB | Python | Outcome |
|---|---:|---:|---|
| 100,000 proofs | 1.6958 | 2.3124 | One pair on both |
| 100,001 proofs | 1.6808 | 2.3043 | DuckDB resource-limit with no rows, Python one pair |
| Selective equality first | 1.0053 | 1.3141 | Both return (−2,−2) |
| Selective equality second | 1.0336 | 1.8857 | Both return (−2,−2) |

These are separate observations after snapshot preparation, including initial worker startup. The second row is the required over-limit refusal. The two mixed-filter cases use 100,001 different source values from −50,000 through 50,000 with a fixed target of −2 and a nonnegative proof check. The intermediate candidate before the filter repair timed out at 5.5104 seconds including cleanup when the selective predicate came second. The original public 100,000-proof case timed out in three of three runs. A further native regression verifies worker reuse after a recoverable refusal. No deadline or work limit changed.

## Numeric and ordering controls

The private worker charges proofs before removing duplicate projected tuples. It batches insertion with the typed JSON loader. Repeated pure head inputs can share a projection. It reuses a filter decision only for the same ordered operands on adjacent rows. Direct comparisons can prune within the first eight predicates, stopping at an unproved operation. Long exact operands retain the row for ordered checks. All predicates still run in order on the surviving rows. This bounds the optional SQL optimization without capping the accepted filter count.

For a Decimal value of 1 and a sequence of inequalities against distinct integers encoded as Decimal literals, the provisional implementation produced 1,394,722 SQL bytes and 33,152 parameters at 256 comparisons. At 16, 32, 64, 128 and 256 comparisons the final statement held at 1,954 bytes and 44 parameters. A later false filter still rejects the binding. A private control combined a String containing a quote, newline and non-ASCII characters with Rational −7/11 and the signed 64-bit minimum. Both predicate orders returned exactly one expected tuple. A separate NUL-bearing input was outside the declared String domain and refused as unsupported.

Final rounded Float heads remain supported. The session refused a subsequent self-join and direct comparison on a rounded mean before execution. The existing 38-digit intermediate proof, positive recursive closure, negative higher stratum and failure propagation checks still pass. This evidence does not extend to arbitrary Float intermediates, general recursion or all predicate shapes.

## Fixed 20-head measurements

The [small](small.json) and [large](large.json) ledgers preserve all 200 ordered questions at each scale. All 200 matched Python at each scale with no unexpected outcome. The driver ran five small and three large paired repetitions, with one worker thread, a 256 MB setting and a five-second request deadline. Benchmarks and focused tests used separate processes on the same machine and overlapped. Do not attribute a difference between revisions to a single optimization.

| Seconds | 6,200 rows | 620,000 rows |
|---|---:|---:|
| DuckDB warm evaluation median | 0.02996 | 0.04063 |
| Python batch evaluation median | 0.01608 | 0.61009 |
| DuckDB fresh total | 0.59875 | 3.05041 |
| Python fresh snapshot with one batch | 0.26723 | 3.18858 |
| Python fresh snapshot with 20 single evaluations | 0.32381 | 2.98267 |
| Separate native ingest probe | 0.004746 | 0.013487 |
| Compile 27 clauses | 0.000235 | 0.000280 |
| Execution | 0.022485 | 0.027269 |
| Collection and decode | 0.001739 | 0.001816 |
| Validation | 0.000550 | 0.000567 |
| Group setup at 1, 10, 100 | 0.001245, 0.004657, 0.038649 | 0.001332, 0.004682, 0.041260 |

The large warm batch was about 15 times faster than Python on this selection. Small favored Python at the full batch. Fresh large DuckDB beat the Python batch total but trailed the repeated-call total. The first faster tested warm prefix had size one at both scales. The small wins were 1, 2, 4 and 8, and the large wins also included 16 and 20. No population crossover was measured. Stage probes are independent of total-time samples. The observed RSS samples included two DuckDB-arm processes or one Python process. Maximum sampled aggregate RSS was 238,944,256 bytes on small and 2,876,964,864 bytes on large. These samples do not measure a process-tree peak or the worker memory limit.

## Verification

The [verification record](verification.json) includes source hashes, all red and green summaries, controller checks, supervisor probes and frozen commands. Five native failures preceded each of the first two repairs. The final size regression failed before the pruning cap. After the three measured turns the native module passed 87 tests and the default module passed eight. The complete focused selections passed 158 direct, 78 consumer, 455 affected, 78 parity corpus, 204 additional and 940 guard tests plus the measurement smoke. Counts overlap. The supervisor regenerated the component and dynamic inventories. The direct query count remains 301. Strict component checks passed. The optional rules inventory is unconfigured. Ruff exited 1 with byte-identical output to the [116-finding baseline](../../../evidence/ruff-baseline.txt), within the [owner exception](../../../notes/phase-6-gate.md).
