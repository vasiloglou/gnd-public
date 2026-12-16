# Phase 1 amendment · 2026-12-15

The owner approved direct work on structural validation, saved judgments and literature reading and replay in the existing phase, with focused checks and one local commit. No full suite, additional review or publication.

## Structural validation

A replay of the dispatch edge limit exceeded case spent 15.38 seconds repeating successful structural checks within one parse scope. Reuse the existing parse scope and the witness harness's ordered plain JSON representation. Match both the document and schema on every lookup. Always run the input screen and semantic checks. Do not retain errors or reuse results for aliases, YAML extensions or another scope. The YAML stream guard and synthesis mutation helper serve different purposes. The existing write check still runs. The RF6 successor ties the exact implementation to its predecessor.

The instrumented case fell from 46.06 to 21.97 seconds locally. Repeated checks of the same two documents took 0.65 seconds afterward. All four edge boundary cases passed together in 42.30 seconds on two workers. The regression counted two validations for one unchanged input before the change. It also checks fresh scopes, copied contexts, schema edits, nested changes, scalar types, ordering, failures, aliases and YAML metadata.

## Reading and judgments

Verification and checking read completed inputs concurrently, with separate process limits, deterministic error priority and a join before cleanup. The overlap regression timed out on its barrier before the change. A clean baseline took 87.66 seconds for 128 reading and replay tests. The candidate took 59.47 seconds with all original IDs and two extra cases. An earlier baseline overlapped a temporary import error in the edited checkout and was discarded.

A trial parse scope around the judgments API took 8.52 seconds against 8.04 seconds without it on the same 50 cases, so the API stays unchanged. For focused runs, the same selection took 9.49 seconds serially and 6.04 seconds with two workers including process startup. All 448 IDs matched collection and passed in 40.60 seconds on two workers. Installed jobs already run two independent families at a time. Keep their existing schedule and avoid nested worker pools.

These are local samples on a shared host. The affected selection and additional regressions reported 1,119 passes, with one existing slow test deselected. All 31 layering tests passed. Ruff matched the pinned report of 116 findings. No hosted timing is claimed for this revision.
