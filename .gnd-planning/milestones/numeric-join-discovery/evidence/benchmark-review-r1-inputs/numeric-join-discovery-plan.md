# Numeric rules across a join

Draft sketch, 2026-11-29. Awaiting owner review. No plan review has run because the request was for a sketch. Proposed effort is 2–4 engineering weeks for one engineer familiar with GND, including the comparison and conditional integration.

**Goal.** Discover an exact arithmetic relationship across two asserted fact types and determine whether Z3 buys enough over an optimized enumerator to ship. Completion requires a checker-replayed example, an independently reproducible comparison, and a recorded backend decision. A finding in favor of enumeration completes the experiment.

## 0. Binding design rules

Discovery proposes induced, advisory constraints. GND validates the candidate model and independently checks each surviving candidate on the input population. Parse model roles through the existing model and population APIs. Preserve typed identity, redaction, work limits and deterministic evidence. The default installation and existing discovery families must work without a solver.

## 1. Scope, sources and authority

| Obligation or observed capability | Source | Owner |
|---|---|---|
| Exact comparisons over a typed join | Owner request and ORM core representation reference, “Guarded constraints” and exact numeric terms | NJ1 |
| Bounded candidate generation, independent verdict and support | Discovery reference, “What is kept” and “Discover guarded joins”, and discovery service admission | NJ1, NJ2 |
| Show what Z3 gains on equal terms | Owner request | NJ1 freezes protocol, NJ3 measures |
| Optional package, user-facing discovery recipe and evolution handoff | Discovery reference and the packaged gnd-induce Discover intent | NJ4 |

Source inspection used checkout 6560f440 and local origin/main 582f53ea. The latter includes src/gnd/skills/gnd-induce/SKILL.md. Confirm the implementation base before starting. Existing component homes include discover.joined for bounded typed row handling, discover.service for admission, and discover.output for proposals. The existing joined generator specializes in endpoint classification. Its classifier requirement and evidence mapping are specific to that family.

## 2. Contract proposal

The caller selects two covered asserted fact types, one common typed key role on each side, a target integer role on the left and ordered compatible integer predictor roles on the right. The caller selects commensurate quantities, for example cents. V1 requires one distinct selected tuple per key per side after typed deduplication. Reject ambiguous keys and redacted selections. Report unmatched key counts on each side. Support counts distinct matched bindings, which under this restriction equals matched keys. Reject empty matches. Report original fact references for both sides using existing disclosure rules.

Start with pairwise comparisons of the target to each predictor using equality and the two non-strict orderings. The motivating control is refunded cents ≤ paid cents. Next search for an equality of the form y = Σ aᵢxᵢ, over at most 12 caller-selected predictors, with at most four nonzero coefficients, all in {−2, −1, 0, 1, 2}. An example is statement net = gross − discount + tax. Propose one shortest exact equality, minimizing nonzero coefficient count, then absolute coefficient sum, then the coefficient tuple in declared predictor order. Exclude constant-only expressions. Suppress duplicate simple equalities. The control and wider search are scored separately.

## 3. Dependencies and artifact homes

NJ1 → NJ2 → NJ3 → NJ4. The canonical spec for the first phase is [phase-NJ1-spec.md](phase-NJ1-spec.md). Keep the baseline implementation available to reproduce the benchmark. Run Z3 behind an optional dependency with a tested version range chosen on the implementation base. Preserve default discovery output bytes when the new family is absent. Store the frozen manifest, run commands, environment, raw measurements and outcome under this milestone's evidence directory when produced.

## 4. Phases and gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| NJ1 · Define the rules and build the baseline | A typed joined-row fixture, optimized Python enumerator and independent tiny exhaustive oracle. Freeze ranking, budgets and evaluation partitions. | Both implementations agree on tiny cases. A guarded rule passes on training facts and warns on a withheld violating binding. |
| NJ2 · Implement the Z3 experiment | Each joined row contributes a linear integer constraint on the coefficient vector. Implement the same bounds, objective and tie-break. Feed the selected rule through GND's proposal and checker path. | Both backends agree on complete results for the differential corpus, including ties and infeasibility. A forced resource stop is inconclusive and emits no partial rule. |
| NJ3 · Measure incremental value | Run the frozen comparison below. Document the first crossover, losses, and any workload where neither finishes. | Publish the paired table and apply the predeclared decision rule. |
| NJ4 · Integrate the measured outcome | Integrate the justified backend for an opt-in numeric-join family. Document the winning scope, installation, bounded outcomes and gnd-induce example. | Installed CLI produces an advisory evolve proposal and preview. Exercise default install, requested missing backend, disclosure and affected consumers. |

