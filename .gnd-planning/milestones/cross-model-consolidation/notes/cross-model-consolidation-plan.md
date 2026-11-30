# Cross-model consolidation

Draft for owner review, 2026-11-30. The owner selected milestone planning for #365 and #372. Plan review has not run. The owner has yet to select a review instrument or approve implementation.

A reviewer should be able to nominate differently named entity types in a merged model, then generalize comparable facts from independent models while preserving the identity of each observation and its source. Completion requires the public two-document replay in §9 and an accepted milestone close record.

## 0. Binding design rules

Use the existing model and proposal loaders, ModelIndex, typed row identity, source-span verification and bounded discovery counters. Keep the original input models immutable. Keep discovery advisory. Bind decisions to the input bytes, selected members and reviewed evidence. Preserve existing single-model report identities and refusal order for existing invocations. Apply the repository rules on total input handling, pre-work charging, validation order, shared policy, one normative reference and measured representation choices. [Project rules](../../../../.claude/skills/process-phase/references/project.md)

## 1. Scope, sources and authority

At default-branch commit `74f423e9`, supplying a second model to `gnd consolidate candidates` returned exit 64. The Work, Publication and Paper control produced one near-name pair, Publication with its key, and no synonym group. The large-corpus counts in the issues come from the reporter. A station coverage census measures one domain model's experimental claims and cannot establish support for these framework operations. [#365](https://github.com/vasiloglou/gnd-public/issues/365) · [#372](https://github.com/vasiloglou/gnd-public/issues/372)

The predecessor closed single-model consolidation and source-verified growth. Its plan explicitly deferred cross-model alignment. CW1 subsequently fixed the visibility of budget exhaustion. Preserve both contracts, including the ability to reconsider changed evidence. The open-question register assigns its four historical carryovers elsewhere. [CG plan and amendments](../../cross-document-growth/notes/cross-document-growth-plan.md) · [CG close](../../cross-document-growth/008-milestone-close.md) · [CW1 close](../../consolidation-work-limits/003-milestone-close.md) · [Project register](../../../open-questions.md)

## 2. Proposed product contract

1. For a single merged model, accept an explicit list of proposed synonym groups from the host. The candidate finder and decision driver must agree on membership and evidence. Shared string keys alone convey little about meaning. A supplied nomination identifies a group for human review and carries no approval to merge. This selects one of the interfaces offered in #372.
2. For several models, enumerate comparable fact types with a shared pinned seed or include. Bind each member to its input model digest and local fact ID. Compare parsed readings with generalized role slots, using declared common supertypes when available. Return differing role players, input membership and counts of distinct source documents. Preserve role order and distinguish repeated players by role. Ambiguous readings remain proposals.
3. Require a reviewed role mapping for each source fact. Each role maps to the general fact, to a qualifier attached to the same result identity, or to an explicitly recorded and approved drop. A retained quantity, metric, setting or condition must remain attached to its own observation. Equal numeric values do not identify observations.
4. Deliver one valid output model plus its replayable decisions. Input files stay immutable. Bind source document files and exact excerpts at preview and apply, and count duplicate located observations with multiplicity. Revalidate the candidate's constraints and preserve existing transaction recovery.

## 3. Dependencies and artifact homes

| Existing component | Decision and ownership |
|---|---|
| `evolve.candidates` and the candidates CLI | Adapt candidate evidence, group identity and budget handling in CC1 and CC2. Use model readers and indexes for each input. |
| `evolve.consolidation` and `evolve.service` | Reuse decision hashes, accepted previews and publication recovery. CC3 owns the new role mapping and context checks. Existing transfers require a total role bijection. |
| `model.composition` | Reuse its source and explicit-renaming concepts when appropriate. It composes populations against a supplied model. CC2 and CC3 must produce the generalized schema and handle conflicting local IDs. |
| CG1 located additions | Reuse document and excerpt checks for every migrated observation. Preserve included definitions' ownership. |
| Issue #371 | Separate defect in entity reference redirects. CC1 discovery and CC2 fact grouping can be implemented independently. Exercise redirects at integration if a chosen fixture uses them. |

The catalog review flagged 99 entries whose descriptions predate source edits. The entries above were checked against their implementation and existing tests. [Component catalog](../../../../dev/components/COMPONENTS.md)

## 4. Phases and obligations

