# GF1 · Vocabulary disclosure in unattended extraction

Owner-decided (2026-12-01).

## Provenance

December 1, 2026. The owner approved milestone revision 2, SHA-256 `a6bcadd9292494ea5fd408abde7b97ea684f191d17e2f0d8d82905b54a85dbad`. The [plan gate](../001-plan-gate.md) records that decision. The light panel read the earlier milestone plan. This phase spec is presented for its first owner decision. The compatibility baseline is v0.6.6, commit b3083a89.

## Obligations

| Source | Required result | Discharge |
|---|---|---|
| Owner item 1, #395, plan §§2–4 | Show the vocabulary a valid unattended model actually carries. Preserve status and modality. | T1, including proposed/deontic together |
| Prior EG1 close delta, plan §§0 and 4 | Preserve confirmed intersections, included declarations and exact source literals. | T2 and T4 |
| Plan §§0, 4 and 9 | Compare default blind bytes, digests and exits to the tagged baseline. Keep the checker verdict independent of disclosure. | T3 and T4 |
| Plan §§3 and 5 | Document the selection beside the extraction flag and retain the contract for GF5's later routing paragraph. | Documentation and impact checks |
| Plan §§7–10 | Record focused gate results for this must. A skipped demonstration blocks closure. | Verification ledger |

## Standing rules and component reuse

The component index searches for “extraction” and “vocabulary” identify subsystem.extract and cli.extract_command. The existing CLI flag, indexed prose writers, rendering helper and ModelIndex query surface cover the feature. Use ModelIndex.iter_constraints_shared() over the resolved model. Its first tuple element is the positional reference even when a constraint lacks an ID. Keep the truthy primitive resolver, the existing included-model loader and the strict-list intersection helper. Read shared rows without mutation. Serialize values with the repository's JSON conventions and exercise quoted and multiline values. GF1 has no pair search, seed analysis or historical kind-report branch.

## Goal

On a valid unattended root, assisted extraction exits 0 and shows the directly declared proposed/deontic String codes with both labels. A document literal survives extraction even when it violates a confirmed list. The checker delivers the baseline verdict for identical rows in either mode.

## Design

Retain `string_code_lists(model: Model) -> dict[str, tuple[str, ...]]` in src/gnd/extract/guidelines.py as the existing confirmed/alethic view. Add a read-only `labelled_code_lines(model: Model) -> tuple[str, ...]` there. Walk root and fact-local constraints in the resolved model. Select type-wide value constraints targeting a value object whose effective primitive is String and whose nonempty allowed list contains only strings. Use the validated declaration's status and modality. Admit proposed/deontic, proposed/alethic and confirmed/deontic. The existing helper owns confirmed/alethic behavior, including mixed-list narrowing and inherited restrictions.

Show each selected declaration on its own line under its declared target. Sort by target, then constraint ID or positional reference, with positional reference as tie-breaker. Use the explicit ID when present and identify a positional reference as a location when absent. Sort distinct codes by their exact strings. Encode targets, identifiers, locations and code strings with JSON escaping. Examples:

    String vocabulary for "polarity" (constraint "known_polarities", status proposed, modality deontic): ["asserted", "negated"]
    String vocabulary for "polarity" (location "constraints[0]", status proposed, modality deontic): ["asserted", "negated"]

Use the actual positional reference returned by ModelIndex. The two declarations in a conflict stay visible independently. A declaration on a supertype is displayed under that supertype. Advisory labels never enter the strict intersection or become enum constraints in the population schema.

Extend the existing code_dictionary and render_guidelines functions with an optional keyword-only `labelled_lines: tuple[str, ...] = ()`. In src/gnd/extract/service.py compute the lines once inside the existing --value-lists branch. Supply them to the verbalization and, when requested, the guidelines. Preserve their common dictionary rendering. The artifact index already hashes each emitted prose file. Its model digest binds the model bytes, and the projection digest distinguishes disclosure modes. A change confined to advisory codes changes the model and disclosed prose digests. It need not change the projection digest within a mode.

The normative documentation home is src/gnd/skills/gnd-extract/references/extraction-contract.md, in the value-list section. Align the selection guidance in the packaged SKILL.md and check the CLI help for claims that restrict the flag to confirmed lists. The default, flag spelling and sidecar format stay compatible with v0.6.6.

## Decisions

| ID | State | Ruling or proposal |
|---|---|---|
| D1 | Approved at plan gate | Labelled opt-in disclosure is owner priority 1. |
| D2 | Owner approved (2026-12-01) | One line per declaration carries its target, ID or positional reference, status, modality and exact code strings. This preserves attribution for conflicting declarations and supports valid models with unnamed constraints. |

## Tests and verification ledger

Extend tests/test_extract_value_lists.py and reuse its bundle, sidecar and verifier helpers.

| Gate | Fixture and expected outcome |
|---|---|
| T1 · Labels | Validate an authored unattended root containing a source-grounded proposed/deontic list, then extract with --value-lists, with and without --guidelines. Both commands exit 0. Each indexed prose surface present has exactly one expected line per declaration. Separately exercise proposed/alethic and confirmed/deontic using legal source/mode combinations or a reviewed pinned include. Include conflicting declarations, absent ID, fact-local scope, escaped newline, duplicate codes and case distinctions. |
| T2 · Eligibility | On the pre-existing strict-only fixture compare disclosed output with v0.6.6. Overlap, empty intersection, mixed-list narrowing and subtype intersection retain baseline results. A conflicting advisory declaration leaves the strict line intact. Role-scoped, numeric, range and mixed lists produce no labelled line. Repeat extraction for deterministic bytes. Valid extracts exit 0. |
| T3 · Blind compatibility and integrity | Freeze blind index and artifact bytes from b3083a89 with the same relative model spelling, fixture bytes and options, with and without guidelines. Assert byte and digest equality and extract exit 0. Select disclosure explicitly as a positive control. Change one advisory code and assert the disclosed prose digest changes. A disclosed sidecar presented to blind fidelity still refuses with exit 3. |
| T4 · Verification | Exercise in-list and out-of-list rows on the existing confirmed fixture and on the new labelled model. Give each run the correct sidecar. Compare checker verdict, diagnostics and literal rows across modes, accounting separately for mode provenance. The baseline confirmed fixture gives exit 0 for asserted and exit 1 for positive in both modes. Mismatched disclosure gives exit 3. For the new fixture compare with its own v0.6.6 checker results. |

During preparation the existing confirmed-fixture verifier test was replayed on b3083a89 and produced the T4 exits above. The phase's new assertions remain prospective. At implementation run the focused test file and uv run python scripts/test_affected.py. Record commands, base identity, observed exits, changed artifact hashes, and any omitted check. Inspect CLI help pins if wording changes and update the component index for affected runtime homes. The integration workflow owns the default full suite.

## Out of scope

GF2 owns sidecar feedback; GF5 owns unattended-growth routing. GF1 does not add an authoring or confirmation route.

## Size

Estimated 45–90 production lines, 60–120 test lines, and localized extraction documentation.

## Approval instrument

Approved instrument (2026-12-01): this prose and its T1–T4 expected outcomes. The phase extends indexed guidance within an existing bundle format. The owner may amend D2 or request fixture-first review. The process-phase owner gate precedes implementation.

## Owner ruling

On December 1, 2026 the owner approved the prose spec at afac72416c7af4793e9d9e2bd6de886af039376ebe51c1a9035a4e483d07e246 in commit b89afca1. The owner wrote, “I approve GF1 as specified, including the per-declaration format and tests T1–T4. Record the approval and proceed with GF1 implementation, verification, and review.”
