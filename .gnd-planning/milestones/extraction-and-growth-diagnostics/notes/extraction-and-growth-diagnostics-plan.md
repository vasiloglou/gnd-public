# Extraction vocabulary and growth diagnostics

Draft for owner review, 2026-12-01. Plan review has not run because the owner has not selected a panel. Baseline: v0.6.5, c866dbb0. Four implementation phases and a separate close. First draft: [EG1](phase-EG1-spec.md).

A host extracting from a paper needs the model's code vocabulary. A host growing the model needs to see when different ids describe indistinguishable relations or when a paper-specific name has been modeled as a kind. Close when the public commands pass the four gates below, including their negative controls, and the owner accepts the review and phase records.

## 0. Binding rules

Preserve the shape-only projection and the blind fidelity lane. Advisories identify evidence for a human decision. They must never change a proposal, merge populations, decide admissibility or change a successful exit. Use ModelIndex with explicit primitive semantics and existing reading, reference and signature helpers where their semantics fit. Preserve structured output compatibility, deterministic order, bounded discovery and zero new layer exceptions. Never specialize on a paper, benchmark suffix or fixture id.

## 1. Sources, evidence and authority

| Obligation and source | Evidence and owner |
|---|---|
| [395, reproduction and alternatives](https://github.com/vasiloglou/gnd-public/issues/395) | Reporter found zero occurrences of the code in the indexed extraction inputs and three contexts guessed wrong. EG1 owns vocabulary, indexing and blind controls. |
| [397, four-type reproduction](https://github.com/vasiloglou/gnd-public/issues/397) | Reporter observed silent validation and score 90 for both loose and exact matches. EG2 owns validation, candidate preview and ranking. |
| [396, items 1–3](https://github.com/vasiloglou/gnd-public/issues/396) | Of 705 reported groups only three included an existing fact type. Of 712 additions, 481 used exclusively new players. EG3 owns object comparisons and sample evidence. EG4 owns comparison after substitution. |
| [396, subtype follow-up](https://github.com/vasiloglou/gnd-public/issues/396#issuecomment-7315732567) | EG3 owns added subtype edges for both growth and consolidation, including changes to existing entities. The table includes missing evidence and singleton names with no evident lexical match. |
| [MG plan, MG-D6/D18 and MG3–4](../../model-growth-guardrails/notes/model-growth-guardrails-plan.md), [close boundaries](../../model-growth-guardrails/008-milestone-close.md) | Honor the prior blind default, grouped shape report and distinction between indexed and verified evidence. Any new disclosure requires an explicit design ruling. |
| CONTRIBUTING.md and .devtools/project.md | Each phase owns its consumer tests, docs, component entries, independent review and focused gates. |

The corpus counts and 0.2% versus 87% held-out reuse are reported observations. They motivate the design and do not establish classifier accuracy. A framework experiment-claim census cannot establish whether these CLI behaviors work.

## 2. Proposed product contracts

**EG1 — show the codes before extraction.** Offer `gnd extract --value-lists` independently of `--guidelines`. Expose confirmed type-wide String enumerations in extraction prose, with the mode recorded in the index. Use it in ordinary assisted extraction of coded facts. Keep blind measurement opt-in boundaries explicit in the skill.

**EG2 — identify the exact collision.** Compare the forward reading after the public reading substitution and the object-type ids in declared role order, including multiplicity. Keep case, punctuation and role distinctions of the rendered reading. The existing shape signature sorts players and cannot establish ordered equality. Validate reports a deterministic group of distinct ids. Preview reports newly colliding pairs by comparing final candidate and preimage, including updates to existing readings or roles. A third id joining an existing pair must be visible. Consolidation emits an exact group with signal `identical` ranking ahead of loose fact groups, even under a host's small decision budget. Preserve existing group identities, partial-work disclosure and advice-only behavior. Equal prose alone never establishes relation identity.

**EG3 — show evidence for a new kind or subtype.** Add a sibling opt-in preview report, proposed `--kind-report`. Compare base and final candidate for added entities and newly present subtype edges, including edges between previously existing ids. For added types inspect proposed samples, and for changed edges on existing types inspect available candidate samples including retained rows. Resolve role bindings and entity references structurally. Deduplicate repeated observations of the same reference across facts. State evidence source, distinct count and comparison basis. Zero usable references means insufficient evidence. Several distinct references defeat the singleton signal. For singleton references use deterministic Unicode case and punctuation normalization. Distinguish an exact normalized match from a weaker modifier match, e.g. PAINT in PAINTMethod. Require a generic token-boundary rule with negative controls. Alias, acronym and version similarity require declared evidence or a separately specified rule.

For parallel kinds, compare added entities to pre-existing entities with the applicable object signals from consolidation. Emit both ids and signal evidence. Characterize actual signal coverage: counted-noun currently targets particular value/unit shapes, and token near-name alone need not connect SWMBenchmark to Benchmark. Exercise CulturalDataset/Dataset, SWMBenchmark/Benchmark and LabelNoiseModel/NoiseModel. Where needed propose a shared, weaker whole-token kind-name signal with controls for common tokens and incidental substrings. Preserve multiple plausible matches; the host decides which to use.

**EG4 — compare facts under candidate substitutions.** For each surviving added fact, use EG3's new-to-existing alternatives to compare with indexed existing fact signatures. Return existing fact ids, readings and the substitutions supporting each match. Use the ordinary shape report's multiset semantics here, including repeated players. A given new kind has one consistent replacement per witness. Keep unaffected players fixed. Compare against plausible existing signatures and meter work before expansion. Return deterministic partial status and counters on budget exhaustion. A missing comparison under partial status cannot support a claim of uniqueness.

## 3. Dependencies and artifact homes

EG1 and EG2 can proceed independently. EG3 requires the baseline consolidation and preview services. EG4 requires EG3's mapping, evidence and work-budget contract. Each phase leaves a usable public feature. EG2 and EG3 share the preview service and should land sequentially if their patches overlap. Existing owners include src/gnd/extract/service.py, src/gnd/extract/guidelines.py, src/gnd/evolve/candidates.py, src/gnd/evolve/shapes.py and src/gnd/evolve/service.py. Keep validation's shared equality calculation below its consumers. Recheck exact module homes at each spec gate.

## 4. Phase deliverables and completion predicates

| Phase | Measurable acceptance |
|---|---|
| EG1 | On the two-type reproduction, all three codes appear with their type in the indexed opt-in prose. All blind and verification controls in the first spec pass. |
| EG2 | The four-type reproduction produces an advisory naming both ids and a higher-ranked exact candidate. An edit introducing that collision appears in preview. Reordered players, different readings, old unchanged collisions and large loose groups exercise distinct branches. |
| EG3 | Preview of both an ADD and a subtype edit returns the evidence described above. CoffeeBench is a positive control, MIRAGE has no sample, BAO and Qϕ exercise unresolved names, and the three distinct LargeAudioLanguageModel references defeat a singleton finding. Include a parallel-kind positive and unrelated negative for each supported signal. |
| EG4 | An added fact whose players are all newly introduced can point to an existing reading. Test ambiguity, mixed old/new roles, repeats, no mapping, and exhaustion. The same inputs and budgets yield the same result on rerun. |

## 5. User-facing documentation and compatibility

EG1 owns extract CLI help, indexed bundle contract, gnd-extract instructions and fidelity examples. EG2 owns validate/preview advisory documentation and consolidation's signal catalog. EG3 and EG4 own evolution-contract.md, unattended-growth.md, applicable report schemas and text/JSON examples. Show how a host records a named system as a row of an existing kind when the evidence supports it. Include a legitimate subtype the host keeps. Each phase updates the component index with its code.

## 6. Risks and controls

One observed reference in a small sample is weak evidence. Always display its sample scope. A common noun can match unrelated kinds. Display the basis and alternative candidates, and keep missing/partial evidence explicit. For #397 a group of size n admits n(n−1)/2 pairs: represent groups compactly and avoid unmetered pair expansion. For #395 preserve literal code spelling and escape line breaks in extractor-facing text. Compare blind bytes and exercise out-of-list verification.

## 7. Scope boundaries

Automatic merges, inferred acronym dictionaries, recoding historical populations, full corpus replay, release and certification are separate work. The optional verbalization marker in #397 is deferred pending demonstrated need after the advisory is visible.

## 8. Execution and approval

Default auto=false. Select the maintained panel explicitly for plan review under the project’s four-reviewer bar. Record instrument and reviewed digest, then seek owner rulings. Each phase requires a concrete spec, owner gate, focused implementation and consumer tests, independent diff and refactoring reviews, and a phase record. Close independently with all four records, residuals and maintained-panel evidence. Topic branches and PRs carry changes. Merge requires owner authorization.

## 9. Verification and consumers

EG1 uses the [phase test matrix](phase-EG1-spec.md). EG2 exercises validate and evolve preview through normal CLI dispatch plus tests/test_consolidation_candidates.py. EG3/EG4 extend tests/test_evolve_shape_matches.py or adjacent tests, covering option on/off, returned machine data, unchanged preview outcome and bounded work. For each phase run affected consumer tests, repository-wide ruff, and the project.md structure and inventory guard block. Record exact commands and results with the phase. No model calls or private paper corpus are required.

## 10. Decisions for owner review

1. Approve the opt-in disclosure mode and eligibility boundary in EG1, including use by ordinary assisted extraction. The prior blind default is an accepted contract.
2. Approve forward-reading plus ordered-role equality, the new advisory ranking and deferral of the optional verbalization marker.
3. Approve a sibling kind report and evidence grades. In particular, the follow-up's nine examples cannot all be labeled positive by the proposed singleton-name predicate.
4. Approve deterministic partial reporting under existing discovery-style limits. EG3/EG4 specs must pin exact wire fields, limits, charging units and negative controls before implementation.

## 11. Plan review amendment, December 1

The original proposal above is retained for provenance. The following decisions govern §§2–10. The four valid responses in [round one](plan-review-r1.md) reviewed the original digest recorded in the gate. The bounded phase order is EG1, EG2, EG3, EG4. Each phase pins its text, wire fields, option defaults and affected consumer fixtures before implementation. Retain runnable reproductions from issues 395 and 397. Each phase exercises the previous default-output contract, affected parsers and layer guards.

* **Extraction.** Adopt EG1 decisions D1–D3 and its six test cases. The CLI defaults to blind. Ordinary assisted extraction explicitly selects value lists, while fidelity inputs are generated in blind mode. A blind host authenticates indexed prose and refuses a disclosed index. Emit every eligible code, deduplicated and sorted, for the directly targeted type. Use the existing validated model input size limit. Put a type dictionary once in each enabled prose surface if repetition across roles would multiply the output size. Each role identifies its dictionary by type ID.
* **Exact readings.** Compare the public vocabulary.reading_text of the forward reading and the tuple of object-type IDs in declared role order, including repeats. Validate emits one advisory per equivalence class with at least two distinct IDs. Preview reports a final class only if two final members had different original keys or at least one member is new. Describe old subgroups compactly, with new IDs individually distinguishable. This allows the host to recover every new pair, including two joining old groups. Emit ordinary advisory text and additive machine fields according to the EG2 spec. Exact groups have a separate signal and identity, rank before loose groups, and preserve all old group IDs. Test output budget one, equal-priority ties by stable key and a partial input scan in which the only duplicate lies outside admitted input. Only admitted input supports a ranking claim.
* **Kind report.** Select the opt-in sibling gnd evolve preview --kind-report for EG3 and EG4. Off omits the report. Both report switches may be used together. Diff directly declared subtype pairs, including explicit redundant edges, reparenting and existing endpoints. For each relevant sample use an exact structural reference key before lexical normalization. Report source and coverage. Complete scans yield zero, exactly one or at least two distinct references. Only exactly one supports a name comparison. Use NFKC and casefold with Unicode alphanumeric tokenization, handling camel-case and acronym boundaries before casefold. Test equality after punctuation removal, weaker complete-token modifiers, and incidental substrings. BAO and Qϕ receive no inferred alias. Require all three named parallel-kind pairs to appear on applicable entity inputs and retain multiple alternatives. The comparison domain is added-to-pre-existing entities. Sibling additions remain outside that domain. All evidence is attributed to the observed model sample, without a claim of independent verification.
* **Budgets and substitution.** Specify finite shared counters for sample evidence, object comparisons and substitution search, charged before each operation. Exhaustion is public even when no witnesses were returned. Incomplete evidence cannot establish a singleton, a unique alternative or exhaustive absence. Use deterministic iteration of admitted IDs and normalized mapping tuples. EG4 visits surviving added facts with at least one mapped new entity player. Every introduced entity player that needs replacement must have an alternative. Each such ID has a single target per witness, several IDs may select one target, and other players stay fixed. Compare the complete substituted multiset, including repeats, to base signatures. An introduced value type remains fixed and therefore cannot match a signature that lacks its ID. Return all distinct mapping/existing-fact witnesses on complete search and mark partial results when a shared budget ends. Safe pruning may discard only branches that cannot equal an indexed multiset. These are structural candidates; the EG2 reading test belongs only to exact groups. EG4 tests include competing assignments, many-to-one substitution, partial upstream mappings and deterministic work counts.

The EG1 spec takes precedence on selection and escaping. The once-per-type dictionary ruling above supersedes repeating the array in every guideline role. Phase specs settle implementation-level limits and wire names before code. The accepted scope carries one completed plan panel, one independent review per phase and a separate light close panel.

## 12. Close reconciliation, December 1

The first paragraph records the historical draft state. The decisions in §11 and the approved phase specifications superseded it. The following refinements retain the original language above for provenance.

* The [EG1 record](../002-phase-EG1.md) resolves “eligible” against simultaneous inline, mixed and inherited type-wide constraints. A participating host binds the disclosure mode to the extraction case as well as the bundle.
* The [EG2 record](../003-phase-EG2.md) distinguishes a new pair from an existing pair whose ID merely changed. Frozen schema 1 and 2 readers retain their earlier field sets.
* The [EG3 record](../004-phase-EG3.md) distinguishes a scan with no observations from a scan with unresolved sample bindings. Numeric spelling variants use typed numeric identity. An explicit rename preserves sample provenance and direct-edge lineage. Diagnostics describe inline model samples.
* The [EG4 record](../005-phase-EG4.md) distinguishes a base fact from its current candidate identity. Scans charge for repeated witness text as well as mapping assignments and stop with deterministic partial evidence. The historical standalone export pin and owner-accepted managed lint findings have the dispositions in the phase records.
