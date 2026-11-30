# SAT and SMT for GND Rule Discovery · r9.1

**Goal.** Ship solver-assisted rule discovery in the installed `gnd discover` command. GND generates typed partial rules from facts, uses standalone SAT for discrete choices and Z3 SMT for arithmetic completion, and checks the resulting proposals independently. When several rules fit, the modeler can see a case that distinguishes them. When a proposal conflicts with or follows from accepted rules, the modeler gets an explanation.

**Status.** R9 is the direct-development plan for the existing `numeric-join-discovery` milestone. The [earlier pilots](../evidence/solver-discovery-pilots/REPORT.md) supply regression examples. The [r7 review](../evidence/benchmark-review-r7/R6-FINDINGS-CLOSURE.md) applies to that revision. Four seats reviewed the frozen r9 text in the [light panel](../evidence/benchmark-review-r9/PANEL-REVIEW.md). R9.1 incorporates the dispositions below under the milestone delegation. The [NJ1 spec](phase-NJ1-spec.md) defines the first implementation handoff.

## 0. Binding design rules

Discovery proposes induced, advisory constraints. GND validates each candidate model and independently checks its rules on the population. Preserve typed identity, redaction, work limits, deterministic evidence and existing discovery defaults. Keep the solver-free behavior available in the base installation. Package standalone SAT and Z3 as supported opt-in capabilities. Keep expected answers outside discovery and freeze each proposal before exposing its replay facts.

## 1. Scope, sources and authority

| Obligation | Evidence or authority | Owner |
|---|---|---|
| Exact typed join, direct comparisons and canonical sparse equality | Owner's refund/payment and ledger-reconciliation workloads, grammar in §2 | NJ1 |
| Independent ground truth, fresh keys, positive and violating replay | Owner's r7 decision and §9 | NJ1 prepares the grader. NJ2 freezes the integrated build before the draw. NJ3 records the blind result. |
| Installed opt-in family agrees with evaluated rules and checker results | R6 panel, owner’s r7 decision and §9 | NJ2 supplies the installable candidate. NJ4 verifies that artifact on the entire NJ3 roster. |
| Complete partial hypotheses from GND using standalone SAT and Z3 | Owner’s solver-discovery request and §11 | NJ2 |
| Distinguish competing candidates on a feasible example | Discount pilot and §4 | NJ2 implements, NJ4 verifies |
| Audit proposed rules against accepted rules and facts across families | Credit-policy pilot and §4 | NJ2 implements, NJ4 verifies |

R5's signed workload and its phase-close findings remain attributable to the original bytes. In the two repaired A/A series all 4,240 comparator calls completed correctly. Timing variation exceeded the r5 limit on 16 and 22 of 212 replicas. Those measurements describe runs on known calibration data. Held-out correctness remains unmeasured. [Approved r5 plan](../evidence/benchmark-review-r5-inputs/numeric-join-discovery-plan.md) · [Close review](NJ1-phase-close-review.md) · [Repair and calibration record](../evidence/NJ1/REFREEZE.md)

## 2. Rule contract

The caller selects two covered asserted fact types, one common typed key role on each side, a target integer role on the left and ordered compatible integer predictor roles on the right. The caller selects commensurate quantities, for example cents. V1 requires one distinct selected tuple per key per side after typed deduplication. A conflicting key anywhere on either selected side, or a redacted selection, refuses the whole numeric family. No offending row is silently removed. Report unmatched key counts on each side. Support counts distinct matched bindings, which under this restriction equals matched keys. Require at least three matched keys, a varying target and a varying predictor. Exclude constant predictors and record the count. Report original fact references for both sides using existing disclosure rules.

Start with pairwise comparisons of the target to each predictor using equality and the two non-strict orderings. The control is refunded cents ≤ paid cents on one refund and one payment per key. Multiple refunds against one payment require a different model or aggregation. Next search for an equality of the form y = Σ aᵢxᵢ, over at most 12 caller-selected predictors, with at most four nonzero coefficients, all in {−2, −1, 0, 1, 2}. An example is statement net = gross − discount + tax. Propose one shortest exact equality, minimizing nonzero coefficient count, then absolute coefficient sum, then ascending signed-integer lexicographic order of the full tuple in declared predictor order (zero for an excluded predictor). For identical predictors with y = x₁ = x₂, (0, 1) precedes (1, 0). Exclude constant-only expressions. Suppress duplicate simple equalities. Record direct comparisons and the sparse result separately.

## 3. Dependencies and artifact homes

NJ1 → NJ2 → NJ3 → NJ4. Reuse `gnd.discover.numeric_join` and `gnd.discover.numeric_search` for typed bindings and exact numeric discovery. Use the shared discovery service, candidate identities and checker for integration. Keep solver imports behind the opt-in path. Store phase records and correctness evidence in this milestone.

