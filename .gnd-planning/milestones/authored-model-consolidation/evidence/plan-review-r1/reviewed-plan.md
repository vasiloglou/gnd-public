# Consolidating authored models

Draft for owner review, 2026-11-30. Plan review is pending selection of a review instrument. Planning baseline is main at ec8bf7bc. Phase execution requires owner approval.

**Goal.** An author can take independently validated YAML programs through discovery, review and exact-destination publication, then recover the source observations and recompute their derived answers. Completion requires all four gates below and a milestone close record.

## 0. Binding design rules

Use the existing model reader, ModelIndex, effective constraint scopes, derivation grammar and evaluator. Keep source files immutable. Every merge needs its existing review evidence. Preserve exact destination approval, per-source provenance, work limits, atomic installation and recovery. New runtime homes must respect tools/gnd_layers.json. Use ordinary offline fixtures with known answers.

## 1. Scope, sources and authority

The owner's request opens planning for [#378](https://github.com/vasiloglou/gnd-public/issues/378) and [#379](https://github.com/vasiloglou/gnd-public/issues/379). At ec8bf7bc the public CLI validated the supplied YAML, refused its sample locator during inventory with exit 3, and accepted equivalent JSON. Separate builder trials reproduced the internal uniqueness refusal and the unrelated derived-fact refusal. The reported seven equivalences and private three-program workload remain reporter evidence.

The [previous close](../../cross-model-consolidation/014-milestone-close.md) accepted named fixture results and retained conservative scope refusals. The [work-limit close](../../consolidation-work-limits/003-milestone-close.md) fixes partial-work behavior. Both milestones are closed. Their approvals apply to their recorded subjects. This framework repair is measured on the consolidation interfaces. A domain experiment census would measure a different population.

## 2. Proposed product contract

For equivalent YAML and JSON roots, inventory preserves the same semantic locator coordinates and occurrences after accounting for each root's identity. Each syntax retains its own review subject where input bytes are bound.

Allow a reviewed player equivalence for a source-owned carried fact with internal uniqueness when the translated fact retains its role tuple, source relation, identity semantics and rule. A mandatory or other population-sensitive rule still needs a representable source scope or an already supported, approved lift. A passing trial alone cannot establish future scope.

Carry supported derived declarations through structured reference translation. Preserve dependencies, rule variables, role bindings, evaluation order and source domains. Keep derived results computed on subsequent populations. A translation with an ambiguous dependency, unsupported construct or widened input must refuse before installation and identify the affected fact and reason.

## 3. Dependencies and artifact homes

AC1 owns intake in gnd.evolve.consolidation_inputs. AC2 and AC3 own publication behavior in gnd.evolve.publication_model and its existing rule, identity and verification collaborators. The component catalogue lists both modules in dev/components/modules/evolve.md. Shared behavioral documentation lives in src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md. AC4 owns the combined CLI fixture and independent source-answer comparison. Phase records and evidence belong in this milestone. AC2 and AC3 can be specified independently against JSON controls. AC4 depends on AC1–AC3.

## 4. Phases and obligations

| Gate | Source and obligation | Demonstration |
|---|---|---|
| AC1 | #378, consolidation_inputs.load_bundle and the unattended model reader | Valid YAML row zero and later rows reach inventory with all cited spans. JSON parity and invalid-row controls pass. See the [first spec](phase-AC1-spec.md). |
| AC2 | #379 constrained player, previous CC3 scope and identity controls | A reviewed equivalence across compatible types publishes with internal uniqueness over a carried role tuple. A post-publication violating tuple still fails the checker. Cover compound uniqueness, source identity collisions and a mandatory rule that would widen. Preserve existing rejection or explicit scoped handling. |
| AC3 | #379 carried derivation, publication_model.Destination.carried | Publish a carried derived fact under renamed aliases. Test a multi-step dependency and identical local IDs in different roots. Compare each source's answer set before and after publication, then change a source input in the test population and compare again. Require a negative cross-source join control. |
| AC4 | Both reports, previous CC3 recovery and work-limit records | From YAML roots with both features, inventory, nominate, record decisions, preview, approve, publish and recover through public interfaces. Compare all expected origin coordinates, asserted tuples, derived results and constraint verdicts in each source projection. Repeat in reversed input order with fresh approval. Include an unsupported case that leaves no installed destination. |

## 5. Documentation and compatibility

AC1 documents locator typing. AC2 documents admitted constraint shapes and retained refusals. AC3 documents admitted rule shapes and diagnostics. AC4 verifies the published workflow against the shipped reference. Each phase retains existing supported JSON paths, CLI exits, ledger and approval checks. Update affected component entries with source changes.

## 6. Risks and controls

A shared type can introduce new role players, join partners or key collisions. Construct fixtures where that would change answers. A positive fixture must have a nonempty derived answer and a constraint that can be violated. Retain duplicate citations and multiplicity. Use a hand-written expected answer table independent of the publisher. Preserve existing item and pair budgets and exit 19 on partial discovery. No timing improvement or private-corpus success is claimed.

## 7. Out of scope

General objectification translation, new discovery heuristics, release numbering and publication to package registries require separate scope. Retain the explicit objectification refusal. Private programs are optional supplementary evidence.

## 8. Execution, approval and review

Default auto=false. Select a plan review instrument and obtain the project plan gate. Each phase requires its spec ruling, targeted regression checks, independent diff review, refactoring review and record. Use topic branches and PRs. Owner authorization governs merging. Record milestone close separately after plan-versus-results review against exact subject bytes.

## 9. Verification and closure

AC1 uses the candidate CLI and compares normalized evidence. AC2 and AC3 extend tests/test_consolidation_publication.py with public preview/publish controls and independent checker or evaluator results. AC4 records commands, exits, reviewed subject and artifact digests, exact expected and actual answer sets, refusal evidence and full-suite outcome. Run existing candidate, nomination, publication and widening regressions, repository guard checks and strict component checks. The closure denominator is every declared fixture, source, tuple and verdict in the phase specs. Record any unavailable private-corpus evidence separately. No product tests were run as part of drafting this plan.

## 10. Owner decisions

Proposed scope is source-owned carried facts, with internal uniqueness as the first supported constrained case. AC3 must inventory the existing derivation grammar and name its supported forms and refusals before its spec gate. Prioritize the reporter's comparison and rate forms and record precisely which are representable. An excluded form that still blocks the public representative workflow keeps #379 open. Plan review, scope approval and AC1 execution approval are pending.
