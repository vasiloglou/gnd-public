# Consolidating authored models

Draft for owner review, 2026-11-30. Revision 2 addresses the [first full panel](../evidence/plan-review-r1/PANEL-REVIEW.md). Five seats reviewed the [original draft](../evidence/plan-review-r1/reviewed-plan.md), SHA-256 41876e633b8fac3d3bd287c352398cc1f4bb5faef1733b05f34a43ff200cf717. Revision 2 awaits independent review and owner ruling. Planning baseline is main at ec8bf7bc. Phase execution requires owner approval.

**Goal.** An author can take independently validated YAML programs through discovery, review and exact-destination publication, then recover the source observations and recompute their derived answers. Completion requires all four gates below and a milestone close record.

## 0. Binding design rules

Use the existing model reader, ModelIndex, effective constraint scopes, derivation grammar and evaluator. Keep source files immutable. Every merge needs its existing review evidence. Preserve exact destination approval, per-source provenance, work limits, atomic installation and recovery. New runtime homes must respect tools/gnd_layers.json. Use ordinary offline fixtures with known answers.

## 1. Scope, sources and authority

The owner's request opens planning for [#378](https://github.com/vasiloglou/gnd-public/issues/378) and [#379](https://github.com/vasiloglou/gnd-public/issues/379). At ec8bf7bc the public CLI validated the supplied YAML, refused its sample locator during inventory with exit 3, and accepted equivalent JSON. Separate builder trials reproduced the internal uniqueness refusal and the unrelated derived-fact refusal. The reported seven equivalences and private three-program workload remain reporter evidence.

The [previous close](../../cross-model-consolidation/014-milestone-close.md) accepted named fixture results and retained conservative scope refusals. The [work-limit close](../../consolidation-work-limits/003-milestone-close.md) fixes partial-work behavior. Both milestones are closed. Their approvals apply to their recorded subjects. This framework repair is measured on the consolidation interfaces. A domain experiment census would measure a different population.

**Baseline replay, ec8bf7bc.** With the issue’s two-root reproducer, `gnd validate a/m.yaml --document doc.txt` exited 0. `gnd consolidate candidates a/m.yaml b/m.yaml --inventory` exited 3 with “invalid source sample locator”. Substituting both JSON paths exited 0 with `complete=true`. Separately, calling Destination on two JSON roots with a reviewed-equivalence-shaped group over their person entities and internal uniqueness on A’s unary fact raised “equivalence would change the player of a constrained source fact”. Building with no selected groups and a carried unary rule over A’s asserted person fact raised “unrepresented carried fact derivation or objectification”. These last two observations exercise the builder directly. AC4 supplies the independent public-driver evidence.

## 2. Proposed product contract

For equivalent YAML and JSON roots, inventory preserves the same semantic locator coordinates and occurrences after accounting for each root's identity. Each syntax retains its own review subject where input bytes are bound.

Allow a reviewed player equivalence for a source-owned carried fact with internal uniqueness when the translated fact retains its role tuple, source relation, identity semantics and rule. A mandatory or other population-sensitive rule still needs a representable source scope or an already supported, approved lift. A passing trial alone cannot establish future scope.

Carry supported derived declarations through structured reference translation. Preserve dependencies, rule variables, role bindings, evaluation order and source domains. Keep derived results computed on subsequent populations. A translation with an ambiguous dependency, unsupported construct or widened input must refuse before installation and identify the affected fact and reason.

**AC2 admission and refusal cases.** Preserve the existing reviewed nomination, source ownership, entity reference scheme, scalar representation and declaration/provenance comparisons in Destination._merge_equivalent. Apply the new permission only to internal uniqueness over named roles of a single carried relation. Inspect *every* constraint touching the affected roles, including root-level constraints. A rule is population-sensitive if adding another root’s individuals or tuples can change what the source is obliged to satisfy.

