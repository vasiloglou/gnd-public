---
milestone: nested-includes
scope: phase-NI3
station: phase NI3
date: 2026-12-03
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
gate:
  command: "python scripts/test_affected.py"
  exit: 0
  summary: "2281 passed, 4 deselected in 959.20s (0:15:59)"
slow_cadence: "uv run pytest -q -m 'evidence or census' on historical-evidence or census changes"
---
# NI3 closed

Delegated approval (auto=true) under the owner’s named milestone delegation. The [consumer matrix](notes/NI3-consumers.md) records the actual route contracts. The structural command in the project reference returned `889 passed, 2 deselected in 253.43s (0:04:13)`. The direct consumer selection returned `300 passed in 128.41s (0:02:08)`. The final Ruff baseline gate returned `16 findings, 0 outside the milestone baseline`.

The larger selections exercised the implementation before the final filename simplification. The last publication regressions returned `3 passed, 58 deselected in 2.76s`, and the post-repair query, architecture and nested-consumer checks returned `34 passed in 29.75s`. Initial failures in the structural and CLI checks required an exact query inventory, removing a circular import and updating the independently declared flatten help. No query budget or lint rule changed.

A single independent Claude Code reviewer ran twice. Both rounds requested changes. The final local corrections preserve authored basenames and suffixes. They were made after the last review and have direct tests. The review ledgers record all findings including the optional-note compatibility difference. The complete v6 tree is verified at the resolver. Consumer code reuses those captures. Authenticated snapshot validation lives with the evolution data types, avoiding a runtime dependency cycle.
