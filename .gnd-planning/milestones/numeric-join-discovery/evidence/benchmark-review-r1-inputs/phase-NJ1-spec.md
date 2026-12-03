# NJ1 · Joined integer rules and enumeration baseline

Awaiting owner review.

## Provenance

First phase of the [numeric join discovery plan](numeric-join-discovery-plan.md), draft of 2026-11-29, §§0–4 and 9. No review has run. Work starts from the owner-selected implementation base.

## Obligations

| Source | Discharge |
|---|---|
| Plan §§0–2, 6 | Typed, bounded joins and canonical rule selection below |
| Plan §§4 and 9 | Independent exhaustive oracle, checker replay and frozen comparison manifest |
| Discovery reference, support and eligibility | Match checker binding counts and preserve source fact references |

## Standing rules applied

Reuse ModelIndex, PopulationView and the existing candidate document, check and evolve paths. Inspect discover.joined for eligibility, identity and budget handling. A numeric join binds integer variables on both sides and needs evidence from both rows. Use structured rules and role coordinates throughout. The production contract belongs in the discovery reference at integration. Differential tests vary role names, order and values.

## Goal

Produce a reference implementation and fixtures against which a solver can be falsified, using only ordinary Python for the baseline. Verify existing GND guarded syntax and admission on the simplest passing and failing examples before expanding the search.

## Design

Keep NJ1 experimental. Proposed fixture and benchmark helpers live under this milestone's evidence/NJ1/ and direct regression cases under tests/ if retained for integration. Expose a pure baseline operation over ordered integer bindings, returning a canonical coefficient tuple or a completed no-fit result. Its input rows contain a key, target, ordered predictor vector and the two source fact references. A budget refusal is a distinct outcome. The first phase adds no public flags.

1. Resolve roles and check input coverage, type, redaction and configured row limit before materializing joined bindings. Require non-Boolean Integer values, identical declared key types and two distinct fact types. Index by typed key, collapse identical projections, refuse multiple distinct selections per key and count unmatched keys. Keep the first original row reference on each side. Distinct source and target values are required for the example. Proposed minimum evidence for inference is three matched keys, a varying target and at least one varying predictor. Exclude constant predictors and report the number excluded.
2. Run the pairwise comparisons and bounded sparse equality search from plan §2. The tiny oracle exhausts every allowable coefficient tuple and sorts its solutions; the optimized path enumerates sparsity levels and rejects failed candidates early. Present a completed, observed rule as an existing two-atom guarded constraint binding the shared key on both atoms with an exact comparison consequent. Give the rule induced/proposed/advisory provenance. Require GND's independently measured support and verdict to agree before emitting it.
3. Freeze the evaluation generator, partitions, expected outcomes, objective and budgets from plan §9. Include complete searches with no fit, ambiguous solutions, and solutions first reachable at higher sparsity. Keep fixtures synthetic with no user data.

## Decisions

| ID | Proposal and consequence |
|---|---|
| D1 | A matched key yields one projected tuple per side. A conflicting duplicate refuses the family. Supporting fan-out later would require a new support and evidence definition. |
| D2 | Use exact integer arithmetic and the canonical bounded grammar in plan §2. Wider coefficients or free offsets enlarge the measured search. |
| D3 | Freeze 30 seconds, 512 MiB and five cold runs before trials. Changing a threshold after seeing results requires fresh evaluation cases. |

## Tests

| Case | Expected outcome |
|---|---|
| Refund ≤ payment and one refund equal to payment | Guard passes on all matched keys. Changing one refund to exceed payment produces an advisory warning with the offending binding. |
| Net = gross − discount + tax, with distractor roles | Baseline and oracle agree on the unique planted vector in a full-rank fixture. Independent held-out keys pass; a one-cent perturbation warns. |
| Duplicate projections, unmatched keys, permuted facts, renamed roles | Same rule and support, unmatched counts are exact, evidence points to the correct original rows. |
| No overlap, constant target, redacted or ambiguous input, insufficient support, input budget | Explicit reason and zero proposals from the family. |
| Collinear predictors, negative values, zero and a value beyond binary64 exact integer precision within model limits | Canonical tied rule and exact arithmetic agree with the oracle. |
| No allowable equality on a fully observed varying population | Completed no-fit. A forced search cutoff instead returns an incomplete result. |

## Scope boundary

NJ2 owns solver calls and optional dependency evaluation. NJ3 owns timed comparisons and the backend decision. NJ4 owns public CLI spelling, installed behavior and skill documentation.