| Phase | Source and deliverable | Acceptance |
|---|---|---|
| CC1 | #372, reviewed synonym nominations on one merged model. [First draft spec](phase-CC1-spec.md) | Work, Publication and Paper appear as one nominated group. Reject an entity/key nomination. A leave survives restart. Existing unaided groups remain reproducible. |
| CC2 | #365 items 1–2, cross-model discovery and explicit mapping proposal | Two models with a shared pinned seed yield an ordered, source-qualified fact group. Report counts and player differences. Refuse unrelated seeds and ambiguous mappings. Reversing input order produces the same group and evidence identities. |
| CC3 | #365 items 3–5, source-verified migration and delivery | With the CC2 proposal, preserve all four “outperforms” observations and both qualified result observations. Validate the output model, every located row and decision replay. Demonstrate all refusals in §9. |

CC1 and CC2 are independently testable. CC3 consumes CC2's qualified identities and mapping format. Their combined example belongs to the close gate. Later phase specs follow their own gates.

## 5. Documentation and compatibility

CC1 owns the nomination option, its meaning and the budget example in the CLI reference and consolidation skill. CC2 owns multi-input invocation, shared-seed eligibility, provenance reporting and mapping examples. CC3 owns the migration contract and its example with a missing qualifier. Provide one normative home for each new wire format. Exercise old CLI, Python and decision-journal callers with their original arguments.

## 6. Risks and controls

An all-pairs comparison can exhaust the budget before emitting a group. Charge input, candidate pairs and evidence before allocating or emitting them, including dense buckets. Distinguish completed-empty from partial search. Model-local IDs and equal values collide across sources. Carry model identity, occurrence, role identity and source identity separately. Include two equal quantities under different settings as a negative control. Prove source immutability on refusal and replay an interruption immediately after publication.

## 7. Scope boundaries

The first milestone targets reviewed proposals for common-seed models and root-owned changes. Provider-backed automatic synonym ranking, empirical recall on the private corpus, new defaults for work limits and a release are separate decisions. Existing near-name pairs remain visible in ordinary discovery.

## 8. Execution and gates

The November 30 approval covers drafting this plan and CC1 spec. The review instrument, plan gate, per-phase specs, execution and close follow the project's milestone workflow. Each phase records focused tests, independent diff review, refactoring review and disposition. At plan and close, use the project panel selected by the owner and record the exact reviewed bytes. Default execution is manual.

## 9. Verification and closure

- **CC1** exercises the public finder and decision driver with and without nominations, shuffled members, malformed and stale input, an exact budget, one less, leave and restart. Record exit codes and report identities. The reporter's 0.55 million items per scan is an example for that corpus. Document how to read actual per-scan and cumulative charges.
- **CC2** builds two small source models over one pinned vocabulary. Use repeated role players, different local IDs, same local ID for unrelated declarations, two documents and reversed input order. Check each source-qualified member, reading, distinct document count, differing role players, deterministic ordering and stale-seed refusal. Compare the existing single-model baseline.
- **CC3** maps the four comparison rows and preserves subtype identity or records an explicit demotion. Two result rows retain their own quantities, benchmarks and any observed metric or setting. Represent missing qualifiers as absent assertions bound to a shared result key. Verify document hashes, excerpt offsets and original row multiplicity. Refuse an unmapped role, an unlinked qualifier, a mismatched excerpt, a stale input, and a constraint violation. A recorded approved drop is distinct from a silent loss.
- Require an unattended output and `gnd validate OUTPUT --require-documents --document A.txt --document B.txt` with both fixture sources, a passing affected population check, unchanged inputs after each refusal, and matching output and journal identities after restart. CC3's spec must pin the complete fixture commands before implementation. At close retain the fixture, commands, version, output digests, work counters and disposition per issue.

## 10. Owner decisions

| Decision | Proposal for the gate | Consequence |
|---|---|---|
| D1, synonym source | Start with host nominations, an option explicitly requested in #372. | Makes review possible without an external inference service. Autonomous synonym discovery would require another signal and a measured false-positive target. |
| D2, shared vocabulary | Require an identical pinned seed or include. | Explicitly refuse unrelated or drifting vocabularies. Broadening eligibility changes the identity contract. |
| D3, missing qualifiers | Objectify or key each result and attach observed qualifiers. | Both fixture rows remain valid without inventing a null metric or setting. |
| D4, drops | Require a named role, rationale and explicit reviewer acceptance. | An omitted mapping or detached retained measurement refuses publication. |

These are proposed decisions. Record the owner's rulings and the selected review instrument at the plan gate.
