# Nested includes milestone results

Issue 416 asks for a paper model that can depend on a cluster, area and general vocabulary while preserving the identity of each source. The four-phase implementation is on the topic branch for PR 418. Merge, release and certification are outside the delegated scope.

## Compatibility baseline

NI1 pinned an existing v5 root, its vocabulary, flat projection and record. The compatibility suite also distinguishes a forbidden section from a version refusal. NI1 reported 202 direct, 289 affected and 889 structural tests passing. The owner accepted exactly 16 inherited Ruff diagnostics for this milestone. The gate hashes the reference and compares complete diagnostics with multiplicity. A new finding blocks even when an old one goes away. The negative control introduced one temporary diagnostic, and the gate exited 1.

## Loader and limits

NI2 delivered validation and the authenticated tree in 3863df48, with corrective changes through ad5b00c2. A v6 root can import an authored v5 layer with its original pinned v1–4 leaf. Every file must be eligible at its own depth. The resolver validates sibling pins in authored breadth-first order and composes child views before their parent. It enforces the approved depth, fan-out, edge and byte limits. Per-layer provenance identifies attachments to inherited facts. The existing direct v5 route remains in place. See the NI2 gate summary and the regression tests in tests/test_nested_model_includes.py.

Fresh CLI processes validated depth-eight trees in 0.963 seconds with one 8 MiB leaf and 1.177 seconds with three. The 64-edge case took 1.558 seconds. Peaks were 151044096, 170213376 and 102334464 bytes of RSS. This is one macOS development machine. NI2 reported 1,253 affected tests passing, four deselected, and 889 structural tests passing, two deselected. The final 22 tree tests passed. The NI2 confirmation requested changes, and local tests exercised the final source-label and collision-diagnostic repairs.

## Consumer behavior

The NI3 consumer matrix records actual public route observations. The v6 flatten record gives the ordered dependency id path, raw digest, local and root-relative path. Every declaration's provenance includes its root-relative owner identity, source mode and authored and composed position. The independently constructed record oracle checks the three edges and three attachment owners. V5 still emits its previous record. Re-pinning a changed leaf alters every digest on the edited chain, while an untouched sibling stays stable.

Ordinary evolution of a root-owned rule on an inherited fact survived preview, apply and finalize. Complete captures can be replayed after their directory is gone. Missing, surplus and substituted captures refuse. A v6 re-pin proposal refuses before reading a supplied previous-include file. Consolidation retains the original authenticated nested files and places each direct subtree in a separate directory. The final regression publishes through a 32-component direct edge and preserves uppercase suffix parsing. Deontic notes carry their declaring-file digest. Candidate discovery gives the same owner table for live roots and an offline inline union.

The integration rerun reported 2,281 affected tests passing, four deselected. The guard suite reported 889 passing, two deselected. A 300-test direct selection exercised the consumer routes. Those larger runs preceded the final publication filename simplification at 695df20f. The post-repair publication tests passed three cases and the post-repair query, architecture and nested consumer selector passed 34. The NI3 confirmation verified both first-round repairs and requested changes on two filename cases. Local regressions cover the final correction. No round issued independent approval over those later bytes.

## Author workflow

The runnable example is in examples/layered-vocabularies. The four models contribute citation, venue, benchmark and repository facts. The two co-located papers validate against a shared tree. A copied paper in a disjoint directory validates with identical dependency digests. The demo changes the general vocabulary, observes exit 3 for a stale pin, refreshes area, cluster and paper in order and revalidates. The second shared paper must also accept its updated cluster pin. The independent copy remains valid. Importing the flat projection instead of the authored subtree reports include:forbidden-section. A clean-copy test compares output with the expected answers written before NI4 implementation and checks that the original files remain unchanged.

NI4 measured 154 affected tests passing after the example repairs. Its structural selection passed 889 tests with two deselected before those repairs. Claude confirmed the structured negative cases distinguish the stale general edge from a stale cluster edge and check the forbidden section by name. The test checks all three declaring-relative and root-relative path pairs and four observed owner digests against values from the authored fixture files. The confirmation requested one README wording change. At 29707e63 the documented command flattened successfully through a symlinked output ancestor. Phase records 002–005 contain the delegated gates and their limitations.
