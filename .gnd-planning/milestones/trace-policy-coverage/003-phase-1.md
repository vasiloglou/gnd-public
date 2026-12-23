---
milestone: trace-policy-coverage
station: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-1
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_trace_policy_inventory.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short"
    exit: 0
  - command: "structure and inventory guard list from project.md, in three parallel parts"
    exit: 0
  - command: "uv run python scripts/test_affected.py --base c9d6507e"
    exit: 0
  - command: "python3.13 scripts/components_index.py changed --base c9d6507e --strict"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
  - command: "ontology_admission.py start --kind phase --target trace-policy-coverage/phase-01 (dvtm 0.3.0)"
    exit: 2
  - command: "usage_capture.py check --milestone trace-policy-coverage --phase phase-1 --harness claude --completed RUN_ID"
    exit: 0
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "separately requested"
  reason: "phase 1 changes inventories and one test, no product code"
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/auto-intake.md
    sha256: 775578f307b1897cec4bdf9b884c2cff7f8daccccc48bed86407f01acd0e2228
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/phase-1-spec.md
    sha256: 6e1c7c99e65439fe968962c975fa9d19b032599764eb5563ff4cd7dd16555f0f
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/phase-1-gate.md
    sha256: b64da4d575304f0fca635e8161cc628ed89dd08f0b4c8a8797445a474dc41b61
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/phase-1-verification.md
    sha256: 26362be81584842d9135466cd2f7a7737b1a35c9479a96910d1b8a7a8b66dccb
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/policy-map.md
    sha256: 465017ff66f0f1a287919ad2370990c3e4af3de215ca272baea83b5a19d522d8
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/clauses.tsv
    sha256: 9c8151fb5e55e8af082e90a43c5c7f403cdc1cb1e2f9a31e354c9e106639e93b
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/formulas.tsv
    sha256: 336159cf32bbd7051116e62d68dd899492e111740d3c6c2da6b9b8f1e3624ae9
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/histories.json
    sha256: bf296508da07f3c06db63e23825ed2475ac14af0538fc09ca75f78727a4e82ce
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reader-a.json
    sha256: 770f29e9ad2197e94e932a033b882f861b204ab1209137ad7b2be209499b2a70
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reader-b.json
    sha256: 6e1fed96bb10c01bf01b0f66e4126b982a3ba922b802eaf384facae77a4e365f
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-1-r1/review.md
    sha256: c98a4cb76d7f0cd0ce1e878ce53bdd080c9190c0048bd108858aa354f302e624
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 904a4208cd4da872695d5c13c61d3e2b2755e284e20cd69acd57a0c5dbea0e06
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-1/gates.txt
    sha256: f402188f5aefe6046b56eeb90f6d1d57284395ff64230af3ea805379adc11ee4
  - path: tests/test_trace_policy_inventory.py
    sha256: 94398151300bcc14b183c4b87a39639d0ec6ef147c221307975a20aeeb015594
---

# Claim

The C1 inventory test exited 0 over 98 formulas, 128 Airline clauses and ten cancellation histories. Two separate reader sessions labelled the histories before any checker ran, and the frozen digest `2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8` still reproduces. [How each C1 clause was checked](notes/phase-1-verification.md).

## Gate output (verbatim)

    Phase 1 gate output, December 23, 2026. Tree: merge of claude/read-452-456-425-9fb969 (c9d6507e) plus the wording edits in this commit.

    $ uv run pytest -q tests/test_trace_policy_inventory.py --tb=short
    4 passed in 0.14s
    exit 0

    $ uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short
    155 passed in 35.17s
    exit 0

    Structure and inventory guard list from project.md, run as three parallel parts
    293 passed in 69.65s (0:01:09)
    304 passed, 1 deselected in 91.80s (0:01:31)
    343 passed, 1 deselected in 121.86s (0:02:01)
    exit 0, 0, 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    215 passed in 25.58s
    exit 0

    $ python3.13 scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 18 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors.
    exit 1. The list of findings is identical to origin/main at 92096d86. None is in a phase 1 file.

    Freeze: cat clauses.tsv formulas.tsv histories.json reader-a.json reader-b.json | shasum -a 256
    2edeec169c9fe9b453deab867dbdb245d8e8a2a2ae49c81853972576226c7bd8  -

- `ruff check` exited 1. Its 116 findings are identical to `origin/main`; none is in a phase 1 file.
- The component-index admission check exited 2 with `ambiguous_scope`. It was not passed. The owner allowed the milestone to proceed past it; the older strict checker exited 0.
- Token capture: the closing turn completed with 12 observations. Input counters are known; output counters are unknown on all 12 rows. The eight runs that produced the inventories on December 21 are completed and observed in an earlier private journal.

## Review

One reviewer, `gemini-4-neon-high`, read `84b0fa5e..d82e0cac` and found no blocker. Its text was recovered from a log with two short gaps. Three findings were fixed in `6e08f663` and the fourth in `9154dd9c`. No reviewer has read those fixes.

## Boundary -- what this result did NOT establish

- Nothing about what GND can check. A clause disposition measures the printed formulas only.
- Both readers used one model, so they can share a mistake.
- The owner has not reviewed the clauses one by one.
- The spec ruling was recorded after the work, as [the ruling](notes/phase-1-gate.md) says.
- The larger 145-file selection caused by the merged shared setup is not claimed as a gate. Three process-cleanup tests in `tests/test_agent_cli.py` failed once in it under load, then passed alone.

## Open questions

- Should cancellation eligibility use original or current cabin after an upgrade? Both readings stay in H02, outside every denominator. Owner's decision; carried to the close record.

## Refactoring review

None needed. The phase added data files and one test, and no product code.
