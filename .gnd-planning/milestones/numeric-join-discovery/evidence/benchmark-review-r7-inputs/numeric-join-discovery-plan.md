# Numeric rules across a join · r7

**Goal.** Add an opt-in `numeric-join` family to `gnd discover`. Given refund and payment facts, it should propose a bound such as refunded cents ≤ paid cents. Given statement and ledger facts, it should recover a reconciliation such as net = gross − discount + tax. A reviewer must be able to see which matched facts support each proposal and which key violates it when a value changes.

**Revision and status.** On 2026-11-29 the owner requested r7 following the [r6 panel assessment](../evidence/benchmark-review-r6/R6-ASSESSMENT.md). R7 requires a recorded code freeze before the held-out draw and verification of the installed command on the same cases. The [NJ1 spec](phase-NJ1-spec.md) gives the custody sequence and development acceptance cases. This document revision has not had a new panel review. The r7 manifest, owner signoff and held-out results are pending.

## 0. Binding design rules

Discovery proposes induced, advisory constraints. GND validates each candidate model and independently checks its rules on the population. Preserve typed identity, redaction, work limits, deterministic evidence and existing discovery defaults. Use the solver-free implementation for the release path. Keep expected answers outside discovery and freeze each proposal before exposing its replay facts.

## 1. Scope, sources and authority

| Obligation | Evidence or authority | Owner |
|---|---|---|
| Exact typed join, direct comparisons and canonical sparse equality | Owner's refund/payment and ledger-reconciliation workloads, grammar in §2 | NJ1 |
| Independent ground truth, fresh keys, positive and violating replay | Owner's r7 decision and §9 | NJ1 freezes code before the draw and prepares the packet. NJ3 records the blind result. |
| Installed opt-in family agrees with evaluated rules and checker results | R6 panel, owner’s r7 decision and §9 | NJ1 supplies the installable candidate. NJ4 verifies that artifact on the entire NJ3 roster. |
| Demonstrated gap before a solver experiment | Owner's r7 deferral and §10 | NJ2, deferred |

R5's signed workload and its phase-close findings remain attributable to the original bytes. In the two repaired A/A series all 4,240 comparator calls completed correctly. Timing variation exceeded the r5 limit on 16 and 22 of 212 replicas. Those measurements describe runs on known calibration data. Held-out correctness remains unmeasured. [Approved r5 plan](../evidence/benchmark-review-r5-inputs/numeric-join-discovery-plan.md) · [Close review](NJ1-phase-close-review.md) · [Repair and calibration record](../evidence/NJ1/REFREEZE.md)

## 2. Rule contract

The caller selects two covered asserted fact types, one common typed key role on each side, a target integer role on the left and ordered compatible integer predictor roles on the right. The caller selects commensurate quantities, for example cents. V1 requires one distinct selected tuple per key per side after typed deduplication. A conflicting key anywhere on either selected side, or a redacted selection, refuses the whole numeric family. No offending row is silently removed. Report unmatched key counts on each side. Support counts distinct matched bindings, which under this restriction equals matched keys. Require at least three matched keys, a varying target and a varying predictor. Exclude constant predictors and record the count. Report original fact references for both sides using existing disclosure rules.

Start with pairwise comparisons of the target to each predictor using equality and the two non-strict orderings. The control is refunded cents ≤ paid cents on one refund and one payment per key. Multiple refunds against one payment require a different model or aggregation. Next search for an equality of the form y = Σ aᵢxᵢ, over at most 12 caller-selected predictors, with at most four nonzero coefficients, all in {−2, −1, 0, 1, 2}. An example is statement net = gross − discount + tax. Propose one shortest exact equality, minimizing nonzero coefficient count, then absolute coefficient sum, then ascending signed-integer lexicographic order of the full tuple in declared predictor order (zero for an excluded predictor). For identical predictors with y = x₁ = x₂, (0, 1) precedes (1, 0). Exclude constant-only expressions. Suppress duplicate simple equalities. Record direct comparisons and the sparse result separately.

## 3. Dependencies and artifact homes

