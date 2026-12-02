# GF5 · Routing feedback in unattended growth

Prepared against revision 2 and GF3 implementation 275ed6b8. GF1 and GF2 are complete. GF5 execution depends on GF3 completion. The packaged reference and public example commands already exist, so this phase needs one paragraph edit and a walkthrough.

## Proposed paragraph

After each round, pass the shape and kind reports from `gnd evolve preview --shape-report --kind-report` back to the grower before it drafts the next proposal. The host sets the consolidation interval. Review the whole model about every ten documents, or sooner if the shape report flags several fact types with the same role players or the entity type count exceeds the fact type count. After consolidation, use `gnd-extract` to populate the consolidated model from the source documents. Select `--value-lists` when the extractor should see labelled vocabulary.

## Acceptance

1. Replace the opening paragraph under “The consolidation round” in the packaged unattended-growth reference. Read that paragraph on its own and identify both reports, the recipient and timing, the host's cadence and earlier triggers, and the extraction step.
2. Walk the route using the GF3 seed/replay and distinct-template fixtures, the GF1 disclosure fixture, and the GF2 verified-feedback-to-growth fixture. Record the actual report fields, consolidation decision point, extraction bundle and sidecar consumed by the following proposal. The host chooses whether to act on a suggestion.
3. Verify packaged skill and disclosure docs tests and inspect the packaged source diff for scope. The separate workflow restructuring in #398 remains deferred.

Prepared under the milestone's auto delegation. Recheck the paragraph against GF3's independently reviewed interface before execution.

## Fixture walkthrough before execution

At the next proposal, the grower can inspect the pinned seed comparison in the kind report. The GF3 fixture reports one distinct fact for the seed kind and four for its grown counterpart. At consolidation the candidate lists its matching fact pairs and role slots; repeating a reading leaves its distinct-template count unchanged. At extraction the GF1 fixture exercises vocabulary disclosure. The GF2 fixture verifies `extracted.population.json` with `extracted.population.extraction.json` and traces the unplaced claim and stretched row to distinct operations. Withholding either observation removes its corresponding addition. These are separate small fixtures covering the handoffs. The ten-document interval is a host decision.

Preparation check: the seed/replay, distinct-template, unattended disclosure, and independent-additions cases plus packaged-skills and disclosure-doc tests passed (73 tests). Repeat the packaged-reference check after the paragraph is applied.

## Delegated approval

Delegated approval (auto=true), December 1, 2026, under the named milestone invocation. Approved the paragraph and three acceptance checks over SHA-256 02126c53a14022e42e24174472265b97a88bc9296dec93b6f2d733ac091cf2cf. GF3's repair preserved both preview options and the two report fields. A combined seeded preview returned shape_matches and kind_report in the same result. Use the existing host-controlled cadence, a single documentation edit and one focused Claude Opus review under the owner's explicit scope.

## Amendment to the delegated ruling

Delegated approval (auto=true), December 1, 2026. The original last sentence is preserved above. Approve its replacement in commit 8ded3a4b, “When the extractor should see labelled vocabulary, build its bundle with `gnd extract MODEL --out DIR --value-lists`.” The reference guard rejected the bare option and accepts the complete invocation. The accepted shipped paragraph has SHA-256 6abc49e85285a49c8f496f85de5f19024e25ccbe27f88bedf9dc59143d5e9749 (UTF-8 paragraph text without its trailing newline). Approve three removal-sensitive documentation cases and retention of the actual disclosure-mode verify inputs. These changes implement the existing acceptance checks under the same budget and scope.
