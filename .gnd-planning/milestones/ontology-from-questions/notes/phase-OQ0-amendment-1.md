# Phase OQ0, amendment 1: the lint clause of gate G0.7

Date: 2026-12-13. Status: delegated ruling (auto=true); the ruling is in
record 011. The approved plan and the approved OQ0 spec keep their bytes.

## What the gate says

Plan r4, G0.7, and the OQ0 spec's T9: the guard list and `uv run ruff check`
exit 0.

## What was measured

`uv run ruff check` over the repository exits 1 with 116 findings, before and
after this phase. All of them are in ten files this milestone does not touch:

| Findings | File |
|---|---|
| 30 each | `scripts/python_reach.py` and its copies under `.claude/skills/components/scripts/` and `.codex/skills/components/scripts/` |
| 9 each | `dev-handoff/scripts/handoff.py` under `.claude/skills/` and `.codex/skills/` |
| 2 each | `process-phase/scripts/review_tool.py` under `.claude/skills/` and `.codex/skills/` |
| 1 each | `components/scripts/rules_check.py` under `.claude/skills/` and `.codex/skills/` |
| 2 | `tools/check_skill_upgrade.py` |

The skill scripts are delivered from dev-tools and are not edited in this
repository (AGENTS.md). They arrived with the upgrade commits `a8f3f89e` and
`ea660594`, which are older than this milestone's base. The phase's own
sources (`tests/test_oq0_regression_case.py`, `tests/support/oq_regression.py`,
`tests/support/oq_regression_build.py`) have no finding.

## The amendment

For phase OQ0, the lint clause of G0.7 reads: `uv run ruff check` reports no
finding in any file the phase adds or changes, and the repository-wide run's
findings are recorded with their files and are all in files the phase does
not touch. The guard-list clause is unchanged.

## What it does not change

- The milestone's exit gate (plan r4, section 9) still names
  `uv run ruff check` with exit 0. Whether the ten files are cleaned,
  excluded as `scripts/components_index.py` already is, or the exit gate is
  amended is a decision for the owner before the close (question OQ0-Q3).
- Later phases state their own lint gate in their specs, with this baseline.
