# Soufflé phase 5 · Clause identity and worker cleanup

The candidate at 7b0461342e5984b152b14d6094529822bfe81cf7 addresses the [round seven findings](../../../notes/reviews/close-r7/FINDINGS.md) on the private backend. The [phase gate](../../../notes/phase-5-gate.md) covers measured implementation and local verification.

## Clause coverage

Before bounding work, compare selected components and normalized clauses with the source model. A repeated, missing or altered clause causes refusal. On beast-3 two input edges and the forward and reverse branches produced four rows in the public control and four in the native bundle, with a work bound of four. Removing the second branch from the private plan previously gave a bound of two and four results. The same partial plan now refuses with malformed-result.

Two default tests failed before the first change. The first candidate passed 46 default tests but failed four signed endpoint cases because the validated YAML reader represents zero with an Integer subclass. The second change compares scalar categories and values, retaining Boolean, Integer and Float distinctions. The final selection passed 54 default and 15 native tests.

## Process supervision

The supervisor waits for group disappearance within the remaining one-second allowance after reaping the leader, then attempts directory cleanup. A failed cleanup overrides an otherwise successful result. An earlier refusal is preserved. The tests exercise a surviving group through the deadline and verify that an absent group receives no further signal. The separate five-second request deadline is unchanged.

The supervisor repeated the early exit probe six times with a sleeping descendant and six times with one that acknowledged ignoring SIGTERM before its leader exited 7. No descendant PID was visible on entry to directory cleanup or after the allowance in any run. All requests returned execution-failure. Previously the resistant PID was visible at cleanup six times. A PID can denote a zombie. These checks do not establish behavior under every scheduler or after loss of the parent itself.

## Measurements on beast-3

[Small](small.json) and [large](large.json) retain every one of the 200 generated questions per scale. Both runs used the same 64-bit Soufflé 2.5 binary with SHA-256 0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c. The driver observed no mismatches or omissions. The timing columns are medians in seconds over individual successful head requests, pooled across repetitions of the eligible subset of 20 selected questions. Neither column estimates a 20-head batch.

| Base rows | Fit | Unsupported | Resource refusal | Timed heads | Repetitions | Python | Soufflé |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 129 | 69 | 2 | 12 | 5 | 0.005848 | 0.546401 |
| 620,000 | 129 | 69 | 2 | 12 | 3 | 0.004834 | 1.090773 |

Other checks ran concurrently. RSS reports are cumulative high-water marks. Direct child accounting omits grandchildren. No process census or general speedup is inferred. Source and executable hashes were checked before and after measurement. The ledger replaces the runtime directory with $RUNTIME and retains raw and normalized digests in [verification.json](verification.json).

## Verification and scope

The [verification record](verification.json) includes intermediate failures, exact focused check results, supervised turns and probe output. The final selections overlap. Strict component checks passed. The snapshot projection helper returns existing fact rows and cannot verify the selected derivation clauses. The new projection uses the same clause iterator as plan construction. The optional rules inventory is absent. Four dynamic lookups were recorded. Direct reads stayed at 304 against a ceiling of 365.

Ruff exited 1 with output identical to the [116-finding baseline](../../ruff-baseline.txt) under the approved exception. Independent review and a new four-review close panel are pending. Shared supervisor integration and registration remain with #443.