| Input under review | Required outcome |
|---|---|
| Compatible entities with the same translated reference scheme, or compatible simple scalar types, with single or compound internal uniqueness | Publish. Preserve the unique role tuple. A second tuple sharing its unique key but differing on another role must fail the alethic checker. |
| Incompatible reference scheme, units or scalar declaration, or an equal individual key without licensed identity | Refuse preview. A type equivalence alone provides no individual identity witness. |
| Mandatory rule would acquire other individuals, or a type range or external uniqueness would gain scope | Refuse the new equivalence route. Pair internal uniqueness with a second inadmissible rule as a negative control. |
| Existing supported and explicitly approved mandatory mapping lift | Replay the existing successful lift with its per-source participation checks and explicit approval. |

**AC3 source scope and rewriting.** Resolve each schema-declared fact reference, including dependencies and atoms inside clauses, in its original root. Map that qualified identity to the carried destination relation or to a verified equivalent source-specific projection. Traverse structured rule terms. Preserve role bindings, variables, constants, comparisons, arithmetic and aggregate grouping. A text value coinciding with a local fact ID stays a text value. Admission requires a source-domain witness for every input, including negated and aggregate inputs. A relation fed by several roots requires a projection with enforceable membership on subsequent populations. Refuse opaque constructs, ambiguous or missing targets, and inputs without that scope witness. Exercise each refusal at preview and verify the affected fact, diagnostic reason, absence of an install and absence of a publication approval. Include a derived/asserted name collision across roots.

**Recovery contract.** A source projection selects the contributing root’s facts, identities and occurrences through the published origin data. Retain the source coordinate and citation for every contributing occurrence, including both witnesses for an identified tuple. For a derived fact, recover its structured rule up to qualified renaming and verify it against the source declaration. Recompute cited sample answers and retain their witnesses. A contradictory cited result must produce a diagnostic before installation.

## 3. Dependencies and artifact homes

AC1 owns intake in gnd.evolve.consolidation_inputs. AC2 and AC3 own publication behavior in gnd.evolve.publication_model and its existing rule, identity and verification collaborators. The component catalogue lists both modules in dev/components/modules/evolve.md. Shared behavioral documentation lives in src/gnd/skills/gnd-consolidate/references/cross-model-inputs.md. AC4 owns the combined CLI fixture and independent source-answer comparison. Phase records and evidence belong in this milestone. AC2 and AC3 can be specified independently against JSON controls. AC4 depends on AC1–AC3.

## 4. Phases and obligations

| Gate | Source and obligation | Demonstration |
|---|---|---|
| AC1 | #378, consolidation_inputs.load_bundle and the unattended model reader | Valid YAML row zero and later rows reach inventory with all cited spans. JSON parity and invalid-row controls pass. See the [first spec](phase-AC1-spec.md). |
| AC2 | #379 constrained player, previous CC3 scope and identity controls | A reviewed equivalence across compatible types publishes with internal uniqueness over a carried role tuple. A post-publication violating tuple still fails the checker. Cover compound uniqueness, source identity collisions and a mandatory rule that would widen. Apply the case-specific outcomes in section 2. |
| AC3 | #379 carried derivation, publication_model.Destination.carried | Publish a carried derived fact under renamed aliases. Test a multi-step dependency and identical local IDs in different roots. Compare each source's answer set before and after publication, then change a source input in the test population and compare again. Require a negative cross-source join control. |
| AC4 | Both reports, previous CC3 recovery and work-limit records | From YAML roots with both features, inventory, nominate, record decisions, preview, approve, publish and recover through public interfaces. Compare all expected origin coordinates, asserted tuples, derived results and constraint verdicts in each source projection. Repeat in reversed input order with fresh approval. Include an unsupported case that leaves no installed destination. |

## 5. Documentation and compatibility

AC1 documents locator typing. AC2 documents admitted constraint shapes and retained refusals. AC3 documents admitted rule shapes and diagnostics. AC4 verifies the published workflow against the shipped reference. The intended transitions from refusal to success are valid YAML locators (AC1), eligible constrained equivalences (AC2) and representable carried derivations (AC3). Existing supported JSON paths, other refusals, ledger and approval checks remain binding. Update affected component entries with source changes.

## 6. Risks and controls

A shared type can introduce new role players, join partners or key collisions. Construct fixtures where that would change answers. A positive fixture must have a nonempty derived answer and a constraint that can be violated. Retain each valid source occurrence, including citations from separate roots that support the same destination tuple. Use a hand-written expected answer table independent of the publisher. Preserve existing item and pair budgets and exit 19 on partial discovery. No timing improvement or private-corpus success is claimed.