The required path is **NJ1 → NJ3 → NJ4**. NJ2 retains its phase ID for a possible later Z3 experiment. Every input needed to release the solver-free family is owned by a required phase. Production code lives in `gnd.discover.numeric_join` and `gnd.discover.numeric_search`. Freeze manifests, independent certificates, reservations, sealed observations and checker results under the milestone evidence directory.

## 4. Phases and gates

| Phase | Deliverable | Exit evidence |
|---|---|---|
| NJ1 · Prepare the solver-free correctness gate | Exact baseline, installable discovery command, independent oracle, grader and versioned r7 manifest | Pass the NJ1 development cases. Record the code freeze, draw the cases under separate custody, then obtain owner signoff on the exact packet as specified in §9. |
| NJ2 · Deferred Z3 investigation | A separately scoped feasibility experiment only if §10's trigger is met | A reproducer and owner decision to open the experiment. This phase has no required release deliverable. |
| NJ3 · Verify the frozen baseline | One reserved evaluation of the approved roster, followed by independent grading and replay | Every required case passes §9. Publish per-case observations and verdicts, including any failures. |
| NJ4 · Verify integration and release | Verified installed family and documented evolution handoff | Install the frozen distribution and pass the same-case check in §9 for all 216 fixtures. Exercise disclosure, deduplication, mixed-family behavior and the two named business joins through the installed interface. |

## 5. Documentation and compatibility

Expose `numeric-join` alongside the existing families through the family selector. The caller supplies the two fact types, key roles and numeric roles. The base installation handles both direct comparisons and sparse equalities.

Use the shared population view, eligibility and redaction checks. Append numeric guarded candidates with their support and row references to the discovery service's candidate stream in a fixed order. Use the common model validation, checker admission, proposal size accounting and evolution output. Preserve ordinary output bytes when the family is absent. In a mixed run, a numeric-family refusal or exhausted search is reported locally. Completed direct scans may contribute rules even when sparse search is incomplete. Existing global input and integrity failures retain their normal exits.

Use a canonical identity for numeric guarded comparisons, including join roles, bound terms, comparison direction and normalized coefficient vector. Match against declared numeric guards and other generated candidates. Preserve existing atom/absence guard identities. A direct and a sparse derivation of the same keyed equality produce one constraint. Existing `equality` compares sets of projected values and keeps its distinct rule even when a numeric comparison uses those roles. Bind evidence from both source facts to each sampled key. Verify the checker's binding count independently. NJ1 includes the release-candidate CLI wiring and report fields needed to exercise numeric discovery before the draw. NJ4 owns installed verification, mixed-family regression tests, the discovery reference and the `gnd-induce` recipe.

## 6. Risks and controls

A training population can admit several exact rules. Freeze the tie-break and independently certify the expected result, including no-fit. Replaying a proposal on fresh keys and deliberate perturbations tests the claimed behavior on those cases. Retain the evidence so a modeler can judge its domain meaning. Hold back certificates and replay populations until the applicable stage. Preserve reservations and raw outcomes to prevent a replacement policy from reusing exposed inputs.

## 7. Scope boundary

This release covers single-key integer joins without fan-out. Aggregation, noisy fits, tolerances, offsets, decimal or temporal arithmetic, multiple joins and model-wide proofs would each require their own rule and evidence contract. Solver packaging, routing, SAT dependencies and performance comparisons belong outside the required phases.

## 8. Execution, approval and review

Use the existing owner gates for phase specs and manifest signoff, focused verification, independent diff and refactoring review, and phase records. The signed r5 receipt and the r6 panel findings describe their respective revisions. NJ3 requires a separately signed r7 manifest and a reservation before collection.

## 9. Correctness and held-out replay release gate

1. **Freeze the code on development data.** Record an immutable registry receipt for the solver-free runtime and its imports, dispatch and configuration, the installable distribution including the CLI and checker, the generator, oracle and grader. Commit the grammar, roster design, limits and comparison fields in the same receipt. This fixes the code that will be evaluated and shipped.
2. **Draw under independent custody.** Only after that receipt exists, the custodian draws fresh evaluation and replay seeds, materializes the cases and independent certificates, and binds their identities to the freeze receipt. Record the order in the registry. Keep cases and answers outside development. A draw that predates the freeze, reused inputs or a digest mismatch invalidates the packet.
3. **Sign and reserve.** The owner signs the exact r7 manifest digest. NJ3 reserves that packet once before collection. The discovery worker receives only training facts and role selections. Seal its entire discovery outcome before exposing replay facts to the checker. Only the independent grader receives the expected answers.

