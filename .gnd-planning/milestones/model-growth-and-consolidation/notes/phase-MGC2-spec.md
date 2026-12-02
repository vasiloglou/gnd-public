# MGC2 — Explicit shared entity display names

Implementable once MGC1 is recorded and this spec receives the delegated gate.

## Provenance

The [plan](model-growth-and-consolidation-plan.md), sections 2, 4, 5, 9 and 11, assigns issue #394 and recovery to this phase. The plan review covered the earlier plan bytes. This spec is the implementation instrument.

## Obligations

| ID | Contract and discharge |
|---|---|
| N1 | Choose one display label for an accepted group of entities. Write it once on the destination declaration. Inspect carried templates, global rendering and source-scoped published readings in both input orders. |
| N2 | Preserve the allocated ID, provenance, source definitions, occurrence and role maps. Compare two valid labels and the original source-only views. Retain previous description and seed checks. |
| N3 | A different frozen label changes approval. Missing, invalid and unauthorized labels refuse without creating a destination. The ordinary structural and identity checks continue to run. |
| N4 | At the integration gate recover a real v2 unequal-name installation produced with the parent implementation, compare its complete tree before/after, and check tampering. For an unfinished legacy intent, require new preview and approval before installing a newly named result. |

## Standing rules

The bounded publication choice reader validates v3 entries over arbitrary JSON before member lookup. Check labels in one linear pass bounded by the existing input cap, and keep the existing bounded candidate scan. Exercise scale on the added label-validation path. Preserve the existing refusal sequence through accepted nomination and structural validation for the missing-name diagnostic. All entity groups share one name decision in Destination. Source and merged readers consume that single destination declaration. The cross-model publication reference is the normative operator guide. Use byte and projection comparisons to settle identity and recovery questions.

## Goal

A successful reviewed publication displays the chosen neutral entity label in both sources' published readings. A fresh unnamed unequal-entity preview exits 3 with an actionable group diagnostic. Installed recovery still exits 0 after validating every byte.

## Design and reuse

Use version 3 in the existing `--publication-choices` document. Keep the v2 top-level fields. Change each `equivalent_types` entry in v3 to an object, e.g. `{"members":["alias-a","alias-b"],"display_name":"Language Model"}`. The members field is required. Omitting display_name requests the legacy default, allowed for entities only when their effective source names match. Scalars admit members alone. V1 and v2 keep their historical syntax. Scope is the exact member set and current subject, through the existing nomination/ledger checks. Each choice remains inside the signed approval payload. Explicit null, non-string, blank, outer whitespace, non-printable characters, braces and colon refuse as unrepresentable chosen labels. Interior spaces, punctuation outside the reading delimiters, and printable Unicode are supported.

`src/gnd/evolve/publication.py`: adapt `_approval_choices(path, subject)` and `_type_equivalences(report, choices)`. Parse v3 entries by version and validate closed keys with the existing loader. Keep raw choices intact in the approval subject and reviewed proposal. Normalize only for group lookup. Attach the chosen display name to a local copy of the matched report group; never mutate the review report.

`src/gnd/evolve/publication_model.py`: in `Destination._merge_equivalent(self, group)`, resolve the entity display name after existing source scope and structural checks. Preserve target ID allocation from member aliases. Equal display names on distinct IDs retain the model's existing positional role binding. The finding for identically verbalized facts stays advisory. Existing merge description logic stays in force.

Use `test_authored_model_acceptance.py` for the actual LlmBackend/LanguageModel public analogue and both input orders. Migrate test inputs that explicitly choose unequal entity groups. Preserve archived receipts and compare all matching historical files for a choice that explicitly selects the former label. Update the publication component and the cross-model inputs reference.

## Decisions

D1 adopts the versioned member object. Existing version 2 groups with distinct entity names need a fresh choice. D2 treats the display name solely as presentation. A reviewer may choose one original label explicitly. D3 leaves already installed recovery receipt-bound. A stale intent for an absent output cannot install changed bytes through recovery.

## Tests

1. Public roots in forward and reversed order. Inspect merged model, both published source views, original names, stable IDs, template roles and rows. Compare approvals and audit aliases under two choices.
2. Reject missing/unrepresentable labels, unknown fields, unaccepted or partial groups and a label on a scalar. Include unrelated same-name type and historical no-choice scalar and same-name entity controls. Exercise malformed entries without tracebacks.
3. Change only a label between preview and approval. Require exit 3 and no destination. Reuse the existing route, staged intent, atomic install and recovery tests. Rerun the pre-change installed analogue and tamper control. Compare retained inventory and recovered identity.
4. Run affected public/model acceptance tests, affected-test selector, structure guards, component check and whole-tree Ruff. Report baseline failures separately.

## Scope and estimated size

Publication choices, destination naming, associated tests and operator guide. Estimated 40–80 source and 80–160 test lines. Automatic synonym invention, scalar renaming and historical corpus replays stay outside this phase.

## Approval instrument

This prose, the public authored-root fixtures and the captured pre-change v2 integration installation. Claude will independently review the implementation diff. The close panel reads the plan, measured results and delta.

### Implementability sweep and ruling, December 1

Component searches for “destination preview” and “render attributed source definitions” both resolved evolve.consolidation and its publication checks. The public analogue already contains the two names from #394. A pre-change process at ed7adf10 produced one complete v2 installation and a second v2 intent interrupted before rename. Both are available for cross-version checks. Plan decision 2 and this spec's D1–D3 receive **delegated approval (auto=true)** under the owner's December 1 milestone instruction. Budget covers the focused phase gate and bounded Claude review. Plan and close use the selected light panel.

### Delegated amendment after phase review, December 1

Retain the original N2 decision permitting distinct IDs with the same display name. Add an approval-bound advisory listing the conflicting target IDs when a selected display name exactly matches another destination type. Preserve the author's exact Unicode spelling. N4 also covers an idempotent repeat of publish on an already installed v2 receipt. Permit historical label selection only to reconstruct the exact installed legacy approval after full receipt verification. Fresh and uninstalled destinations still require the v3 choice. An indirect constraint regression must supply the display name so the mapped-dependency test reaches its original check. These repairs are approved under the same scoped delegation and test budget.
