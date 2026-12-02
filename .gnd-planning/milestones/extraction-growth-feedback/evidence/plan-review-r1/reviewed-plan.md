# Extraction and growth feedback for v0.6.7

Draft for owner review, 2026-12-01. Plan review has not run because the owner has not selected a panel. Baseline b3083a89 (v0.6.6). Completion requires evidence for all three musts. Each should has its own gate and needs an explicit disposition at close if deferred.

## 0. Binding design rules

Keep extraction faithful to the source. Keep review suggestions advisory. Use parsed readings, ordered roles and ModelIndex queries. Bound whole-model searches and report partial results using the existing budget contract. Preserve blind bundle compatibility, include provenance, old sidecars and prior kind reports. Keep credential-free fixtures runnable locally.

## 1. Scope, sources and authority

The owner's December 1 brief sets priorities. The prior extraction-and-growth-diagnostics milestone's plan §§11–12 and notes/close-delta.md describe the confirmed vocabulary, duplicate-reading checks and bounded round-level witnesses already shipped. EXP-006's corrected conclusion attributes the CoffeeBench-style subtypes to growth. The experimenter reports that eight of nine were flagged in their originating rounds. Treat this as evidence for returning reports to the grower. It is neither a new detection target nor evidence of a consolidation defect. The observations below come from the issue reporters. Acceptance uses independently constructed fixtures.

## 2. Proposed product behavior

Expose vocabulary at its actual review status and modality. Have extraction record the source claims it could not represent and identify the rows it fitted imperfectly. Give a consolidator evidence for comparing kinds and a grower evidence for revisiting a neglected seed kind. The host decides what to change.

## 3. Dependencies and artifact homes

GF1 owns extraction vocabulary rendering and its bundle tests. GF2 owns extraction sidecar, verify summary and the extraction-to-growth handoff. GF3 owns single-model consolidation candidates and seed-aware growth diagnostics. GF4 owns evolution preview and extraction verifier repairs. GF5 owns the packaged unattended-growth paragraph. GF1–GF4 can be specified independently. Coordinate changes to extraction verification between GF2 and GF4. GF5 follows GF2 and GF3. The GF2 handoff must work without GF5.

## 4. Obligations and phase gates

| Priority / phase | Source and baseline | Required demonstration |
|---|---|---|
| Must GF1 | #395 reproduction uses confirmed/alethic codes. The v0.6.6 extraction filter excludes the unattended cases. | An unattended fixture exposes proposed and advisory String enumerations with their respective labels when disclosure is selected. Exercise combined status/modality, confirmed strict and blind controls. |
| Must GF2 | #403 reports omitted dataset splits and ablation rows with dataset packed into measure text. | Extract one ordinary claim, leave one unplaced, and place one stretched row alongside an ordinary row of the same fact type. Record a closed unplaced list with source span, note and optional nearest fact type/reason, plus a fact-type marker identifying affected rows and why. Verify reports counts without failing for these annotations. Feed the evidence into a subsequent growth proposal and trace the new role or fact to the original passage. |
| Must GF3 | #402 reports 23 Framework/Method pairs, four Benchmark/Dataset pairs, and Work/ResearchPaper usage of 1/70. #372 addresses separate models. | In a single model, report ordered one-player substitution witnesses and rank by distinct templates. Duplicating one generic template must not inflate support. Separately identify seed versus grown origin, count distinct fact types using each, and explain plausible competition for the seed's declared role even with zero shared readings. Include a rare unrelated seed control. |
| Should GF4a | #401 four-type, unchanged candidate with one modify operation. | Return a documented ordinary no-change refusal in default preview, additive preview and kind-report mode. Cover multiple operations with zero net effect and a real modification. Preserve invalid-proposal refusal precedence. |
| Should GF4b | #404 copies header_template verbatim, then verifies using an absolute path. | Identical model digest verifies under relative and absolute spellings and for a byte-identical copy. A changed model at the original path fails. Retain independent header and bundle integrity checks. |
| Should GF5 | Owner brief item 6, corrected #396 and deferred #398. | One paragraph in the packaged unattended-growth procedure tells the host to return each round's reports to the grower, consolidate about every ten documents, and populate with gnd-extract. Check the reader can locate all three actions. |

## 5. Documentation and compatibility

GF1 updates the vocabulary contract alongside its flags. GF2 documents empty versus absent feedback, source anchoring, and the growth consumer in the extraction skill. GF3 documents the denominator, origin evidence and search limits beside each signal. GF4 documents the refusal and verifier identity rule. GF5 owns the short routing paragraph in src/gnd/skills/gnd-model-from-text/references/unattended-growth.md.

## 6. Risks and controls

GF2 records what an extractor observed. Counts cannot measure document recall. Test legacy sidecars with absent fields, stale row references, invalid spans, multiple affected rows and explicit empty observations. GF3 must distinguish a popular kind from evidence that it serves a seed kind's purpose. Require seed provenance or a supplied seed snapshot, show the basis for comparison, and mark unavailable evidence. Test shifted role position, distinct fixed players and generic predicates that admit unrelated kinds. Preserve work-limit reporting when search is incomplete.

## 7. Scope boundaries

Defer #398's skill redesign. Release tagging, package publication, and changes to merge authority require separate decisions.

## 8. Execution and review

Default auto=false. Review the plan using the owner-selected maintained panel and record the reviewed digest and owner gate. Each phase needs its concrete spec, owner decision, implementation, focused tests, independent diff and refactoring review, and phase record. Use topic PRs. Closure needs the project close review, evidence for the three musts and dispositions for all three shoulds.

## 9. Verification and consumers

GF1 runs the disclosure matrix through extract and verify. GF2 replays a sidecar through verification and an additive preview. GF3 runs candidates against a grown fixture and checks the grower's seed comparison independently of reading overlap. GF4 compares exit codes and documents the exact ordinary refusal code in its phase spec. GF5 checks the shipped skill reference against the working workflow. Record commands, fixture identities, expected/observed exits and any skipped checks in the owning phase. No live corpus rerun is required to test the contracts.

## 10. Decisions for owner review

The draft selects labelled disclosure for GF1 from the two options offered. GF2's exact sidecar schema and growth input, GF3's seed input and ranking criteria, and GF4a's public refusal code require concrete phase specs. The reported counts motivate the fixtures and do not set universal thresholds. No release or execution decision has been recorded.
