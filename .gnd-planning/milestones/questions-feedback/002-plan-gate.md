---
station: plan-gate
scope: plan-gate
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-14
gates:
  - command: "ruling: owner amended .gnd-planning/milestones/questions-feedback/notes/plan-amendment-1.md sha256 4c0dec6f02ca4ce424b3b19730e025fb6074715b7d485918148ff238f4931641"
    exit: "n/a -- ruling"
  - command: "uv run ruff check"
    exit: 1
  - command: "uv run pytest -q tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short"
    exit: 1
  - command: "coders check --base 92ea51130e405487f120dbc3bff2b06b9b6b8a69 --pending <message>"
    exit: 0
---

# D7 · zero new failures

## Claim

The [original ruling](001-plan-gate.md) stands with [amendment 1](notes/plan-amendment-1.md).
The owner chose the policy in chat on December 14. The coordinator specified
its comparison method under delegated approval (auto=true) on that date.

## Gate output (verbatim)

> I approve GLM phase reviews, the full GND panel at close, the Codex controller and manual commit checks for all seven phases. Amend D7 to require zero new failures against the pinned base and continue in auto.

Baseline summaries from a separate checkout at `507ee843711a1874e13d95b96a9de3f4b17ac220`

```text
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
FAILED tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap
1 failed in 1.35s
```

## Boundary and open questions

This discharges 001 Q1 as a milestone dependency. The repository maintainer
retains the underlying repair before release. Recheck every candidate and
close under the amended rule. Phase 1 must supply the comparison evidence.
No review rerun was requested or performed on these bytes. Earlier panel
digests and dispositions remain in 001. Close still needs a fresh full panel.

## Refactoring review

None needed. Only the verification rule and authorization record changed.
