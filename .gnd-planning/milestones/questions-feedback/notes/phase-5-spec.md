# Phase 5 · Accepted populations

Delegated approval (auto=true) · December 15, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `b4ae3cc54f2555f708b7dbee1ceae262d81da24b`. The [intake](auto-intake.md) authorizes the controller and manual commit checks. The owner switched phase review to Gemini via agy in [006](../006-phase-4.md). No spec panel or prior implementation verdict covers these bytes.


[U6](../../ontology-from-questions/notes/phase-U6-spec.md) O3–6, O8 and O11, OQ3d and OQ4a, r3 P5 and [Phase 4](../006-phase-4.md). The ledger and answer key remain independent.

## 3. Obligations and controls

| Source | Expected evidence |
|---|---|
| T1 · O3–4 | Run separately on the clean population and a copy with the ledger's three incomplete observations. Inputs remain byte-identical. Both views retain the same 38 observations. Only C-X1, C-X2, C-X3 are excluded for missing measure, period and scope respectively. Report type, counts and reasons. |
| T2 · D6 | Exercise both mandatory families, confirmed modalities, unconfirmed and unrelated constraints, subtypes, rosters, reused identifiers, multiple roles, includes, fixed references and an unrelated shipped staffing or approvals model. Covered empty with a subject must expose the missing requirement. Uncovered or inconclusive evidence yields unknown and withholds the view. |
| T3 · §4 | Check a cascade, a newly true negation and a changed aggregate. Remove affected rows and roster identities, retain asserted coverage even when empty, drop stale derived claims and their coverage. Require reload, recheck and stable reapplication. |
| T4 · O5, O8 | Check Q01 and Q02 independently. On each reloaded view run all 18 cases for 14 questions including Q08's two shapes and Q12/Q13. Require 18 passes and exit 0. Exercise changed tool-hire totals. |
| T5 · §§0, 2, 6 | Check both disclosure modes, missing data, malformed or oversized inputs before evaluation, unknown and protected evidence, aliasing paths, races and I/O failure. No input overwrite, unsafe view, leaked reason or partial output. Time near limits and prove over-limit refusal. |
| T6 · O6, O11 | Check catalogue routing in gnd-populate and gnd-extract, CLI, format, inventories and installed policy. Demonstrate the shipped GND policy itself determines dispositions, including conflicting or absent evidence. |

## 4. Standing rules

Use typed subject identities, ModelIndex with explicit resolver, checker evidence and existing GND evaluation. Never parse messages, duplicate policy in Python, or interpret an absent verdict as success. Bound each pass and cumulative work. Keep public data and opaque internal subject identifiers separate.

## 5. Goal

Show which members have usable evidence and give authors a separate, validated population for question answering.

## 6. Design and write set

Search mandatory, acceptance and population loading. Reuse check.service, check.snapshot_decision, checker.evaluate, model.population_loading and the subtype universe. Add checking-layer acceptance.py with a reusable in-memory operation for P6, accept(model, population, *, view=None), run and CLI dispatch. Package an internal native GND policy over normalized subject and obligation facts. Use existing package data, model validation and evaluator. Update checking commands, inventory maps, catalog, tests and helper fixtures, gnd-question-rules acceptance-format.md, skill routes, formats, release and disclosure docs. Estimate 300–700 runtime lines and a small policy model plus tests.

## 7. Delegated decisions

D1. `gnd accept MODEL POPULATION [--view FILE]` emits gnd-acceptance-v1. A completed report exits 0 even with exclusions. Withhold an unsafe or unprovable requested view (1). Invalid input 3, missing 66, I/O 74. Require separate safe publication after validation.
D2. In response to the owner's question about implementing GND in GND, use native rules to derive dispositions from actual checker observations. Python owns evidence projection, bounded iteration, validation and file operations. Document any specific language limits. No new interpreter or grammar.
D3. Start at 64 checks of successive populations, 100000 cumulative subject/obligation and row visits, 128 MiB cumulative input and 32 MiB evidence. Include policy calls, joins and fixed references. Respect tighter existing limits and document actual ceilings. Refuse unsafe products before materialization. Treat the above cases and existing ledger as the approval instrument.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_oq3d_acceptance.py tests/test_oq4a_question_rules.py tests/test_oq2d_rule_forms.py tests/test_v6_phase2_mandatory.py tests/test_v6_phase2_mandatory_disjunctive.py tests/test_subtype_universe.py tests/test_verify_cli.py tests/test_disclosure_mode.py tests/test_rf1_cli_pins.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base b4ae3cc54f2555f708b7dbee1ceae262d81da24b --strict
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py --self-test
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
```

```text
dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection","reason":"Focused checks cover current contracts. Historical replays and exhaustive tree scans are separate."}}
```

## 9. Exclusions

No private corpus, live host, grammar extension, relaxed disclosure, release or cross-phase implementation. Maintain existing exit semantics unless stated above.

## 10. Size and evidence

Record actual product, test, generated, documentation and workflow sizes separately. Keep fixture successors and branch inventories in their established homes. Reproduce findings before changes and retain failing controls.

## 11. Approval instrument

Use the explicit case table and existing independent fixtures under the decisions in §7. Apply plan §8 and the original standing rules. Require a measured Codex implementation turn, one Gemini review through agy on stdin and at most one repair round subject to convergence, refactoring review and a numbered phase record. Omit the optional spec panel.
