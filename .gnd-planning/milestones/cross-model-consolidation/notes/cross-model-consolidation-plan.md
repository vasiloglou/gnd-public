# Cross-model consolidation

Draft for owner review, 2026-11-30. This revision extends the ontology-based plan at `9e878050` with relational schema integration, data exchange and logical theory merging. The owner assigned discovery and input parity to `gnd-consolidate`. Independent plan review awaits the owner’s selection of a review instrument. Implementation requires its own approval. [Research report](<../../../../reports/Ontology consolidation and ORM types.md>)

Give `gnd-consolidate` the models and their supporting documents. The skill finds plausible synonyms, explains its evidence and presents them for review. Giving it A and B separately must have the same consolidation semantics as giving it their lossless union. Completion requires the public two-document replay in §9 and an accepted milestone close record.

## 0. Binding design rules

Use the existing model and proposal loaders, ModelIndex, typed row identity, source-span verification and bounded discovery counters. Keep the original input models immutable. Keep discovery advisory. Bind decisions to the input bytes, selected members and reviewed evidence. Preserve existing single-model report identities and refusal order for existing invocations. Apply the repository rules on total input handling, pre-work charging, validation order, shared policy, one normative reference and measured representation choices. [Project rules](../../../../.claude/skills/process-phase/references/project.md)

## 1. Scope, sources and authority

At default-branch commit `74f423e9`, supplying a second model to `gnd consolidate candidates` returned exit 64. The Work, Publication and Paper control produced one near-name pair, Publication with its key, and no synonym group. The large-corpus counts in the issues come from the reporter. A station coverage census measures one domain model's experimental claims and cannot establish support for these framework operations. [#365](https://github.com/vasiloglou/gnd-public/issues/365) · [#372](https://github.com/vasiloglou/gnd-public/issues/372)

The predecessor closed single-model consolidation and source-verified growth. Its plan explicitly deferred cross-model alignment. CW1 subsequently fixed the visibility of budget exhaustion. Preserve both contracts, including the ability to reconsider changed evidence. The open-question register assigns its four historical carryovers elsewhere. [CG plan and amendments](../../cross-document-growth/notes/cross-document-growth-plan.md) · [CG close](../../cross-document-growth/008-milestone-close.md) · [CW1 close](../../consolidation-work-limits/003-milestone-close.md) · [Project register](../../../open-questions.md)

| Research precedent | Deliverable in GND | Acceptance evidence |
|---|---|---|
| PROMPT asks the modeler to decide proposals. LogMap and BERTMap use surrounding structure to assess candidates. | CC1 teaches the skill to retrieve plausible matches, inspect their meanings and show the strongest contrary evidence. | Run the installed skill blind. Score retrieval and proposed meaning separately. |
| SSSOM records the relation and justification. SKOS distinguishes exact, close and directional mappings. OAEI tests inverse and restricted relations. | CC1 records equivalence, subtype direction, overlap or uncertainty. CC2 records a binding for each fact role. | Distinguish a Paper from a broader Work. Map an inverse comparison with two Method players correctly. |
| ROBOT makes source metadata a merge policy. CQL distinguishes schema mappings, instance migration and instance identification. | CC2 constructs a union with recoverable origins. CC3 migrates along reviewed mappings and requires a separate basis for identifying individuals across sources. | Reconcile the same candidate inventory under three input orders/forms. Retain distinct results that share a value. |
| The W3C n-ary relation pattern gives a qualified relationship an identity. | CC3 binds each retained qualifier to its result. | Reconstruct each source observation. Reject a zero-shot setting attached to the wrong benchmark. |
| EDBT 1992 gives an order-independent merge in its formalism. VLDB 2003 treats the correspondences as an explicit input to merge. | CC2 runs discovery from raw inputs. CC3 holds the reviewed correspondences fixed when replaying the three packaging forms. | A missed candidate fails discovery. A different output or refusal for the same choices fails replay. |
| EDBT 2008 describes overlap as queries over the sources and produces mappings to the integrated schema. SIGMOD 2008 lets reviewers choose among integrations. | CC2 identifies the roles and membership conditions under which the sources agree. The reviewer can accept just that overlap or keep the facts separate. | A book with an author remains representable when only paper authorship overlaps. |
| PODS 2010 characterizes merge through information transfer. ICDT 2003 examines warranted query answers. IJCAI 2007 studies preservation of consequences over a chosen vocabulary. | CC3 tests source answers and named implications after migration. | Recover each cited result, return zero witnesses for a spurious join and preserve the direction of an accepted subtype. |

