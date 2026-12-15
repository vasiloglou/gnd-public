# Phase 7 · Offline author workflow

Delegated approval (auto=true) · December 15, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `5f93955eacce1af833fc702cd09d12a0bef14b6a`. The [intake](auto-intake.md) authorizes the controller and manual commit checks. The owner switched phase review to Gemini via agy in [006](../006-phase-4.md). No spec panel or prior implementation verdict covers these bytes.


[027](../../ontology-from-questions/027-phase-U7.md) findings 1–7 and [028](../../ontology-from-questions/028-close.md) U7-Q1–3, U4-Q4 and U5-Q4. Use the current commands and native decisions from records 003–008. The earlier run supplies questions only.

## 3. Obligations and controls

| Source | Required evidence |
|---|---|
| T1 · 027.1–3 | Build fresh public files. Reproduce a computed output as unchecked (needs exit 4) and held readiness (1). Distinguish the unchecked subset of failed. Replace it with the required input rows and verify the checks pass. |
| T2 · 027.4, U4-Q4, U5-Q4 | Drive the actual public commands through a held gap with unchanged model bytes, amend and rerun, make a decision, keep a family with a reason and record review. Check checkpoint and gap-report exit 1 while held. Prove readiness 0 on resolution, and preserve the hold without the required evidence. |
| T3 · r3 §2 | Use the marina path through vessel, mooring, berth and pier. Require exactly 4 and 2 distinct vessels on the respective piers from independent expected rows. Two moorings of one vessel on one pier must not inflate its count. Run a wrong count while ready and require exit 1, then a correct case and unchanged readiness. Repeat the distinction on another domain. |
| T4 · 027.2–7 | Update the question-spec steps 5–8, ontology specification mode, readiness examples and how-to. Show --interval, --record-review, file shapes for decisions, resolutions and keeps, exits, missing catalogue population in replies, source-grounded unnamed events and the difference between population-wide output and case parameters. Route to acceptance, rules and scores without treating any grade as a readiness override. |
| T5 · §§0, 5, 9 | Verify skill installation and doctor in a clean target, run shipped examples using installed code and check package and CLI pins. Preserve document growth, disclosure and earlier example consumers. Include failure propagation and an independent control that would fail if the replay ignored outputs. |

## 4. Standing rules

No live host or credential, external data or retained planning inputs. Parse structured reports with existing readers. Require expected exits, identities and results. Use bounded commands and fresh or isolated files. Never synthesize an answer key from output.

## 5. Goal

An author can reproduce a held and then cleared run and see a separate answer failure locally.

## 6. Design and write set

Search specification replay and ontology run. Extend skills.specification_replay and the named skill pages and docs. Use cli.ontology_command, check.run_record and the installed rules, acceptance and score commands. Add test_questions_feedback_workflow.py, examples or support, package checks, catalog, release and necessary inventory updates. Keep existing public commands and the specification_replay.py optional workspace interface. Estimate 200–500 example lines plus tests and docs.

## 7. Delegated decisions

Use the public marina expectations and a second model such as tool hire. Keep the planned replay offline with prepared replies. GND rules own decisions. Python coordinates the public commands. Use existing enforced budgets and verify interruption or refusal on invalid evidence. A separately chosen live run stays outside the gate. The T cases and independent expectations are the approval instrument.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_questions_feedback_workflow.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_oq1d_run.py tests/test_oq4a_question_rules.py tests/test_oq4b_scores.py tests/test_packaged_skills.py tests/test_install.py tests/test_doctor_uninstall.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base 5f93955eacce1af833fc702cd09d12a0bef14b6a --strict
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
