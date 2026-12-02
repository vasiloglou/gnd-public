# GR1 · Freeze the compatibility baseline

Status — awaiting owner review.

## Provenance

Derived from sections 2, 4, 5 and 9 of the [milestone plan](goal-based-skills-plan.md), issue 398's inventory, v0.6.5 and main at 48a6705606107cb9e826bff7dda1bd8209710087. This draft has no independent review opinion.

## Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan GR1 and issue inventory | All 22 legacy skills, including reference and maintainer entries | Baseline catalog and exact membership test |
| F2, F3, F5–F9, F12 | Distinguish old modes that call for different actions | Per-mode prompts and expected effects |
| Plan §§5, 9 | Helpers, schemas, scripts, docs URLs and anchors, installation surfaces | Installed path and rendered site inventories |
| Owner decision, 2026-12-01 | Continue supporting documented interfaces until retirement | Frozen compatibility fixture consumed by GR2–GR5 |

## Standing rules

Use trusted, versioned test data with the existing YAML and JSON readers. This phase introduces no runtime input reader, untrusted workload, refusal order or element-policy walk. The frozen fixture is the single baseline. Compare observed surfaces against both revisions and exercise missing-entry controls to establish that the comparator detects omissions.

## Goal

Capture the legacy behavior before changing any package entry. The focused pytest run exits 0 for the baseline and detects each deliberate inventory omission.

## Design

Reuse the inventory in tests/test_packaged_skills.py and the install.skill_lifecycle component returned by component searches for “packaged skills” and “installer”. Reuse release documentation build settings and actual generated heading IDs. Freeze observable public targets. Distinguish public guide bookmarks from internal build files.

Place compatibility fixtures in tests/fixtures/skill_migration/ and checks in tests/test_skill_migration.py. Record the baseline revision, skill name, invocation prompt, canonical destination and mode, expected artifact or decision, and prohibited side effect for each case. Store released helper paths with invocation or consumption examples and rendered documentation targets as page/fragment pairs. Resolve modes from user intent and existing inputs.

| Legacy skill (gnd- prefix) | Destination and behavior |
|---|---|
| authoring | formalize one document with source comparison |
| model-from-text | model for dialogue, MVP-fast and one-shot, ontology for unattended growth |
| consolidate | ontology for one-model review, merge for multiple sources including a union envelope |
| extract, render-doc | populate, forward extraction/verification or reverse rendering respectively |
| merge-sanity | merge in receipt-check mode |
| model-from-code, adopt | model for code recovery or GSD requirement mapping and validation |
| model-evolve | change an existing model under the selected policy |
| induce, judge-fact-types, model-multivalued | learn with the corresponding label, evidence or shape operation |
| new-project, codegen, conformance | build at scaffold, generate or check only |
| solve | gnd for route selection, build for the software station walk |
| dev-session | experiment at the requested session operation |
| review-panel, review-panel-light | review with original command and effort |
| export, orm-core | retain export operations and format-reference lookup |
| update-review-panel | repository maintainer route with legacy helper compatibility |

## Decisions

D1 (owner, 2026-12-01). Preserve legacy names and documented paths until explicit retirement. D2 (pending). Accept the frozen-interface approach and the first-phase scope in this spec. GR1 inventories and tests the baseline. Later phases supply migrated implementations.

## Tests

Run uv run pytest -q tests/test_skill_migration.py tests/test_packaged_skills.py. Require the pinned name set and every listed mode, including a union envelope at a single path. Compare manifests and documented targets against independent sources. For each missing name, mode, helper and fragment, deliberately remove one entry from a temporary candidate and assert the comparator identifies the exact omission. Preserve the released baseline fixtures when adding candidate checks in later phases.

## Out of scope

Renaming, redirect creation, installer changes and public page edits belong to GR2–GR5.

## Size

Estimated 100–180 lines of test code plus data proportional to the discovered public paths and prompts. Record measured sizes at close.

## Approval instrument

The owner gates this spec as prose after milestone plan review. The inventory records actual public interfaces before any migration edit.
