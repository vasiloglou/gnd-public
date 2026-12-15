# Phase 3 · Decisions, ownership and readiness

Delegated approval (auto=true) · December 15, 2026 · revision 1

## 2. Provenance

[Plan r3](questions-feedback-plan.md) §§0–10 and [amendment 1](plan-amendment-1.md) at phase base `1de94a18a116a6373d0169c3a1fe737130cb39e2`. The [intake](auto-intake.md) authorizes the controller, manual commit checks and GLM diff review. No spec panel or prior implementation verdict covers these bytes.

Read [023](../../ontology-from-questions/023-phase-U3.md) U3-Q2–5 and gate rules, [024](../../ontology-from-questions/024-phase-U4.md) U4-Q1–3, [025](../../ontology-from-questions/025-phase-U5.md) U5-Q1, Q2, Q5 and 027 finding 7. Phase 2 supplies the checked outcomes and explicit limits. Preserve confirmed obligations and pins.

## 3. Obligations and controls

| Source | Falsifiable case and outcome |
|---|---|
| P3a, U3-Q2 and gate rules | T1. Confirm once at first checkpoint, then reject and attempt repeat growth. Verify the log holds the rejection, no suppression is inferred, growth may propose it again and pins stay exact. Keep a first checkpoint without a confirmation and confirmation through a foreign include refused (3). |
| P3a, U3-Q3 | T2. Interrupt the process before and after each replacement of log, reviewed file and root at checkpoint one and a later checkpoint. Retry on those bytes. Prove recovery by exact pre/post byte identities, valid pins, sequential log and at most one copy of a decision. A committed operation must not replay. Also interrupt recovery. Change each file independently to unknown bytes, test concurrent edits, a missing backup, corrupt state and unsafe paths. Refuse with restoration guidance and leave unknown bytes untouched. |
| P3a, U3-Q4–5 | T3. Compare T01/T02 directly with targets.yaml, with an independent negative mismatch. Time guarded YAML comment runs at 60, 120, 240, 480 KiB and the reader cap, including over-limit refusal. Record actual figures. Report a shared parser regression separately. |
| P3a, D6 | T4. For pass, unchecked and failure together require total 3, passed 1, failed 2, unchecked 1 and not ready. Check all unchecked, all pass, no file, empty where admitted, a held checkpoint and an otherwise clear checkpoint. Exit 0 only if nonempty, all pass and clear. A held or unready result exits 1. |
| P3b, U4-Q1–3 | T5. Exercise CLI from-reply, preview and apply on an included vocabulary. Reuse included identifiers once and validate with unchanged pin and included bytes. Test an unused constant without a name match and a misleading name. Retain candidate-only reporting. Check asymmetric uniqueness from both directions and a free-role control. |
| P3b, U5-Q1–2, Q5 | T6. Identify owner for each active family member in mixed and pinned families. No host paths. Preserve the three distinct explained keeps in the repaired fixture, stale evidence refusal and refusal to restructure a confirmed dependency. Test the held exits and unrelated vocabulary. |
| §§0, 5, 6, 9 | T7. Bound recovery input, validate combinations of defects, preserve existing CLI/API contracts and both disclosure modes. Keep unrelated historical data unchanged. |

## 4. Standing rules

Reuse bounded readers and existing size limits. Limit recovery to fixed sibling files with known identities and a bounded transaction for one root. Preflight all identities before mutation, check them on each operation, preserve owner edits and handle partial cleanup safely. Never trust supplied recovery paths. Use one policy for first and later checkpoints. Validate structure before applying any decision. Use independent byte comparisons, ordered assertions and legal inputs outside the regression example.

## 5. Goal

A restarted decision either converges to an exact authorized state or stops safely with instructions. A reviewer can identify the owner of a family member and how many unmet needs remain unchecked.

## 6. Design and write set

| Capability | Component searches and reuse |
|---|---|
| Decisions | Search checkpoint, decisions. Adapt check.decisions in src/gnd/decisions.py. Reuse the filesystem identity and guarded publication helpers and the current staged model validation. |
| Checkpoint and readiness | Search checkpoint, gap report. Adapt check.run_record in runrecord.py. Reuse ModelIndex and the loader's ownership data, check.gap_report and check.catalogue. |
| Composition and timing | Search reply translation, growth. Reuse discover.reply_translation, cli.evolve_command and the existing YAML scanner. Exercise the actual CLI. |

Keep `decide(root: str | Path, decisions: str | Path) -> dict[str, Any]`, `checkpoint` and `readiness` signatures. Preserve gnd-decision-log-v1, gnd-decide-report-v1 and output order. Add `headline.needs.unchecked` to gnd-readiness-v1 as the count of per-need unchecked outcomes within failed. Keep failed equal to total minus passed. Add a per-member ownership map to the checkpoint family packet using root or logical include identifiers. Keep historical consolidations separate from current declarations. Preserve 3 for invalid input and 74 for I/O or concurrent replacement errors, with existing missing-input conventions.

Edit decisions.py and runrecord.py, plus only necessary fixes to catalogue.py, gapreport.py or reply translation. Add focused tests in the named suites, update gnd-orm-core decisions-format.md and catalogue-format.md and gnd-ontology run-format.md, components, inventory and successor pins. No shared scanner rewrite. Estimate 200–500 runtime lines plus tests.

## 7. Delegated decisions

D1. Use an internal recoverable transaction with old and proposed identities, no external repinning. Resist unknown or forged recovery content. Validate the prospective state and bind any restoration to the original root and pin. D2. Preserve log-only rejection, confirmations, collision scope, explicit keeps, candidate wording and dependency refusals. D3. Prefer logical include ownership, no absolute paths. Use additive v1 counts with documented subset semantics. D4. Existing decisions, growth and readiness fixtures plus the explicit new cases serve as the approval instrument. No new public input grammar. Fail the controls on the old code before repair.

## 8. Verification selection

G1 covers all phase cases, issue order, outcomes and consumers above. G2 covers the complete structure, packaging, disclosure and link guards. G3 recomputes impact. G4 and G5 check repository lint and ownership. G7 compares against the detached BASE at 507ee843711a1874e13d95b96a9de3f4b17ac220 and exercises the comparator. Commands must exit 0 except for verified inherited G2/G4 failures under D7. Re-run after applicable source, test, fixture, definition, baseline or tool changes. Recheck impacted consumers on interface changes and repeat on the integrated tree at close.

```sh
uv run pytest -q tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3c_restructure.py tests/test_oq3b_specification_mode.py tests/test_yaml_comment_neighbor.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base 1de94a18a116a6373d0169c3a1fe737130cb39e2 --strict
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
