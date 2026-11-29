# MA1 · File-local defaults

Implementation 2188ed66 and reviewed corrections in this record's commit. Model parsing expands each declaring file independently and retains immutable rule origins through composition. Ordinary callers still serialize the explicit model. The checked issue fixture and include cases live in tests/test_model_and_population_authoring_phase1.py. No migration rewrites user models.

Initial focused selection passed 175 tests. Shared guards passed 1048 with 2 deselected. After the independent review, all five MA1 regression tests and Ruff passed. The wider evolve and consumer selection passed 513 and exposed two outdated expectations from earlier milestones. The DB1 intact catalog intentionally supports guarded exists. The CG1 evolution policy is an instance method and its call-order spy must bind the receiver. Both regression expectations are corrected, preserving the original baseline fixture. The independent findings and their dispositions are in notes/reviews/MA1-r1. Strict component check reported zero fixes and zero warnings.

Refactoring sweep kept the schema reader shared and the raw parse cache independent of source provenance. Deduplicated composed origins and reused that source information in include diagnostics. No open MA1 design decision. Proceed to MA2 under the separate spec ruling.
