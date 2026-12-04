# NJ1 · Joined integer rules and enumeration baseline

Draft r2, 2026-11-29. Awaiting owner review.

## Provenance

First phase of the [r2 plan](numeric-join-discovery-plan.md), §§0–6 and 9. The [r1 panel](../evidence/benchmark-review-r1/PANEL-REVIEW.md) reviewed the governing plan. The [r1 spec](../evidence/benchmark-review-r1-inputs/phase-NJ1-spec.md) was context. R2 incorporates that feedback and awaits its own gate.

## Obligations

| Source | Discharge |
|---|---|
| Plan §§0–2, 6 | Typed, bounded joins and canonical rule selection below |
| Plan §§4 and 9 | A deployable exact row-reduction/enumeration policy, independent oracle and separately certified decision instances |
| Plan §§5 and 9 | Freeze the direct scan, comparable resource accounting, decision-cell generators and shipping-gate fixtures. NJ4 owns mixed-family CLI tests |
| Discovery reference, support and eligibility | Match checker binding counts and preserve source fact references |

## Standing rules applied

Reuse ModelIndex, PopulationView and the existing candidate document, check and evolve paths. Inspect discover.joined for eligibility, identity and budget handling. A numeric join binds integer variables on both sides and needs evidence from both rows. Use structured rules and role coordinates throughout. The production contract belongs in the discovery reference at integration. Differential tests vary role names, order and values.

## Goal

Produce a reference implementation and fixtures against which a solver can be falsified, using only ordinary Python for the baseline. Verify existing GND guarded syntax and admission on the simplest passing and failing examples before expanding the search.

## Design

Keep NJ1 experimental. Store fixtures, generators, the manifest and reproducible commands in the milestone's evidence/NJ1/ directory. Use implementation modules with direct tests for code intended for NJ4. NJ1 introduces no public flags.

### Inputs, ranking and admission

Resolve selected roles through the model and population APIs. Use asserted covered fact types, a common declared key type and non-Boolean Integer values. Enforce disclosure and join limits before allocating large intermediates. Index by typed key and collapse identical selected projections, retaining the first original fact reference on each side. A conflicting projection anywhere on either side refuses the whole family. Count unmatched keys. Require at least three matched keys, a varying target and a varying predictor. Remove constant predictors from the search and restore zeros in their original positions when reporting the coefficient tuple.

Run the pairwise equality and ordering scan once. For sparse equalities use the plan §2 grammar and lexicographic objective. Emit an ordinary two-atom guarded constraint with shared key, induced/proposed/advisory provenance and independent checker support. Sample both fact references per reported key under the existing disclosure limits. Keep evidence for completed direct comparisons separate from a sparse timeout. An exhausted sparse search returns an incomplete status even if it found a feasible vector before proving optimality.

### Exact solver-free comparator

1. Form the integer system X·a = y from the joined bindings. Compute an exact echelon basis of the augmented rows, recording pivot columns, rank of X and augmented rank. Use integer-preserving or exact rational arithmetic throughout. A nonzero residual target on a zero predictor row proves inconsistency. At full column rank, solve once and test integral coefficients, bounds and sparsity. Failure of any grammar check proves no fit.
2. With free variables, use the reduced equations to prune enumeration. For example, enumerate bounded assignments to free coefficients, recover pivot coefficients and reject out-of-grammar vectors. Retain the best feasible vector by term count, coefficient cost and signed lexicographic tuple. Claim optimality only after all remaining branches have been excluded by a sound bound or exhausted. Verify a selected vector on all original matched rows. Log the selected path, ranks, candidates tested, rows touched and completion reason.
3. Implement an optimized enumeration-only path for calibration, scanning by term count and coefficient cost with early rejection on a fixed prefix. Select a deterministic prefix length/order and an input-based dispatch policy on calibration data, record them in the manifest and freeze the actual executable comparator. Count row selection, reduction, dispatch and full verification in its time. Evaluation may also show the component paths individually. The shipping denominator always uses the frozen policy.
4. Build the tiny oracle independently using direct evaluation of every legal vector followed by sorting. Give it raw rows and the shared public grammar. Keep its expected results, and the decision certificates described below, outside the timed inputs for both backends.

### Freeze before NJ2

NJ1 owns the generator, hardware-class record, evaluation manifest and baseline revision. Include role order, support and variation rules, grammar and ordering, rank/nullity, key counts, distributions, value ranges, prefix policy, seeds, source/version hashes and the plan §9 caps and decision criteria. Freeze calibration/evaluation separation and ten independent instances per decision cell and common-case workload. Record the intended usage behind the synthetic distributions. Any decision-cell change after evaluation requires new held-out seeds.

