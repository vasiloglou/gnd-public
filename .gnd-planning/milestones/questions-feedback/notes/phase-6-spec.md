# Phase 6 · Scores and readiness

Delegated approval (auto=true) · December 15, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `2e489c8e2517145f5108b4bf84692ffe1e3ab5c3`. The [intake](auto-intake.md) authorizes the controller and manual commit checks. The owner switched phase review to Gemini via agy in [006](../006-phase-4.md). No spec panel or prior implementation verdict covers these bytes.


[U6](../../ontology-from-questions/notes/phase-U6-spec.md) O9–11, OQ4b, r3 §§2 and 4, D5–6 and records 004–007. Preserve the ledger, answers and the 15 declared needs. Carry P4 typed comparisons and P5-Q1 bounds forward.

## 3. Obligations and controls

| Source | Expected evidence |
|---|---|
| T1 · §4 | In plan order require raw ratios 36/38, 36/38, 36/38, 13/15, 18/18, 16/18 on the three planted errors. Pin Q04 and Q11, N04 and N11. All six equal 1 on clean inputs. Measure raw extraction separately from cases on the accepted extraction. |
| T2 · §2 | Compare complete typed role-bearing descriptions across populations. Ignore own surrogate, preserve multiplicity up to the smaller count. Test renamed surrogate, complete preferred neighbor key, shared labels under different parents, multi-role facts, numeric text, equivalent decimals and instants, partial matches, duplicates, reordered facts and unequal denominators. Refuse ambiguous identities. |
| T3 · D5 | Distinguish 38 source cells from 19 printed lines. First prove a line with two cells, one missing, scores 1/2 by cell. Exercise missing and multiple measures, unambiguous source bindings and no cross-product inflation. Preserve the independent key. |
| T4 · §4 | Test needs and question bases, dangling and unlinked needs, multiple links with a failing case, missing cases on one question, no cases, empty correct answers versus zero rows containing a value, ties and multiple projections. Verify the native GND credit policy against independent expectations. |
| T5 · D6 | Add scores to readiness. Only a nonempty set of passing needs and a clear checkpoint is ready. Holds, unchecked, failed, no needs and mixed inputs remain unchanged with valid scores. Prove native policy authority. Refuse altered model, equal-sized changed needs, wrong basis, count mismatch, invalid or noncanonical fractions and malformed reports. An answer-only edit changes identity. Never label unverified scores current. |
| T6 · §§0, 6 | Exercise incomplete, protected and unavailable evidence in both modes. No grade or data leaks. Exercise unrelated shipped material, covered empties, includes, fixed references, malformed inputs, repeated work, timing near limits and refusal beyond. |

## 4. Standing rules

Use the P4 and P5 evaluator paths, ModelIndex with explicit resolver, bounded readers, validated content identities and exact arithmetic. Check all structures first. No message parsing, alternate evaluator or duplicated decision logic. Preserve pinned inputs and other measurement formats.

## 5. Goal

Explain what a score measures and which evidence earned credit. No grade changes readiness.

## 6. Design and write set

Search scoring, readiness, exact fractions. measure.score grades constraint verdicts. Add checking-layer scoring.py and focused support as needed, use questionrules and acceptance, extend runrecord.readiness and checking and ontology commands. Add packaged policies alongside acceptance, update CLI, disclosures, skill and scoring reference, format and release pages, catalog, inventory, layer map, tests and test helpers. Estimate 500–1000 runtime lines plus native policies and controls.

Use r3 §2 command signatures. gnd-scoring-v1 declares kind, source_unit fact and role selectors, and one_value. gnd-scores-v1 carries six canonical fractions, integer counts, basis and SHA-256 identities per §4. Readiness labels a matching attachment historical when remaining inputs cannot be verified. Preserve score-free outputs.

## 7. Delegated decisions

D1. Use GND itself for credit and readiness decisions over validated evidence. Python supplies typed evidence and identities, performs bounded I/O and exact serialization. Prefer native computation where expressible. Document concrete representation limits.
D2. Completed measurement exits 0 regardless of grade. Incomplete or withheld evaluation exits 1 without a grade. Invalid inputs including zero denominators and invalid attachments exit 3, missing 66, I/O 74. Readiness retains existing exits.
D3. Cap scoring sidecar and attachment separately at 1 MiB. Enforce P4 and P5 ceilings together with a cumulative scoring budget for inputs, intermediate rows, joins, evaluations and output. Begin with 256 MiB combined input work, 2 million additional operations, 100000 intermediate rows and 10000 selected rows per native call. Measure and document actual bounds. Use the T cases and original corpus for approval.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_oq4b_scores.py tests/test_oq3d_acceptance.py tests/test_oq4a_question_rules.py tests/test_oq1d_run.py tests/test_measure_score.py tests/test_oq3b_specification_mode.py tests/test_rf1_cli_pins.py tests/test_disclosure_mode.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base 2e489c8e2517145f5108b4bf84692ffe1e3ab5c3 --strict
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
