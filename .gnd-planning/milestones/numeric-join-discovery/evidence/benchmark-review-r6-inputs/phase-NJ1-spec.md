# NJ1 · Solver-free joined integer rules and held-out replay · r6

**Phase outcome.** Deliver a frozen solver-free discovery policy and a correctness packet that NJ3 can run once and audit. NJ1 proves the gate can detect a wrong answer on development inputs. NJ3 establishes the held-out result. NJ4 owns the installed release. The [r6 plan, §9](numeric-join-discovery-plan.md) defines the release decision.

**Authority and current state.** On 2026-11-29 the owner selected correctness and held-out replay as the release gate, descriptive timing, and a concrete missing-rule trigger for Z3. This revision specifies that direction. R6 spec review, r6 manifest signoff and held-out execution remain pending. The signed r5 receipt and its later blocked draft have distinct identities. [Approved r5 spec](../evidence/benchmark-review-r5-inputs/phase-NJ1-spec.md) · [R5 owner receipt](../evidence/NJ1/owner-signoff-r5.json) · [Blocked r5 draft](../evidence/NJ1/held-out-r5-refreeze-1/manifest.json)

## Obligations and existing evidence

| Source | NJ1 responsibility |
|---|---|
| Plan §§0–2 and 5 | Reuse the model/population APIs, typed identity, admission and checker paths. Preserve disclosure, bounded work, support and both source references. |
| Plan §§4 and 9 | Freeze the baseline, workload and oracle. Specify a single-policy decision over the entire signed roster. Exercise that decision on development cases before signoff. |
| Phase-close findings | Carry forward the archived import tree, single-use reservations, sealed observations, cap attribution and direct-result preservation on sparse cutoff. [Review](NJ1-phase-close-review.md) · [Repairs](../evidence/NJ1/REFREEZE.md) |
| Plan §10 | Record any reproducible rule the baseline misses. NJ2 is deferred and supplies no inputs to this phase. |

The refund/payment and ledger examples are synthetic domain fixtures. They establish behavior on the stated joins; production workload frequencies are unknown. The current solver-free implementation uses `gnd.discover.numeric_join` and `gnd.discover.numeric_search`. Reuse the independent fixture generator, checker, runtime archive verification and registry where their contracts fit r6. The repair suite passed 173 focused cases. Both A/A runs returned 2,120 correct completions, with 16 and 22 noise failures respectively. These are development and calibration results. The r6 release record must come from its signed held-out run. [Calibration 04](../evidence/NJ1/calibration-04/REPORT.md) · [Calibration 05](../evidence/NJ1/calibration-05/REPORT.md)

## Inputs, ranking and admission

Resolve selected roles through the model and population APIs. Use asserted covered fact types, a common declared key type and non-Boolean Integer values. Enforce disclosure and join limits before allocating large intermediates. Index by typed key and collapse identical selected projections, retaining the first original fact reference on each side. A conflicting projection anywhere on either side refuses the whole family. Count unmatched keys. Require at least three matched keys, a varying target and a varying predictor. Remove constant predictors from the search and restore zeros in their original positions when reporting the coefficient tuple.

Run the pairwise equality and ordering scan once. For sparse equalities use the plan §2 grammar and lexicographic objective. Emit an ordinary two-atom guarded constraint with shared key, induced/proposed/advisory provenance and independent checker support. Sample both fact references per reported key under the existing disclosure limits. Keep evidence for completed direct comparisons separate from a sparse timeout. An exhausted sparse search returns an incomplete status even if it found a feasible vector before proving optimality.

## Exact solver-free policy

1. Form the integer system X·a = y from the joined bindings. Compute an exact echelon basis of the augmented rows, recording pivot columns, rank of X and augmented rank. Use integer-preserving or exact rational arithmetic throughout. A nonzero residual target on a zero predictor row proves inconsistency. At full column rank, solve once and test integral coefficients, bounds and sparsity. Failure of any grammar check proves no fit.
2. With free variables, use the reduced equations to prune enumeration. For example, enumerate bounded assignments to free coefficients, recover pivot coefficients and reject out-of-grammar vectors. Retain the best feasible vector by term count, coefficient cost and signed lexicographic tuple. Claim optimality only after all remaining branches have been excluded by a sound bound or exhausted. Verify a selected vector on all original matched rows. Log the selected path, ranks, candidates tested, rows touched and completion reason.
3. Preserve the optimized enumeration-only path. It scans by term count and coefficient cost with early rejection on a fixed prefix. Freeze the actual request-time dispatch, row order and prefix length with the worker and its transitive imports. Check the chosen vector on every original binding.
4. For the small oracle, enumerate all legal vectors on raw bindings with a separate implementation and sort by the public mathematical ranking. For the wide generator, independently certify the defining equations, rank and augmented rank against the materialized rows, count legal fits and record the optimum or no-fit. Derive expected direct comparisons and replay outcomes independently of production search.

