# DuckDB 1.5.5 · Phase 7 private qualification

Measured application a2e6b02bd17452fd6df1882e495b4800654a32dd. Source and tools manifest ae95674365abc7451a573ce2db208729fb4d4ad442069c19e25b30720dbb1320 verified before and after runs on beast-3. [Verification](verification.json) includes the approvals’ unchanged Ruff exception. Direct 159, native 105, measurement 1, consumers 78, affected 456, corpus 78, guards 940 and layer and policy tests 204 passed. Counts overlap. Strict component checks passed. Ownership remains advisory.

## Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

The [phase 6 controls](../../phase-6/repair/results.md) and repeated native suite cover signed Integers, canonical Decimal and Rational with 38-digit intermediate checks, exact equality pruning through 18 characters with longer operands checked separately, and final-only rounded Float output. Positive binary reachability passed cycle, diamond, empty and negative higher-stratum controls. Broader recursion and arbitrary projection types remain unqualified.

Each of four runs matched all 200 synthetic heads, expected answer digests, generator, inputs, Python oracle, worker and fixed 20 timed heads against phase 6. Zero missing, refused or unsupported cases in this workload. Five paired samples at 6,200 rows and three at 620,000. See [small](small.json) and [large](large.json). Times in seconds. Timing runs used no external observer and followed focused testing. An initial shell expansion error stopped before the timing driver launched. Both observed runs completed separately alongside focused checks.

| Rows | DuckDB warm median | Python warm median | DuckDB fresh | Python prepared | Python repeated | Crossover reported by driver |
|---:|---:|---:|---:|---:|---:|---:|
| 6200 | 0.032759 | 0.017161 | 0.655120 | 0.288826 | 0.347169 | 1 |
| 620000 | 0.039677 | 0.567156 | 2.919105 | 3.114230 | 2.890176 | 1 |

Warm DuckDB was about 14.3 times faster on the large workload and slower on small. Fresh DuckDB also trailed repeated Python in these runs. No general acceleration or break-even guarantee follows from the sampled crossover.

## F5 · Memory

The Darwin observer and summary in [the original memory report](../../close/memory-r9/results.md) were reused byte for byte. Trace and process statistics in the adjacent memory directory preserve ordinal identifiers. All memory values below are bytes. Sample gaps are nanoseconds.

| Scale | Polls | Most readable processes | Highest group RSS | Highest group footprint | Driver wait4 RSS | Largest observed child lifetime footprint | Longest gap | Failed reads |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| small | 7870 | 5 | 371965952 | 248646128 | 127287296 | 80921200 | 1660000 | 16 |
| large | 97529 | 5 | 1562558464 | 1456098016 | 1417592832 | 105906848 | 8993000 | 16 |

The observer enumerates the driver group including helpers and workers. Sequential readings can miss short peaks or exited processes and RSS can double-count shared pages. Cumulative driver and child high-water values need not coincide. The 256MB connection setting with one thread and no spill governs DuckDB allocations. It gives no ceiling for the driver or the process group.

## Round nine repairs and limits

- F1. The [independent probes](probes.txt) used 20,000 six-column rows copied twice. A one-row filter returned 1 and a grouped count returned (1, 20000) at both 1,000 and 10,000. Overflowing prefixes were discarded. In the wide case, ordering the one-row answer first preserved it. A deliverable 110,000-cell first head still incurred resource-limit with no partial rows. The next call succeeded. The 100,000-cell transfer budget remains distinct from proof and caller limits.
- F2 and F3. Empty and populated String sum, bad projection and String post-filter controls all refused before SQL. Missing roles and incomplete components returned controlled refusals. The first implementation exposed a lint issue corrected on turn two. Twelve API cases and one missing-component regression failed before turn three. All 21 API cases and the new regression then passed. Two earlier refused attempts remain in the private ledgers. The new qualified 0.2.91 route completed the repair without another refusal. The three measured turns recorded 23, 25 and 7 observations with no trace issues.
- F4. The owner amended C3 to private testing only. The unmodified registry still returns unqualified-backend. Integration under #443 owns registration, shared plumbing and parity checks before any public use.

Independent review of this phase and four valid reviews on updated close evidence remain pending.
