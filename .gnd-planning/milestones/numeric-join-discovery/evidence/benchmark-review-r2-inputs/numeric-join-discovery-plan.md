# Numeric rules across a join

Draft r2, 2026-11-29, awaiting owner review. The [six-seat review](../evidence/benchmark-review-r1/PANEL-REVIEW.md) covered the [r1 plan](../evidence/benchmark-review-r1-inputs/numeric-join-discovery-plan.md), SHA-256 `9d6858f71a969d5976c3699488307d5259be5ddf3333183cdec4e667b3d3afeb`, with the [r1 NJ1 spec](../evidence/benchmark-review-r1-inputs/phase-NJ1-spec.md) available as context. Five valid reviewers requested revision. The panel opinion applies to r1. R2 and its thresholds await review and approval. Re-estimate the original 2–4 engineering weeks once NJ1 establishes the cost of exact elimination, independent certificates and the evaluation grid.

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

The caller selects two covered asserted fact types, one common typed key role on each side, a target integer role on the left and ordered compatible integer predictor roles on the right. The caller selects commensurate quantities, for example cents. V1 requires one distinct selected tuple per key per side after typed deduplication. A conflicting key anywhere on either selected side, or a redacted selection, refuses the whole numeric family. No offending row is silently removed. Report unmatched key counts on each side. Support counts distinct matched bindings, which under this restriction equals matched keys. Require at least three matched keys, a varying target and a varying predictor. Exclude constant predictors and record the count. Report original fact references for both sides using existing disclosure rules.

Start with pairwise comparisons of the target to each predictor using equality and the two non-strict orderings. The control is refunded cents ≤ paid cents on one refund and one payment per key. Multiple refunds against one payment require a different model or aggregation. Next search for an equality of the form y = Σ aᵢxᵢ, over at most 12 caller-selected predictors, with at most four nonzero coefficients, all in {−2, −1, 0, 1, 2}. An example is statement net = gross − discount + tax. Propose one shortest exact equality, minimizing nonzero coefficient count, then absolute coefficient sum, then ascending signed-integer lexicographic order of the full tuple in declared predictor order (zero for an excluded predictor). For identical predictors with y = x₁ = x₂, (0, 1) precedes (1, 0). Exclude constant-only expressions. Suppress duplicate simple equalities. The control and wider search are scored separately.

## 3. Dependencies and artifact homes

NJ1 → NJ2 → NJ3 → NJ4. The canonical spec for the first phase is [phase-NJ1-spec.md](phase-NJ1-spec.md). Keep the baseline implementation available to reproduce the benchmark. Run Z3 behind an optional dependency with a tested version range chosen on the implementation base. Preserve default discovery output bytes when the new family is absent. Store the frozen manifest, run commands, environment, raw measurements and outcome under this milestone's evidence directory when produced.

## 4. Phases and gates

| Phase | Deliverable | Exit gate |
|---|---|---|
| NJ1 · Build and freeze the comparator | Direct scan, exact row reduction with pruned enumeration, independent exhaustive oracle, fixture generator and signed-off benchmark manifest (§9). | All exact solve branches pass differential checks, including integers beyond binary64 precision. Freeze a deployable solver-free policy, instrumentation, expected outcomes and replay cases before NJ2. |
| NJ2 · Implement the Z3 experiment | Use the same exact grammar and score. On calibration data choose an exact reduced row basis or incremental counterexample rows with full verification. Charge encoding, reduction and canonical optimization. Freeze the implementation and any routing rule before opening evaluation inputs. | Differential cases agree, including optimal ties and infeasibility. An interrupted search yields an incomplete status. GND checks each proposed rule. |
| NJ3 · Measure incremental value | Run the frozen comparison below. Document the first crossover, losses, and any workload where neither finishes. | Publish the paired table and apply the predeclared decision rule. |
| NJ4 · Integrate the measured outcome | Integrate the justified backend for an opt-in numeric-join family. Document the winning scope, installation, bounded outcomes and gnd-induce example. | Installed CLI produces an advisory evolve proposal and preview. Exercise solver-free installation, mixed-family runs, disclosure, budget exhaustion and duplicate suppression (§5). |

