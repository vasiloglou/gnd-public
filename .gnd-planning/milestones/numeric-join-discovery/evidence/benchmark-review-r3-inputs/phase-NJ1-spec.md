# NJ1 · Joined integer rules and enumeration baseline

Draft r3, 2026-11-29. Awaiting owner review.

## Provenance

First phase of the [r3 plan](numeric-join-discovery-plan.md), §§0–6 and 9. The [second panel](../evidence/benchmark-review-r2/PANEL-REVIEW.md) reviewed the [r2 plan](../evidence/benchmark-review-r2-inputs/numeric-join-discovery-plan.md) with the [r2 NJ1 spec](../evidence/benchmark-review-r2-inputs/phase-NJ1-spec.md) as context. R3 incorporates its feedback. The current drafts await review and owner approval.

## Obligations

| Source | Discharge |
|---|---|
| Plan §§0–2, 6 | Typed, bounded joins and canonical rule selection below |
| Plan §§4 and 9 | A deployable exact row-reduction/enumeration policy, independent oracle and separately certified decision instances |
| Plan §§5 and 9 | Freeze the direct scan, fast narrow and wide controls, route-wide independent grading, equivalent external limits and a scorer for every §9 decision-table row. NJ4 owns mixed-family CLI tests |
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
3. Implement an optimized enumeration-only path for calibration, scanning by term count and coefficient cost with early rejection on a fixed prefix. Select a deterministic prefix length/order and an input-based dispatch policy on calibration data, record them in the manifest and freeze the actual executable comparator. Record the executable, configuration and dispatch hashes together as its identity. Count row selection, reduction, dispatch and full verification in its time. Evaluation may also show the component paths individually. The shipping denominator always uses the frozen policy.
4. Build the tiny oracle independently using direct evaluation of every legal vector followed by sorting. Give it raw rows and the shared public grammar. Keep its expected results, and the decision certificates described below, outside the timed inputs for both backends.

### Freeze before NJ2

NJ1 owns the comparator, calibration report, expected-answer generator, gate scorer and evaluation manifest. Freeze the plan §9 grammar, cell/control dimensions, role order, row and prefix policies, support thresholds, rank and nullity, distributions, seeds, hardware class, external limits and run schedule. Record the owner-accepted workload rationale, including evidence for quick wide calls. Collect baseline stage times, peak process-tree memory, cold-start variation and cap counts for each calibration shape. Benchmark repeated identical comparator runs to expose timing noise at the regression margins. A cheap comparator is evidence to retain the solver-free route. Freeze NJ2's candidate identity separately, before opening evaluation inputs.

**Fixtures and coverage.** Generate ten independently seeded instances of each S1/S2/C1/C2 decision cell and of each of the 16 control workloads in plan §9. Cross each listed size with both a full-rank positive and a quick inconsistency. Grade the completed direct scan and sparse result together. The eight wide workloads exercise 8 and 12 predictors at 1,000 and 10,000 keys. Log both intended and observed route selection. Define deterministic paired boundary fixtures on calibration data for each reachable dispatch arm or threshold. Freeze the generator in NJ1 and its concrete route inputs in NJ2 before evaluation. If the route bypasses quick wide calls, their whole-process timings must include the bypass decision. Record that the solver module was never loaded on the bypass path.

**Independent answers.** Name and hash the small oracle corpus in the manifest. Use the 2- and 4-predictor, 100-key control fixtures (40 instances) plus fixed edge fixtures for ties, underdetermination, no-fit and integers beyond binary64. For these, enumerate every legal vector on raw bindings with a separate direct implementation. Production reduction, pruned enumeration, dispatch and candidate scoring code may supply neither expected vectors nor certificate checks. Use exact integer arithmetic and the same mathematical ranking. Keep answers offline and freeze their hashes.

Certify all other evaluated in-domain instances as well, including controls, route boundaries and descriptive cells. For wide fixtures one feasible independent method is exhaustive evaluation against separately generated defining equations with an exact row-span check against the original augmented data. Record the number of fits, the canonical optimum or no-fit, and expected direct results and support. C2 requires a unique legal four-term vector. C1 requires a rationally consistent system with zero legal vectors. Certify alternate training fits against the canonical tie-break. For each emitted rule under test, freeze at least three fresh valid matched keys and one deliberately violating matched key, with separate replay seeds and exact expected binding IDs. Valid replay must pass and the perturbed replay must flag exactly the expected binding for the tested rule. A no-fit is graded against its certificate even when the other backend never completes.

