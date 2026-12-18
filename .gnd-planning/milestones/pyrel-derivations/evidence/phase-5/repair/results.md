# PyRel 2.5.0 on DuckDB 1.5.6

The private candidate at 678877167af469257f71a3b3954daddf9213f98e met the five-second target in the final run. This demonstrates the timing of the tested inputs on beast-3. Python was faster on both scales. Earlier misses remain evidence against unconditional qualification. The [phase specification](../../../notes/phase-5-spec.md) and [prior measurements](../../phase-4/repair/results.md) remain in force. Independent repair review and four valid close reviews are still required. No registration, publication or closure of #443.

## Runtime and input checks

The [installation guide](../../../../../../docs/reference/pyrel-derivations.md) uses a dedicated interpreter. The [2.5.0 distribution](https://pypi.org/project/relationalai/2.5.0/) requires DuckDB at least 1.5.6 and below 2. The selected isolated pair ran on Python 3.13.18. The historic 1.30.1 and 1.5.5 tutorial environment is unchanged. The worker checks both distributions before executing generated code. With the old pair the private worker reports missing-runtime. The public supervisor reports execution-failure with no extensions. Removing the deployment configuration selected an incompatible engine. The working local configuration sets the internal and public schemas with an in-memory connection. The initial installation compatibility probe took about 8.86 seconds and is separate from request timing.

The compiler now passes explicit .json model buffers to GND's strict JSON reader. It preserves mapping, depth, finite number, duplicate key, size and integer checks. YAML and untagged inputs retain the exporter reader. Three same-buffer probes on the 82,455-byte corpus model took 0.115–0.121 seconds through the YAML parser versus about 0.002 seconds for JSON decoding alone. The candidate also walks the decoded values to enforce exporter bounds. Preparation and native runtime costs vary between runs. The reader measurement alone cannot explain the end-to-end difference.

## Workload

The [small](small.json) and [large](large.json) ledgers preserve source and population hashes, exact questions, outcomes, launch timestamps, process observations and samples. Each retains 200 questions, 168 supported with matching answers, 30 unsupported domain counts and two joins refused for resources. The same 15 of the fixed 20 timing heads ran before the coverage sweep and in later fresh batches. No fallback. The first comparable request starts a fresh interpreter. Later requests also use separate interpreters.

| Seconds | 6,200 rows | 620,000 rows |
|---|---:|---:|
| First preparation | 0.2477 | 2.3158 |
| First evaluation and cleanup | 1.5651 | 1.5022 |
| First total | 1.8127 | 3.8180 |
| Later PyRel totals | 1.6846, 1.6993, 1.6841, 1.6812, 1.6871 | 3.9915, 4.0136, 3.9894 |
| Later median total | 1.6846 | 3.9915 |
| Median preparation | 0.2419 | 2.4182 |
| Median evaluation and cleanup | 1.4448 | 1.5781 |
| Paired Python median total | 0.2566 | 2.4432 |

The request deadline covers compilation through validated return. The separate end-to-end measurement includes snapshot preparation and cleanup. Neither clock missed in the final run. Median columns are calculated independently. Of 206 and 204 public calls, 176 and 174 started a compiler, respectively. The 174 and 172 launched workers each recorded a request read, response write and successful return. These counts exclude internal engine copies. Parent peak RSS was 89,145,344 and 2,022,096,896 bytes, respectively. The child high-water readings of 333,529,088 and 333,905,920 bytes do not measure a simultaneous process-tree peak.

## Earlier attempt and verification

Before the reader change, the isolated 2.5.0 pair at small scale had a first total of 1.8137 seconds. The large first batch took **5.0682 seconds** including 2.8372 seconds of preparation and 2.2310 seconds for evaluation and cleanup. The later large totals were 4.8448, 4.9982 and 4.8732. Its large driver exited 1. No results were discarded. See before_json_reader in the [verification record](verification.json) for both earlier reports and the source digests. Host workloads differed. The earlier environment also missed several deadlines.

The first pin tests failed six times on the prior code. The initial port passed 78 default tests but failed 20 of 21 native cases. Correcting the deployment schema and testing refusal at the appropriate boundary brought all 21 to green. Four new strict-reader regressions failed against the prior compiler. The revised module passed 82 default and 21 native tests. The final selections passed 181 direct, 78 consumer, 600 affected, 204 additional and 940 guard cases plus the measurement smoke. Selections overlap. Strict component checks passed. The dynamic inventory records one return annotation and no direct query changes. The optional rules inventory is unconfigured. The only nonzero frozen check was the owner-approved byte-identical [116-finding Ruff baseline](../../../evidence/ruff-baseline.txt).

The original controller's third work reservation stopped on a rejected write. No candidate file changed, as confirmed against all seven earlier file hashes. The audit retained the charge and gap. A separately authorized qualification and one measured turn supplied the strict-reader change. The supervisor regenerated inventories. The verification record includes observed counts for all three completed implementation turns. No further reviews were included.