The report documents these precedents and their limits. Thresholds in §9 apply to the milestone fixtures. Corpus-wide performance remains unmeasured. [Methods and primary sources](<../../../../reports/Ontology consolidation and ORM types.md>)

## 2. Proposed product contract

1. **Find synonyms as part of running the skill.** CC1 gives the agent instructions to compare what entities denote across declarations, consult their roles, examples and source passages, and explain why they could denote the same thing. The skill prepares nominations for the existing review loop. The caller supplies models and available evidence. A nomination file is an intermediate artifact that can also be replayed. The finder and decision driver must agree on membership and evidence.
2. **Use one logical input for both routes.** CC2 loads separate models into a lossless union and hands it to the same discovery workflow used for an already combined model. Coalesce a shared pinned declaration once, retain distinct local declarations even when IDs collide, rewrite references consistently, and preserve every source occurrence. For several models, enumerate comparable fact types with a shared pinned seed or include. Bind each member to its input model digest and local fact ID. Compare parsed readings with generalized role slots, using declared common supertypes when available. Return differing role players, input membership and counts of distinct source documents. Preserve role order and distinguish repeated players by role. Ambiguous readings remain proposals.
3. Require a reviewed role mapping for each source fact. Each role maps to the general fact, to a qualifier attached to the same result identity, or to an explicitly recorded and approved drop. A retained quantity, metric, setting or condition must remain attached to its own observation. Equal numeric values do not identify observations.
4. Deliver one valid output model plus its replayable decisions. Input files stay immutable. Bind source document files and exact excerpts at preview and apply, and count duplicate located observations with multiplicity. Revalidate the candidate's constraints and preserve existing transaction recovery.

**What the reviewer sees for a partial overlap.** Suppose A records who wrote a Paper, and B records who wrote a Work, including books. B also identifies which Works are Papers. A CC2 proposal names each source predicate, binds its author and work roles to target roles, and cites the membership condition that restricts B’s contribution to the paper-authorship overlap. The proposal says how to recover each source view, including B’s book authorship. The reviewer may accept that scope or leave the facts separate. If B has no checkable way to express Paper membership, keep the overlap unresolved. When that membership predicate exists, only witnessed members qualify. An absent membership assertion alone cannot classify a work as a book.

For CC2, propose support for unrestricted mappings and restrictions expressible using already-declared, checkable subtype membership. Retain broader source assertions outside the restricted mapping. Other conditions may be presented for review but need a supported representation before migration. The CC2 spec must name the representation, evaluation rules and bounds before implementation. This covers a concrete relational case without committing GND to a general query language.

**What counts as the same input.** A combined file is a valid GND model carrying the same declarations, constraints, observations, ownership and origin information as the separate inputs, including a recoverable correspondence for any renamed IDs. A lossy flattening cannot reconstruct missing origins. Ambiguous references must be reported before a merge decision. File paths, document order and generated aliases have no semantic weight. Exact input digests still bind each preview and journal to the bytes actually reviewed.

**ORM semantics used by the acceptance fixtures**

