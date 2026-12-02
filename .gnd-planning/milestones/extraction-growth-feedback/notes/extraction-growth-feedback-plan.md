# Extraction and growth feedback for v0.6.7

Revision 2, awaiting owner approval, 2026-12-01. The light panel reviewed [revision 1](../evidence/plan-review-r1/reviewed-plan.md), SHA-256 e4b35c7a9790162c6c1cd4a26818b24311179d42402068a8196fbe496b615474. Its [finalized report](plan-review-r1.md) applies to those bytes. Revision 2 incorporates the findings. Baseline b3083a89 (v0.6.6). Completion requires evidence for all three musts. Each should has its own gate and needs an explicit disposition at close if deferred.

## 0. Binding design rules

Keep extraction faithful to the source. Keep review suggestions advisory. Use parsed readings, ordered roles and ModelIndex queries. Bound whole-model searches and report partial results using the existing budget contract. Preserve blind bundle compatibility, include provenance, old sidecars and prior kind reports. Keep credential-free fixtures runnable locally.

## 1. Scope, sources and authority

The owner's December 1 brief sets priorities. The prior extraction-and-growth-diagnostics milestone's plan §§11–12 and notes/close-delta.md describe the confirmed vocabulary, duplicate-reading checks and bounded round-level witnesses already shipped. The experimenter's [correction on #396](https://github.com/vasiloglou/gnd-public/issues/396) and reported update to EXP-006's conclusions attribute the CoffeeBench-style subtypes to growth. The experimenter reports that eight of nine were flagged in their originating rounds. Treat this as evidence for returning reports to the grower. It is neither a new detection target nor evidence of a consolidation defect. The observations below come from the issue reporters. Acceptance uses independently constructed fixtures.

## 2. Proposed product behavior

Expose vocabulary at its actual review status and modality. Have extraction record the source claims it could not represent and identify the rows it fitted imperfectly. Give a consolidator evidence for comparing kinds and a grower evidence for revisiting a neglected seed kind. The host decides what to change.

## 3. Dependencies and artifact homes

GF1 owns extraction vocabulary rendering and its bundle tests. GF2 owns extraction sidecar, verify summary and the extraction-to-growth handoff. GF3 owns single-model consolidation candidates and seed-aware growth diagnostics. GF4 owns evolution preview and extraction verifier repairs. GF5 owns the packaged unattended-growth paragraph. GF1–GF4 can be specified independently. Land GF2 before GF4b. GF2 owns the sidecar reader and verifier feedback fixtures. GF4b owns bundle identity and must replay those fixtures. GF4a is independent. GF3 takes the grown model and seed evidence as inputs and requires no extraction sidecar. GF5 follows GF1–GF3. The GF2 handoff must work without GF5.

## 4. Obligations and phase gates

| Priority / phase | Source and baseline | Required demonstration |
|---|---|---|
| 1. Must GF1 | #395 reproduction uses confirmed/alethic codes. The v0.6.6 extraction filter excludes the unattended cases. | An unattended fixture exposes proposed and advisory String enumerations with their respective labels when disclosure is selected. Exercise combined status/modality, confirmed strict and blind controls. |
| 2. Must GF2 | #403 reports omitted dataset splits and ablation rows with dataset packed into measure text. | Extract one ordinary claim, leave one unplaced, and place one stretched row alongside an ordinary row of the same fact type. Record a closed unplaced list with source span, note and optional nearest fact type/reason, plus a fact-type marker identifying affected rows and why. Verify reports counts without failing for these annotations. Feed the evidence into a subsequent growth proposal and trace the new role or fact to the original passage. |
| 3. Must GF3 | #402 reports 23 Framework/Method pairs, four Benchmark/Dataset pairs, and Work/ResearchPaper usage of 1/70. #372 addresses separate models. | In a single model, report ordered one-player substitution witnesses and rank by distinct templates. Duplicating one generic template must not inflate support. Separately identify seed versus grown origin, count distinct fact types using each, and explain plausible competition for the seed's declared role even with zero shared readings. Include a rare unrelated seed control. |
| 4. Should GF4a | #401 four-type, unchanged candidate with one modify operation. | Return a documented ordinary no-change refusal in default preview, additive preview and kind-report mode. Cover multiple operations with zero net effect and a real modification. Preserve invalid-proposal refusal precedence. |
| 5. Should GF4b | #404 copies header_template verbatim, then verifies using an absolute path. | Identical model digest verifies under relative and absolute spellings and for a byte-identical copy. A changed model at the original path fails. Retain independent header and bundle integrity checks. |
| 6. Should GF5 | Owner brief item 6, corrected #396 and deferred #398. | One paragraph in the packaged unattended-growth procedure tells the host to return each round's reports to the grower, consolidate about every ten documents, and populate with gnd-extract. Check the reader can locate all three actions. |

