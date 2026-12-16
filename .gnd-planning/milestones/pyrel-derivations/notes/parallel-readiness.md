# Parallel readiness for pyrel-derivations

Working draft for [#443](https://github.com/vasiloglou/gnd-public/issues/443). No plan, spec or execution approval is recorded here. Base b6a9f8817d73c5357795917ce5cc964c14c7130a contains the [Python contract close](../../derivation-backends/004-milestone-close.md). The recorded comparison covers CPython 3.14.7 only. No external engine inherits that result.

| Phase | Prerequisite | Spec | Review, decision and completion | Next observation |
|---|---|---|---|---|
| 1 | #27 merged, plan ruling required | [Draft](phase-1-spec.md) | None yet | Use a private worker per batch to retrieve inferred rows independent of divergent claims. Verify the installed PyRel and DuckDB versions. |
| 2 | Recorded phase 1 | Pending | None yet | Compare the shared matrix, recursion and precision refusals. Track launches and input copies. |

## Integration

The original phase draft proposes a module inside derivation_backends. The merged contract uses src/gnd/derivation_backends.py. Prefer a sibling src/gnd/derivation_backend_pyrel.py to preserve that import. Keep the first implementation private until the engine demonstrates its declared matrix and refusals.

The current process boundary already spawns per request. Account for interpreter isolation and transfer costs within one deadline. Reject narrowing before dataframe conversion. Isolate PyRel from the SQL adapter and never infer parity from shared DuckDB execution.

Sequence registry, package, layer map, RF6 successor, disclosure and common documentation edits through one writer. Refresh the other branches and rerun affected checks before reporting parity. Freeze case IDs, versions, negative reasons and workload bounds before native runs. Keep each engine's evidence separate. Milestone 31 starts after DuckDB and requires all three decisions for its last phase.

## Initial SHA-256 bindings

    7dbda084fc6d093666055f410939630d20c2162efbae41ef680adb329d47c1f5  .gnd-planning/milestones/derivation-backends/004-milestone-close.md
    694a945371b2e8e8e661b40c124b64fd49ce5aeb5b178ef3167d33dfffd9b6ed  .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    093aec4a1cb58ff4f290503191539c7cf5fc5599e6d80953279a28670c7baac4  .gnd-planning/milestones/pyrel-derivations/notes/phase-1-spec.md