## 4. Phases and gates

| Phase | Deliverable | Done when |
|---|---|---|
| NJ1 · Generate candidates from facts | Wire numeric discovery into the service and CLI. Pass typed bindings, source references and bounded partial hypotheses to NJ2. | Development regressions recover the refund bound and ledger equation, preserve keyed evidence, generate an incomplete invoice-fee template without supplying the expected answer, and verify the numeric grader and custody controls on development data. |
| NJ2 · Build the solver-backed features | Implement standalone SAT and Z3 completion, distinguishing questions and rule-interaction explanations in the discovery workflow. Include checker support for the shipped rule forms. | From GND-generated candidates, complete a guarded fee, produce a valid case separating rival rules, and independently demonstrate conflict, implication and an unreachable guard. Exercise an existing nonnumeric family such as subset or exclusion. Complete packaged CLI help, distribution recipes and optional solver dependencies, then freeze the integrated build before the held-out draw. |
| NJ3 · Verify correctness | Run the signed numeric roster and focused correctness cases for each solver-backed feature on the frozen build. | All 216 numeric cases meet §9. Independently validate completed rules, generated cases and explanations against the declared facts and bounds. Record unknown or stopped results as incomplete. |
| NJ4 · Deliver the installed command | Verify the installed package and document how to enable the solvers and read proposals, questions and explanations. | Replay the same NJ3 cases through the installed command, check mixed-family behavior and disclosure, and verify the base installation and the solver-enabled installation. |

The former NJ5 question-generation and NJ6 rule-audit work is included in NJ2 and NJ4. Milestone completion requires both working solver integrations and the installed acceptance checks.

## 5. Documentation and compatibility

Expose `numeric-join` alongside the existing families through the family selector. The caller supplies the two fact types, key roles and numeric roles. The base installation handles both direct comparisons and sparse equalities.

Use the shared population view, eligibility and redaction checks. Append numeric guarded candidates with their support and row references to the discovery service's candidate stream in a fixed order. Use the common model validation, checker admission, proposal size accounting and evolution output. Preserve ordinary output bytes when the family is absent. In a mixed run, a numeric-family refusal or exhausted search is reported locally. Completed direct scans may contribute rules even when sparse search is incomplete. Existing global input and integrity failures retain their normal exits.

Use a canonical identity for numeric guarded comparisons, including join roles, bound terms, comparison direction and normalized coefficient vector. Match against declared numeric guards and other generated candidates. Preserve existing atom/absence guard identities. A direct and a sparse derivation of the same keyed equality produce one constraint. Existing `equality` compares sets of projected values and keeps its distinct rule even when a numeric comparison uses those roles. Bind evidence from both source facts to each sampled key. Verify the checker's binding count independently. NJ1 includes the release-candidate CLI wiring and report fields needed to exercise numeric discovery before the draw. NJ2 finishes all recipe and help bytes that ship in the distribution before the freeze. NJ4 verifies those bytes, the discovery reference, mixed-family behavior and evolution output through the installed interfaces.

## 6. Risks and controls

A training population can admit several exact rules. Freeze the tie-break and independently certify the expected result, including no-fit. Replaying a proposal on fresh keys and deliberate perturbations tests the claimed behavior on those cases. Retain the evidence so a modeler can judge its domain meaning. Hold back certificates and replay populations until the applicable stage. Preserve reservations and raw outcomes to prevent a replacement policy from reusing exposed inputs.

## 7. Scope boundary

The numeric baseline covers single-key integer joins without fan-out. Aggregation, noisy fits, tolerances, offsets, decimal or temporal arithmetic, multiple joins and model-wide proofs would each require their own rule and evidence contract. The supported solver features use bounded grammars and explicitly declared input domains. Further ideas such as rounding-policy inference and lifecycle traces remain options for later work.

## 8. Execution, approval and review

Use the existing owner gates for phase specs and manifest signoff, focused verification, independent diff and refactoring review, and phase records. The signed r5 receipt and the r6 panel findings describe their respective revisions. NJ3 requires a separately signed manifest bound to the r9 plan, spec and integrated build and a reservation before collection.

## 9. Correctness and held-out replay release gate

1. **Freeze the code on development data.** Record an immutable registry receipt for the baseline and both solver runtimes, their versions and imports, dispatch and configuration, the installable distribution including the CLI and checker, the generator, oracle and grader. Commit the grammar, roster design, limits and comparison fields in the same receipt. This fixes the code that will be evaluated and shipped.
2. **Draw under independent custody.** Only after that receipt exists, the custodian draws fresh evaluation and replay seeds, materializes the cases and independent certificates, and binds their identities to the freeze receipt. Record the order in the registry. Keep cases and answers outside development. A draw that predates the freeze, reused inputs or a digest mismatch invalidates the packet.
3. **Sign and reserve.** The owner signs the exact r9 manifest digest. NJ3 reserves that packet once before collection. The discovery worker receives only training facts and role selections. Seal its entire discovery outcome before exposing replay facts to the checker. Only the independent grader receives the expected answers.

