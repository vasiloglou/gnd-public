# Phase 1 · Verify the fixes a rule author sees

Delegated approval (auto=true) · December 14, 2026 · revision 2 · see §11 and the separate digest ruling.

## 2. Provenance

[Questions feedback r3](questions-feedback-plan.md) §§0–10, December 14, 2026. [Amendment 6 F4](../../ontology-from-questions/notes/plan-amendment-6.md#f4-not-in-this-milestone) and [028 PA6-Q3](../../ontology-from-questions/028-close.md#open-questions-sweep) put these hints first. [Issue 440](https://github.com/vasiloglou/gnd-public/issues/440) supplies the external use case. [Amendment 1](plan-amendment-1.md) replaces D7. No panel reviewed this spec.

PR 441 is integrated at `507ee843711a1874e13d95b96a9de3f4b17ac220`. Phase 1 starts at b7c5a4d4 with identical production and test files. The earlier candidate is superseded. Exercise the public behavior and reuse the tests listed in the [coverage inventory](auto-intake.md#phase-1-preparation).

## 3. Obligations

| ID and source | Obligation | Discharge |
|---|---|---|
| O1 · #440 requests 1–2, plan P1 | Explain post-aggregate scope on both paths and show how to filter inputs | §6 A, T1–T3 |
| O2 · #440 request 3, 028 PA6-Q3 | Give a usable order only for a supported permutation | §6 B, T4–T6 |
| O3 · #440 “What worked”, plan §§2, 9 | Follow the advice through the CLI and check actual rows | §6 C, T2, T4 |
| O4 · Plan §§0, 5–7 and 9 | Preserve issue identity, order, disclosure, exit bands and evaluator behavior. Exercise unrelated data and bounded work | §§4, 6, T1–T7 and G2 |
| O5 · Plan §§3, 8, 10 D1/D7 | Verify the integrated diagnostics and enforce zero new lint or scaffold failures. Keep gates, capture, review and records independent | §§7–8, 11, G3–G6 |

## 4. Standing rules applied

1. **Totality belongs to the function.** No new document reader. T3/T5 feed malformed data through the existing boundary and check refusal without tracebacks.
2. **Bound the algorithm.** T6 checks the hint layer with many repeated roles. Enumerating permutations is unacceptable.
3. **Validation order.** T1 compares the ordered issue list, paths and sides. T3 distinguishes malformed syntax from a semantic error. Where failures are indistinguishable retain a source-order control in the defining tests.
4. **One policy walk.** Use the existing aggregate analysis for shorthand and explicit clauses. Use the reading validator's existing label semantics. No test-side matcher.
5. **One normative home.** The [representation reference](../../../../src/gnd/skills/gnd-orm-core/references/representation-format.md#exact-aggregates-in-derivation-bodies) governs scope and fact readings. Tests check behavior. A competing description yields to that page.
6. **Measure disputed representations.** T2 distinguishes row filtering from testing the final sum and from deduplicating equal amounts. T5 distinguishes role names from a matching type multiset.

Protect against fixtures fitted to examples by changing domain, order, names and role multiplicity. Count each branch independently. Review repairs with their negative neighbors. No interchange digest, new operator, schema, skill or registry entry is proposed. A single diff opinion cannot satisfy the plan or close bar.

## 5. Goal

On integrated code a writer can repair both invalid models using the messages alone. Both invalid inputs exit 3. Each repaired model exits 0. The repaired calculation returns one typed row whose sum is 200. Product coverage changes are public regression tests only. A separate planning check enforces D7.

## 6. Design

| Capability | Component searches via scripts/components_index.py search | Decision |
|---|---|---|
| Aggregate diagnostics | `aggregate scope`, `derivation`, `validate` | Reuse model.validation. `git grep` for the rule IDs locates the shared analysis and issue projection in src/gnd/model/_validation.py |
| Reading order | `reading placeholders`, `validate model`, `validate` | The first found vocabulary rendering. `git grep` for semantic:reading-placeholders identifies model.validation as the actual owner. Reuse its decisions |
| Command and answer | `check with extensions`, `validate` | Reuse cli.checking_command, cli.api and semantics.extensions. Use support.cli_runner and support.v62_phase4_corpus, located in tests/support |

**Write set.** Proposed `tests/test_questions_feedback_validation.py`, about 150 lines, plus a catalog test association if needed. No edits to production, existing fixtures, pins or discovery links. Reuse tests/test_validation_hints.py unchanged. Add evidence/d7.py under this milestone for the amended gate. Use the existing scaffold document reader and Ruff JSON, fail closed on errors, and exercise both substitutions from amendment 1. Keep verdicts independent of sample filenames or diagnostic counts. Do not import a test module for helpers.

**A. Aggregate projection.** Exercise `gnd validate MODEL` and `gnd validate MODEL --format json` through `run_gnd_text(*args: str, cwd: Path = REPO_ROOT) -> subprocess.CompletedProcess[str]`. Read JSON with its loader. Use `gnd.api.validate(model, *, unredacted=False, references=None)` for structured parity. Check the ordinary internal output against these fields, leaving all existing envelope fields intact.

```json
{"exit_code":3,"outcome":"ill_formed","issues_total":2,"issues_truncated":false}
```

In the shorthand fixture expect the following ordered fields. Compare messages separately.

| rule_id | path | severity |
|---|---|---|
| semantic:aggregate-where-scope | $.fact_types[2].derivation_rule.aggregate | error |
| semantic:derivation-term-unbound | $.fact_types[2].derivation_rule.where[0].left | error |

Both messages should explain that `where` runs after aggregation, name group variables and the aggregate result as available, and direct the author to filter in a lower derived fact type then aggregate over it. Require a pointer to the named section or a worked example. Check text by direct containment of the structured guidance. Do not parse human prose for values.

**B. Reading projection.** A separate copy has exactly one `semantic:reading-placeholders` at `$.fact_types[id=scenario_sum].reading`. Preserve the mismatch location and identify the suggested role names in placeholder order. Make no suggestion when the evidence is contradictory or ambiguous across types. This recommendation does not grant qualifiers new validation semantics.

**C. Repair and observation.** Build temporary copies using `document() -> dict[str, Any]` from [the scenario corpus](../../../../tests/fixtures/v62-phase4/models/aggregates.orm.yaml). Find facts by ID. For the visible numeric control omit the fixture's rb redaction flag in the temporary synthetic model only. Keep the original protected variant for T7. Give the lower rule scenario, sample and rb. Group the upper rule by scenario, sum rb over sample. Use `gnd.api.check_with_extensions(model, population, *, fact_types, max_rows=1000, unredacted=False)` with only scenario_sum requested. Require complete status and exact rows. Both commands leave inputs unchanged.

## 7. Decisions

| Open | Proposed ruling | Cost of the alternative |
|---|---|---|
| D1 · plan D1 | Use the integrated #440 revision in §2 and cover public gaps | Taking responsibility for the validator requires an amended write set, design and fresh review |
| D2 · ambiguous readings | Allow declaration-order assignment among interchangeable roles of one type after reserving named matches. Suppress conflicting assignments | Guessing across types can recommend a wrong binding. Suppressing all repeats loses useful hints. Exits stay 3 |
| D3 · plan D7 | Retain both whole-tree checks and require zero new failures under amendment 1 (o) | Baseline debt stays with repository maintenance before release. Counts alone could hide a new failure |
| D4 · approval | Use prose plus the case table, with no optional spec panel proposed | A separate fixture-first gate would duplicate the existing model and base observations. Changing admission or an exit requires reconsideration |

## 8. Tests and verification selection

T1–T7 belong to the proposed test module or an equivalent test in the integrated #440 change, cited by node at the spec gate. Every named test must pass. Exits below are the observed command targets within those tests.

| Case | Input and falsifiable expectation | Covers |
|---|---|---|
| T1 | Add `$rb <= 110` to scenario_sum. Expect §6 A in both formats, exit 3. Repeat on an explicit clause and a nested right operand, with the correct clause and side paths | O1, O4 |
| T2 | Three north samples with distinct identifiers and values 100, 100, 120. Unfiltered sum 320. Apply the lower-rule repair, validate 0 and get exactly `[{"scenario":"north","sum":200}]`. Filtering the sum would drop the group. Deduplicating values gives 100. A legal result-only comparison validates 0 | O1, O3 |
| T3 | Nonaggregate unbound comparison and malformed comparison list each exit 3 without lower-rule advice. A bad aggregate head gets no comparison hint at its head path | O1, O4 |
| T4 | Use `{Integer:sum} is the sum for {Scenario:scenario}`. Exit 3 with order sum, scenario. Reorder complete role declarations as suggested, validate 0. A correct reading has no issue | O2, O3 |
| T5 | On repeated types, reserve a named later role before an unqualified earlier occurrence. Require a valid full suggestion for a resolvable alias. Wrong count, unknown label, repeated qualifier with a positional mismatch and ambiguous cross-type aliases each produce no suggested order | O2, O4 |
| T6 | Reuse the candidate's direct reading-layer test if present. 10000 same-type roles and one displaced distinct role must yield the full order in under two seconds, excluding process startup. Check first and last names and multiplicity | O2, O4 |
| T7 | Keep rb protected in a separate control. Supply an observation carrying a unique sentinel to the extension call and check that protected rows are withheld. Verify customer-mode validation respects existing disclosure policy. Never request unredacted output. Include a known readable control and verify input bytes after calls | O4 |

The December 14 probes on the base reproduced T1 shorthand, T4's mismatch and T2's repaired row. They establish feasibility only. Demonstrate failing guidance assertions against the pre-fix base and passing controls on the integrated revision. No inherited gate.

| Gate and obligations | Selection | Boundary, justification and invalidation |
|---|---|---|
| G1 O1–O4 | Run first command, exit 0 | Direct CLI/API and existing validation, exact aggregation and disclosure consumers. Rerun for changed test data, reader, renderer, evaluator or candidate revision |
| G2 O4 | Run second command and G7. Require all other nodes green | Full project guard list covers imports, inventories, packaging and links. Baseline fails on a prior record linking to an unpublished intake. Refresh on tree or generated-input change |
| G3 O5 | Run third command, exit 0 | Selector includes changed tests and component consumers. Recompute after any diff or merge-base change |
| G4 O5 | Run fourth command and G7. Preserve raw exit | Whole tree and lint config. Red on the planning baseline. Recheck after upstream cleanup or version change |
| G5 O5 | Run last two commands, exit 0 | Component inventory and strict delta. Refresh against current base, catalog and modules. Also compare against the actual phase base at record time |
| G6 O5 | Cadence below | Historical evidence and exhaustive census are separate. Revisit if a pinned contract changes. Main CI owns the full suite |

```sh
uv run pytest -q tests/test_questions_feedback_validation.py tests/test_validation_hints.py tests/test_model_validation.py tests/test_v62_phase4_validation.py tests/test_v62_phase4_aggregate.py tests/test_oq1c_date_aggregates.py tests/test_disclosure_mode.py --tb=short
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/test_affected.py
uv run ruff check
uv run python scripts/components_index.py --check
uv run python scripts/components_index.py changed --base main --strict
uv run python scripts/components_index.py changed --base b7c5a4d4 --strict
uv run python .gnd-planning/milestones/questions-feedback/evidence/d7.py "$BASE"
```

G7 · O5. Use the last command with the pinned checkout from amendment 1, exit 0. Preserve raw G2 and G4 failures when present. Fail any new diagnostic, link, bootstrap or other test failure. Rerun after input changes. The integrated module supplies T5, part of T1 and T3, and timing for T6. Use the full suggested order for the remaining T6 assertion without parsing rendered text. G1 also includes every new control. The [inventory](auto-intake.md#phase-1-preparation) names each reused node.

```text
dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection","reason":"Focused checks cover current contracts. Historical replays and exhaustive tree scans are separate."}}
```

## 9. Out of scope

No competing implementation of #440, automatic edits to a user's model, new syntax, change in accepted inputs, U6 port or changes to the meaning of readiness. No claim about the reporter's private models.

## 10. Size

Estimate 0 production lines, 130–180 hand-written test lines and up to one catalog association. Record actual sizes separately from generated inventory, review artifacts and planning notes.

## 11. Approval instrument

Under the owner's milestone delegation on December 14, 2026, adopt D1–D4 above. D3 applies the owner's later D7 direction. Use prose and T1–T7 because the existing validation predicate, error codes and wire format stay fixed. The integrated hints and fixture support both repairs. The existing timing test asserts only a suffix, so full multiplicity still needs a separate assertion. No new parser or rule semantics are needed.

Use the measured Codex driver, no spec panel, then GLM on stdin for the diff and a separate refactoring review. Budget one initial and at most one repair round under plan §8. The hook inspector exited 1 as recorded in the intake. Apply the explicit phase 1 manual exception and run the staged checker on every commit. Reachability is disabled. No implementation claim precedes verification.
