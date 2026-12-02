---
milestone: extraction-growth-feedback
station: phase-GF3
scope: phase-GF3
skill: "n/a -- repository development"
date: 2026-12-01
gates:
  - command: ".venv/bin/python -m pytest -q tests/test_kind_growth_feedback.py"
    exit: 0
    output: "23 passed"
  - command: "python3 scripts/components_index.py changed --base 8b06be44 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: ".venv/bin/ruff check . --output-format concise"
    exit: 1
    output: "14 baseline diagnostics in receipt-managed scripts; identical to pre-milestone baseline"
  - command: ".venv/bin/python -m pytest -q tests/test_kind_growth_feedback.py tests/test_rf5_commands.py tests/test_rf6_query_policy.py tests/test_consolidation_loop.py tests/test_cross_model_consolidation.py --tb=short"
    exit: 0
    output: "372 passed"
  - command: ".venv/bin/python -m pytest -q tests/test_consolidation_loop.py tests/test_kind_growth_feedback.py tests/test_cross_model_consolidation.py --tb=short"
    exit: 0
    output: "95 passed"
evidence:
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/phase-GF3-spec.md
    sha256: 652d0baf3fb6e63f58a93869d63bad332d84fa45af736eb8d18f85551e276855
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/brief.json
    sha256: 5346f4d9379df318a4ec6f76113a340e71f74d8bc2d5f290099e1a7fa048f220
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/run.json
    sha256: 7f34f723e446cabc92c62194276f519e3711b0f29f00926afc3530ee550963ae
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/review.md
    sha256: 3862840f80aebd40e5eee9a3cbb59ac115fe647282abeae2c327279d7dee8578
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r1/FINDINGS.md
    sha256: 7589d2f33088f331a290256def1eb096ff0249feb7bfc1eb606dd5a6b629ae81
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/brief.json
    sha256: 3b904593c92266cc3f5d7dc9b69a97262c7d2bcb06a12e966f5aa29c3c12e660
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/run.json
    sha256: c76fbbf5bd0621687adc18b1b2e5b2b989124e8e7f5dd00ab08e8a75462a836e
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/review.md
    sha256: b69957216beba84b0cb6b3c0456b9f435b420172062569fced2bd77043c4c254
  - path: .gnd-planning/milestones/extraction-growth-feedback/notes/reviews/phase-GF3-r2/FINDINGS.md
    sha256: 67dcbe4308aedfb0db391242c243f1e0796a2d1a327868c2212925505d0eff5e
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF3/cli-successors.json
    sha256: 9e2646752aece8f0fd88784da85101fd8648011541f0971fed01520bbfee4d19
  - path: .gnd-planning/milestones/extraction-growth-feedback/evidence/GF3/dynamic-query-successor.json
    sha256: 404c4c7d0ac46310be9ccf4e333a763541198f4d5941af1f7f347a4692a09d2b
---

# GF3 · Single-model substitutions and neglected seed kinds

The delegated approval covers D1–D4 and T1–T8. The input freeze is 7ea725b7. The first implementation is 275ed6b8 and the review repair is 6f337f37.

The candidates fixture ranks Framework/Method (two distinct templates, slots 0 and 1) above Benchmark/Dataset (one). Repeating a reading leaves its support unchanged. Both facts and the forward slot are cited for each witness. Equal support sorts by member IDs. Budget exhaustion yields an incomplete report. A separate pinned seed comparison finds Work in one fact and ResearchPaper in four; the witness requires matching normalized row meaning and direct reference. Seed mutation refuses replay. Missing, incompatible and incomplete evidence have distinct reported states. The cross-model fixture continues to use its own matching signals.

One reviewer is one reviewer. The owner selected Claude Opus. [Round 1](notes/reviews/phase-GF3-r1/review.md) approved the CLI signals and identified four findings. Three additional checks failed on the original bytes. The [ledger](notes/reviews/phase-GF3-r1/FINDINGS.md) maps the fixes and additional tests to the findings. The original affected run passed 1,019 tests; the repair suite passed 372. The local older helper initially failed to delimit the prompt and produced no opinion. The installed helper successfully ran both independent rounds.

## Refactoring review

The repair applies the existing pinned-survivor rule at the common merge decision check. The display consumes the same recorded basis as JSON. The candidate and kind reports remain independent consumers of their respective evidence. No further phase refactor is needed.

## Boundary

The fixtures test the algorithm and public contracts. Corpus counts from #402 remain reporter evidence. Names and similar descriptions alone cannot establish equivalence. The grower decides what to do with a finding. The prior full-repository lint baseline remains open outside GF3.

## Final repair ruling

[Round 2](notes/reviews/phase-GF3-r2/review.md) requested changes on 6f337f37. Opus exercised a successful mixed root/include entity merge and a failing pre-existing mixed-ownership fact merge. Its four findings all concerned round 1 edits, triggering the process-phase convergence rule (4/4). The [ledger](notes/reviews/phase-GF3-r2/FINDINGS.md) binds the three corrections to 713dddd3 and defers only optional explanation text on a leave-only group. Before correction the mixed-fact test and two low-budget tests failed. After correction 95 consolidation, kind and cross-model tests passed. The reviewer did not read 713dddd3. Its evidence consists of the review on the predecessor, failing regressions, and green post-repair tests. Delegated acceptance under auto=true on that basis.