Freeze the solver feature cases in the same packet, with their own expected results and case IDs. Retain the numeric denominator of 216, comprising 80 narrow controls, 80 wide controls, 40 structured sparse-search cases (ten each of S1, S2, C1 and C2), 12 grid cases and four declared refusals. They cover full-rank, inconsistent, correlated, multiple-fit, uniquely feasible and no-fit systems.

| Check | Passing evidence |
|---|---|
| Discovery on each of the 212 eligible inputs | Using only its training facts, return the certified direct-rule set and canonical optimum or certified complete no-fit. Verify support, original source references and rule identity against the matched keys. |
| Replay of every emitted rule | Freeze the discovered rule, apply it through the ordinary GND checker to independent valid facts and to perturbations on known keys. Match the expected verdict, binding count and exact offending-key set for each rule and population. A sparse no-fit can still have direct rules to replay. |
| Four expected refusals | Match the predeclared reason and emit zero numeric proposals. A crash, timeout or partial result cannot satisfy a refusal certificate. |
| Evidence integrity | Match the approved hashes, registry reservation and entire scheduled roster. Keep every attempted outcome. A missing observation, exposed split, mismatched certificate or unusable checker evidence leaves the release decision incomplete. |

**Decision.** Release eligibility requires all required results to be present, correct and replayed wherever a rule exists. One wrong rule, false no-fit, missed violation, incorrect refusal or incomplete required discovery blocks release. Preserve any confirmed mismatch even if another record is invalid. NJ4 also has to pass its installed integration gate.

**Installed command.** After NJ3 passes, NJ4 installs the distribution identified in the freeze receipt in a clean environment and records its digest and resolved discovery configuration. Invoke the installed `gnd discover` with the numeric family selected on the identical training facts and role selections for all 216 fixture IDs. Seal the command’s own proposals, then replay them through the ordinary installed checker on the identical valid and perturbed facts. Compare each case with NJ3’s sealed observations on rule identity, full direct-rule set, canonical sparse result or complete no-fit, support, source references, refusal reason and zero proposals where expected, checker verdicts, binding counts and exact offending keys. Every case must match. A confirmed difference fails the installed check. Missing evidence or an artifact identity mismatch withholds release. This is an integration audit on already observed inputs. NJ3’s blind result stays sealed.

**Frozen feature roster.** Schedule ten additional case IDs, one per row below. Use independent post-freeze seeds for population materialization and replay. Run the numeric 216 with the base installation. Bind the solver-enabled environment and backend versions to these ten feature cases. For completions, run each applicable SAT and SMT path on the same training data. Seal each result before checker replay. Apply the numeric Pass, Fail and Incomplete discipline independently to every expected semantic outcome and every installed comparison.

| Case | Independent expected result |
|---|---|
| Unique conditional fee | Enumerate raw eligible guards and fees on joined facts. Compare branch support, replay and keyed one-cent violation. |
| Confounded guards | Report the canonically ordered distinct surviving rules as alternatives. Withhold an unconditional choice pending disambiguation. |
| No admissible fee | Exact residual arithmetic rules out every guard. A cutoff is incomplete. |
| Distinguishable alternatives | Independently check schema validity and opposite verdicts on the generated case. |
| Equivalent pair | Bounded exhaustive evaluation finds no disagreement within the declared domain. |
| Conflicting rules and facts | The cited subset is inconsistent; removing each cited member restores consistency for an irreducible explanation. |
| Reachable implied conclusion | Independently exhibit a reachable guard and check implication over the finite domain. |
| Unreachable guard | Independent evaluation finds no admissible triggering fact under the cited accepted rules. |
| Nonnumeric interaction | Evaluate a discovery-generated subset or exclusion proposal against a declared relation and check the explanation on bounded ordinary facts. |
| Redacted guard | Enforce the existing disclosure policy before solving. The report, hypothetical record and explanation omit protected values and retain only permitted sampled references. |

A shared generator defect can make two solvers agree on an incorrect answer. Compute reference outcomes independently of proposal generation. On development cases, remove a legal predicate from both backends and require an oracle mismatch. A missing or incompatible explicitly selected backend reports a diagnostic without partial solver output. Installing the solver extra preserves default discovery until selected. Each discovery invocation and each checker replay invocation has its own supervised bound.

**Installed solver features.** On the same NJ3 feature inputs, enable the packaged SAT and Z3 paths. Check a generated conditional rule and its violation, a feasible question with opposite checker verdicts, a conflict explanation and a redundant rule. For the base install, an explicit request for an unavailable backend returns an actionable diagnostic. Preserve ordinary discovery defaults.