## 5. Documentation and compatibility

Expose `numeric-join` alongside existing opt-in families through the current family selector. The caller supplies the two fact types, key roles and numeric roles. Direct scans own pairwise comparisons. The backend decision in §9 applies only to sparse equalities. The base install runs the solver-free policy. An optional Z3 dispatch must be reproducible from information available at request time and include the cost of choosing the path.

Use the shared population view, eligibility and redaction checks. Append numeric guarded candidates with their support and row references to the discovery service's candidate stream in a fixed order. Use the common model validation, checker admission, proposal size accounting and evolution output. Preserve ordinary output bytes when the family is absent. In a mixed run, a numeric-family refusal or exhausted search is reported locally. Completed direct scans may contribute rules even when sparse search is incomplete. Existing global input and integrity failures retain their normal exits.

Use a canonical identity for numeric guarded comparisons, including join roles, bound terms, comparison direction and normalized coefficient vector. Match against declared numeric guards and other generated candidates. Preserve existing atom/absence guard identities. A direct and a sparse derivation of the same keyed equality produce one constraint. Existing `equality` compares sets of projected values and keeps its distinct rule even when a numeric comparison uses those roles. Bind evidence from both source facts to each sampled key. Verify the checker's binding count independently. NJ4 owns CLI and report schema changes, mixed-family regression tests, the discovery reference and the `gnd-induce` recipe.

## 6. Risks and controls

One population can support multiple accidental rules. Include correlated predictors in training, expose the tie-break, and replay on held-out keys with independent values. Record minimum support and variation requirements before measuring. Cap join materialization as well as solver work. Distinguish no supported candidate, exhausted search, insufficient evidence and unsupported input. Keep timings in benchmark artifacts so run-to-run jitter stays out of user proposal bytes.

## 7. Scope boundary

Later work could cover noisy fits, learned tolerances, decimal or temporal arithmetic, many-to-many joins, labels, multiple joins and model-wide SMT proofs. Each changes the search or evidence contract. A separate SAT package is unnecessary for this experiment.

## 8. Execution, approval and review

Planning only, auto=false. Owner gates apply to the plan and each phase spec. Each implementation phase carries focused tests, independent diff and refactoring review, and a phase record. Plan review and milestone close use the repository's selected review protocol. Record comparison results before deciding what to package. The r1 review is recorded above. Benchmark results, backend selection and implementation approvals remain pending.

## 9. Verification and comparison

### Comparator and frozen workloads

The comparator for **both** shipping branches is the deployable solver-free policy frozen in NJ1. It uses exact elimination to recover the only possible vector in a full-column-rank system, reject inconsistent equations, or reduce a rank-deficient system before bounded enumeration. Benchmark the optimized enumeration-only path separately during calibration. If it wins for some inputs, freeze an input-based dispatch to it. Charge dispatch and preprocessing. Benchmark the resulting executable policy on each held-out instance. The independent oracle supplies expected results offline. Timed processes receive only ordinary inputs.

The grammar admits 141,904 nonzero vectors at 12 predictors, including 15,184 with at most three terms. Include full-rank cells as controls. Vary nullity, coefficient sparsity, value range, zero frequency, and correlated or duplicated predictors to exercise the harder cases. Use the original 2, 4, 8 and 12 predictor grid at 100, 1,000 and 10,000 keys for descriptive measurements. Record the default discover command's capability separately. The direct numeric scan supplies the pairwise timing baseline.

Before NJ2, freeze distinct calibration and evaluation seeds, hardware class, value distributions, product-relevant workload rationale, row ordering, inference thresholds and external caps. Use ten independent evaluation instances per decision cell and per common-case workload. Five fresh runs of one instance measure timing variation. The proposed decision cells below are within the shipping grammar. NJ1 must demonstrate on calibration seeds that each generator actually produces the named rank and canonical outcome.