For S1, S2 and C2 produce positive fixtures with the stated ranks and optimal sparsities. Certify the expected canonical vector independently of both timed paths. One feasible offline check is exhaustive evaluation of the grammar against independently generated defining equations, with exact verification that they span the augmented data. Record the number of fits and rank; require exactly one fit if grading against the planted vector as uniquely identifiable, including every C2 instance. For C1 construct a consistent rational system of the prescribed rank whose exact bounded grammar admits zero fits. Record the independent infeasibility certificate. Preserve held-out valid keys and a deliberate violating binding for each qualifying positive, and keep negative-case certificate checks separate from checker replay of an emitted rule.

The benchmark runner must distinguish time cap, process-tree memory cap, internal work limit, crash, completed no-fit and completed optimum. Before timing evaluation data, exercise the plan §9 scorer on fabricated paired records. Record expected pass, fail and inconclusive cases for each decision branch. NJ2 may tune Z3 on calibration data, with the same full-input verification and charged preprocessing. NJ3 runs the frozen gate.

### Interface to the other families

Return numeric candidates, support, both source references and family-local outcomes to the discovery service. NJ1 fixtures establish keyed equality semantics and rule identity. NJ4 wires the family selector, checker batch, disclosure, reports, proposal budgets and one combined evolution proposal. Preserve the existing atom/absence guard identities. Normalize supported numeric guarded comparisons across direct, sparse and already-declared forms while preserving projection-set equality as a separate constraint.

## Decisions

| ID | Proposal and consequence |
|---|---|
| D1 | A matched key yields one projected tuple per side. A conflicting duplicate refuses the family. Supporting fan-out later would require a new support and evidence definition. |
| D2 | Use exact integer arithmetic and the canonical bounded grammar in plan §2. Wider coefficients or free offsets enlarge the measured search. |
| D3 | Adopt plan §9's proposed workloads, correctness requirements, resource caps, practical saving and regression floors. Freeze a dispatch that a deployed comparator can actually run. |
| D4 | Limit the backend choice to sparse equality. Direct comparison always uses the one-pass scan. |

## Tests

| Case | Expected outcome |
|---|---|
| Refund ≤ payment and one refund equal to payment | Guard passes on all matched keys. Changing one refund to exceed payment produces an advisory warning with the offending binding. |
| Net = gross − discount + tax, with distractor roles | Baseline and oracle agree on the unique planted vector in a full-rank fixture. Independent held-out keys pass; a one-cent perturbation warns. |
| Duplicate projections, unmatched keys, permuted facts, renamed roles | Same rule and support, unmatched counts are exact, evidence points to the correct original rows. |
| No overlap, constant target, redacted or ambiguous input, insufficient support, input budget | Explicit reason and zero proposals from the family. |
| Collinear predictors, negative values, zero and a value beyond binary64 exact integer precision within model limits | Canonical tied rule and exact arithmetic agree with the oracle. |
| No allowable equality on a fully observed varying population | Completed no-fit. A forced search cutoff instead returns an incomplete result. |
| Full rank, nonintegral solution, coefficient out of range, or too many terms | Recover the unique vector exactly and return fit or certified no-fit as appropriate. Include a nearly dependent large-integer system and a contradictory augmented row. |
| Rank-deficient systems with one, several and zero legal fits | Reduced enumeration and exhaustive oracle agree on the exact optimum or no-fit; signed lexicographic tie selects (0, 1) for equal predictors and y = x₁. |
| Duplicate candidate provenance and swapped values across two keys | Direct and sparse keyed equalities collapse to one. Swapping amounts across keys preserves set equality while the checker flags the keyed equality. |
| Refusal, sparse cutoff and mixed-family fixtures | Check reasons and absence of partial sparse rules. Completed direct candidates survive a sparse cutoff. Provide NJ4 fixtures for a combined run with a standard family. |
| Frozen decision fixtures | Verify ranks, canonical outcomes, certificates and distinct seeds for S1, S2, C1 and C2. A positive rule passes on independent valid keys and warns on the deliberately violating binding. |
| Gate scorer with synthetic timing records | Accept an all-correct speed win meeting both floors in both cells. Reject a tiny 2× gain, partial speed pairs, fast wrong results, an enumeration-only timeout when the deployed baseline finishes, and a common-case regression. Exercise completion wins, internal-limit exclusions and cap-sensitive inconclusive cases. |

## Scope boundary

NJ2 owns solver calls and optional dependency evaluation. NJ3 owns timed comparisons and the backend decision. NJ4 owns public CLI spelling, installed behavior and skill documentation.
