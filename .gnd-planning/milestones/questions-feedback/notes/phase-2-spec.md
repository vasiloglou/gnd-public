# Phase 2 · What a need can prove

Delegated approval (auto=true) · December 14, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `f2efa44cfe7c766772779e9e3df600b1fee24709`. The [intake](auto-intake.md) authorizes the controller, manual commit checks and GLM diff review. No spec panel or prior implementation verdict covers these bytes.

Read predecessor 019 U2-Q1/Q4/Q6/Q9, R2-Q1–3, [022](../../ontology-from-questions/022-entry-review.md) E-Q1–5 and the [entry findings](../../ontology-from-questions/notes/reviews/entry-U3-needs-r3/FINDINGS.md) 6, 7, 14, 16–24, plus 025 U5-Q3. The product inputs are independent of phase 1.

## 3. Obligations and controls

| Source | Case and expected result |
|---|---|
| P2a, E-Q1 | T1. Swap inline literals for binding constants, rename variables and permute repeated atoms. Check the same exact outcomes and reasons. Preserve distinct question constants. Exercise competing joins, incompatible fits and a real counterexample. No arbitrary first match may earn pass. |
| P2a, E-Q2, U2-Q4 | T2. A repeated derived head forces the same witness in every position through nested unfolding. Conflicting assignments cannot pass. A caller variable matching a generated name stays distinct. A computed head, including a function, stays unchecked even if another atom binds its variable. Add a filter, negation and extra clause independently that change answers. Preserve all conditions or return unchecked. |
| P2b, E-Q3–4 | T3. Test Rational, Float, Number and Duration independently with a real evaluator round trip or explicit unsupported reason. Test an explicit YAML string such as a numeric-looking identifier against its quoted equivalent. Unsafe and unknown tags, collisions, oversized or malformed bytes refuse with exit 3. |
| P2b, E-Q5 | T4. Tighten S1, S5/S17, S8/S9, S14, R5/R7/R15/R17, T1 projection and unrelated-domain checks per findings 18–24. Observe protected reads, validation before evaluation, one read, exact unfolding size, constants and full coherent report evidence. Reject equal-but-wrong pairs, hidden truncation and contradictory results. |
| P2b, U5-Q3, U2-Q6, R2-Q1 | T5. A composed root with a citable passage binds without modifying included files or losing reference ownership. A root with no passage gives a located refusal, exit 3. Verify a reference-backed need uses its declared rows. |
| U2-Q1/Q9, R2-Q2–3, §§5–7 | T6. Check part renaming, many-to-many joins and the limits of the method against the shipped projection and documentation. Preserve unaffected ledger rows. Staffing yields exit 1, two passes, two cross joins, two neighbour matches, one unbound and one disconnected. Approvals yields exit 1, two passes and a kind mismatch with independently joined population rows. No contradictory guidance. |
| §§0, 6, 9 | T7. Probe near and past work bounds. Exercise unsupported, hidden and malformed combinations in both disclosure modes. Keep static failures ahead of evaluation and withhold protected evidence even as a neighbour. |

## 4. Standing rules

Use the existing guarded reader (1 MiB), validate every binding before evaluation, and retain strict resolution. Enforce 256 unfolded atoms, 256 scenarios per need, 1024 evaluations per file and bounded 100000-step searches. Check exact boundary, measured near-limit completion and safe exhaustion. Overflow in unfolding refuses the file. Incomplete search leaves an explicit unchecked reason. Use one walk across forms, one format reference, independently derived values and unrelated domains.

## 5. Goal

Evidence about stored inputs must survive equivalent rewrites. When a probe cannot represent the original request faithfully it must disclose that limit. No new claim of answer correctness.

## 6. Design and write set

| Capability | Component search and reuse |
|---|---|
| Binding and checking | Search needs, reuse check.needs_round_trip in src/gnd/needs.py and its ModelIndex snapshot with strict primitive lookup. Preserve evaluator and extension policy. |
| Typed input | Search data file, reuse infra.data_file in src/gnd/datafile.py and the existing bounded YAML reader. Avoid relaxing unrelated consumers. |
| Consumers | check.run_record, check.gap_report and specification replay use the existing outcome contract. Exercise their tests. |

Preserve `check(model: str | Path, needs: str | Path, *, population: str | Path | None = None) -> tuple[dict[str, Any], int]` and `review(model: str | Path, needs: str | Path) -> tuple[dict[str, Any], int]`. Preserve gnd-needs-v1 and gnd-needs-report-v1 with format, model_id, counts and ordered needs containing id, outcome, also, findings, unchecked and optional population_rows. Keep 0 all-pass, 1 any failure, 4 unchecked only, 3 invalid, 66 missing and 74 I/O.

Change the two named modules as needed, their tests in test_oq2a_needs_check.py and test_oq_other_domain.py, and the normative gnd-orm-core/references/needs-format.md. Update affected component entries, generated inventory and necessary successor pins with their tests. Avoid unrelated migrations. Estimate 150–400 product lines plus controls.

## 7. Delegated decisions

D1. Retain bounded probes. Prove coverage of tied alternatives within budget or return unchecked. Preserve independently proven failures. D2. Use typed witnesses accepted by the evaluator. Where unsupported, record why. Accept unambiguous explicit string scalars with collision checks. D3. Preserve existing identifiers, composition, disclosure, report shape and exits. D4. Use the existing fixture corpus and case table because no serialized shape or exit is introduced. Demonstrate failing regressions on the phase base first. Earlier records describe a refusal on includes, but the integrated loader already has a composition path. Exercise it before changing it.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3b_specification_mode.py tests/test_rf1_cli_pins.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base f2efa44cfe7c766772779e9e3df600b1fee24709 --strict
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
