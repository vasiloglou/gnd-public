# Cross-model consolidation

Draft for owner review, 2026-11-30. The owner selected milestone planning for #365 and #372. Plan review has not run. The owner has yet to select a review instrument or approve implementation.

Give `gnd-consolidate` the models and their supporting documents. The skill finds plausible synonyms, explains its evidence and presents them for review. Giving it A and B separately must have the same consolidation semantics as giving it their lossless union. Completion requires the public two-document replay in §9 and an accepted milestone close record.

## 0. Binding design rules

Use the existing model and proposal loaders, ModelIndex, typed row identity, source-span verification and bounded discovery counters. Keep the original input models immutable. Keep discovery advisory. Bind decisions to the input bytes, selected members and reviewed evidence. Preserve existing single-model report identities and refusal order for existing invocations. Apply the repository rules on total input handling, pre-work charging, validation order, shared policy, one normative reference and measured representation choices. [Project rules](../../../../.claude/skills/process-phase/references/project.md)

## 1. Scope, sources and authority

At default-branch commit `74f423e9`, supplying a second model to `gnd consolidate candidates` returned exit 64. The Work, Publication and Paper control produced one near-name pair, Publication with its key, and no synonym group. The large-corpus counts in the issues come from the reporter. A station coverage census measures one domain model's experimental claims and cannot establish support for these framework operations. [#365](https://github.com/vasiloglou/gnd-public/issues/365) · [#372](https://github.com/vasiloglou/gnd-public/issues/372)

The predecessor closed single-model consolidation and source-verified growth. Its plan explicitly deferred cross-model alignment. CW1 subsequently fixed the visibility of budget exhaustion. Preserve both contracts, including the ability to reconsider changed evidence. The open-question register assigns its four historical carryovers elsewhere. [CG plan and amendments](../../cross-document-growth/notes/cross-document-growth-plan.md) · [CG close](../../cross-document-growth/008-milestone-close.md) · [CW1 close](../../consolidation-work-limits/003-milestone-close.md) · [Project register](../../../open-questions.md)

## 2. Proposed product contract

1. **Find synonyms as part of running the skill.** CC1 gives the agent instructions to compare what entities denote across declarations, consult their roles, examples and source passages, and explain why they could denote the same thing. The skill prepares nominations for the existing review loop. The caller supplies models and available evidence. A nomination file is an intermediate artifact that can also be replayed. The finder and decision driver must agree on membership and evidence.
2. **Use one logical input for both routes.** CC2 loads separate models into a lossless union and hands it to the same discovery workflow used for an already combined model. Coalesce a shared pinned declaration once, retain distinct local declarations even when IDs collide, rewrite references consistently, and preserve every source occurrence. For several models, enumerate comparable fact types with a shared pinned seed or include. Bind each member to its input model digest and local fact ID. Compare parsed readings with generalized role slots, using declared common supertypes when available. Return differing role players, input membership and counts of distinct source documents. Preserve role order and distinguish repeated players by role. Ambiguous readings remain proposals.
3. Require a reviewed role mapping for each source fact. Each role maps to the general fact, to a qualifier attached to the same result identity, or to an explicitly recorded and approved drop. A retained quantity, metric, setting or condition must remain attached to its own observation. Equal numeric values do not identify observations.
4. Deliver one valid output model plus its replayable decisions. Input files stay immutable. Bind source document files and exact excerpts at preview and apply, and count duplicate located observations with multiplicity. Revalidate the candidate's constraints and preserve existing transaction recovery.