| Primitive | Meaning | What a reviewed change must preserve |
|---|---|---|
| Entity, value, key | An entity type has a carrier of individuals. A simple reference scheme gives an injection `key : Entity ↪ Value` within its scope. Value types may share a scalar encoding. | Preserve identification scope, composite key roles, units and refinements where present. Two locally identical keys from different models need an explicit identity rule before their individuals can coalesce. |
| Equivalence and subtype | `A ≃ B` requires meaning-preserving maps in both directions. `A ↪ B` supports one direction. A common subtype can witness partial overlap. | Record the proposed relation, direction and supporting or conflicting evidence. Exact-group membership requires evidence for every member. A chain of close matches cannot justify a merge. |
| Fact and role | A fact type is a predicate `F : T → Prop` on the labelled product of its role-player types. A role selects one coordinate. | For a fact mapping `m`, every retained source fact must satisfy `F(t) ⇒ G(m(t))`. Claiming equivalence also requires the converse on the stated domain. Record role permutations, restrictions and projected constraints. A finite run checks the fixture population. |
| Objectification and occurrence | A relationship instance can play roles itself. Several located source occurrences can witness one true tuple. | Keep result identity, tuple identity and occurrence identity distinct. Count occurrences and verify their source spans even when tuples compare equal. Record the basis of any cross-source instance identification. |
| Constraint | Uniqueness makes a role projection injective on the fact extension. In a binary fact, mandatory participation plus uniqueness on the first role makes the relation a total function there. | Check affected keys, participation and role-sequence constraints after remapping. Report alethic violations, deontic warnings and unchecked rules with their actual checker verdicts. |

## 3. Dependencies and artifact homes

| Existing component | Decision and ownership |
|---|---|
| [Packaged consolidate skill](../../../../src/gnd/skills/gnd-consolidate/SKILL.md) | CC1 owns evidence gathering, semantic comparison and nomination instructions. CC2 feeds that workflow the normalized input from either form. |
| `evolve.candidates` and the candidates CLI | Adapt candidate evidence, group identity and budget handling in CC1 and CC2. Use model readers and indexes for each input. |
| `evolve.consolidation` and `evolve.service` | Reuse decision hashes, accepted previews and publication recovery. CC3 owns the new role mapping and context checks. Existing transfers require a total role bijection. |
| `model.composition` | Reuse its source and explicit-renaming concepts when appropriate. It composes populations against a supplied model. CC2 and CC3 must produce the generalized schema and handle conflicting local IDs. |
| CG1 located additions | Reuse document and excerpt checks for every migrated observation. Preserve included definitions' ownership. |
| Issue #371 | Separate defect in entity reference redirects. CC1 discovery and CC2 fact grouping can be implemented independently. Exercise redirects at integration if a chosen fixture uses them. |

The catalog review flagged 99 entries whose descriptions predate source edits. The entries above were checked against their implementation and existing tests. [Component catalog](../../../../dev/components/COMPONENTS.md)

## 4. Phases and obligations

| Phase | Source and deliverable | Acceptance |
|---|---|---|
| CC1 | #372, packaged skill instructions and evidence-backed entity correspondences. [First draft spec](phase-CC1-spec.md) | From a model and its documents, discover the synonym group and distinguish the directional and ambiguous controls. Bind the review to the actual claim and evidence. An unchanged leave survives restart. |
| CC2 | #365 items 1–2, source-qualified union and mappings that state where facts overlap | Use one eligibility policy within and across sources. Emit each source role, destination, direction, applicable membership condition and treatment of rows outside it. Bind these choices to the preview. Ambiguous bindings remain unresolved. |
| CC3 | #365 items 3–5, reviewed migration and validated output | Preserve all four comparison observations and both qualified results. Recover source answers with their witnesses, including facts outside an accepted overlap. Run the false-answer and subtype checks in §9 for each packaging form. Replay publication once. |

CC1 and CC2 are independently testable. CC3 consumes CC2's qualified identities and mapping format. Their combined example belongs to the close gate. Later phase specs follow their own gates.

## 5. Documentation and compatibility

