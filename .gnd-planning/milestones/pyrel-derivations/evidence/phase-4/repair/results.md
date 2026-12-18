# PyRel phase 4 measurements

**Qualification remains blocked.** The first small batch exceeded the five-second deadline. Preserve this failure even though subsequent fresh calls returned usable results. The times below include all failures in the miss count. Each scale used the first 15-head selection before coverage. Later medians describe successful paired calls in seconds.

| Asserted rows | First preparation | First evaluation and cleanup | First total | Pairs | Later PyRel median | Later Python median | Misses including first |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 0.306 | 5.028 | 5.334 (timeout) | 5 | 2.300 | 0.299 | 1 |
| 620,000 | 2.627 | 2.092 | 4.719 (ok) | 3 | 5.039 | 2.876 | 3 |

The 620,000-row first batch finished below five seconds. All three later totals exceeded the target at 5.001, 5.039 and 5.137 seconds. All 172 native worker starts at this scale had matching writes and reads. At 6,200 rows, 174 launches led to 173 writes and reads and one timeout. Neither scale qualifies. The five-second end-to-end target includes preparation. The separate execution budget starts after preparation.

PyRel 1.30.1 used DuckDB 1.5.5 locally on beast-3. The [small ledger](small.json) and [large ledger](large.json) each include 200 questions, 168 supported results matching the reference, 30 unsupported aggregates and two resource refusals. The 15 shared timing heads exclude the unsupported questions. These results apply to the observed host load. The first small batch stopped during program setup, before model creation. Its event sequence ends with controller return and no later response write before the next launch. The earlier phase 3 run recorded a late write. This observation and the explicit lifecycle tests support the cleanup repair. They cannot establish a general latency guarantee.

## Changes and limits

The request owner bounds private compilation and directly supervises the isolated local interpreter using the remaining budget. Output validation uses the same deadline. Cases include a stalled launch, a stalled worker, a descendant after its leader exits, an unrelated process, a subsequent request and the deadline boundary. The new compiler groups compatible selections by ordered primitive signatures and tags each head, preserving typed rows and empty results. The shared checking layer calls the adapter capability without importing the higher-level PyRel module. No fallback, default registration, version substitution or prewarming is used.

The reference to similar components was reviewed. Conformance payload construction, inheritance validation and operation-obligation compilation cannot replace isolated runtime execution. The supervisor regenerated the component and counted query inventories. The first attempts exposed a Darwin group error, test assertions against the wrong result layer and a reverse import. The final controls include all three cases.

## Provenance and remaining decisions

The [verification record](verification.json) binds application e7c7a5af63f43145ba0fb8eb01982973560ab5dc, the original measurements, the red and green checks and the final source hashes. All three measured work turns and qualification finished. The owner separately authorized an unmeasured two-parenthesis formatting correction for ISC004 in derivation_backend_pyrel.py. The before and after Python abstract syntax trees were identical. The earlier run used the earlier hash of that file. Its small and large first batches took 5.292 and 5.653 seconds. Both missed the target. Its deadline misses remain in the verification record. The final measurement used fresh runs at both scales. The host ran other jobs concurrently.

The [phase gate](../../../notes/phase-4-gate.md) allows manual staged checks and the same 116 pre-existing Ruff findings only. The digest is a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. The optional component rules file is absent. The rules check exited 2 and provided no verification. The other required focused checks passed. F1 and F2 of the [fifth review](../../../notes/reviews/close-r5/FINDINGS.md) remain open for qualification. The milestone needs an independent review of the repaired diff, resolution of the timing failures and four valid close opinions on the current evidence. Keep #443 open.
