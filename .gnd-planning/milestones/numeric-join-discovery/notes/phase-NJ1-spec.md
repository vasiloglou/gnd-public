# NJ1 · Solver-free joined integer rules and held-out replay · r9

**Phase outcome.** Connect the existing solver-free worker to discovery, generate typed partial hypotheses and prepare the numeric grader on development fixtures. NJ2 integrates both solvers and freezes the release candidate. NJ3 owns the signed evaluation and NJ4 verifies the installed command. [R9 release gate](numeric-join-discovery-plan.md#9-correctness-and-held-out-replay-release-gate)

**Authority and current state.** R9 plans SAT and SMT in this same milestone. NJ1 owns the numeric baseline and its development handoff to NJ2. The [r7 panel](../evidence/benchmark-review-r7/R6-FINDINGS-CLOSURE.md) reviewed the archived r7 documents. R9 review, phase approval, manifest signoff and held-out evaluation are pending. [Approved r5 spec](../evidence/benchmark-review-r5-inputs/phase-NJ1-spec.md) · [R5 owner receipt](../evidence/NJ1/owner-signoff-r5.json) · [Blocked r5 draft](../evidence/NJ1/held-out-r5-refreeze-1/manifest.json)

## Obligations and existing evidence

| Source | NJ1 responsibility |
|---|---|
| Plan §§0–2 and 5 | Reuse the model/population APIs, typed identity, admission and checker paths. Preserve disclosure, bounded work, support and both source references. |
| Plan §§4 and 9 | Prepare the numeric grader, freeze-receipt validation and the per-case comparison NJ4 will use. NJ2 freezes the integrated candidate before the draw. Exercise both on development inputs. |
| Phase-close findings | Carry forward the archived import tree, single-use reservations, sealed observations, cap attribution and direct-result preservation on sparse cutoff. [Review](NJ1-phase-close-review.md) · [Repairs](../evidence/NJ1/REFREEZE.md) |
| Plan §§3–4 and 11 | Give NJ2 reproducible development inputs and baseline outcomes for implementing standalone SAT and Z3 completion. Keep the signed evaluation split under independent custody. |

The refund/payment and ledger examples are synthetic domain fixtures. They establish behavior on the stated joins; production workload frequencies are unknown. The current solver-free implementation uses `gnd.discover.numeric_join` and `gnd.discover.numeric_search`. Reuse the independent fixture generator, checker, runtime archive verification and registry where their contracts fit r9. The repair suite passed 173 focused cases. Both A/A runs returned 2,120 correct completions, with 16 and 22 noise failures respectively. These are development and calibration results. The r9 baseline release record must come from its signed held-out run. [Calibration 04](../evidence/NJ1/calibration-04/REPORT.md) · [Calibration 05](../evidence/NJ1/calibration-05/REPORT.md)

## Inputs, ranking and admission

Resolve selected roles through the model and population APIs. Use asserted covered fact types, a common declared key type and non-Boolean Integer values. Enforce disclosure and join limits before allocating large intermediates. Index by typed key and collapse identical selected projections, retaining the first original fact reference on each side. A conflicting projection anywhere on either side refuses the whole family. Count unmatched keys. Require at least three matched keys, a varying target and a varying predictor. Remove constant predictors from the search and restore zeros in their original positions when reporting the coefficient tuple.

Run the pairwise equality and ordering scan once. For sparse equalities use the plan §2 grammar and lexicographic objective. Emit an ordinary two-atom guarded constraint with shared key, induced/proposed/advisory provenance and independent checker support. Sample both fact references per reported key under the existing disclosure limits. Keep evidence for completed direct comparisons separate from a sparse timeout. An exhausted sparse search returns an incomplete status even if it found a feasible vector before proving optimality.

## Exact solver-free policy

1. Form the integer system X·a = y from the joined bindings. Compute an exact echelon basis of the augmented rows, recording pivot columns, rank of X and augmented rank. Use integer-preserving or exact rational arithmetic throughout. A nonzero residual target on a zero predictor row proves inconsistency. At full column rank, solve once and test integral coefficients, bounds and sparsity. Failure of any grammar check proves no fit.
2. With free variables, use the reduced equations to prune enumeration. For example, enumerate bounded assignments to free coefficients, recover pivot coefficients and reject out-of-grammar vectors. Retain the best feasible vector by term count, coefficient cost and signed lexicographic tuple. Claim optimality only after all remaining branches have been excluded by a sound bound or exhausted. Verify a selected vector on all original matched rows. Log the selected path, ranks, candidates tested, rows touched and completion reason.
3. Preserve the optimized enumeration-only path. It scans by term count and coefficient cost with early rejection on a fixed prefix. Freeze the actual request-time dispatch, row order and prefix length with the worker and its transitive imports. Check the chosen vector on every original binding.
4. For the small oracle, enumerate all legal vectors on raw bindings with a separate implementation and sort by the public mathematical ranking. For the wide generator, independently certify the defining equations, rank and augmented rank against the materialized rows, count legal fits and record the optimum or no-fit. Derive expected direct comparisons and replay outcomes independently of production search.

## R9 correctness packet and custody

NJ1 exercises this procedure with development fixtures. The real freeze follows solver integration in NJ2.

1. **Record the code freeze.** On development data, build the integrated distribution including both solver backends with the numeric family selector, argument mapping, output fields and checker that NJ4 will exercise. Verify the install locally. Write an immutable, ordered registry receipt identifying the distribution digest, worker and transitive imports, dispatch and configuration, generator, oracle, grader, grammar, roster design, comparison fields and operational envelope. Record it before drawing either evaluation or replay seeds.
2. **Draw and certify.** A custodian independent of development draws disjoint evaluation and replay seeds after the registry accepts the freeze. Materialize the 216 fixtures for refund/payment and ledger reconciliation. Check seeds and input hashes against each other and previously reserved or exposed material. Bind the draw record to its predecessor receipt. Keep inputs and certificates outside development. Derive expected rules, support, keyed replay and source references independently of the production join.
3. **Sign and reserve.** Generate the r9 release manifest binding the plan/spec revision, freeze and draw records, case IDs, input, replay and certificate digests, expected designations, scope, limits and registry identity. Include the separate solver feature cases and backend versions specified in plan §9. The owner signs its exact digest. NJ3 verifies the order, identities and signature, then reserves the packet once before collection. Reject a pre-freeze draw, changed executable or grader, stale packet, widened scope or reused seeds. The r9 path accepts the packet independently of historical A/A results. Preserve the r5 generator, scorer and receipts under their original schema.
4. **Collect and replay.** Discovery receives only training facts and role coordinates. Seal each complete discovery record, including the direct and sparse outcomes, rule identities, support, references, refusal or stop reason. Only then expose replay facts to the ordinary checker. Only the independent grader receives certificates. Replay every emitted rule on the four fresh matched keys, the valid population and the prescribed low/high perturbations. Grade the expected verdict for that operator, binding count and exact offending keys. A low perturbation can preserve an upper bound. Check the one-cent ledger perturbation and replay direct rules even when the sparse result is a certified no-fit.
5. **Seal and hand off.** Retain all outcomes under the reservation, including missing cases, interruptions and confirmed errors. An offline audit uses the original grader and oracle on the sealed records. A confirmed incorrect result disqualifies that policy identity until repair and refreeze. A new blind collection, including after a diagnosed interruption with unchanged code and no confirmed mismatch, requires a freeze receipt, disjoint draw, new signature and reservation. NJ4 gets a separate integration record for its prescribed comparison on those same inputs. Its observations cannot substitute for NJ3’s.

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

An external supervisor enforces 30 seconds and 512 MiB across the process tree per invocation for both NJ3 and NJ4. A supervisor record of normal completion plus a complete sealed result allows correctness grading. A supervisor stop, or missing completion evidence, leaves the required case incomplete. Retain any independently established mismatch. Report elapsed time, peak memory and hardware when available. Omitted or noisy measurements on a confirmed completion do not affect its grade. The r5 A/A threshold, speed and cap credits and five-pair schedule remain historical.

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
| Draw evaluation or replay seeds before committing code, then sign a manifest containing all the correct hashes | Reject the packet. A later signature cannot supply the missing freeze-before-draw evidence. Accept the ordered control with fresh disjoint inputs. |
| Change the worker, installed distribution or grader after the draw | Reject the identity mismatch. Freeze the repair and use a new disjoint draw before a new blind evaluation. |
| Compare installed output for a wide development join whose answer needs the fifth predictor, then simulate an entry point dropping that role | The intact command matches the sealed reference. The changed result fails equivalence even if both simple business examples pass. Omitting the wide case leaves the comparison incomplete. |
| A previously failed policy later passes a fresh packet without a repair | The confirmed mismatch still blocks release for that policy identity. |
| Stop an in-grammar search, including repeated timeouts | Record incomplete discovery and diagnose the stop. A cap gives no evidence that either solver adds a capability. |
| Present the blocked r5 draft to the new path, or present noisy calibration alongside a properly signed r9 packet | Reject the r5 packet. Accept the r9 packet for evaluation when all integrity and scope checks pass. |

Run the focused comparator, guarded-join, fixture, custody and new r9-grader cases under the repository's normal phase protocol. Keep the r5 scorer tests as compatibility evidence. NJ1 exit requires passing development regressions, generated partial hypotheses, a verified numeric grader and custody procedure, and the phase review and record. The owner signs the actual packet after NJ2 freezes the integrated candidate. NJ3 supplies the held-out verdict. Timing collection alone cannot discharge either phase.

## Interface, boundaries and handoff

NJ1 wires the opt-in numeric selector, argument mapping, candidate and refusal outputs, budgets and checker path into the distribution before the freeze. Return support and both source references. Use the standard candidate identity and deduplication for direct, sparse and already-declared numeric guards. Preserve the existing atom/absence guard identities and the separate projection-set equality rule.

NJ4 verifies the installed command in a clean environment. Check the installed artifact digest and configuration against the receipt. Invoke installed `gnd discover` with the numeric family selected on the same 216 fixture IDs, exact training facts and role coordinates used by NJ3. Capture the command’s own output before replaying its proposals with the installed checker on the identical valid and violating facts. For each eligible case compare rule identities, the complete direct set, canonical sparse tuple or complete no-fit, support, original source references and checker verdicts, binding counts and exact offending keys. For each refusal match the reason and zero numeric proposals. A confirmed difference fails. Missing evidence, a cap or an identity mismatch withholds release. Compare semantic outputs independently of timing. Retain the comparison alongside the sealed NJ3 observations. NJ4 also owns the mixed-family and evolution checks, discovery reference and `gnd-induce` recipe.

For NJ2, expose development-only model and population inputs, selected role coordinates, typed joined bindings, baseline outputs and both source references. Generate each partial hypothesis from these inputs with its fixed terms, open slots and their legal domains. Provide an example with multiple exact explanations as well as a uniquely identified one. NJ2 fills the open slots and exposes the results through discovery. NJ3 retains exclusive blind collection on its signed packet. [Phase dependencies and exit criteria](numeric-join-discovery-plan.md#4-phases-and-gates)

## NJ1 implementation contract under r9.1

Keep `numeric-join` outside the default families. Add `--numeric-left FACT KEY TARGET`, `--numeric-right FACT KEY PREDICTOR [PREDICTOR ...]` and optional repeated `--numeric-guard ROLE`. Require both role groups and explicit numeric-family selection. Argument shape mismatches are usage errors. Semantically inadmissible data yield a numeric-family-local reason and zero affected proposals. The service accepts an optional numeric selection and preserves previous callers. The opt-in report carries the direct and sparse outcomes, bounded source pairs, unmatched counts and partial hypotheses. A conditional hypothesis identifies fixed typed terms and the legal predicates and fee bounds. It contains no inferred fee or expected outcome before solver completion. Use the existing candidate admission, checker and evolution paths. Numeric identity is independent of variable naming, and existing projection-set and atom/absence identities retain their meanings.

The [unseen-by-discovery expected outcome for a development fee case](nj1-development/conditional-fee.json) is a regression oracle. Decode its source roles in the documented order. Training has four keys with both guard roles independently varied. Express uniquely implies a 500-cent fee. Changing replay key 22 by one cent must flag only key 22. NJ1 exposes a template with two open slots. NJ2 owns filling them. The plan's §9 roster owns the held-out feature contract.

| Obligation | Local verification, expected exit 0 | Invalidation |
|---|---|---|
| Direct numeric search, refusals, source rows and partial templates | `uv run pytest -q tests/test_numeric_join_baseline.py tests/test_discover_numeric_join.py` | Changes to selection, join, report, template or checker admission |
| Default and mixed discovery compatibility | `uv run pytest -q tests/test_discover.py tests/test_discover_guarded_join.py` | Parser, family dispatch, canonical keys, evidence or budget changes |
| Grader and ordered custody | Exercise r9 development positives, wrong rules, stale or missing evidence, premature draw, repeated mismatching identity, and immutable audit. Use the development registry only. | Changes to packet, grade or reservation semantics |
