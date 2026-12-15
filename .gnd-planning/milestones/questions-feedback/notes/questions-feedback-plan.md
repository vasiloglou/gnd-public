# Questions feedback

Draft r1 · December 14, 2026 · auto=false · awaiting owner review. The maintained GND panel has not run because it has not been selected for this milestone. No approval, delegation or implementation.

**Goal.** Let an author repair a refused rule, check the stored facts a question needs, and show separately whether the answer is right. Carry the feedback from the first specification run through a reproducible workflow, including the parked rules, acceptance and scoring work.

**Complete when** all seven phases have approved specs, passing gates, independent diff and refactoring reviews and records. The integrated tree must distinguish a held run from a wrong answer, answer all 18 cases for 14 questions through both accepted views, and reproduce the six scores and their counts (§4). Closure requires a fresh question sweep, integrated evidence, independent close review and a separate ruling. [First draft spec](phase-1-spec.md).

## 0. Binding design rules

Apply the six [project rules](../../../../.claude/skills/process-phase/references/project.md#standing-design-rules-section-0-the-paid-for-rules-spec-section-4-standing-rulesmd) in every phase.

1. Total readers cap the read, reject invalid structure and non-finite numbers, and preserve disclosure on failures. Treat replies, models, cases and sidecars as untrusted.
2. Bound work separately. Price combinations, search, rows and output before allocation. Give each new layer a near-limit timing test and an over-limit refusal. Exhaustion cannot earn a pass.
3. Pin validation order, including combinations of defects. Keep structural errors ahead of evaluation, and unavailable evidence distinct from empty results.
4. Use one policy walk for all forms. Use the model loader, ModelIndex with an explicit primitive variant, checker verdicts, and the existing derivation evaluator. No second rule interpreter or parser for rendered messages.
5. One normative home per format (§5). Keep compatibility aliases, source-scan coverage, registered family dispatch and zero new layer allowances.
6. Measure contested representations with examples that give different answers. Use made-up public data, independent expected rows and an unrelated shipped model per new check. Keep fixtures and successor pins under tests, outside planning. No phase may adjust an answer key to fit a run.

## 1. Scope, sources and authority

The owner named this successor and explicitly included parked U6 in planning on December 14. The proposed partition follows [close 028, open-questions sweep](../../ontology-from-questions/028-close.md#open-questions-sweep) and [amendment 6, F2–F4](../../ontology-from-questions/notes/plan-amendment-6.md). The predecessor stays closed. Its approvals, exceptions, paid runs and publishing instructions grant no authority here.

Use the [prior plan r4](../../ontology-from-questions/notes/ontology-from-questions-plan.md) with amendments 1–6 as history. [019](../../ontology-from-questions/019-close.md) closed the core, [amendment 5](../../ontology-from-questions/notes/plan-amendment-5.md) reopened work and 028 records the final cut. [PR 439](https://github.com/vasiloglou/gnd-public/pull/439) brought OQ0, U1–U5 and the U7 write-up to the public base. The [U6 spec](../../ontology-from-questions/notes/phase-U6-spec.md) supplies candidate obligations, not a live ruling. Neither the [project roadmap](../../../PROJECT.md) nor the [public register](../../../open-questions.md) assigns another owner to this successor.

**Observed on 02a68de19ab8c7a6c281bf374bdf14f876f8c089.** The three validation messages lack repair guidance (§9). Running `uv run gnd needs check` on the [U7 vocabulary](../../ontology-from-questions/evidence/U7-run/README.md) with the original file returned three passes and an unchecked count (exit 4). Substituting the rows file gave four passes (0). In `runrecord.readiness`, failed equals total less passed. The [retained U7 run](../../ontology-from-questions/027-phase-U7.md) reports readiness exits 1 and 0 respectively. Only the vocabulary checks were replayed here. A model's experiment-claim census cannot test CLI hints, checkpoint recovery or answers across populations.

**Unverified inputs.** The 29 refusals and five reading errors in [#440](https://github.com/vasiloglou/gnd-public/issues/440) are reporter counts. The local candidate at `4aaf1017` is separate from the base. The parked `9d71afeb` on `ontology-from-questions-u6-parked` has no completed review, affected gate or phase record. A read-only patch check against the base failed for `dev/components/COMPONENTS.md`, `dev/components/graph.md` and the OQ dynamic-query successor. Port by capability after approval. Reconcile the catalog and regenerate inventories on current code. Exclude old review artifacts, generated links and private material from the port. If the local commit is unavailable, use the public spec and fixtures to reconstruct the behavior. No mandatory gate depends on private files.

## 2. Proposed contract

A count illustrates three independent checks.

- **Storage.** Specify the rows and keys that the count needs. A binding may read a derived fact type, but cannot contain an aggregate. A computed result as a need stays unchecked. A row check cannot prove a count.
- **Readiness.** Require at least one need, every need passing and a clear checkpoint. Keep v1 totals compatible and explain the unchecked subset separately (§10). Never turn an unchecked result into a pass by changing a report label.
- **Answers.** A question rule computes the count from the accepted view. A case supplies parameters, the set where applicable and expected rows. Count distinct subjects at the declared grain. Compare typed rows, including ties, against the key. A wrong count fails even when the run is ready. Score extraction separately against the original population. Scores cannot clear a hold.

| Proposed command | Contract to settle at the phase gate |
|---|---|
| `gnd rules check MODEL RULES --population FILE --cases FILE` | P4 binds temporary declarations without modifying the source model. Compare each declared question against its own cases. Validate IDs, role types and output columns before evaluation. Report pass, fail, unavailable or inexpressible per case and list questions without cases |
| `gnd accept MODEL POPULATION [--view FILE]` | P5 reports unusable instances with reasons by entity type. A requested view excludes their rows and roster entries, updates coverage and never overwrites an input. Refuse a view when offending identities are unresolved |
| `gnd score MODEL --rules R --cases C --expected GOLD --extracted FILE --scoring SPEC [--needs NEEDS]` | P6 measures facts on raw inputs and evaluates answer cases on the accepted extraction. Use all declared needs when given, otherwise one per question. Report raw counts beside fractions |
| `gnd ontology run readiness RUN --scores FILE` | P6 validates all six fields and corresponding counts, adds scores for display only and rejects impossible or inconsistent ratios |

Success is 0, completed rule check with any unsatisfied question 1, invalid input 3, missing input 66 and I/O failure 74. An acceptance report can successfully identify unusable observations. A score below one is a measurement. Preserve existing commands' exit contracts, including needs exit 4 for unchecked-only gaps and exit 1 when any need fails.

## 3. Dependencies and artifact homes

Run in numbered order. Phase 1 coordinates #440. Phase 2 has independent inputs. Phase 3 consumes 2. Phase 4 uses 1 and 2. Phase 5 needs 4 for its answer controls. Phase 6 uses 2–5. Phase 7 integrates 1–6. No optional live run is a prerequisite. The product dependencies do not authorize parallel execution or bypass an earlier gate.

Component searches covered aggregate scope, readings, validation, needs, catalogue, confirmation, checkpoints, reply translation, gap report, readiness, specification replay, question rules and cases, mandatory verdicts, extraction, scoring and exact fractions. The index covers 386 modules. Its review flagged 96 older descriptions. The project's opening no-index sentence conflicts with its final Component index section. Use the actual [catalog](../../../../dev/components/COMPONENTS.md) for discovery and verify against the defining code. Admission was advisory with ownership unverified. No ontology snapshot supplies evidence.

| Phase | Existing component and path under src/gnd | Proposed reuse or addition |
|---|---|---|
| 1 | model.validation in model/_validation.py, cli.checking_command in commands/checking.py, cli.api | Exercise the public repairs and fixed rule through existing dispatch and extensions |
| 2 | check.needs_round_trip in needs.py, infra.data_file, model.query_index | Repair construction of probes and comparisons, retain evaluator and bounded reader |
| 3 | check.catalogue, check.decisions, check.run_record, check.gap_report in catalogue.py, decisions.py, runrecord.py, gapreport.py | Test decision recovery, keep identity and holds. Reuse discover.reply_translation in discover/from_reply.py and infra.yaml_comments |
| 4 | check.needs_round_trip, semantics.extensions, cli.api | Share in-memory binding with composed sources. Add questionrules.py for rules and cases |
| 5 | checker.evaluate, check.service, semantics.phase1_slice, subsystem.extract | Add acceptance.py for projecting existing verdicts into a separate view |
| 6 | measure.score grades constraint verdicts. check.run_record owns readiness | Add scoring.py for extraction and answer denominators. Reuse typed identity and exact arithmetic |
| 7 | skills.specification_replay in skills/gnd-ontology/examples/specification_replay.py, cli.ontology_command | Extend the offline host example and verify packaged instructions |

No matching rules, acceptance-view or six-score format was found in the current source or tests. New CLI handlers belong in the established command groups. Record paths and layer assignments at each spec gate.

## 4. Obligations, deliverables and gates

The following are proposed targets. Record numbers link to the preceding milestone. Each row owns its cited residuals even where the decision is to preserve a limitation.

| Gate | Source | Required result |
|---|---|---|
| P1 · Actionable validation | 028 PA6-Q3, amendment 6 F4, #440 requests 1–3 | Verify both aggregate messages and a sound role-order suggestion in text and JSON. Same errors and exits. Follow each repair to validation 0 and evaluate the filtered sum. No parallel fix while #440 is active |
| P2a · Binding correctness | [022](../../ontology-from-questions/022-entry-review.md) E-Q1–2, [findings 6, 7, 14](../../ontology-from-questions/notes/reviews/entry-U3-needs-r3/FINDINGS.md), 019 R2-Q3 | Inline and bound constants agree. Permuting repeated atoms or renaming variables preserves outcomes. Preserve equality of repeated head positions through nested unfolding. Prove coverage of competing fits within bounds or return unchecked. Include a conflicting fit and a true counterexample |
| P2b · Limits and evidence | 022 E-Q3–5, findings 16–24, [025](../../ontology-from-questions/025-phase-U5.md) U5-Q3 | Exercise Rational, Float, Number and Duration independently with evaluator-admitted witnesses or explicit unsupported outcomes. Accept safe explicit string tags if approved, reject unsupported tags. Tighten all seven test findings against independently wrong results, including disclosure and truncation. A root without a citable passage must give a located refusal, never fabricated provenance |
| P3a · Decisions and catalogue | [023](../../ontology-from-questions/023-phase-U3.md) U3-Q2–5 and gate rules | Reproduce rejection followed by repeat growth. Preserve the rejection in the log and disclose whether growth consumes it. Interrupt before and after each replacement at both checkpoints. Verify exact recovery or a safe stop with restoration instructions on unknown bytes. Compare T01/T02 to targets.yaml independently. Measure comment runs at 60/120/240/480 KiB and the reader cap. Escalate a regression in shared parsing separately |
| P3b · Composed growth | [024](../../ontology-from-questions/024-phase-U4.md) U4-Q1–3, 025 U5-Q1–2, Q5 | Drive from-reply, preview and apply on a pinned vocabulary. Reuse included IDs once, preserve the pin and validate. Test candidate-only constant hints and collision scope on asymmetric uniqueness. Preserve the three explained keeps, reject stale evidence and refuse restructuring a confirmed dependency. Identify which file owns each family member without exposing absolute paths |
| P4 · Question rules | U6 O1–2, O7, O11 and r4 OQ2d/OQ4a | Port rules, cases and worked skill. Use existing joins, exact arithmetic, negation and aggregates. Require Q11 sum 37850000, Q12 Alderbrook, Q13 Cobwell by relative growth and Q14 count 2. Correct claims through gnd check exit 0, four wrong claims 1. Test the two-winner tie, subset changes and set isolation. Reject reported results with hidden computation. An unavailable, inexpressible or untested question cannot pass |
| P5 · Acceptance | U6 O3–6, O8, O11 and r4 OQ3d/OQ4a | Use confirmed mandatory and mandatory-disjunctive verdicts. On the ledger's 41 observations name only C-X1, C-X2, C-X3 with the missing measure, period and scope respectively. Keep 38 usable. Leave the input byte-identical. Drop obsolete derived claims from the separate view. Check Q01/Q02 independently and all 14 questions, 18/18 cases on **each** of clean and augmented views |
| P6 · Scores | U6 O9–11, r4 OQ4b, ledger extraction-errors | Produce the counts below and six exact fractions. On clean data all six equal 1. Test unequal precision and recall denominators, one-to-one duplicate matching, missing and multiple measures, empty expected answers, no cases and bad fractions. Attaching scores preserves every other readiness field and exit |
| P7 · Host proof and guidance | [027 findings 1–7](../../ontology-from-questions/027-phase-U7.md#findings), 028 U7-Q1–3, U4-Q4 and U5-Q4 | Replay a fresh offline run with the public commands. Show one held gap without model change, amendment and rerun, decision, family keep and review, then readiness. Reproduce the marina distinction in §2 and verify counts 4 and 2 by pier through rule cases. A wrong count must fail. Include a second domain. Document the limitation of population-wide output |

Use the [regression ledger](../../../../tests/fixtures/ontology-from-questions/regression/expected/ledger.yaml) and [answer key](../../../../tests/fixtures/ontology-from-questions/regression/expected/answers.yaml) as independent inputs. Do not generate expected results from candidate output. Port the acceptance-dependent tests of the parked rules module in P5. The parked acceptance tests themselves require the P4 rules module. Preserve Q08's two share rows and one amount-only row. Keep Q12/Q13 in case coverage even though the current 15 needs do not include dedicated entries for them.

| P6 field | Planted errors, proposed raw ratio | Comparison |
|---|---|---|
| recall | 36/38 | right over expected observations |
| precision | 36/38 | right over extracted observations |
| captions_on_one_measure | 36/38 under D5 | expected source units with exactly one extracted measure over all expected units |
| needs_that_rejoin | 13/15 | all linked questions covered and all their cases right, over all declared needs |
| rules_that_run | 18/18 | cases returning at least one row over all cases |
| answers_right | 16/18 | exact case matches over all cases |

Serialize in lowest terms as text. Whole numbers have no denominator. Refuse zero denominators. An expected empty answer may be right without contributing a nonempty run. Pin Q04 and Q11 as wrong, N04 and N11 as failing to rejoin. Compare by declared role types, match each expected instance at most once and never drop a failed case from the denominator.

## 5. Documentation, skills and compatibility

- P1 checks the reference section “Exact aggregates in derivation bodies” and fact readings in `gnd-orm-core/references/representation-format.md`. P2 owns `needs-format.md`. P3 owns `decisions-format.md`, `catalogue-format.md` and checkpoint, gap and resolution sections of `gnd-ontology/references/run-format.md`.
- P4 introduces `gnd-question-rules` with its rules and cases reference, a worked tool-hire example and routing. P5 adds the acceptance reference and catalogue instructions in `gnd-populate` and `gnd-extract`. P6 adds the scoring reference and the optional readiness input. Stage skill links and examples only when their commands exist.
- P7 owns `gnd-question-spec` steps 5–8, `gnd-ontology` specification mode, the readiness headline in run-format.md and [the how-to](../../../../docs/how-to/build-a-model-from-questions.md). Show `--interval`, `--record-review`, decisions, resolutions, keeps and both held exits (checkpoint and gap-report return 1). Explain why replies carry no catalogue population and how to identify unnamed events without inventing evidence. Route parameter selection to cases. No separate graphics are required.
- Each owner updates affected formats, disclosure, entry-point and release documentation, component and query inventories, pins and package data in the same change. P4 checks AGENTS, both marketplace manifests, goal catalog, migration table, wheel inventory, installer-generated discovery links and doctor. P7 repeats installation and example checks in a clean target. Never hand-edit links.

## 6. Risks and required controls

| Failure | Control |
|---|---|
| A second validator or a hint based on an example | P1 uses public diagnostics and checks the proposed repair on a different model. Test ambiguity, repeated roles and malformed inputs |
| A false pass after a bounded search | P2 retains 1 MiB, 128 needs, 256 evaluations per need, 1024 per file, 256 unfolded atoms and 100000 search steps per documented search. Exercise both sides of every boundary. Keep protected needs out of comparisons |
| A stale or partial checkpoint | P3 verifies byte identities before restoration, including concurrent edits and interrupted later checkpoints. No unattended repin or automatic replacement of unknown files |
| Parked code diverges from its spec | P4–6 separately review ports against integrated source. Test includes, fixed references, rosters, subtypes, multiple roles, malformed data and both disclosure modes. Never publish a view or grade when required evidence is hidden or incomplete |
| Legal files multiply work | At P4–6 spec gates size the joint budget for distinct parameter sets, evaluator calls, expansion and output. Candidate ceilings are 4 MiB per rules/cases file, 500 questions, 5000 cases, 1000 set members, 10000 rows per result and 1 MiB per scoring sidecar. These alone do not bound total work. Use batches of at most 64 requested extensions. No unmeasured throughput claim |
| A fixture proves only itself | Each phase adds a discriminating negative and a shipped unrelated model. P4–6 include the approvals or staffing models alongside the new example. P7 uses independent expected rows and fresh run files, never reads retained planning evidence from tests |

## 7. Out of scope

No merge of the parked branch, private corpus, extraction benchmark, paid host run, new aggregate syntax, automatic correction, change to the ORM grammar, parameter flag on needs check, or revival of the predecessor's dropped five-case live proof. Preserve existing document-growth mode. No release, certification, publication or repository-policy change.

## 8. Execution, approval and review

Follow [contribution rules](../../../../CONTRIBUTING.md) and the installed dvtm milestone protocol. Plan and close each require the maintained full GND panel at the project's four-reviewer bar, explicitly selected, and a separate owner ruling over current bytes. No prior opinion transfers. Record the plan path, SHA-256, reviewed digest and dispositions in NNN-plan-gate.md only at ruling.

Every numbered phase has its own harvest, spec, owner decision, implementation, focused verification, independent diff review in another tool via stdin, refactoring review and NNN-phase-N.md. Select the driver and commands at each spec gate. Check the commit hook and applicable project controls at entry. Arm private token capture for that worktree and phase before implementation, require a fresh live driver check before edits and its successful completed-run check after each turn. Missing observation blocks completion. Keep private identifiers out of Git.

Reproduce findings with a failing control before repair. Ask for an unseen legal input for any new matcher, split, slice or special case. Triage blocking, hardening and completeness separately. Budget one initial and at most one authorized repair round per artifact. Apply the convergence ledger before repetition. Stop if over half the findings arose from the previous repair, most concern completeness, or same-seat counts stay level or rise for two successive rounds as severity drops. Escalate remaining blockers. Changed bytes require fresh evidence.

Use explicit paths on a topic branch and a PR for delivery. Merge, publication and certification require separate authority. At close, replay §9 on the integrated tree, retain exact commands, exits, summaries, input identities, review dispositions, limitations and refactoring decisions. Sweep all inherited and new questions to evidence, accepted residual with owner, or named deferral and target. Record the independent review and close ruling in NNN-milestone-close.md.

## 9. Verification story

P1 uses the v62 scenario model. A comparison reading the input of a sum produced two errors (exit 3), a swapped reading one error (3). A lower rule filtering at 110 on samples 100, 100, 120 produced exactly 200 through the public extension API. These were temporary authoring probes on the base. Later results below are targets.

| Phase | Direct and affected selection under tests/ | Observable result |
|---|---|---|
| 1 | test_questions_feedback_validation.py, model validation, v62 validation and aggregation, OQ date aggregates, disclosure | P1 and [spec §8](phase-1-spec.md#8-tests-and-verification-selection) |
| 2 | test_oq2a_needs_check.py, test_oq_other_domain.py, needs review and growth consumers | P2a/b, exact outcomes on staffing and approvals, unchanged unaffected ledger rows |
| 3 | test_oq1b_catalogue.py, test_oq2c_decisions.py, test_oq1d_run.py, test_oq2b_gap_report.py, test_oq3c_restructure.py | P3a/b, held checkpoint 1, resolved 0, invalid decisions 3, changed write target 74 |
| 4 | proposed test_oq2d_rule_forms.py and test_oq4a_question_rules.py, needs, CLI, reference and package consumers | P4, six worked cases pass, missing, surplus and unavailable outcomes fail |
| 5 | proposed test_oq3d_acceptance.py, rerun P4 with both accepted views, verification and disclosure | P5, no writes to inputs, no protected identifiers, view reloads |
| 6 | proposed test_oq4b_scores.py, measurement and readiness consumers | P6, exact raw and reduced counts, invalid score report 3 |
| 7 | proposed test_questions_feedback_workflow.py, test_oq3a_question_spec.py, test_oq3b_specification_mode.py, replay and installed skills | P7, unchecked need 4, held readiness 1, cleared 0, incorrect case 1 |

Select exact later commands with their specs. Run the affected selector and the project's entire structure guard block on changes outside planning. Require repository-wide lint and strict component checks. On this base `uv run ruff check --statistics` reported 116 errors (exit 1). Separately, the scaffold reference test fails on the prior milestone. Its document checker found missing links in seven predecessor documents on this base, including the unpublished intake linked from 019. Resolve that upstream without exposing private inputs or modifying historical records here. The predecessor's narrower exception in amendment 4 D2 expired. Until the base is repaired or the owner rules on D7, the lint gate remains red. No broad, reserved, native acceptance or live lane is selected. The main push workflow owns full default CI.

Proposed integrated exit commands and slow cadence follow. New test paths become available in their owning phases. Run the §9 direct selections again at integration, with exact final commands frozen before the plan ruling if changed.

```text
dvt-close {"phases":["phase-1","phase-2","phase-3","phase-4","phase-5","phase-6","phase-7"],"questions":["How are computed answers distinguished from checked input rows?","Which uncertainties prevent readiness or use of a view?","What source unit and denominator define each score?","What residuals remain from the predecessor and the phase records?","How were the inherited lint and scaffold failures resolved?"],"requirements":{"exit":"uv run pytest -q tests/test_questions_feedback_validation.py tests/test_oq2a_needs_check.py tests/test_oq_other_domain.py tests/test_oq1b_catalogue.py tests/test_oq2c_decisions.py tests/test_oq1d_run.py tests/test_oq2b_gap_report.py tests/test_oq3c_restructure.py tests/test_oq2d_rule_forms.py tests/test_oq4a_question_rules.py tests/test_oq3d_acceptance.py tests/test_oq4b_scores.py tests/test_oq3a_question_spec.py tests/test_oq3b_specification_mode.py tests/test_questions_feedback_workflow.py --tb=short","affected":"uv run python scripts/test_affected.py","lint":"uv run ruff check","index":"uv run python scripts/components_index.py changed --base main --strict"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Separate owner selection","reason":"Focused checks cover current contracts. Historical replays and exhaustive tree scans are separate."}}
```

## 10. Decisions for the owner

All answers below are proposals. Inclusion of U6 is settled. Its former delegated decisions are open here.

| ID | Conflict or choice | Proposed ruling and cost |
|---|---|---|
| D1 | PA6-Q3 and separate #440 work | Accept evidence on an integrated base. Coordinate with the existing change. If it stalls, reassign the fix explicitly before altering product files |
| D2 | 019 R2-Q3, E-Q1–5, U5-Q3 | Keep bounded synthetic probes for storage. Support safe scalar tags and typed witnesses where feasible. Prefer explicit unchecked or refusal over unreliable inference. Replacing the method would need a new design |
| D3 | U3 gate rules and Q2–4, U4-Q1–2, U5-Q1–2 and Q5 | Keep first confirmation, cross-include limits, log-only rejection, candidate labeling, narrower collision scope, three reasoned keeps and confirmed-rule refusal. Add ownership to the packet and recover interrupted decisions when identities agree. Automatic suppression or relaxed confirmation would change growth policy |
| D4 | U6 prose says one result. Parked Q08 uses two shapes. U6-Q1 proposes existing forms | Allow one question with multiple typed result projections sharing parameters, union by column names and values. Use set facts and existing forms. Single-result-only would lose one Q08 alternative or require a new encoding |
| D5 | Ledger counts 19 printed lines. Parked scorer uses 38 document and full line-reference pairs | Prefer explicit source roles and 38 cells. Both give 18/19 here. Require a two-cell line with one missing cell to distinguish them before changing any ledger wording. The isolated example scores 1/2 by cell and 1 by line. Retaining line semantics requires an explicit line identity |
| D6 | U7-Q1/Q3, finding 7 and U6 acceptance | Check input rows and rule cases independently. Hold unchecked needs, retain v1 failed as all nonpasses and expose the unchecked subset with clear labels. Distinguish unresolved acceptance from usable. A strict disjoint headline needs versioning. Case parameters cover the request without changing population output |
| D7 | Lint and the scaffold link guard fail on the current baseline | Keep the full gate and repair upstream separately. Any scoped exception requires a dated ruling, changed selection and recorded residual before acceptance |

**Earlier residuals.** PA6-Q1 and PA5-Q2 are historical after PR 439, PA5-Q1 ended at the cut, and PA6-Q2 is taken up in P4–6. Carry the earlier 019 sweep forward by reference. P2 checks U2-Q1/Q4/Q6/Q9, R2-Q1 and R2-Q2 against current composition, name mapping and tests. P4 checks U1-Q6 and the OQ0-Q1 coverage boundary. Split fixture support before extending the old regression helper. Keep unrelated DateTime comparison and exit-policy issues, parser promotion, test cost and shared tooling maintenance with their existing owners unless a phase depends on them. Do not count the old 1712-test run, a parked test, or a retained panel opinion as successor evidence.