## 5. Documentation and compatibility

Put CLI semantics in docs/reference/discover.md. Give gnd-induce a short recipe linked to that reference. Keep ordinary invocations solver-free. If the experiment favors enumeration, publish the Z3 comparison and ship the enumerator for this family. If neither search fits the agreed limits, document the limit and seek a scope decision before making the wider family public.

## 6. Risks and controls

One population can support multiple accidental rules. Include correlated predictors in training, expose the tie-break, and replay on held-out keys with independent values. Record minimum support and variation requirements before measuring. Cap join materialization as well as solver work. Distinguish no supported candidate, exhausted search, insufficient evidence and unsupported input. Keep timings in benchmark artifacts so run-to-run jitter stays out of user proposal bytes.

## 7. Scope boundary

Later work could cover noisy fits, learned tolerances, decimal or temporal arithmetic, many-to-many joins, labels, multiple joins and model-wide SMT proofs. Each changes the search or evidence contract. A separate SAT package is unnecessary for this experiment.

## 8. Execution, approval and review

Planning only, auto=false. Owner gates apply to the plan and each phase spec. Each implementation phase carries focused tests, independent diff and refactoring review, and a phase record. Plan review and milestone close use the repository's selected review protocol. Record comparison results before deciding what to package. No benchmark, review or implementation is claimed by this sketch.

## 9. Verification and comparison

* **Control.** Time current default discovery on the example to document capability, then compare both experiment backends on the same numeric grammar. Report the direct one-pass comparison on the simple case. It is the expected low-cost baseline.
* **Strong baseline.** Enumerate by increasing term count and coefficient cost. Use indexed join rows, prune on a discriminating row prefix, stop after the first feasible complexity tier and settle ties canonically. Include an exact row-reduction baseline: a full-rank system yields at most one coefficient vector to test against the grammar; inconsistent systems can be rejected directly. For rank-deficient systems, use the reduced equations to prune enumeration. Compare Z3 against the fastest applicable baseline. Charge all preprocessing. Both backends consume identical rows, eligible roles, ordering and checker admission.
* **Workloads.** Cross 2, 4, 8 and 12 predictors with 100, 1,000 and 10,000 matched keys and fixed public generator seeds. Include identifiable planted sparse formulas, rank-deficient cases with dependent distractors and multiple possible fits, and inconsistent populations with varying columns. Keep disjoint calibration and evaluation seeds. Reserve separate keys and perturbed rows for replay. Freeze manifests and hardware class before evaluating either backend.
* **Measurements.** For each cell report completed runs over attempts, canonical rule and support agreement, held-out violations, end-to-end median time over five fresh processes, search-only time and peak RSS. Include solver import/startup, joining and checker replay in end-to-end results. Alternate backend order on one machine under the same 30-second and 512-MiB per-process caps. Record timeouts explicitly. Never compute a speedup from an unfinished run.
* **Proposed shipping decision.** Require zero discrepancies on jointly completed cases and agreement with the oracle on the small corpus. Require either ≥2× median end-to-end speedup in at least two prespecified wide cells (8 and 12 predictors at 1,000 keys with a planted three-term rule), or repeatable completion on all five runs of a prespecified wide cell where enumeration exhausts its budget every time and the recovered rule matches the planted, uniquely identifiable formula and passes held-out replay. For ties or gains confined to synthetic cases, label them accordingly. Report simple-case overhead even if Z3 wins the wide cells.
* **Closure.** Preserve raw results, exact commands, package versions, proposal and checker outputs, anomalous cases and backend decision. No crossover is a valid outcome.

## 10. Owner decisions

Proposed for review are the one-to-one scope, bounded coefficient grammar, benchmark budgets and shipping threshold. No gain or crossover has been measured. The first decision is whether these are the real joins and rule shapes worth optimizing.