Keep all 216 cases in the denominator, comprising 80 narrow controls, 80 wide controls, 40 structured sparse-search cases (ten each of S1, S2, C1 and C2), 12 grid cases and four declared refusals. They cover full-rank, inconsistent, correlated, multiple-fit, uniquely feasible and no-fit systems.

| Check | Passing evidence |
|---|---|
| Discovery on each of the 212 eligible inputs | Using only its training facts, return the certified direct-rule set and canonical optimum or certified complete no-fit. Verify support, original source references and rule identity against the matched keys. |
| Replay of every emitted rule | Freeze the discovered rule, apply it through the ordinary GND checker to independent valid facts and to perturbations on known keys. Match the expected verdict, binding count and exact offending-key set for each rule and population. A sparse no-fit can still have direct rules to replay. |
| Four expected refusals | Match the predeclared reason and emit zero numeric proposals. A crash, timeout or partial result cannot satisfy a refusal certificate. |
| Evidence integrity | Match the approved hashes, registry reservation and entire scheduled roster. Keep every attempted outcome. A missing observation, exposed split, mismatched certificate or unusable checker evidence leaves the release decision incomplete. |

**Decision.** Release eligibility requires all required results to be present, correct and replayed wherever a rule exists. One wrong rule, false no-fit, missed violation, incorrect refusal or incomplete required discovery blocks release. Preserve any confirmed mismatch even if another record is invalid. NJ4 also has to pass its installed integration gate.

**Installed command.** After NJ3 passes, NJ4 installs the distribution identified in the freeze receipt in a clean environment and records its digest and resolved discovery configuration. Invoke the installed `gnd discover` with the numeric family selected on the identical training facts and role selections for all 216 fixture IDs. Seal the command’s own proposals, then replay them through the ordinary installed checker on the identical valid and perturbed facts. Compare each case with NJ3’s sealed observations on rule identity, full direct-rule set, canonical sparse result or complete no-fit, support, source references, refusal reason and zero proposals where expected, checker verdicts, binding counts and exact offending keys. Every case must match. A confirmed difference fails the installed check. Missing evidence or an artifact identity mismatch withholds release. This is an integration audit on already observed inputs. NJ3’s blind result stays sealed.

**Operational limits and reporting.** An external supervisor enforces 30 seconds and 512 MiB across the process tree per invocation and records normal completion or termination for NJ3 and NJ4. Grade a normally completed, evidenced result on correctness, even if descriptive elapsed time, peak memory or hardware details are missing or noisy. A supervisor stop or missing proof of completion leaves a required case incomplete. Preserve any independently established error. Timing comparisons, A/A noise, cap credits and repeat runs have no release threshold.

**Recovery.** Seal every failed or interrupted attempt. Audit identical sealed observations with the original grader and oracle. A new blind collection, including one after an interruption with unchanged code, needs a freeze receipt, a fresh disjoint draw, owner signoff and a new reservation. The prescribed NJ4 same-case check has its own record and cannot replace NJ3 observations. Any repair to frozen code, including the installed entry point, starts the sequence again.

## 10. Owner decisions and deferred Z3 trigger

The owner selected the solver-free release path and the §9 gate. The next decision is signoff on a versioned r7 correctness packet once NJ1 can generate and validate it.

Reopen NJ2 only for a **named domain rule the solver-free baseline cannot discover**. An in-grammar error belongs to NJ1. A timeout or memory stop records incomplete discovery and also goes to NJ1 for diagnosis. Even repeated stops, or Z3 finding the same rule faster, cannot by themselves reopen NJ2.

A proposal for NJ2 supplies the ordinary joined facts, the intended guarded rule, expected support, independent positive and violating keyed replay, the baseline digest and its observed result. Explain the capability gap independently of elapsed time, why a plausible solver-free extension is insufficient and how SMT would recover the rule. For example, a fixed fee in `net = gross + 100` is outside the current grammar. Consider a bounded constant term before proposing a solver. The owner decides whether to open a scoped experiment. Shipping a solver would require a separate decision.