## 7. Out of scope

Derived object types, derived subtypes, general objectification translation, new discovery heuristics, release numbering and publication to package registries require separate scope. Retain the explicit objectification refusal. Private programs are optional supplementary evidence.

## 8. Execution, approval and review

Default auto=false. The selected instrument is the full GND review panel. For revision 2 budget one further review, limited to repaired blockers and new regressions. Compute findings targeting repaired text divided by total findings and each seat’s count by round. Stop at the budget or earlier under the repository convergence rule. Obtain the owner’s plan gate. Each phase requires its spec ruling, targeted regression checks, independent diff review, refactoring review and record. Use topic branches and PRs. Owner authorization governs merging. Record milestone close separately after plan-versus-results review against exact subject bytes.

## 9. Verification and closure

AC1 uses the candidate CLI and compares normalized evidence. AC2 and AC3 extend tests/test_consolidation_publication.py with public preview/publish controls and independent checker or evaluator results. AC4 records commands, exits, reviewed subject and artifact digests, exact expected and actual answer sets, refusal evidence and full-suite outcome. Run existing candidate, nomination, publication and widening regressions, repository guard checks and strict component checks. The closure denominator includes every case in sections 2, 4 and 9 plus the fixtures, source tuples and verdicts added by approved phase specs. Record any unavailable private-corpus evidence separately. The baseline commands in section 1 were replayed during revision. All proposed publication acceptance cases await implementation.

**Mandatory comparison and rate evidence.** The checked-in orders fixture uses structured comparisons (tests/fixtures/pyrel-rules-derivations/orders.orm.json). The floats fixture binds operands from two relations and uses a nested div term (tests/fixtures/v62-phase5/models/floats.orm.yaml). Both have a source representation today. Publication support is the proposed deliverable. AC3 must publish a variable-to-variable comparison, a variable-to-literal threshold and a joined rate. Include an upstream aggregate feeding a rate, and test an empty group and zero divisor against the standalone evaluator, including its unavailable status where applicable. Capture that standalone expectation before running publication. Give AC2 and AC3 a YAML preview/publication smoke case alongside JSON.

For a hand-checked joined rate, give roots A and B the same join key and source-local numerator/denominator pairs (6,2) and (8,4). Their rates are 3 and 2. The full destination must exclude 1.5 and 4, which require mixed-source joins. With a strict threshold above 2, only A qualifies. Change A’s numerator to 2 in a subsequent test population. The rates must become 1 and 2 and the threshold relation must become empty. Check the merged result, each source projection and each recovered rule, before and after the change. Retain per-source multiplicity when answers coincide. For aggregate scope, add B-only rows that would change A’s denominator if leaked.

**AC4 workload and closure.** Use three offline YAML roots with overlapping identities and several reviewed equivalences. Map each reported group to a public analogue: Work/Publication/Paper for a three-root entity, LlmBackend/LanguageModel and Claim/Claim for two-root entities, Percent/Percentage and Count/ItemCount for measured scalars, and the three-root backend-name and two-root method-name groups for source-local naming and carried-rule coverage. Exercise each group independently and in a compatible combined publication. Record the public verdict and the private-replay evidence gap separately for each group. A failure on any required public positive case keeps #379 open. A known unsupported private form receives an explicit disposition before claiming reporter coverage.

Run discovery, nomination, decision, preview, exact approval, publish and recovery. Attempt publication without a current decision and against a different destination approval. Both must refuse and leave the destination absent. Reverse source order with fresh approval and compare normalized complete results, occurrence multisets, recovered rules and checker verdicts for equality. Archive both subject digests. Repeat a shared-tuple case with witnesses from two roots and verify both projections independently.

## 10. Owner decisions

The proposed scope covers the source-owned facts and public workloads above. AC3’s spec must map the remaining grammar forms to a supported translation or an explicit refusal. The seven private equivalences have no independent replay. An actual reporter-specific closure claim requires corresponding evidence. The owner’s plan and phase decisions remain pending.