### Acceptance fixtures

**GF1 · Vocabulary.** With disclosure off (the default), compare pre-existing blind bundle bytes, digests and exits against v0.6.6 for the same path and options. With `--value-lists`, show proposed/deontic vocabulary in the indexed prose with both labels. Keep the existing confirmed/alethic intersection. Labels belong to the vocabulary guidance. Emit the literal supported by the source, including an out-of-list literal. For identical rows the checker verdict and diagnostics must agree between the two modes. Compare mode-specific provenance separately.

**GF2 · Feedback to growth.** The phase owns a document, a frozen expected inventory of its claims, an extracted population and its sidecar. Include ordinary and stretched rows of the same fact type, and at least two unplaced claims. Compare the recorded unplaced identities with the expected set. Deleting one must fail the fixture comparison. For each stretched row, bind the fact type, affected row and original passage. Restrict exhaustiveness claims to this fixture.

The host reads the verified sidecar and source document to prepare one additive preview with two identifiable proposals. One new fact type represents a previously unplaced claim. A second, more expressive fact type gives the stretched row's packed value its own role. Trace each to its own source span and the second to its original row. Replay the handoff with each observation independently withheld. Only its corresponding proposal should disappear. Use the original document with additive preview's sample-document input where sample evidence is required. This route requires neither rewriting an old row nor teaching preview to parse a sidecar.

Valid observations leave the verifier verdict unchanged and produce separate counts for unplaced claims and affected rows. A named v0.6.6 sidecar with absent feedback still verifies and reports collection status as unknown. Explicit empty feedback reports zero. Exercise malformed entries, unknown keys, stale or missing row references, out-of-bounds spans and a changed source or population. Require an ordinary verification failure with a diagnostic locating the offending input. Preserve existing digest checks on population, model, projection and document. They bind the referenced inputs. They do not authenticate the extractor's judgment. The phase spec must pin the versioned wire shape, reference semantics and diagnostic codes before coding.

**GF3 · Two independent reports.** For consolidation, match parsed readings by ordered role occurrence. Replace only the compared player at the differing position. Hold literal text, arity and other player bindings fixed. Count distinct resulting templates per unordered kind pair across the single model. Additional fact types with distinct IDs but the same template add no support. In the fixture, a pair supported by two distinct templates outranks a pair supported by one even after duplicating the latter ten times. Fix tie order and normalization in the spec. Include a shifted position and a different fixed player as negative controls.

For seed reuse, the fixture author supplies the original seed and its digest alongside the grown model, preserving seed IDs and the declared purpose of each seed kind. GF3 owns validating the seed input, identifying additions and counting distinct fact types containing each kind. Require evidence relating the grown kind to the declared purpose, such as matching independently stated reference semantics in seed and grown declarations. Counts alone cannot establish a match. Before implementation the spec must name the evidence fields, deterministic comparison rule and fixture expectations. On a complete scan, a rarely used seed and a grown kind with that same purpose must appear together, with counts and citations, even with zero substitution witnesses. A rare unrelated seed and a merely popular unrelated grown kind must yield no displacement suggestion. A grown/grown substitution pair has witnesses and no seed-use finding. Missing seed provenance must yield an explicit unavailable state while still permitting substitution discovery. The positive seed gate requires available evidence.

Force exhaustion using a deliberately small consolidation budget. Require exit 19, the existing partial-result reason and work counters, deterministic ordering of the witnesses returned, and no decision from an incomplete scan. Mark any unfinished diagnostic incomplete or unavailable. Repeat with sufficient budget and require exit 0 and the full expected witnesses.

