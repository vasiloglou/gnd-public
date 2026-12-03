# MGC1 — Verify round feedback and duplicate readings

Implementable once the milestone plan and this spec have their review and approval gates.

## Provenance

[Plan sections 0, 1, 4 and 9](model-growth-and-consolidation-plan.md), issues #396 and #397, and EG2–EG4 as recorded in the [EG close](../../extraction-and-growth-diagnostics/007-milestone-close.md). Baseline `48a67056`. This draft has received no independent review.

## Obligations and discharge

| Criterion | Observable evidence in the test section |
|---|---|
| K1, observed references | T1 grades singleton signals and keeps distinct reference values distinct |
| K2, parallel kinds and host choice | T1 checks alternatives, eligibility, partial scans, public preview and apply |
| K3, substituted signatures | T2 checks existing identity and readings against a product oracle and bounded prefix |
| F1, advisory validate and preview | T3 checks both output formats, named IDs, new versus historical groups and successful apply |
| F2, candidate rank | T3 checks exact membership and score within a larger loose group |
| EG compatibility and host handoff | T1–T3 cover historical previews and gate budgets. Inspect the unattended-growth guide in T4. |

## Standing rules

Totality and refusal order remain with the existing validated preview and publication readers. This verification introduces no input consumer or refusal branch. The algorithmic bounds are checked by T2's exhausted-budget and long-reading cases. One walk over declarations remains in the existing candidate implementation. Normative host instructions stay in the unattended-growth guide (T4). Resolve disputed behavior by running the public controls and recording the actual fields and exit codes.

## Goal

On the milestone base, the complete focused selection exits 0. Valid advice-bearing previews still permit apply. An exhausted candidate search reports its partial status. The record maps each requested observation to a discriminating case.

## Design

Reuse `gnd evolve preview --shape-report --kind-report`, `gnd validate MODEL [--format json]`, and `gnd consolidate candidates MODEL`. The existing public tests drive these entry points. Preserve the exact diagnostic code `fact:identical-reading` and candidate signal `identical`. Reuse the source model fixture and temporary CLI workspaces. No new callable, wire field or product module is proposed. If a control misses an issue obligation, capture a failing example and amend the spec before implementing a fix.

## Decisions

| ID | Proposed ruling and consequence |
|---|---|
| D1 | Credit shipped functionality when every required observation is demonstrated on the candidate. Record an unmet observation explicitly and add only its missing control or repair. |
| D2 | Preserve advisory exit behavior and defer the optional verbalization marker under the EG close. A hard refusal would reject valid models with intentionally distinct relations. |

## Tests

Run from the candidate checkout with the default lane filter:

```sh
uv run pytest -q tests/test_evolve_kind_report.py tests/test_evolve_substitutions.py tests/test_identical_readings.py --tb=short
```

- T1. The kind-report module checks Unicode, modifiers, multiple or missing references, side-by-side alternatives, eligibility and incomplete scans. Its public CLI case previews and applies. Expect pytest exit 0.
- T2. The substitutions module checks mapped signatures against its product oracle, preimage and current IDs, charged witness text and historical apply. Inspect returned readings as well as IDs. Expect pytest exit 0.
- T3. The identical-readings module checks validation text and JSON, exact versus reordered or near readings, changed and historical collisions, apply compatibility and rank inside a loose group. Valid commands exit 0 and zero-budget discovery exits 19 with incomplete output. Expect pytest exit 0.
- T4. Read the round and instance examples in `src/gnd/skills/gnd-model-from-text/references/unattended-growth.md`. Record the two flags, the proposed row and the counterexample that retains a legitimate subtype.

Planning baseline: the checkout's source on PYTHONPATH and the repository Python environment ran T1–T3 with pytest caching disabled. **43 passed in 3.11s**. T4 currently gives CoffeeBench as a possible Benchmark row and ClinicalBenchmark as the subtype counterexample. Repeat against the gated candidate for the phase record.

## Out of scope

Publication naming belongs to MGC2. Host extraction rates and automatic type demotion are outside the verification contract.

## Size

Estimate zero production and test lines if the existing controls discharge the issue requirements. Deliver one phase record with command results and public evidence.

## Approval instrument

This spec and its named public controls are the approval instrument. Record the digest and delegated ruling after the plan gate. Prior EG reviews are historical evidence.

## Delegated spec ruling, 2026-12-01

D1 and D2 are approved under the owner's milestone-wide auto delegation. H1 adds the legacy replay, bounded-search, successful advisory apply and host-routing checks described in plan section 11 to the phase record. Use Claude for a single focused phase review. The focused test and reading budget is the three existing test modules plus the development smoke selection. Production changes require a demonstrated gap and an amended gate.