**Operational limits and reporting.** An external supervisor enforces 30 seconds and 512 MiB across the process tree per invocation and records normal completion or termination for NJ3 and NJ4. Grade a normally completed, evidenced result on correctness, even if descriptive elapsed time, peak memory or hardware details are missing or noisy. A supervisor stop or missing proof of completion leaves a required case incomplete. Preserve any independently established error. Timing comparisons, A/A noise, cap credits and repeat runs have no release threshold.

**Recovery.** Seal every failed or interrupted attempt. Audit identical sealed observations with the original grader and oracle. A new blind collection, including one after an interruption with unchanged code, needs a freeze receipt, a fresh disjoint draw, owner signoff and a new reservation. The prescribed NJ4 same-case check has its own record and cannot replace NJ3 observations. Identify a policy by its executable logic, transitive solver dependencies, dispatch and configuration digests. A confirmed correctness mismatch disqualifies that identity across later draws, including a packaging-only rebuild. Repair and refreeze before collecting fresh evidence. An interruption with no confirmed mismatch can use unchanged code only via the full fresh collection sequence above. Any repair to frozen code, including the installed entry point, starts the sequence again.

## 10. Solver behavior

Both solver backends are product deliverables. Report the selected backend and supported domain for each result. Preserve alternative completions when training facts cannot distinguish them. Report unknown, timeout or memory stop as incomplete. For rule audits, verify base consistency first and return the relevant rule IDs and fact references. For a generated question, replay each rival rule independently and label the case as hypothetical. Timing is descriptive.

## 11. Solver completion of partial rules

Use the invoice-fee case for completion, the discount case for distinguishing questions and the credit-policy case for explanations. The [Fable consultation](fable-5-2-z3-ideas.md) records possible future extensions.

**What GND generates.** From caller-selected fact types and roles, discovery enumerates typed, bounded rule templates. Each template records the join keys, target, legal predictor and guard roles, the operators already fixed, the remaining choices and their domains. Generate templates from the model and training facts without access to expected rules or replay data. Carry support and source references through completion. Other discovery families can later supply compatible templates through the same interface.

**First discriminating example.** Join an invoice to its shipment. Propose the family of hypotheses `total = subtotal + (k if P else 0)`, where `P` ranges over a small declared set of categorical predicates on the shipment and `k` is one shared positive integer fee in cents. The predicate and fee are hidden. For a development fixture, cross express and standard service with both domestic and international destinations. Vary the subtotals. Add 500 cents on express shipments in both destinations. Include distinct keys in both branches and a distractor predicate. This makes the predicate identifiable in the fixture. If two predicates coincide on the training facts, record the ambiguity and freeze a deterministic choice. A fresh case where they disagree can expose a poor generalization.

| Completion path | What it does with the same template |
|---|---|
| Solver-free reference | Enumerate every admissible predicate and use exact residual arithmetic to infer or reject the shared fee. Apply the same support, bounds and ranking as the solver routes. |
| Standalone SAT | Represent each predicate choice by a Boolean variable and require exactly one. For this bounded template, compute each row’s residual. Forbid choices that leave a nonzero residual on an inactive row, disagree on the active fee, exceed its bounds or lack branch support. Decode the selected predicate and its implied fee. Use an actual SAT engine and record its result. |
| Z3 SMT | Encode the predicate choice and a shared bounded integer fee as unknowns in one formula. Assert the conditional equality on every joined row plus the branch-support requirements. Decode the model into a rule. Z3 can also consume a partially fixed choice from SAT. If an upstream choice has no arithmetic completion, try the remaining legal choices before claiming no fit. |

**Acceptance.** Use bounded enumeration as a test oracle on small fixtures. Cover a unique fee, indistinguishable guards, no fit, a valid unseen key and a one-cent violation. Verify support and keyed violations with the ordinary checker. Treat equal results from different backends as agreement on the expected answer. No comparative benchmark is required.

**R9.1 interface decisions.** Select up to eight distinct Boolean or categorical shipment roles explicitly. For categorical guards, enumerate equality against observed admissible values in stable typed order, with a maximum of 32 predicates per request. Refuse a larger domain without truncating the search. Require at least one matched training key on each branch and at least three matched keys overall. Use a shared positive fee between 1 and 1,000,000 cents inclusive. Preserve stable predicate order in alternatives. Conditional identity includes the typed join coordinates, target and base roles, predicate role and typed literal, active/inactive branch and fee. Represent Boolean branches as two ordinary complementary guarded comparisons and check both with GND. Apply disclosure before admitting a guard or exposing a hypothetical record. A resource stop or solver unknown leaves the result incomplete.

The existing wide-case development fixtures exercise bounded completion and no-fit. Record their outcome through the focused development checks. This is a feasibility check within the operational envelope, with no A/A or latency threshold.
