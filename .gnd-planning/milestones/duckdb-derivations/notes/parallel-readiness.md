# Parallel readiness for duckdb-derivations

Working draft for [#443](https://github.com/vasiloglou/gnd-public/issues/443). No plan, spec or execution approval is recorded here. Base b6a9f8817d73c5357795917ce5cc964c14c7130a contains the [Python contract close](../../derivation-backends/004-milestone-close.md). The recorded comparison covers CPython 3.14.7 only. No external engine inherits that result.

| Phase | Prerequisite | Spec | Review, decision and completion | Next observation |
|---|---|---|---|---|
| 1 | #27 merged, plan ruling required | [Draft](phase-1-spec.md) | None yet | Demonstrate one in-memory ingest and repeated private SQL queries. Check duplicate elimination and covered negation. |
| 2 | Recorded phase 1 | Pending | None yet | Prove bounded exact arithmetic and grouping, including two samples, three proofs and one shared value. |
| 3 | Recorded phase 2 | Pending | None yet | Check transitive closure, resource refusal, and warm versus end-to-end timings. |

## Integration

The original phase draft proposes a module inside derivation_backends. The merged contract uses src/gnd/derivation_backends.py. Prefer a sibling src/gnd/derivation_backend_duckdb.py to preserve that import. Keep the first implementation private until the engine demonstrates its declared matrix and refusals.

The current optional worker closes after each request. Specify how the session keeps one validated ingest across requests, how failures invalidate it and how cancellation works. Keep the five-second shared default unless separately ruled. Decimal and Rational currently fail the shared capability check. Require a typed, bounded extension before admission.

Sequence registry, package, layer map, RF6 successor, disclosure and common documentation edits through one writer. Refresh the other branches and rerun affected checks before reporting parity. Freeze case IDs, versions, negative reasons and workload bounds before native runs. Keep each engine's evidence separate. Milestone 31 starts after DuckDB and requires all three decisions for its last phase.

## Initial SHA-256 bindings

    7dbda084fc6d093666055f410939630d20c2162efbae41ef680adb329d47c1f5  .gnd-planning/milestones/derivation-backends/004-milestone-close.md
    521d66a79b421b56a5bc737a2039f3cd86d9a4dd36a45a9c46c59a13a3ed39af  .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    a3e0453da4e970bb4e6f37601183d9dd8dfc21618c266b760ebf15a9c6e20fd3  .gnd-planning/milestones/duckdb-derivations/notes/phase-1-spec.md
