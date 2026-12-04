# Fable 5.2 on Z3 across GND discovery

A one-model brainstorming consultation requested by the owner. Claude Code reported `claude-fable-5-2` for the successful response. The prompt gave a short description of GND and the partial-hypothesis idea. The model had no tools or project files. The examples and counts are illustrative.

## Reading the suggestions

Three details matter before prototyping. For idea 2, observed approvals alone cannot identify a mandatory approval threshold. With independently labeled policy decisions and the rule “approval required iff amount > T,” the greatest amount known to require no approval gives an inclusive lower bound on T, and the smallest amount known to require it gives an exclusive upper bound. For idea 5, an unsatisfiable set has no satisfying witness. Return the conflicting rules and relevant observed facts. Shrinking the core to an irreducible subset takes additional checks. For idea 9, target the actual GND checker or an explicitly defined translation. The SQL and NULL example is hypothetical. Interpret equivalence and impossibility within the encoded schema, accepted assumptions and any stated search bounds.

## Consultation prompt

GND discovers candidate business rules from typed relational facts. Proposed rules go to an independent checker and a human modeler. The owner wants to explore standalone SAT and SMT (Z3) broadly. One idea already on the table is for GND to propose a partial rule over a numeric join and for Z3 to fill in missing predicates and coefficients. What ELSE could GND use Z3 for? This is open-ended brainstorming, not a release review or a request for a single numeric benchmark.

Please propose 7-10 meaningfully distinct uses across the rule discovery lifecycle and across rule families. Include ideas where Z3 helps decide what to ask, why something is ambiguous, how rules interact, or when to withhold a claim if you find them worthwhile. Surprise us. For each give a concrete example on business facts, the actual question asked of the solver and what artifact or action the user gets. Identify where a dedicated SAT solver, a simple algorithm, or plain enumeration is a better control. Separate observed facts, inferred rules and generated examples. End with the two most informative cheap experiments, how to judge useful results beyond speed and one limitation. Keep this under 1100 words; plain Markdown. No tools or external files are needed.

## Fable’s response, verbatim

# Nine further uses of Z3 in GND

Each idea marks its ingredients: **[O]** observed fact, **[R]** inferred rule (a hypothesis until checked), **[G]** solver-generated example (never evidence).

## Deciding what to ask

**1. Distinguishing questions**
- **Example:** [R] A: "discount ≤ 15% unless tier = Gold" and B: "discount ≤ 15% unless order_total ≥ 10,000". Both fit every [O] row.
- **Ask:** is `A(x) ≠ B(x)` satisfiable under the schema constraints?
- **Get:** a [G] case for the modeler: "Silver customer, 12,000 order, 18% discount: allowed?" UNSAT means the two are equivalent, so merge them.
- **Control:** enumeration if all the columns are small categoricals.

**2. Ambiguity intervals**
- **Example:** [R] "orders over T need approval". [O] has approved orders up to 8,400 and unapproved ones from 10,250.
- **Ask:** minimise and maximise T subject to all [O] rows (Z3 Optimize), or ask "is there a second model that differs from this one?"
- **Get:** "T is anywhere in (8,400, 10,250]; the data cannot say more", plus a prompt to confirm the round number.
- **Control:** for one threshold, sort and read the gap. Z3 only earns its place when several coefficients interact, as in `a·qty + b·weight ≤ T`.

## Deciding when to withhold

**3. Vacuity and tautology gates**
- **Example:** [R] "refunds over 500 on prepaid orders need a manager", but an accepted [R] already forbids prepaid refunds over 300.
- **Ask:** is the antecedent satisfiable with the accepted rules and schema? Is the rule valid from the schema alone?
- **Get:** the claim is withheld with a label, "vacuous given R12" or "follows from the foreign key", instead of going to the modeler as a discovery.
- **Control:** a SQL support count catches empirical emptiness. Z3 adds logical emptiness, which the count cannot see.

