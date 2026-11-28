---
milestone: input-and-evidence-portability
station: phase-EP1
scope: phase-EP1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-11-28
---
# EP1 · Raw session evidence comparison

Delegated acceptance under the November 28 instruction. The [spec](notes/phase-EP1-spec.md) and [plan gate](002-plan-gate.md) define the population. All seven trials use the real offline command adapters, same external policy and fresh fixture state. Time is controlled at controller and returned invocation observation boundaries. The process runner keeps its actual deadlines.

| Contract | Raw files | Raw files plus JSON coordinates | Root | MIME table | Candidate byte | Clock | Contract byte | Extension |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| v6 | 19 | 664 | 0 | 59 | 59 | 12 | 41 | 69 |
| v7 | 24 | 1160 | 0 | 57 | 57 | 12 | 46 | 65 |
| v8 | 43 | 2245 | 0 | 57 | 57 | 12 | 46 | 65 |

Each cell after the population is the number of changed coordinates versus baseline. The [matrix](../../../tests/fixtures/session-portability/portable-v1-coordinates.json) pins the roster and every changing coordinate. Tree comparison independently requires byte-identical results after relocation. The fixture records leaf hashes, containers, scalar types and values before comparison. Missing JSON fields and missing raw files both fail. The extension trial changes the filename and its resulting media type. A host-only trial varies classification at a fixed path. Every trial exits 0. These observations cover the selected transition, constraint and protected-judgment fixtures. Optional verifier branches outside those runs have no measured parity claim.

## Review and refactoring

The [Claude Code opinion](notes/EP1-Claude-review.md) hashes to 8c14d78ed51e1f175cc805b98eeea084302a3fd3fbca4836ae88a9043d862b09. The review helper exited 1 before launching a usable opinion. The direct Claude Code review over the same brief on stdin exited 0, verified all three named file hashes and requested changes to 323a7e28. Reproduced F1–F3, then implemented the complete leaf and scalar comparison in c87caa09. The helper status reflects its failed invocation and the repaired bytes have no independent opinion. The [ledger](notes/reviews/phase-EP1-r1/FINDINGS.md) binds each disposition. Refactoring review retained existing fixture builders, CLI entry and evidence tree reader, with one comparison walk for all wire versions.

## Gates

- `python -m pytest -q tests/test_session_evidence_portability.py tests/test_refactoring_input_boundaries.py tests/test_refactoring_session_contracts.py --tb=short` exited 0. 38 passed in 73.30s.
- The 16-file project guard command in the process-phase project hook exited 0. 873 passed, 2 deselected in 298.32s. Its runtime sources match the repair, which touched only the new test and fixture.
- Whole-tree Ruff exited 0. The strict component change check reported zero fixes and warnings.

EP2 owns bounded acquisition and validator contracts. EP3 owns the host-independent opt-in format and relocated replay. Live providers, historical suites and certification were outside the run.