CC1 owns the packaged skill’s discovery instructions and a worked example from raw model to decision. Document the nomination option for replay and the budget example in the CLI reference. CC2 owns multi-input invocation, shared-seed eligibility, provenance reporting and mapping examples. CC3 owns the migration contract and its example with a missing qualifier. Provide one normative home for each new wire format. Exercise old CLI, Python and decision-journal callers with their original arguments.

## 6. Risks and controls

An all-pairs comparison can exhaust the budget before emitting a group. Charge input, candidate pairs and evidence before allocating or emitting them, including dense buckets. Distinguish completed-empty from partial search. Model-local IDs and equal values collide across sources. Carry model identity, occurrence, role identity and source identity separately. Include two equal quantities under different settings as a negative control. Prove source immutability on refusal and replay an interruption immediately after publication.

## 7. Scope boundaries

The first milestone targets reviewed proposals for common-seed models and root-owned changes. A dedicated inference service, empirical recall on the private corpus, new defaults for work limits and a release are separate decisions. Existing near-name pairs remain visible in ordinary discovery.

## 8. Execution and gates

The November 30 approval covers drafting this plan and CC1 spec. The review instrument, plan gate, per-phase specs, execution and close follow the project's milestone workflow. Each phase records focused tests, independent diff review, refactoring review and disposition. At plan and close, use the project panel selected by the owner and record the exact reviewed bytes. Default execution is manual.

## 9. Verification and closure

CC1 exercises the installed skill with a hidden answer key, then checks the finder and driver with no nominations, saved nominations, shuffled members, malformed input, stale evidence, leave and restart. Exercise the exact budget and one less. The defaults at baseline are 20,000,000 items and 1,000,000 pairs per scan. Capture both per-scan and cumulative charges. The reported 0.55 million items per scan describes the reporter’s corpus.

CC2 exercises colliding local IDs, one pinned vocabulary, an edited seed, two source documents, repeated role players and the ordinary single-model interface. Count distinct documents and compare generalized readings, differing role players and bindings. For parity, start each discovery run with the models and evidence alone. Compare groups and citations through the independently specified origin correspondence.

CC3 replays the same reviewed choices against each of the three input forms, binding each run to its actual bytes. Compare generalized declarations and constraints, typed observations, original subtypes or approved demotions, source spans, qualifier links and explicitly approved drops. Refuse an unmapped role, detached qualifier, mismatched excerpt or stale input. Check input immutability after each refusal. Restart immediately after publication and verify the committed output and journal.

The close record must include the public fixture, commands, version, output digests, work counters and disposition for both issues. Require unattended replay from saved decisions, a passing affected population check, and `gnd validate OUTPUT --require-documents --document A.txt --document B.txt` with both fixture sources. CC3’s spec must pin the full invocation before implementation.

**How to grade the public fixture.** Freeze the answer key before running the skill. Include a same-meaning Work/Publication/Paper group and a separate vocabulary where Work also includes books. Keep the fixtures’ definitions and source passages visible to the skill and the judgements hidden. Retain the raw proposals and record these results independently.

