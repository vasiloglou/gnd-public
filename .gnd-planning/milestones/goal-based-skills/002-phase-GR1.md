---
milestone: goal-based-skills
station: phase-GR1
scope: phase-GR1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-01
gates:
  - command: uv run pytest -q tests/test_skill_migration.py tests/test_packaged_skills.py
    exit: 0
  - command: uv run python scripts/test_affected.py tests/test_packaged_skills.py
    exit: 0
  - command: .venv/bin/ruff check tests/test_skill_migration.py
    exit: 0
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: separate owner request
---

# GR1 · Legacy compatibility baseline

The owner approved the [phase specification](notes/phase-GR1-spec.md) and revised plan under the [plan gate](001-plan-gate.md). Commit 8ef13863 records 22 old skill names, 80 package paths, 12 helper/schema examples, two plugin roots, 46 labelled routing cases, and 12 links into packaged references. Each released site had 107 pages, with 888 captured article anchors for v0.6.5 and 889 for v0.6.7.

## Gate output

Focused pytest reported “69 passed in 0.90s”. The affected selector reported “220 passed in 1.71s”. Ruff reported “All checks passed!” The documented release comparator exited 0 for each archived release with Python optimization enabled. An absent tree is now rejected by the same optimized interpreter. The historical strict builds report three existing links outside the site in the CLI reference. GR5 owns a strict candidate build.

## Independent and refactoring review

The [independent review](notes/reviews/phase-GR1-r1/review.md) verified the initial diff and requested changes. The [ledger](notes/reviews/phase-GR1-r1/FINDINGS.md) accounts for all seven findings. Six were repaired and one names later release material outside the approved pins. The final verification exercises the repaired bytes. Bookmark capture reuses the existing HTML reader and frontmatter comes from the existing GND parser. Package and mode omission tests exercise the same comparison paths as the release checks.

## Boundary

These fixtures freeze the observable legacy interfaces and intended routes. Agent routing and candidate-install execution belong to later phases. GR2 starts with its own owner gate.
