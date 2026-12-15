# Phase 4 · Question rules and cases

Delegated approval (auto=true) · December 15, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `42707b102cde41fa46ce76fa8d47142f3eae96b8`. The [intake](auto-intake.md) authorizes the controller, manual commit checks and GLM diff review. No spec panel or prior implementation verdict covers these bytes.


Use [U6](../../ontology-from-questions/notes/phase-U6-spec.md) O1, O2, O7 and O11, OQ2d and OQ4a, U1-Q6, OQ0-Q1 and P2-Q1. Parked 9d71afeb is a source candidate only. P5 owns acceptance and the two complete replays. Carry each rule forward without revising the independent ledger, cases or answer key to match a run.

## 3. Obligations and controls

| Source | Observable acceptance cases |
|---|---|
| O1–2, U1-Q6 | T1. Measure the four existing forms over the repaired facts. Check claims through gnd check, requiring exit 0 for Q11 sum 37850000, Q12 Alderbrook Pantry plc, Q13 Cobwell Instruments plc by relative change, Q14 count 2. Each of four wrong claims exits 1, including absolute growth. Require exactly two winners for the tie. Count on a primitive key unique at the requested grain. Exercise same labels under distinct parents, duplicate observations and an inexpressible external identity. |
| D4, OQ0-Q1 | T2. Preserve all 14 questions, including Q12 and Q13 without dedicated needs. Exercise Q08 with two share rows and one amount-only row. Multiple projections use the same typed parameters. Test changed subsets, ties, empty sets, repeated sets, reordering, shared set facts and unrelated cases in both directions. No population or model mutation. |
| §§2, 4 | T3. Test exact typed set equality on identical column names including a missing or extra column, textual numeric key, equivalent decimal and zoned time, true versus 1, leading zero strings, duplicate rows, zero versus absent and incompatible projected roles. Distinguish malformed input (3) from a valid wrong answer (1). Resolve external references by full keys where applicable. Exercise renamed surrogates across populations again in P6. |
| P4, §§0, 6 | T4. Reject hidden computation under reported results through transitive helpers, model dependencies and alternate bodies. Reject collisions, undeclared or duplicate names, bad types, malformed parameters and defects even in untested declarations. Verify precedence before evaluation. Preserve composition, included sources, existing reference ownership and needs outcomes. |
| §2, O11 | T5. Exercise each outcome, an untested question, unavailable versus genuinely empty, malformed/oversized data, missing and I/O errors, protected inputs and derived dependencies in both modes. No leaked values or partial answers. Repeat on shipped staffing or approvals and verify CLI and payloads. |
| §6, P2-Q1 | T6. Measure near limits and refuse above them including individually legal outputs over the joint limit. Bound distinct set evaluations, reference reads, products, expected and produced rows and serialized output. Prove deterministic refusal or safe partition. |
| O7, §5 | T7. The worked tool-hire skill produces six passing cases with the public command. Check routing, package, disclosure, both marketplace manifests, AGENTS, goal catalog, migration table, wheel and installer inventory. Run project symlink installation and doctor. |

## 4. Standing rules

Use the existing bounded YAML/JSON readers and validators, one walk of rule dependencies, ModelIndex with an explicit resolver, the existing evaluator and typed value semantics. Keep source context across temporary binding. Preserve disclosure on all paths. Never treat non-observation or exhausted work as an answer. Split fixture support before extending the regression helper. No new aggregate syntax or broad permission for layer imports.

## 5. Goal

Let authors test computations independently of storage and readiness and see exactly which questions have been exercised.

## 6. Design and write set

Component searches for question rules, extensions and needs found check.needs_round_trip, semantics.extensions, checker.evaluate and cli.api. Share the temporary binding capability with needs.py. Add src/gnd/questionrules.py in the checking layer, with focused helpers if needed. Keep check(model, rules, population, cases) returning report and status, with run mapping errors to command exits. Register in cli.py and commands/checking.py and apply disclosure.py. Maintain layer and entrypoint maps, component descriptions, successor and CLI pins, format and release docs, skill routing and installer-generated links. Add the G1 modules, fixtures under tests and gnd-question-rules with its examples and rules-format.md. Estimate 500–1000 runtime lines plus cases, documentation and inventories.

Approve the parked v1 examples as format starting points. gnd-question-rules-v1 holds temporary declarations and questions with id, answer, optional needs, sets, and results mapping parameters and returned columns to roles, or an explicit inexpressible reason. gnd-question-cases-v1 holds case id, question, parameters and expect rows. gnd-question-rules-report-v1 carries counts, cases with status and safe evidence, untested and inexpressible questions. The CLI is `gnd rules check MODEL RULES --population FILE --cases FILE`. Exit 0 requires complete pass coverage. Fail, unavailable, protected, untested or inexpressible prevent success (1). Invalid, missing and I/O errors exit 3, 66 and 74.

## 7. Delegated decisions

D1. Use exact existing forms with multiple projections, full ties and independent cases. D2. Adopt plan §6 ceilings of 4 MiB per file, 500 questions, 5000 cases, 1000 members and 10000 result rows. Cap each extension call at 64 extensions and 10000 combined rows. Start with at most 256 distinct evaluations, 100000 cumulative rows and 32 MiB serialized evidence. Charge repeated reference work or share a bounded validated context. Tighten limits where required for measured safe work, document and test them. D3. Use the worked cases, existing independent ledger and T1–T7 as the approval instrument. Preserve v1 needs. Defer acceptance, scoring and host instructions to their owning phases.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_oq2d_rule_forms.py tests/test_oq4a_question_rules.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_rf1_cli_pins.py tests/test_reference_universe.py tests/test_packaged_skills.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base 42707b102cde41fa46ce76fa8d47142f3eae96b8 --strict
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

Use the explicit case table and existing independent fixtures under the decisions in §7. Apply plan §8 and the original standing rules. Require a measured Codex implementation turn, one GLM review on stdin and at most one repair round subject to convergence, refactoring review and a numbered phase record. Omit the optional spec panel.