**What counts as the same input.** A combined file is a valid GND model carrying the same declarations, constraints, observations, ownership and origin information as the separate inputs, including a recoverable correspondence for any renamed IDs. A lossy flattening cannot reconstruct missing origins. Ambiguous references must be reported before a merge decision. File paths, document order and generated aliases have no semantic weight. Exact input digests still bind each preview and journal to the bytes actually reviewed.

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
| CC1 | #372, skill-led synonym discovery on one merged model. [First draft spec](phase-CC1-spec.md) | Starting with the model and documents alone, the skill proposes Work, Publication and Paper with reasons. Keep a related entity with a distinct meaning separate and reject an entity/key nomination. A leave survives restart. Existing unaided groups remain reproducible. |
| CC2 | #365 items 1–2, cross-model discovery and explicit mapping proposal | Two models with a shared pinned seed yield an ordered, source-qualified fact group. Report counts and player differences. Refuse unrelated seeds and ambiguous mappings. Compare the separate, reversed and combined forms using the parity gate in §9. |
| CC3 | #365 items 3–5, source-verified migration and delivery | With the CC2 proposal, preserve all four “outperforms” observations and both qualified result observations. Validate the output model, every located row and decision replay. Demonstrate all refusals in §9. |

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

- **CC1** runs the installed skill on a model and source documents with a separate answer key. Require evidence-backed synonym discovery before exercising the public finder and decision driver with and without saved nominations, shuffled members, malformed and stale input, an exact budget, one less, leave and restart. Record exit codes and report identities. The reporter's 0.55 million items per scan is an example for that corpus. Document how to read actual per-scan and cumulative charges.
- **CC2** builds two small source models over one pinned vocabulary. Use repeated role players, different local IDs, same local ID for unrelated declarations, two documents and reversed input order. Check each source-qualified member, reading, distinct document count, differing role players, deterministic ordering and stale-seed refusal. Compare the existing single-model baseline.
- **CC3** maps the four comparison rows and preserves subtype identity or records an explicit demotion. Two result rows retain their own quantities, benchmarks and any observed metric or setting. Represent missing qualifiers as absent assertions bound to a shared result key. Verify document hashes, excerpt offsets and original row multiplicity. Refuse an unmapped role, an unlinked qualifier, a mismatched excerpt, a stale input, and a constraint violation. A recorded approved drop is distinct from a silent loss.
- **Input parity (CC2 discovery, CC3 publication).** Run the public skill on A+B, B+A and a separately constructed combined fixture. Supply no nominations or preselected decisions during discovery. Compare candidate member sets and their cited evidence through the fixture’s source-ID correspondence. Require the expected synonym and fact groups and exclude the distinct-meaning controls in every route. Separately replay the same reviewed choices in all three. Compare the generalized declarations and constraints, typed observations with multiplicity, source spans, qualifier links and any explicit drops. Assert the same refusal for a detached qualifier. Test colliding local IDs and a shared seed. Compare semantic results across input forms and check exact transaction digests within each run.
- Require an unattended output and `gnd validate OUTPUT --require-documents --document A.txt --document B.txt` with both fixture sources, a passing affected population check, unchanged inputs after each refusal, and matching output and journal identities after restart. CC3's spec must pin the complete fixture commands before implementation. At close retain the fixture, commands, version, output digests, work counters and disposition per issue.

## 10. Owner decisions

| Decision | Proposal for the gate | Consequence |
|---|---|---|
| D1, synonym discovery and input parity (owner direction, 2026-11-30) | `gnd-consolidate` owns discovery. CC1 gives the instructions. Separate models and their lossless union use the same consolidation semantics. | Callers can start with the models alone. The skill must demonstrate discovery from evidence and both input forms must pass the parity gate. |
| D2, shared vocabulary | Require an identical pinned seed or include. | Explicitly refuse unrelated or drifting vocabularies. Broadening eligibility changes the identity contract. |
| D3, missing qualifiers | Objectify or key each result and attach observed qualifiers. | Both fixture rows remain valid without inventing a null metric or setting. |
| D4, drops | Require a named role, rationale and explicit reviewer acceptance. | An omitted mapping or detached retained measurement refuses publication. |

D1 records the owner’s product direction. D2–D4 remain proposals for the plan gate. Plan review and implementation approval are pending.
