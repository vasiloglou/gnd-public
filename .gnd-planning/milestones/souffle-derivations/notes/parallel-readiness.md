# Parallel readiness for souffle-derivations

Working draft for [#443](https://github.com/vasiloglou/gnd-public/issues/443). No plan, spec or execution approval is recorded here. Base b6a9f8817d73c5357795917ce5cc964c14c7130a contains the [Python contract close](../../derivation-backends/004-milestone-close.md). The recorded comparison covers CPython 3.14.7 only. No external engine inherits that result.

| Phase | Prerequisite | Spec | Review, decision and completion | Next observation |
|---|---|---|---|---|
| 1 | #27 merged, plan ruling required | [Draft](phase-1-spec.md) | None yet | Bind complete verified bundles to the captured documents. Refuse projection and exercise cleanup on all exits. |
| 2 | Recorded phase 1 | Pending | None yet | Decide query projection separately. Measure the selected closure against existing input and signed Integer limits. |

## Integration

The original phase draft proposes a module inside derivation_backends. The merged contract uses src/gnd/derivation_backends.py. Prefer a sibling src/gnd/derivation_backend_souffle.py to preserve that import. Keep the first implementation private until the engine demonstrates its declared matrix and refusals.

The prepared service already captures original bytes for optional work. Preserve those identities in the verified runner. Reconcile the shared five-second deadline with the existing thirty-second native ceiling. A larger loader allowance does not enlarge the bundle limits.

Sequence registry, package, layer map, RF6 successor, disclosure and common documentation edits through one writer. Refresh the other branches and rerun affected checks before reporting parity. Freeze case IDs, versions, negative reasons and workload bounds before native runs. Keep each engine's evidence separate. Milestone 31 starts after DuckDB and requires all three decisions for its last phase.

## Initial SHA-256 bindings

    7dbda084fc6d093666055f410939630d20c2162efbae41ef680adb329d47c1f5  .gnd-planning/milestones/derivation-backends/004-milestone-close.md
    45689da7ab21b5886ef01b93c9ce8271d958f228f221db321e6adf61e0325859  .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md
    355e489d01e429cfc02d8a6c327dfc554cc5e9f139c4565e84c2e79344e1ef7d  .gnd-planning/milestones/souffle-derivations/notes/phase-1-spec.md
