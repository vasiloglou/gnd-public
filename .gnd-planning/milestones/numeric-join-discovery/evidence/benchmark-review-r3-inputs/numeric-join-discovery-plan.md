# Numeric rules across a join

Draft r3, 2026-11-29, awaiting owner review. The [second panel](../evidence/benchmark-review-r2/PANEL-REVIEW.md) reviewed the [r2 plan](../evidence/benchmark-review-r2-inputs/numeric-join-discovery-plan.md) with the [r2 NJ1 spec](../evidence/benchmark-review-r2-inputs/phase-NJ1-spec.md) as context. Five valid reviewers requested revisions. The [closure assessment](../evidence/benchmark-review-r2/ROUND-ONE-CLOSURE.md) traces the [first review](../evidence/benchmark-review-r1/PANEL-REVIEW.md) through r2. R3 revises the controls, correctness veto and scoring rules in §9. Its proposed thresholds await approval. Re-estimate the original 2–4 engineering weeks after NJ1 calibration.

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
| NJ2 · Implement the Z3 experiment | Use the same exact grammar and score. On calibration data choose an exact reduced row basis or incremental counterexample rows with full verification. Charge encoding, reduction and canonical optimization. Freeze the implementation and any routing rule before opening evaluation inputs. | Demonstrate a certified rank-deficient no-fit and canonical optimum on calibration data. Verify that the route selector uses only request-time information and that a bypass avoids solver import. An interrupted search yields an incomplete status. GND checks each proposed rule. |
| NJ3 · Measure incremental value | Run the frozen comparison below. Document the first crossover, losses, and any workload where neither finishes. | Publish the paired evidence, route-wide correctness and regression checks, and the §9 decision for the exact frozen route. |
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

Planning only, auto=false. Owner gates apply to the plan and each phase spec. Each implementation phase carries focused tests, independent diff and refactoring review, and a phase record. Plan review and milestone close use the repository's selected review protocol. Record comparison results before deciding what to package. The recorded reviews cover r1 and r2. Benchmark results, backend selection and implementation approvals remain pending.

## 9. Verification and comparison

### Comparator and frozen workloads

The comparator for every scored outcome is the deployable solver-free policy frozen in NJ1. It uses exact elimination to recover the only possible vector in a full-column-rank system, reject inconsistent equations, or reduce a rank-deficient system before bounded enumeration. Benchmark the optimized enumeration-only path separately during calibration. If it wins for some inputs, freeze an input-based dispatch to it. Charge dispatch and preprocessing. Benchmark the resulting executable policy on each held-out instance. The independent oracle supplies expected results offline. Timed processes receive only ordinary inputs.

The grammar admits 141,904 nonzero vectors at 12 predictors, including 15,184 with at most three terms. Include full-rank cells as controls. Vary nullity, coefficient sparsity, value range, zero frequency, and correlated or duplicated predictors to exercise the harder cases. Use the original 2, 4, 8 and 12 predictor grid at 100, 1,000 and 10,000 keys for descriptive measurements. Record the default discover command's capability separately. The direct numeric scan supplies the pairwise timing baseline.

Before NJ2, freeze distinct calibration and evaluation seeds, hardware class, value distributions, product-relevant workload rationale, row ordering, inference thresholds and external caps. Use ten independent evaluation instances per decision cell and per control workload. Five fresh runs of one instance measure timing variation. The proposed decision cells below are within the shipping grammar. NJ1 must demonstrate on calibration seeds that each generator actually produces the named rank and canonical outcome.

| Cell | Predictors × keys | Structure and expected outcome |
|---|---|---|
| S1 | 8 × 1,000 | Rank 6 with correlated distractors, cents-scale values and a certified canonical three-term fit |
| S2 | 12 × 1,000 | Rank 8 with low-range, zero-heavy columns and a certified canonical four-term fit |
| C1 | 12 × 10,000 | Rank 8, consistent over the rationals, with a certified absence of any allowed sparse integer vector |
| C2 | 12 × 10,000 | Rank 8 with dependent distractors, a certified unique legal four-term fit and held-out replay |
| Narrow controls | {2, 4} × {100, 1,000} | At each size run a quick full-rank fit and an inconsistent augmented system. Eight workloads total. |
| Fast wide controls | {8, 12} × {1,000, 10,000} | Same two shapes at each size. Eight workloads total, including quick calls at the decision-cell widths and sizes. |

Each control exercises a real numeric-join call with direct comparison and sparse search enabled. Select inputs with cheap baseline exits on calibration data. Record stage times, routing features, actual backend choice and cold import cost. Include tests on both sides of the frozen dispatch boundary wherever it falls. A legitimate bypass is part of the policy under test. NJ1 freezes the boundary-fixture generator and seeds; NJ2 instantiates it from the frozen predicate before opening evaluation inputs.

**Calibration and scope.** For each cell, NJ1 records join, exact reduction, search and verification time, peak memory, jitter and cap hits on calibration inputs. The free-coefficient enumeration has at most 25 assignments in S1 and 625 in S2/C1/C2 after reduction. These bounds exclude preprocessing. Record which advantages the comparator timings leave room to demonstrate. A fast baseline is a legitimate outcome. Keep the practical floors fixed during evaluation. The owner signs off the intended population of calls using named joins, predictor/key counts, observed or domain-justified correlations, rank and value ranges. Without that evidence, keep the conclusion experimental.

### Shipping decision

The comparator is the **single NJ1 executable policy**, including its enumeration-only dispatch, identified by its code, settings and predicate hashes. The candidate is the complete NJ2 policy with optional Z3 routing. Freeze its supported input domain, routing predicate, fallback, binary and configuration before evaluation. A win can authorize only this policy within that domain. Features unavailable at request time (including a fixture ID, certificate or eventual solver outcome) cannot select a backend.

