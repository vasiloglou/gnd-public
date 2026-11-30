# Single-document authoring walkthrough

The installed guide and independent reviewer prompt were built with GND 0.6.0. In an empty project the wheel installed 76 resources per runtime and doctor reported them current. The skill uses a fresh model per document. Cross-document growth remains a separate selection.

For an unattended example, use [the uncued author output](repair/author/model.json) with its source and population. From that directory run `gnd validate model.json --document source.txt --require-documents` and `gnd check model.json population.json --format json`. The historical walkthrough and roster compression fixtures below use one-shot mode. They document the measured experiments and predate the final guide's explicit human-review requirement for that mode. The installation hashes in verification/install-proof.json describe the original ST2 wheel. The milestone close record verifies the wheel built from the revised guides.

## From a passage to a decision

The source says a proof qualifies for the display queue when it has a legibility pass and a color pass. Juniper has both, while Elm has only the first. The author wrote a derived predicate joining the two observations on the same proof. The official row identifies Juniper as qualifying through both passes. The reviewer checked that against W1 and W2. Queue membership itself is never asserted. Withdrawing Juniper’s color pass made its old claim fail at checker exit 1; removing the claim gave exit 0. Incorrectly adding Elm failed, and withdrawing coverage of the computed result gave exit 4.

For the measurements the author kept proof, press, stock finish, margin edge, numerical value and millimeters. The gloss top margin is 10 mm. The source supplies no gloss bottom measurement. The evening reader’s comparison of the two captions remains attributed. The independent grader recovered every keyed passage (W1–W4) from the ledger and rendered program.

## Reproduction

The offline token measurement script requires Python with `tiktoken` and the `o200k_base` encoding. Live reader replay requires an authenticated Codex CLI with access to the configured model (`gpt-6.2-sol` in the saved run) and a GND executable. These tools belong to the experiment environment.

Use the exact wheel built from the candidate skill sources, or build it with `uv build --wheel` and install it into a fresh environment. In a new directory run `gnd install --project` and `gnd doctor --project`. The original wheel digest and the byte hashes of both installed skill trees are in verification/install-proof.json. In the walkthrough directory run:

    gnd validate model.json
    gnd check model.json population.json --format json
    gnd verbalize model model.json
    gnd verbalize population model.json population.json --format jsonl

Compare the last two outputs with schema.txt and rows.jsonl. Token counts use o200k_base on the separate complete UTF-8 outputs. The accepted spec defines each pass criterion. The trial grades identify the grader's additional flags independently of each pass decision.

The synthetic evidence archive contains the steward's sealed sources, key, seed, generator, originals and both official renderings for every packet. It also contains exact reader inputs, responses and usage receipts, the candidate versions, and the grading-key liveness controls. To reconstruct a trial, use the seed order in seal/provenance.json, the installed review.md, and only that packet's source.txt, schema.txt and rows.jsonl with the original read_packet.py from commit 137ee025. The repaired host renders a fresh packet directly from its case directory. New live sessions consume account usage and may give different answers. Replaying the stored outputs requires no model calls. Cross-check each response with grading/id-map.json, trial-grades.json, and the frozen key. The safe/unsafe ST1 fixtures remain in the sibling corpus directory.

## Result of the frozen run

All ten reader trials passed their prespecified item. Both faithful trials raised zero false contradictions. The grader recorded additional non-keyed flags in all ten responses, including primitive-type declarations and intake-desk attribution. This is a result about detection on one synthetic source family. The grader accepted its accurate control and rejected the missed contradiction and false accusation.

The walkthrough already used one measurement relation for all three margins. The compressor preserved its five fact types, all named bindings, proof behavior and nine population rows. It shortened two readings. Full schema tokens fell from 1,573 to 1,561 and row tokens from 385 to 381. The post-compression reader recovered all four passages and found no domain contradiction. Both walkthrough readers noted a misleading repeated-role metadata annotation. The explicit stock roles and the resulting comparison are correct.

**ST2 remains open at T5.** For the separate venue experiment the smaller supertype schema saves 97 tokens and the complete, near-miss and partial checker results match. The deliberately lifted obligation fails on Elm, Ash and Rue. Both fresh source readers independently found an inherited grounding error. The source says what rostered posters must do; it does not establish who is rostered. Five roster assertions lack source support. The visible material also loses explicitly negative information, including Elm's lack of an invitation. The compact version renders “Submission” where the baseline venue row rendered “Note”, making the subtype distinction harder to recover. Thus the structural control has no favorable source comparison. Its original receipt is an ST1 synthetic test fixture, not an independent opinion. The before/after reader calls are diagnostic; no structurally rewritten fixture is adopted. Addressing this requires a source-grounded baseline, a fresh favorable baseline comparison, then a separately checked and reviewed structural rewrite. ST1's historical fixture and sealed ST2 scores stay on their original bytes.

The independent diff review verified the stored scores and found limits on what they establish. The walkthrough author received extra mode and coverage instructions. The live reader runner did not enforce the stale or empty rendering checks exercised by the fixture suite. The grader controls only partly tested classification by meaning. See the [open phase record](../004-phase-ST2.md) and [review dispositions](../notes/reviews/phase-ST2-r1/FINDINGS.md).

See the [review repairs and corrected roster replay](repair/README.md) for the subsequent run.
