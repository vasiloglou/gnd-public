# Numeric rules across a join · r6

**Goal.** Add an opt-in `numeric-join` family to `gnd discover`. Given refund and payment facts, it should propose a bound such as refunded cents ≤ paid cents. Given statement and ledger facts, it should recover a reconciliation such as net = gross − discount + tax. A reviewer must be able to see which matched facts support each proposal and which key violates it when a value changes.

**Revision and status.** On 2026-11-29 the owner directed that correctness and held-out replay govern release, timing be descriptive, and Z3 be deferred until a concrete rule is beyond the baseline. This plan and the [NJ1 spec](phase-NJ1-spec.md) implement that planning decision. R6 document review, signoff on an r6 evaluation manifest, and held-out execution are pending. The current request covered the document revision.

## 0. Binding design rules

Discovery proposes induced, advisory constraints. GND validates each candidate model and independently checks its rules on the population. Preserve typed identity, redaction, work limits, deterministic evidence and existing discovery defaults. Use the solver-free implementation for the release path. Keep expected answers outside discovery and freeze each proposal before exposing its replay facts.

## 1. Scope, sources and authority

| Obligation | Evidence or authority | Owner |
|---|---|---|
| Exact typed join, direct comparisons and canonical sparse equality | Owner's refund/payment and ledger-reconciliation workloads, grammar in §2 | NJ1 |
| Independent ground truth, fresh keys, positive and violating replay | Owner's r6 release decision and §9 | NJ1 prepares the gate, NJ3 records the result |
| Safe opt-in integration through GND’s discovery and evolution interfaces | Existing service admission, candidate output and checker | NJ4 |
| Demonstrated gap before a solver experiment | Owner's r6 deferral and §10 | NJ2, deferred |

R5's signed workload and its phase-close findings remain attributable to the original bytes. In the two repaired A/A series all 4,240 comparator calls completed correctly. Timing variation exceeded the r5 limit on 16 and 22 of 212 replicas. Those measurements describe runs on known calibration data. Held-out correctness remains unmeasured. [Approved r5 plan](../evidence/benchmark-review-r5-inputs/numeric-join-discovery-plan.md) · [Close review](NJ1-phase-close-review.md) · [Repair and calibration record](../evidence/NJ1/REFREEZE.md)

## 2. Rule contract

The caller selects two covered asserted fact types, one common typed key role on each side, a target integer role on the left and ordered compatible integer predictor roles on the right. The caller selects commensurate quantities, for example cents. V1 requires one distinct selected tuple per key per side after typed deduplication. A conflicting key anywhere on either selected side, or a redacted selection, refuses the whole numeric family. No offending row is silently removed. Report unmatched key counts on each side. Support counts distinct matched bindings, which under this restriction equals matched keys. Require at least three matched keys, a varying target and a varying predictor. Exclude constant predictors and record the count. Report original fact references for both sides using existing disclosure rules.

Start with pairwise comparisons of the target to each predictor using equality and the two non-strict orderings. The control is refunded cents ≤ paid cents on one refund and one payment per key. Multiple refunds against one payment require a different model or aggregation. Next search for an equality of the form y = Σ aᵢxᵢ, over at most 12 caller-selected predictors, with at most four nonzero coefficients, all in {−2, −1, 0, 1, 2}. An example is statement net = gross − discount + tax. Propose one shortest exact equality, minimizing nonzero coefficient count, then absolute coefficient sum, then ascending signed-integer lexicographic order of the full tuple in declared predictor order (zero for an excluded predictor). For identical predictors with y = x₁ = x₂, (0, 1) precedes (1, 0). Exclude constant-only expressions. Suppress duplicate simple equalities. Record direct comparisons and the sparse result separately.

## 3. Dependencies and artifact homes

The required path is **NJ1 → NJ3 → NJ4**. NJ2 retains its phase ID for a possible later Z3 experiment. Every input needed to release the solver-free family is owned by a required phase. Production code lives in `gnd.discover.numeric_join` and `gnd.discover.numeric_search`. Freeze manifests, independent certificates, reservations, sealed observations and checker results under the milestone evidence directory.

## 4. Phases and gates

| Phase | Deliverable | Exit evidence |
|---|---|---|
| NJ1 · Prepare the solver-free correctness gate | Exact baseline, oracle, checker-replay fixtures, single-policy grader and versioned r6 manifest | Development cases in the NJ1 spec pass, including cases that deliberately falsify the gate. Verify the frozen runtime and packet identities. Obtain owner signoff on the r6 packet before evaluation. |
| NJ2 · Deferred Z3 investigation | A separately scoped feasibility experiment only if §10's trigger is met | A reproducer and owner decision to open the experiment. This phase has no required release deliverable. |
| NJ3 · Verify the frozen baseline | One reserved evaluation of the approved roster, followed by independent grading and replay | Every required case passes §9. Publish per-case observations and verdicts, including any failures. |
| NJ4 · Integrate and release | Installed, opt-in discovery family and documented evolution handoff | Carry forward NJ3's passing evidence for the shipped discovery semantics. Exercise the installed path on the two named joins, checker replay, disclosure, deduplication and mixed-family behavior. A change to discovery semantics requires renewed correctness evidence. |