**GF4a · No-change refusal.** Capture exit and diagnostic on v0.6.6 and the revision for the four-type case in all three modes and a legal zero-net proposal. The reported baseline is an internal error (70) constructing an empty blast-radius report. Require a stable no-change reason, an ordinary nonzero refusal and no successful preview. A real edit still previews. An invalid proposal must keep its original refusal. Publish the before/after contract for scripted callers. A distinct reason suffices if the existing validation exit band is reused.

**GF4b · Model identity.** Verify the same copied header with relative, absolute and equivalent safe path spellings, including a byte-identical copy. Exercise a renamed copy to catch bundle lookup that depends on the caller's filename. If several indexes could identify the bundle, require deterministic unambiguous selection or an ordinary ambiguity refusal. Preserve the original recorded path as provenance. Compare the caller's model digest and include snapshot to the bundle. Check the population header against its recorded path and independently derived source, covers and model ID. Reject changed bytes at either path, a rewritten header, altered included bytes and a bundle entry escaping its root. Exercise symlink spellings within the existing filesystem policy. Preserve safe-path refusals wherever that policy applies.

**GF5 · Routing paragraph.** Edit the existing cadence passage in the packaged reference. Return each round's shape and kind reports to the grower before the next proposal, consolidate about every ten documents or sooner under the existing triggers, and populate the consolidated model with gnd-extract, selecting labelled disclosure when desired. The host controls the interval. Inspect the packaged reference and walk the paragraph against the GF1–GF3 fixtures. Record the reference location, the report handed back, the consolidation point and the extraction artifact. Omission of any of the three actions fails the documentation check. Repository acceptance uses the packaged source. Distribution remains a separate release decision.

## 5. Documentation and compatibility

GF1 updates the vocabulary contract alongside its flags. GF2 documents empty versus absent feedback, source anchoring, and the growth consumer in the extraction skill. GF3 documents the denominator, origin evidence and search limits beside each signal. GF4 documents the refusal and verifier identity rule. GF5 owns the short routing paragraph in src/gnd/skills/gnd-model-from-text/references/unattended-growth.md.

## 6. Risks and controls

GF2 records what an extractor observed. Counts cannot measure document recall. Test legacy sidecars with absent fields, stale row references, invalid spans, multiple affected rows and explicit empty observations. GF3 must distinguish a popular kind from evidence that it serves a seed kind's purpose. Require seed provenance or a supplied seed snapshot, show the basis for comparison, and mark unavailable evidence. Test shifted role position, distinct fixed players and generic predicates that admit unrelated kinds. Preserve work-limit reporting when search is incomplete.

## 7. Scope boundaries

GF5 covers only the existing unattended-growth paragraph. Defer #398's skill restructuring, automatic routing and migration. Release tagging, package publication, and changes to merge authority require separate decisions.

## 8. Execution and review

Default auto=false. Review the plan using the owner-selected maintained panel and record the owner decision and exact accepted digest in milestone-local 001-plan-gate.md only after the owner rules. Round 1 evidence lives under evidence/plan-review-r1/ and its report under notes/plan-review-r1.md. Each phase needs its concrete spec, owner decision, implementation, focused tests, independent diff and refactoring review, and phase record. Use topic PRs. Closure needs the project close review, evidence for the three musts and dispositions for all three shoulds.

## 9. Verification and consumers

GF1 runs the disclosure matrix through extract and verify. GF2 replays a sidecar through verification and an additive preview. GF3 runs candidates against a grown fixture and checks the grower's seed comparison independently of reading overlap. GF4 compares exit codes and documents the exact ordinary refusal code in its phase spec. GF5 checks the shipped skill reference against the working workflow. Record commands, fixture identities, expected/observed exits and any skipped checks in the owning phase. A skipped must demonstration blocks closure. Each skipped should demonstration requires an explicit owner disposition with its reason and residual impact. No live corpus rerun is required to test the contracts.

## 10. Decisions for owner review

The draft selects labelled disclosure for GF1 from the two options offered. GF2's exact sidecar representation, GF3's seed validation, purpose comparison and tie-breaking, and GF4a's public refusal code require concrete phase specs. The reported counts motivate the fixtures and do not set universal thresholds. No release or execution decision has been recorded.