**Resource and outcome records.** Plan §9 is the single normative scoring table. Implement its scorer against synthetic records in NJ1 before NJ3 collects performance data. For each attempt keep instance, repeat, policy and binary hash, route taken, original or sensitivity limits, wall time, process-tree peak RSS, externally attributed stop reason, certification/replay status and checker result. Instrument the same process tree for both policies. Distinguish external wall timeout, externally enforced memory stop, conflicting/unknown stop reason, internal stop, crash, complete no-fit, complete optimum and invalid partial optimum. Preserve every attempted pair, including incomplete ones. Grade both policies independently, then apply global vetoes, regression controls, the instance table and cell aggregation in that order. No timing statistic can clear a veto. NJ2 owns Z3 calibration, including a completed certified no-fit and canonical optimum. NJ3 scores the frozen route.

### Interface to the other families

Return numeric candidates, support, both source references and family-local outcomes to the discovery service. NJ1 fixtures establish keyed equality semantics and rule identity. NJ4 wires the family selector, checker batch, disclosure, reports, proposal budgets and one combined evolution proposal. Preserve the existing atom/absence guard identities. Normalize supported numeric guarded comparisons across direct, sparse and already-declared forms while preserving projection-set equality as a separate constraint.

## Decisions

| ID | Proposal and consequence |
|---|---|
| D1 | A matched key yields one projected tuple per side. A conflicting duplicate refuses the family. Supporting fan-out later would require a new support and evidence definition. |
| D2 | Use exact integer arithmetic and the canonical bounded grammar in plan §2. Wider coefficients or free offsets enlarge the measured search. |
| D3 | Adopt plan §9's proposed workloads, correctness requirements, resource caps, practical saving and regression floors. Freeze a dispatch that a deployed comparator can actually run. |
| D4 | Limit the backend choice to sparse equality. Direct comparison always uses the one-pass scan. |
| D5 | Apply the correctness veto to the full tested route, with a time-only sensitivity probe and fixed product memory ceiling. Use the plan §9 table and its proposed 10% memory headroom (90% maximum utilization). |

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

### Acceptance cases for the shipping scorer

Use the original 30 s / 512 MiB example budgets below. Times and memory values are fabricated inputs to the scorer. Supply passing certificates, controls and untouched fixture records unless the case overrides them. Verify counts and the final disposition as well as the per-instance output.

| Fabricated records | Expected result under plan §9 |
|---|---|
| C1 completes at 20 s vs 2 s on all pairs. Separately, 1.6 s vs 0.5 s on S1. | Each qualifies for speed in its own cell. A 40 ms vs 20 ms pair misses the absolute floor. Exactly four of five qualifying pairs earns instance credit. |
| Eight of ten instances qualify with the same credit, then seven; alternatively four speed and four time-cap credits | Only the first cell qualifies. A speed cell with any missing original comparator completion cannot qualify on speed. An inconclusive instance stays in the ten. |
| The candidate reports a false no-fit on a descriptive input with a comparator timeout, both policies agree on a wrong control answer, or a partial optimum is presented as complete | Independently grading each completed answer vetoes the candidate in all three cases. Repeat with wrong support, a missed violating key and a wrong tie-break. A wrong comparator or absent certificate invalidates the comparison. |
| Quick wide controls at both widths, with full-rank fits and inconsistencies; one 12 × 1,000 case slows from 100 ms to 2 s, or the candidate times out on a completed comparator pair | New failure or excess median regression blocks the frozen route even if a decision cell wins. Verify a real bypass includes routing overhead and avoids importing Z3. |
| All original comparator runs time out and the candidate finishes at 29 s. All five comparator reruns finish at 31 s (33 s cap) | Zero credit. If all comparator reruns time out and the candidate still completes within original limits, count time-cap credit. If all reruns complete at 31 s vs 12 s, count time-cap credit. Mixed rerun outcomes or a candidate requiring more than 30 s on a rerun earn zero. |
| All five comparator runs hit the externally enforced 512 MiB ceiling; candidate completes every run at 450 MiB, then repeat with one at 470 MiB | First instance earns memory-cap credit; second earns zero. Never raise memory to manufacture a completed pair. A generic OOM without external attribution earns zero. |
| Original comparator runs split between time and memory stops, or completion and timeout; both policies time out; candidate alone exceeds memory | No cap or speed credit. A new candidate stop where the comparator finishes blocks the route. Both capped in a decision cell yields zero; a mandatory control that fails to complete blocks shipment. |
| An internal work budget triggers, a process crashes, the cap monitor fails, or a losing cell contains a wrong answer | No competitive credit. Assert the route veto or invalid comparison from §9. Repeat with a missing representative-workload ruling: retain the solver-free policy even with an apparent qualifying cell. |

## Scope boundary

NJ2 owns solver calls and optional dependency evaluation. NJ3 owns timed comparisons and the backend decision. NJ4 owns public CLI spelling, installed behavior and skill documentation.