## 5. Documentation and compatibility

Expose `numeric-join` alongside the existing families through the family selector. The caller supplies the two fact types, key roles and numeric roles. The base installation handles both direct comparisons and sparse equalities.

Use the shared population view, eligibility and redaction checks. Append numeric guarded candidates with their support and row references to the discovery service's candidate stream in a fixed order. Use the common model validation, checker admission, proposal size accounting and evolution output. Preserve ordinary output bytes when the family is absent. In a mixed run, a numeric-family refusal or exhausted search is reported locally. Completed direct scans may contribute rules even when sparse search is incomplete. Existing global input and integrity failures retain their normal exits.

Use a canonical identity for numeric guarded comparisons, including join roles, bound terms, comparison direction and normalized coefficient vector. Match against declared numeric guards and other generated candidates. Preserve existing atom/absence guard identities. A direct and a sparse derivation of the same keyed equality produce one constraint. Existing `equality` compares sets of projected values and keeps its distinct rule even when a numeric comparison uses those roles. Bind evidence from both source facts to each sampled key. Verify the checker's binding count independently. NJ4 owns CLI and report schema changes, mixed-family regression tests, the discovery reference and the `gnd-induce` recipe.

## 6. Risks and controls

A training population can admit several exact rules. Freeze the tie-break and independently certify the expected result, including no-fit. Replaying a proposal on fresh keys and deliberate perturbations tests the claimed behavior on those cases. Retain the evidence so a modeler can judge its domain meaning. Hold back certificates and replay populations until the applicable stage. Preserve reservations and raw outcomes to prevent a replacement policy from reusing exposed inputs.

## 7. Scope boundary

This release covers single-key integer joins without fan-out. Aggregation, noisy fits, tolerances, offsets, decimal or temporal arithmetic, multiple joins and model-wide proofs would each require their own rule and evidence contract. Solver packaging, routing, SAT dependencies and performance comparisons belong outside the required phases.

## 8. Execution, approval and review

Use the existing owner gates for phase specs and manifest signoff, focused verification, independent diff and refactoring review, and phase records. Plan review and milestone close follow the repository protocol. Earlier panel conclusions and the signed r5 receipt apply to r5. Issue a new r6 packet and receipt before opening the split. The archived blocked r5 draft keeps its original disposition.

## 9. Correctness and held-out replay release gate

Freeze the solver-free executable and configuration, grammar, fixture roster, training and replay identities, oracle, expected outputs, grader and resource envelope. Keep all 216 cases in the denominator: 80 narrow controls, 80 wide controls, 40 structured sparse-search cases (ten each of S1, S2, C1 and C2), 12 grid cases and four declared refusals. The cells cover full-rank, inconsistent, correlated, multiple-fit, uniquely feasible and no-fit systems. They supply correctness coverage across shapes.

| Check | Passing evidence |
|---|---|
| Discovery on each of the 212 eligible inputs | Using only its training facts, return the certified direct-rule set and canonical optimum or certified complete no-fit. Verify support, original source references and rule identity against the matched keys. |
| Replay of every emitted rule | Freeze the discovered rule, apply it through the ordinary GND checker to independent valid facts and to perturbations on known keys. Match the expected verdict, binding count and exact offending-key set for each rule and population. A sparse no-fit can still have direct rules to replay. |
| Four expected refusals | Match the predeclared reason and emit zero numeric proposals. A crash, timeout or partial result cannot satisfy a refusal certificate. |
| Evidence integrity | Match the approved hashes, registry reservation and entire scheduled roster. Keep every attempted outcome. A missing observation, exposed split, mismatched certificate or unusable checker evidence leaves the release decision incomplete. |

**Decision.** Release eligibility requires all required results to be present, correct and replayed wherever a rule exists. One wrong rule, false no-fit, missed violation, incorrect refusal or incomplete required discovery blocks release. Preserve any confirmed mismatch even if another record is invalid. NJ4 also has to pass its installed integration gate.

**Operational limits and reporting.** Retain 30 seconds and 512 MiB per invocation as hard bounds. Reaching a bound ends the invocation and can leave a required correctness case incomplete. Record elapsed time, peak RSS, stop reason and hardware when available. A slower correct completion within the limits has the same verdict as a faster one. A/A jitter, speedup, latency regression, cap credits, paired reruns and crossover measurements have no release threshold under r6.

**Recovery.** Seal failed or incomplete runs and use their smallest counterexamples for development. After a change to the policy, oracle or gate, freeze the repair, obtain signoff and use disjoint held-out inputs. An audit may regrade the identical sealed observations.

## 10. Owner decisions and deferred Z3 trigger

The owner selected the solver-free release path and the §9 gate. The next decision is signoff on a versioned r6 correctness packet once NJ1 can generate and validate it.

Reopen NJ2 only with a **named rule the baseline cannot discover**. Supply the motivating join, ordinary facts, intended guarded rule, expected support and independent positive and violating replay, together with the frozen baseline's result and an explanation of the gap. First distinguish a baseline bug from a limitation of the grammar or search. Repair an in-contract defect in NJ1. For a genuine capability gap, explain how a proposed SMT formulation could recover the rule and request scope approval for that experiment. A faster run of the same rule set does not meet this trigger.
