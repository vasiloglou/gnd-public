# SV1 verification checkpoint

Implementation edfc85be on 2026-12-10. The phase remains open.

| Check | Observed result |
|---|---|
| Direct updater suite, original matcher with new tests | 7 failed, 26 passed |
| uv run pytest -q tests/test_update_review_harnesses.py --tb=short, repaired matcher | 33 passed |
| uv run python scripts/test_affected.py | Exit 0, 186 passed |
| Project structure and inventory guard block, all 16 modules | Exit 0, 937 passed, 2 deselected |
| uv run ruff check | Exit 1, 116 diagnostics |
| Ruff on both changed Python files and git diff --check | Exit 0 |
| Compare Ruff concise diagnostics against a clean export of phase base 24bcf34a | Identical 116 diagnostics. No new lint finding. The repository-wide gate remains red. |

Refactoring check found the two parser copies replaced by one compiled expression with distinct full-match and search call sites. The snapshot and installer implementations did not change. Tests cover all four suffix shapes, legal multi-identifier tokens, invalid native payloads and exact installed/advertised identity on both sources.

The DVT helper attempted the owner-selected Claude Code (Opus) diff review. It exited 1 because the CLI login had expired. The status command classifies the diff as unreviewed. [Review brief](reviews/phase-SV1-r1/BRIEF.md) and [run metadata](reviews/phase-SV1-r1/run.json) identify the attempted bytes. Resume the independent review after authentication is restored. No phase completion or close ruling has been issued.