**1. Correctness veto, before performance.** Independently certify every evaluation input in the proposed route domain: all decision cells, controls, boundary fixtures and applicable descriptive-grid inputs, including bypasses and sensitivity reruns. Grade every completed answer even if the comparator times out, the cell loses, or both programs return the same answer. Check canonical coefficients or complete no-fit, direct rules, support, checker verdict and replay. A wrong answer, false no-fit, or partial optimum represented as complete **vetoes shipment of the entire frozen policy**. A wrong comparator answer or missing certificate invalidates the comparison and precludes a ship decision. Honest incomplete statuses enter the resource table below. NJ1 defines the independent oracle, replay inputs and expected outputs. This veto concerns tested inputs across the claimed domain; finite fixtures cannot prove universal correctness.

**2. Measurement and regression protection.** Run five alternating cold pairs per instance, charging startup, dispatch, solver import, join, encoding, solving, verification and checker replay. Report raw paired times, stage timings, process-tree peak RSS, actual path and termination reason. Proposed original caps are 30 seconds wall time and 512 MiB process-tree memory. Confirm both against the product limits at freeze. An external monitor records the first binding limit. Ambiguous termination carries no resource credit.

All 16 control workloads (160 instances) and all boundary fixtures must complete correctly on both policies in all five original pairs. For every control or boundary instance, candidate median latency may exceed comparator median by at most the greater of 50 ms and 10% of the comparator median. Apply the same regression bound to each other evaluated in-domain instance with five jointly completed original pairs. A candidate resource stop when the comparator completes on that pair blocks shipment even on a losing cell. If caps prevent comparison on both sides of a non-control input, report the censored pair and award zero credit. Record memory peaks on every run and enforce the same hard memory ceiling. Measure baseline-versus-baseline variation during calibration; a machine whose measurement noise obscures the proposed margins needs a new calibration before the freeze.

**3. Decision table.** Apply the rows in order. “Complete” means a certified completion. Each decision instance starts with five original pairs. Evaluate S1, S2, C1 and C2 by the same rules. Controls and descriptive cells never earn shipping credit.

| Observations on the instance | Scorer action |
|---|---|
| Incorrect completion, absent independent evidence, or a wrong comparator | Apply §9.1 veto or invalidation before computing any ratio. |
| Crash, internal work stop, unsupported input or monitor failure | No competitive credit. A candidate crash or unexpected internal/unsupported result on an eligible in-domain input blocks shipment. Comparator or monitor defects invalidate the run set. |
| Candidate hits an external cap | No credit for the instance. Apply §9.2 if the comparator completed or the input is a mandatory control. |
| Both policies complete all five original pairs | **Speed credit** if at least four pairs each show comparator/candidate ≥2 and comparator minus candidate ≥1 second. This includes C1/C2. |
| Candidate completes all five; comparator hits the wall-time cap on all five | Rerun five pairs once with wall time raised by 10% for both and memory fixed. **Time-cap credit** if the candidate stays correct and inside the original limits on all five reruns and the comparator again times out on all five. If both complete all five reruns, the candidate must still complete each within the original limits and meet the same four-of-five speed floors for time-cap credit. All other sensitivity outcomes earn zero. |
| Candidate completes all five; comparator hits the enforced memory ceiling on all five | **Memory-cap credit** only for verified external memory stops, with candidate peak process-tree RSS ≤90% of that same ceiling on each of the five original runs. Keep the product ceiling fixed. A generic OOM message or an unattributed kill cannot qualify. |
| Any remaining mixed pattern (completions and caps, different binding caps, or ambiguous kills) | Inconclusive instance, zero credit. Keep it in the denominator of ten. No repeat on those seeds to seek a different outcome. |

**4. Aggregate once.** A decision cell qualifies when the candidate completes correctly on **all 50 original attempts** and at least **eight of its ten instances earn the same credit type**. Speed credit additionally requires all 50 comparator attempts in that cell to complete. Time-cap or memory-cap credit can qualify any named decision cell, including S1/S2. Publish every instance, including losses. Ship the optional frozen route only if at least one of the four predeclared cells qualifies, the representative-workload requirement is met, the comparison is valid, and every mandatory correctness and regression check passes. A veto, invalid evidence, or no qualifying cell retains the solver-free policy. A change to the route, control set or scoring rule triggers a new freeze and disjoint evaluation set.

**Scoring examples (illustrative).** A C1 comparator at 20 s and candidate at 2 s qualify for speed credit if repeated as above. A candidate at 29 s and a comparator that times out at 30 s but finishes at 31 s under the 33 s probe earn zero credit: the saving exceeds one second but the ratio is below two. A 12-predictor full-rank control that slows from 100 ms to 2 s blocks shipment regardless of either win.

NJ3 archives the manifest, commands, certificate and replay hashes, raw paired records, per-cell counts by credit type, vetoes, cap diagnostics, and final decision. Run one certified descriptive instance and five cold pairs per grid size (12 instances); measure the default discover capability once on the motivating fixture. Report those separately. Record decisions against the measured hardware and frozen route.

## 10. Owner decisions

R3 proposes the restricted join and grammar, fast wide control matrix, single-cell qualification within the frozen deployment scope, route-wide correctness veto, and the wall-time and memory policies in §9. The 10% memory headroom (90% maximum utilization) and 10% time sensitivity are proposed product margins. The plan governs product scope and the decision rule. NJ1 governs baseline implementation and fixture construction. Resolve disagreements and freeze their revisions before evaluation. A changed gate requires a new, disjoint evaluation set. No threshold has been measured or approved.
