# DuckDB · question sweep

[Record audit](../evidence/close/record-audit-r10.json) verifies the numbered records and their referenced bytes at the recording commits. Expanded review patches match the original brief hashes. The prior six phase statuses show superseded files on the current tree. The seventh review covered the latest repair. Earlier findings inform the decision but do not count as reviews of new bytes.

## Which SQL numeric bounds, recursion forms and performance claims survived differential testing?

[Results](../evidence/close/results-r10.md) bind the private 1.5.5 adapter to two frozen populations. Exact signed Integer, canonical Decimal and Rational with guarded 38-digit intermediates survived within the stated subset. Float is final-only and rounded. Supported recursion covers positive binary closure with cycle, diamond and empty controls plus a negative higher stratum. Reject unsupported shapes without fallback. Verify both proof-path deduplication and work spent before deduplication.

## Disposition by record

- **001 and 002**. Use the in-memory snapshot first. Keep direct physical database binding with the integration maintainer under #443. Keep one worker per snapshot and charge all intermediate work. No interchange round trip. C2 resolved exact arithmetic, domain count, unavailable aggregate propagation and an independent answer in the same batch.
- **003 and 004**. The latest small setup samples at 1, 10 and 100 groups were 0.001900, 0.005912 and 0.045482 seconds. Large samples were 0.001314, 0.004441 and 0.040149. No constant overhead assumption. Keep arbitrary mixed failure ordering with the integration maintainer under #443 before registration. The exercised unavailable, overflow, work refusal and malformed combinations remain distinct.
- **005, 006 and 007**. Carry the guarded numeric and recursion limits forward. The earlier private admission and repeated-proof concerns are superseded by explicit controls. Use the [round nine ledger](reviews/close-r9/FINDINGS.md) with the [phase 7 responses](../evidence/phase-7/repair/results.md). An eligible one-row output no longer inherits unrequested transfer costs. A truly deliverable result above the private cell limit still refuses safely.
- **008**. The [owner's amendment](phase-7-spec.md) supersedes the public enablement condition in C3. Keep the engine private. The integration maintainer owns parity, shared writer coordination, supported-version checks, residual typed filters and registration in #443. Unsupported Boolean ordering stops the translation. A coding assistant must obtain a proven equivalent before extending coverage.
- **Performance**. Require a lower warm median for an acceleration claim. Only the large fixed subset met that test. Neither the fresh comparison nor two synthetic workloads prove a production advantage. No release decision. The engine setting is not a limit on total memory.