| Cell | Predictors × keys | Structure and expected outcome |
|---|---|---|
| S1 · speed | 8 × 1,000 | Rank 6 with correlated distractors, cents-scale values and a certified canonical three-term fit |
| S2 · speed | 12 × 1,000 | Rank 8 with low-range, zero-heavy columns and a certified canonical four-term fit |
| C1 · completion | 12 × 10,000 | Rank 8, consistent over the rationals, with a certified absence of any allowed sparse integer vector |
| C2 · completion | 12 × 10,000 | Rank 8 with dependent distractors, a certified unique legal four-term fit and held-out replay |
| Common-case controls | 2 and 4 × 100 and 1,000 | Direct comparisons, quick full-rank fits and inconsistencies representative of the intended joins |

Use synthetic inputs with documented structural justification from the intended workload. If their relevance cannot be established, report experimental results and retain the solver-free product default pending representative evidence. Larger grammars can inform future experiments only.

### Measurement and proposed shipping gate

1. **Correctness first.** On the small corpus require agreement with exhaustive enumeration. Across every jointly completed case require identical canonical rule or no-fit outcome, support and checker verdict. Independently certify the expected result of every qualifying instance, including both completion cells. Where several vectors fit training, grade the canonical vector. A planted vector used as ground truth requires a uniqueness certificate within the grammar. Every qualifying positive rule must pass held-out valid keys and flag its deliberately violating replay. A crash, wrong result, or incomplete optimum disqualifies that result.
2. **Measure user time.** Alternate matched cold runs on one machine, five pairs per instance. Charge process startup, parsing, joining, dispatch, reduction, encoding, solving, verification and checker replay. Publish individual paired times, search-only time, peak process-tree RSS, completions/attempts, spread, resource-stop reasons and baseline work counters. Enforce equivalent whole-run wall-time and memory caps (proposed 30 s and 512 MiB); record product limits and justify or reconcile any difference at freeze. A lower internal limit, crash or unsupported input does not establish a competitive timeout. Never assign a speedup to a censored pair.
3. **Speed branch.** In **both S1 and S2**, require five paired completions on each of ten instances. On at least eight instances in each cell, at least four of five pairs must show **both ≥2× end-to-end speedup and ≥1 second saved** against the frozen comparator. Publish all ten, including losses.
4. **Completion branch.** Qualify in **C1 or C2**, scoring each cell separately. Require the proposed policy to return the independently certified result on all five attempts for all ten instances of that cell. C1 scores a proven no-fit. C2 scores the exact recovered rule with its held-out replay. On at least eight instances the frozen comparator must hit an external cap on all five attempts. For each otherwise qualifying instance rerun the five pairs with the binding external cap raised by 10%, recording the outcome separately. Count the instance only if the comparator still hits the cap on all five runs, or all relaxed pairs complete with a median saving of at least one second. Mixed results remain inconclusive.
5. **Common-case protection and decision.** Either branch must also pass the common-case controls. Require no new failures or timeouts. For each control instance the proposed policy's median end-to-end time may exceed the comparator's by at most the greater of 50 ms and 10% of the comparator median. A policy that sends only selected sparse searches to Z3 must pass as shipped, with routing overhead. If the gate fails, keep direct scan and the solver-free sparse policy. If neither backend can serve a workload within product limits, record that limit explicitly.

NJ3 archives commands, raw rows, versions, frozen hashes, oracle/certificate evidence and the branch-by-branch decision. Each report must say which workload and machine class support its conclusion. A research-only win or absence of a crossover is a valid outcome.

## 10. Owner decisions

R2 proposes the restricted join and grammar, named decision cells, representative-workload requirement, timing and regression floors, external budgets and optional routing policy. The plan governs product scope and the decision rule. NJ1 governs baseline implementation and fixture construction. Resolve disagreements and freeze their revisions before evaluation. A changed gate requires a new, disjoint evaluation set. No threshold has been measured or approved.
