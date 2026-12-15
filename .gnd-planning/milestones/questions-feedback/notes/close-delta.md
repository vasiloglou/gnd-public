# Questions feedback · proposed local close

The [integrated results](integrated-results.md) identify the tested commit,
commands and phase records. The [approved plan](questions-feedback-plan.md)
is r3 with [amendment 1](plan-amendment-1.md). The owner replaced D7 on
December 14. In §§3, 9 and 10 require zero new lint diagnostics and zero
new scaffold failures relative to the pinned PR 441 base. Retain both raw
commands and their nonzero exits. No other failure is allowed. There is
no request to rerun the plan panel or to publish.

## What the commands establish

1. **Stored rows.** [003](../003-phase-1.md) verifies #440 on the integrated
   fix. Filtering samples gave 200 against 320 unfiltered. Filtering the
   total gave no row. [004](../004-phase-2.md) covers probe equality,
   binding order, witness types, inclusion, citations and bounded search.
   An unsupported computation or exhausted search remains unchecked.
   A need checks whether its input facts can be represented.
2. **Readiness.** [005](../005-phase-3.md) covers recovery, evidence and
   ownership. [008](../008-phase-6.md) derives readiness in
   [GND](../../../../src/gnd/policies/readiness.orm.yaml). Require at
   least one need, all passing, and no checkpoint hold. The v1 failed
   count includes unchecked needs. Missing decisions, review, resolutions,
   keeps or fresh evidence where required can hold a run. A historical
   score has no vote.
3. **Computed results.** [006](../006-phase-4.md) covers typed question
   rules, parameters, set inputs and multiple projections per question.
   Compare all typed rows, including ties, against independent expectations.
   Preserve an empty set as distinct from a zero row. Protected or
   unavailable evidence cannot establish a match. The 14 questions
   keep the 15 existing needs and independent answer key.
4. **Usable views.** [007](../007-phase-5.md) uses the
   [acceptance model](../../../../src/gnd/policies/acceptance.orm.yaml)
   over checker evidence for covered, confirmed mandatory and disjunctive
   obligations. Include roster and subtype members. Recheck removals and
   dependencies until stable. Inconclusive checks, unsafe disclosure or
   exhausted work withhold the view. Reloaded views from the original
   and augmented populations retained the same 38 observations. Only
   C-X1, C-X2 and C-X3 dropped for missing measure, period and scope,
   respectively. Both passed 18/18 cases. The independent hire example
   changed a total from 27 to 18.
5. **Author workflow.** [009](../009-phase-7.md) covers both installed
   replays. Marina moved from unchecked-only exit 4 and readiness 1 to
   checked inputs and a cleared checkpoint after amendment and review.
   Distinct counts were 4/2 at the marina and 2/1 for tool hire. In each
   ready run wrong answers exited 1, correct answers 0. Six perfect scores
   still could not remove a hold. No live host result is claimed.

## Which results earn credit

[008](../008-phase-6.md) exercises the [scoring model](../../../../src/gnd/policies/scoring.orm.yaml).
All six clean fractions are 1. The planted run gave the following results.

| Measure | Numerator / denominator | Planted |
|---|---|---|
| Recall | Matched raw observations / expected observations | 36/38 |
| Precision | Matched raw observations / extracted observations | 36/38 |
| One measure | Expected cells with exactly one extracted measure / expected cells | 36/38 |
| Rejoined | Needs linked to questions with complete passing cases / declared needs | 13/15 |
| Run | Cases returning a row / cases | 18/18 |
| Right | Exact case matches / cases | 16/18 |

Credit identical descriptions up to their shared multiplicity. A source
cell pairs a document with a full line reference. The two-cell control
scores 1/2. Without needs use all declared questions, each requiring
cases and all passing. Q04 and Q11 ran but were wrong. N04 and N11 lost
credit. Raw extraction and accepted-view answers measure different things.
Unknown inputs can prevent a grade. Reject an incompatible attachment
and label retained scores historical. Python validates types, binds
opaque identifiers, enforces work limits, iterates and serializes results.
The three packaged GND models determine eligibility, credited sets and readiness.
The generic interpreter and storage probes still run in Python.

## Inherited questions and limits

- [028](../../ontology-from-questions/028-close.md) PA5-Q1/Q2 and PA6-Q1
  are historical after the cut and PR 439. PA6-Q2 and U6 were taken up
  in 006–008, PA6-Q3 in 003. U7-Q1–3 and the offline part of U4-Q4 and
  U5-Q4 are covered by 005–009. A fresh live run remains a separate
  owner selection.
- E-Q1–5, R2-Q1–3, U2-Q1/Q4/Q6/Q9 and U5-Q3 retain bounded probes,
  including refusal when a required citation cannot be made. See 004.
  U1-Q6, OQ0-Q1 and P2-Q1 are addressed by the forms, case coverage, shared reference
  snapshots and capped repeated reads in 006. Computation beyond those limits can
  remain unavailable.
- U3 gates and Q2/Q3/Q5, U4-Q1–3 and U5-Q1/Q2/Q5 retain first confirmation,
  include boundaries and log-only rejection. Recovery recognizes known
  states and stops on unknown edits. The catalogue has independent targets,
  constant hints remain candidates, collision scope stays narrow, confirmed
  dependencies stay protected and the three reasoned keeps stand. See 005.
- U3-Q4 and P3-Q1 stay with scanner maintenance for comparable timing
  before a parser change. Filesystem maintenance owns disk-full temporary
  siblings and post-check races before changing recovery or publication
  (P3-Q2, P5-Q1). The core evaluator owns wire versus typed joins before
  changing equality (P4-Q1). Conservative charges may withhold large
  views. Run maintenance owns P6-Q1 before claiming score freshness.
- For P4-Q2, GLM stopped without a verdict. Gemini's first output was
  incomplete and its second input truncated. Final repairs in 006–008
  have local checks without another diff opinion. This review concerns
  the close evidence. It cannot establish full code inspection.
- Under 001 Q1, 002 and P1-Q1 the inherited 116 lint occurrences and
  eight missing references in seven predecessor files remain with
  repository maintenance before release. The scaffold node is the only
  allowed failing node. Compare occurrences individually and preserve
  historical documents. Release maintenance retains P7-Q1 on uv-build.
  Earlier unrelated DateTime, exit policy, near-name, parser promotion,
  test cost and tooling items retain their prior owners and scope.
  No full default suite, historical campaign, certification or merge
  is claimed.