## R6 correctness packet and custody

1. Produce a **versioned r6 single-policy manifest** for refund/payment and ledger reconciliation. Bind the plan/spec revision, runtime and configuration, oracle, grader, fixture generator, input and certificate digests, replay seeds, workload scope, registry identity and limits. Freeze the designation and expected outcome for every fixture before any discovery run. Retain the full 216-case roster described below. Use disjoint evaluation and replay seeds and input hashes relative to previously exposed or reserved material. Prefer a fresh namespace for the r6 packet.
2. Keep the r5 calibration and comparison artifacts readable under their original schema. The existing r5 generator and shipping scorer require a passing A/A receipt and comparator/candidate fields. Implement an explicit r6 generation, reservation and grading path for one solver-free policy. Its preflight accepts a valid r6 packet with descriptive timing or with historical noisy timing. It rejects an r5 packet presented as r6, a changed code or input digest, a widened scope or reused seeds. Never edit an r5 pass flag to open an r6 run.
3. NJ1 tests the runner and grader using development seeds. Keep the certificate inventory outside the worker. Derive expected source references from the original fact positions and typed keys, independently of the production join. The owner signs the exact r6 manifest digest. NJ3 then reserves the run before collection. Discovery receives the selected training facts and role coordinates. Seal its proposed rules, direct and sparse outcomes, support and references **before** the replay step can inspect replay facts. Only the independent grader receives expected answers.
4. For each emitted rule, load the sealed constraint into the ordinary GND checker. The current fixture recipe supplies four fresh matched keys, a valid population, and low/high perturbations of a known key. Bind the expected verdict per operator: a low perturbation can legitimately preserve an upper bound, while a high perturbation can violate it. Compare binding counts and exact offending keys on every replay. Use the separate ledger example to test a one-cent change. A no-fit result needs its own certificate; replay any direct rules that still apply.
5. Seal all observations under the reservation, including incorrect, interrupted or missing outcomes. Permit identical offline audit. Prevent substitution of another policy or another set of observations on the same evaluation seeds. A repaired policy or grading defect requires a new freeze and disjoint held-out run.

### Roster

| Class | Count | Required evidence |
|---|---:|---|
| Narrow controls | 80 | Ten instances per combination of 2/4 predictors, 100/1,000 keys and full-rank fit/quick inconsistency. Compare small 100-key cases against raw exhaustive enumeration. |
| Wide controls | 80 | The same two outcomes at 8/12 predictors and 1,000/10,000 keys. Verify certificates, direct results and replay across both baseline paths as applicable. |
| S1, S2, C1, C2 | 40 | Ten per shape. Cover correlated three-term and four-term optima, a rationally consistent system with no legal sparse fit, and a unique four-term fit. |
| Descriptive grid | 12 | One instance for each 2/4/8/12 predictors × 100/1,000/10,000 keys. Grade correctness on every instance. |
| Declared refusals | 4 | Conflicting projection, insufficient support, constant target and constant predictors. Match the frozen reason and require an empty proposal set. |

S1 uses eight predictors and 1,000 keys at rank six. S2 uses twelve predictors and 1,000 keys at rank eight, with zero-heavy values. C1 and C2 both use twelve predictors and 10,000 keys at rank eight. C1 is rationally consistent with no admissible sparse integer vector. C2 has a unique legal four-term fit. These structures expose errors that a planted full-rank equality alone would miss.

## Grading and acceptance

**Pass** requires complete, correct discovery on all 212 eligible inputs, correct behavior on all four declared refusals and matching checker results for every emitted rule on its required replay populations. Compare the entire direct-rule set, canonical sparse coefficient tuple or certified no-fit, support, bound key roles and sampled source references on both sides. Use a stable rule identity to compare proposals across row order and role renaming.

**Fail** on a reproducible contract mismatch, including a false no-fit, partial optimum presented as complete, missing rule or replay violation on the wrong key. **Incomplete** covers missing or stale evidence and any required case without a certified result, including an external stop. Both dispositions withhold release. Retain all mismatches when an evidence defect also occurs. The intentional development cutoff below tests bounded behavior. A cutoff on an eligible held-out case still leaves that case incomplete.