**4. Exception-driven guard discovery**
- **Example:** [R] "ship_date ≤ order_date + 5" fails on 14 of 9,000 [O] rows.
- **Ask:** with MaxSMT, find the smallest guard over the available columns that covers all violators and the fewest conforming rows.
- **Get:** the rule is demoted to "holds except region = EU ∧ carrier = X", with the 14 rows attached, or to "no compact guard, likely noise".
- **Control:** a decision stump or tree on a violator flag is the honest baseline and will often win.

## How rules interact

**5. Conflict cores**
- **Example:** [R] "Net-60 terms require credit_score ≥ 700", "strategic accounts always get Net-60", and [O] a strategic account with score 640.
- **Ask:** are the rules jointly satisfiable with the schema? If not, return the unsat core. Also: do two rules give different verdicts on some reachable case?
- **Get:** a minimal conflicting set of 2–3 rules and a [G] witness customer, sent to the modeler as a priority question.
- **Control:** a dedicated SAT solver with a MUS extractor if everything is categorical; an interval-overlap sweep for pure range rules.

**6. Redundancy and impact analysis**
- **Example:** a new [R] "Gold customers with orders ≥ 10,000 get free shipping", when accepted rules already imply it.
- **Ask:** is `accepted ∧ ¬new` UNSAT? When the modeler edits a threshold, rerun the check for every dependent rule.
- **Get:** "derivable from R3 + R7, don't ask", or a [G] case showing what the new rule adds. After an edit, a list of rules that became conflicting or redundant.
- **Control:** syntactic subsumption catches rules of the same shape cheaply; run it first.

## Other rule families

**7. Rounding and aggregation policy**
- **Example:** [O] invoice totals mostly equal the sum of line tax, with some off by a cent.
- **Ask:** with integer cents, which policy fits all [O] invoices: round per line, round on the total, or banker's rounding? Then ask for a [G] invoice where the surviving policies differ.
- **Get:** a named policy, or a two-line invoice to show finance.
- **Control:** replaying each of 3–4 fixed policies over the data is plain enumeration. Z3 is only needed for the distinguishing invoice.

**8. Lifecycle rules by bounded model checking**
- **Example:** [R] transition rules mined from order status logs, with the invariant "never shipped while payment = failed".
- **Ask:** is there a trace of at most k steps that obeys every transition rule and breaks the invariant?
- **Get:** a [G] trace such as "created → paid → payment reversed → shipped", exposing a missing rule. Then check whether [O] contains it.
- **Control:** explicit graph reachability when the state space is small and has no numeric fields, which is the usual case.

**9. Encoding equivalence with the checker**
- **Example:** GND's internal [R] and the SQL the independent checker runs disagree on NULL handling for `discount`.
- **Ask:** is there a smallest database on which the two encodings give different verdicts?
- **Get:** a 2–3 row [G] fixture that goes into the regression suite. This audits the translation only; Z3 must not replace the checker, or its independence is lost.
- **Control:** random differential testing finds most of these. Z3 finds the corner cases with NULLs and boundaries.

Z3 is the wrong tool for discovering functional dependencies and keys, where lattice algorithms such as TANE win. It is also wrong for large, purely Boolean configuration rules, which belong to a SAT solver.

## Two cheap experiments

1. **Replay distinguishing questions (idea 1).** Take past cases where the modeler chose between competing candidates. Generate the [G] question and check whether the answer would have picked the same rule and whether the modeler finds the case plausible. Use enumeration as the control.
2. **Audit the existing rule corpus (ideas 3, 5 and 6).** Run the vacuity, conflict and redundancy checks over accepted and pending rules, and have the modeler label each finding real, trivial or wrong. Use syntactic subsumption and SQL support counts as the controls.

## Judging results beyond speed

- **Modeler effort:** questions asked per accepted rule, and decisions that changed.
- **Claims withheld:** how many were later confirmed bad.
- **Readability:** cores of at most 3 rules, and witnesses the modeler calls realistic.
- **Added value:** findings the control missed, set against the rate of `unknown` results and timeouts.

## One limitation

Z3 reasons about the encoding, not the business. Its models are arbitrary points in the satisfiable region, so [G] cases can be legal but absurd (a 0.01 order with 400 line items) unless plausibility constraints are encoded. "Consistent with [O]" never means "true".