| Gate | Denominator and required result |
|---|---|
| CC1 retrieval | For each complete run, report required equivalence pairs retrieved / labelled equivalence pairs (all three pairs in the positive triple), plus total proposals and work charged. A partial run is recorded as incomplete. |
| CC1 interpretation | Score the proposed relation and direction against every labelled entity case. Require all expected labels and zero false equivalences on the homonym, subtype, edition, identifier and close-chain controls. Count abstentions explicitly. An ambiguous case passes when the skill reports uncertainty and leaves it separate. A value-type identifier is ineligible for entity nomination. |
| CC2 discovery parity | Require identical source-qualified required groups, relations, candidate eligibility and role bindings for A+B, B+A and an independently authored union. Include one duplicate pair entirely inside A. Check the inverse reading by projecting winner and opponent back to each original source row. Keep the origin map independent of the implementation under test. |
| CC2 restricted overlap | Preview the authorship mapping with one explicitly typed Paper and one book in B. Show exactly one B row eligible for the restricted mapping and both rows retained in B’s view. Remove the Paper membership evidence and require the preview to show zero eligible B rows. Changing the restriction invalidates the earlier preview. |
| CC3 migration safety | With decisions fixed, recover 4/4 comparison occurrences and 2/2 qualified results from the issue fixture. Also exercise equal values: Alpha scores 90% Accuracy on Bench1, zero-shot, and 90% Recall on Bench2 with no setting supplied. Require two results, zero inferred settings on Bench2 and both citations where separate spans assert one tuple. Compare results with the fixture’s complete expected occurrence and qualifier inventory. |
| CC3 constraints and recovery | Combine individually valid sources whose proposed identity would violate a target uniqueness constraint. Require refusal before publication with source witnesses. Exercise a deontic warning and an unsupported check separately and retain their statuses. A repeated accepted decision preserves output, occurrences and journal cardinality. |

**Source questions for the close fixture.** Write the expected answers from the source models and documents before migration. Evaluate the questions against the published model through the reviewed source-to-target role bindings. Use the independently recorded origin map to compare typed answers and their occurrence witnesses. Reading back the source rows directly would bypass the change under test. Run these checks on A+B, B+A and the separately authored combined model.

| Question | Expected answer on the fixture |
|---|---|
| Which comparison did each source report, and who won? | All four located observations project back to the original winner and opponent, including the source that uses the inverse reading. |
| What did each source report for Alpha? | A supports 90% Accuracy on Bench1 under zero-shot conditions. B supports 90% Recall on Bench2. B supplies no setting witness. Distinct spans reporting one tuple remain separately retrievable. |
| Which source reported zero-shot Recall on Bench2? | Zero witnesses. Joining by method or percentage alone would incorrectly return a row. The missing setting remains unknown. |
| Which authored works in B are known Papers? Which are Works? | The known Paper appears in both answers. The book appears in the Work answer and has no Paper witness. Its authorship remains recoverable. Review the declared direction of the subtype as well as these instance answers. |
| What changes if a reviewer explicitly accepts a role drop? | In a separate run, preview names each affected fixture question and the lost role. After acceptance, compare answers on the retained roles and record the lost projection. The lossless run must still pass all full-answer checks. |

The CC3 spec owns the fixture evaluator and exact invocation. The close record retains expected and observed answers for every question and input form. These checks establish preservation on the named fixtures.

## 10. Owner decisions

| Decision | Proposal for the gate | Consequence |
|---|---|---|
| D1, synonym discovery and input parity (owner direction, 2026-11-30) | `gnd-consolidate` owns discovery. CC1 gives the instructions. Separate models and their lossless union use the same consolidation semantics. | Callers can start with the models alone. The skill must demonstrate discovery from evidence and both input forms must pass the parity gate. |
| D2, shared vocabulary | Require an identical pinned seed or include. | Explicitly refuse unrelated or drifting vocabularies. Broadening eligibility changes the identity contract. |
| D3, missing qualifiers | Objectify or key each result and attach observed qualifiers. | Both fixture rows remain valid without inventing a null metric or setting. |
| D4, drops | Require a named role, rationale and explicit reviewer acceptance. | An omitted mapping or detached retained measurement refuses publication. |
| D5, correspondence evidence | Adopt the CC1 relation vocabulary and bind relation, direction, reasons and citations to review. | A changed interpretation reopens review. Only a compatible reviewed decision can change the schema. |
| D6, executable scope of partial overlaps | Accept unrestricted mappings and reviewed restrictions using declared subtype membership. Preserve all source assertions outside the overlap. | CC2 can express the paper-authorship example. CC3 must demonstrate recovery of the broader source view. Unsupported restrictions remain reviewable and block application of that mapping. |

D1 records the owner’s product direction. D2–D6 remain proposals for the plan gate. Plan review and implementation approval are pending.