Record available wall time, peak process-tree memory and termination cause. The operational limits remain 30 seconds and 512 MiB. A measured stop must have a matching external observation. A timing fluctuation on a completed, correct run changes only its descriptive report. The r5 noise limit, speed and cap credits, latency regression and five-pair comparison schedule are historical. R6 requires one sealed discovery result per eligible fixture and the associated checker replays.

### Development acceptance cases

| Case | Expected outcome |
|---|---|
| Refund ≤ payment and one refund equal to payment | Guard passes on all matched keys. Changing one refund to exceed payment produces an advisory warning with the offending binding. |
| Net = gross − discount + tax, with distractor roles | Baseline and oracle agree on the unique planted vector in a full-rank fixture. Fresh development replay keys pass; a one-cent perturbation warns. |
| Duplicate projections, unmatched keys, permuted facts, renamed roles | Same rule and support, unmatched counts are exact, evidence points to the correct original rows. |
| No overlap, constant target, redacted or ambiguous input, insufficient support, input budget | Explicit reason and zero proposals from the family. |
| Collinear predictors, negative values, zero and a value beyond binary64 exact integer precision within model limits | Canonical tied rule and exact arithmetic agree with the oracle. |
| No allowable equality on a fully observed varying population | Completed no-fit. A forced search cutoff instead returns an incomplete result. |
| Full rank, nonintegral solution, coefficient out of range, or too many terms | Recover the unique vector exactly and return fit or certified no-fit as appropriate. Include a nearly dependent large-integer system and a contradictory augmented row. |
| Rank-deficient systems with one, several and zero legal fits | Reduced enumeration and exhaustive oracle agree on the exact optimum or no-fit; signed lexicographic tie selects (0, 1) for equal predictors and y = x₁. |
| Duplicate candidate provenance and swapped values across two keys | Direct and sparse keyed equalities collapse to one. Swapping amounts across keys preserves set equality while the checker flags the keyed equality. |
| Refusal, sparse cutoff and mixed-family fixtures | Check reasons and absence of partial sparse rules. Completed direct candidates survive a sparse cutoff. Provide NJ4 fixtures for a combined run with a standard family. |
| Frozen sparse-search fixtures | Verify ranks, canonical outcomes, certificates and distinct seeds for S1, S2, C1 and C2. A positive rule passes on independent valid keys and warns on the deliberately violating binding. |

| Gate regression | Expected disposition |
|---|---|
| Complete, certified roster with correct replay and deliberately noisy elapsed times within the hard limits | Pass. The same observations with timing omitted from the descriptive summary yield the same correctness verdict when operational completion is independently established. |
| Correct training optimum, but wrong support, missing source reference, incorrect tie-break, missed violation or a warning on the wrong key | Fail on each variant, even if all other fixtures pass. |
| Correct no-fit with a certified direct rule | Pass only when the direct rule also matches and replays. A false no-fit fails. |
| Refusal with the wrong reason or a numeric proposal | Fail. A crash or cap cannot discharge the expected refusal. |
| A required fixture or replay is missing, an input or certificate hash differs, or an eligible execution hits its cap | Incomplete. Keep the full denominator and any independently demonstrated mismatch. |
| Reserve a replacement policy on used seeds, substitute observations after sealing, then audit the original observations | Reject both substitutions. Permit the original sealed audit. |
| Present the blocked r5 draft to the new path, or present noisy calibration alongside a properly signed r6 packet | Reject the r5 packet. Accept the r6 packet for evaluation when all integrity and scope checks pass. |

Run the focused comparator, guarded-join, fixture, custody and new r6-grader cases under the repository's normal phase protocol. Keep the r5 scorer tests as compatibility evidence. NJ1 exit requires a verified r6 runner and packet, passing development regressions, exact packet signoff and the phase review/record. NJ3 supplies the held-out verdict. Timing collection alone cannot discharge either phase.

## Interface, boundaries and handoff

Return numeric candidates, support, both source references and family-local outcomes to the discovery service. NJ1 fixtures establish keyed equality semantics and rule identity. NJ4 wires the family selector, checker batch, disclosure, reports, proposal budgets and one combined evolution proposal. Preserve the existing atom/absence guard identities. Normalize supported numeric guarded comparisons across direct, sparse and already-declared forms while preserving projection-set equality as a separate constraint.

NJ4 owns installed CLI behavior, mixed-family tests, the discovery reference and the `gnd-induce` recipe. NJ2 has no scheduled solver implementation, dependency or route to freeze. A candidate follow-up must name a domain rule, exhibit the baseline miss on concrete facts, specify expected checker replay and explain why fixing the existing contract is insufficient. [Z3 reopening criterion](numeric-join-discovery-plan.md#10-owner-decisions-and-deferred-z3-trigger)
