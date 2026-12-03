# AC4 · Three-root publication and recovery

Owner approved the AC4 implementation and one Claude Opus diff review on 2026-11-30. The approved spec had SHA-256 58d6f55813a56ac24f3c8125b0dcae7203024d383ff370a3d208f3575bbfcf47. Phase base e4fdd810, tagged v0.6.3.

## Provenance and obligations

The [approved plan](authored-model-consolidation-plan.md) assigns the final acceptance workload to AC4 in sections 4, 6 and 9. The [AC1](../002-phase-AC1.md), [AC2](../003-phase-AC2.md) and [AC3](../004-phase-AC3.md) records supply the locator, uniqueness and derivation controls. The two plan panels reviewed earlier plan revisions. This phase spec has no independent review yet.

| Obligation | Acceptance case |
|---|---|
| Each reported equivalence must work alone, then in combination | T1 and T2 exercise all seven groups below with exact reviewed nominations. |
| Recompute source answers and recover every occurrence, rule and verdict | T2–T4 compare against independently authored expectations and source evaluators. |
| Preserve approval boundaries, atomic recovery, input bytes and discovery budgets | T3 and T5 check exits, receipt identity, refusal effects and source hashes. |
| Record complete outcomes and distinguish reporter evidence from public coverage | T6 records the run manifest, private-evidence gap for each group, and ordinary full-suite result. |

## Goal and fixture

Three independently validated, document-backed unattended YAML roots must pass inventory, review, preview, exact approval, publication and recovery through the shipped CLI with exit 0. The following columns use the reporter's root order and names. A dash means the root contributes no member. Each row requires its own successful publication with only that type group selected.

| Group | A | B | C |
|---|---|---|---|
| Work entity | Work | Publication | Paper |
| Backend entity | LlmBackend | LanguageModel | — |
| Claim entity | Claim | Claim | — |
| Percentage scalar | Percent | — | Percentage |
| Count scalar | Count | — | ItemCount |
| Backend name | LlmBackendName | ModelName | ModelName |
| Method name | — | MethodName | MethodName |

Give equivalent entities a reference value type supplied by the same pinned vocabulary so an entity-only run can succeed independently of the backend-name and method-name decisions. The pin supplies identifiers only. Keep derivation inputs and constrained facts root-owned. Use matching full scalar declarations on the positive measured pairs. A separate fixture changes only the unit. Use source spans for every sampled occurrence, including at least two row positions. Give equal entity keys explicit identity witnesses for every contributing pair in a selected group. Unselected groups retain source-local identity.

## Design and independent expectations

| Capability checked | Reuse |
|---|---|
| Destination preview and source projections | Component searches for “destination preview” and “source projections” identify evolve.consolidation. Reuse the public candidates and publication drivers, the reviewed nominations format, and v2 publication choices. |
| Recovery, attribution and replay | Use the receipt and public recover operation, origin-table.json, occurrences.json, per-origin views and verbalization/attributions.json. Reuse the failure-injection seam in test_recover_only_exact_atomic_publication for interrupted recovery. |
| Answers and rule validation | Use ModelIndex, the standalone extension evaluator and checker. Compare their results to a hand-written expectation table. Read YAML and JSON with the existing parsers. |

Proposed fixture and tests live under tests/fixtures/consolidation/ and tests/test_authored_model_acceptance.py. The evidence manifest lives under this milestone's evidence/AC4. Estimate three compact roots, a common vocabulary, supporting source documents, one expected-answer table, and 200–400 lines of driver and assertions. The phase introduces no public command or schema. The fixture builder, if needed, must emit the same bytes across runs.

Use one shared work key W1. In A, B and C its source-owned measurements are respectively (6,2), (8,4) and (9,3). Initial rates are therefore 3, 2 and 3. A strict threshold above 2 yields W1 in A and C. Give at least one contributor a second cited row. Include internal uniqueness on the work role of a carried measurement fact. In an independent population, append a different measurement for the same work and require the corresponding alethic failure. Change A's numerator to 2 in another population and require rates 1, 2 and 3. Assert all source tuples, spans, rule syntax and per-origin answers from the frozen fixture. The test expectations must not be generated from the publisher.

For the shared-tuple control, include a separately reviewed mapping of an unrelated asserted relation in the combined run, with explicit same-result approval for equal A/B observations. Verify one target tuple, two source coordinates, two physical document citations and both recovered projections. Keep that mapping out of the seven isolated runs. Do not map a relation used by a carried rule or internal key.

## Acceptance and verification

1. **T1 · Seven isolated runs.** Validate and check each root with its document. Inventory all three. For each group start a fresh review directory, nominate its exact member aliases, record acceptance, preview, approve, publish and recover. Check that the member types resolve to one destination type, and that all other local types retain their expected identities. Record all seven outcomes separately.
2. **T2 · Combined run.** Repeat with all seven groups and the reviewed shared-tuple mapping. Verify sources, declarations, role bindings, asserted tuples, both physical citations and all occurrence multiplicities. Independently invert the serialized fact map on rule atoms and ordered dependencies. Compare parsed source and recovered rule trees including terms, literals, ordering and aggregate arguments. Check source and destination answers and checker verdicts against the fixed table, then repeat the changed-population controls.
3. **T3 · Reversal and recovery.** Repeat the combined run in C/B/A order with a new destination, ledger and approval. Record both preview and receipt digests. Normalize aliases through each run's own origin table to (root, kind, local ID), retaining every contributor. Compare multisets of facts and occurrences, ordered rule syntax, answers and verdicts. Recover after an injected interruption through the public driver; repeat recovery and verify one installation, stable receipt and identical files.
4. **T4 · Oracle controls.** Removing one occurrence from the observed witness multiset must fail the comparison, even when the two rates still agree. Changing an operand must fail the rule comparison even if the sampled answer happens to stay the same. Reuse AC3's independent source evaluator and recovered-rule mutation test where applicable.
5. **T5 · Refusals.** Missing decision, wrong destination approval, incompatible units and an unsupported widened dependency must each exit 3 with a relevant diagnostic and no installed destination. For three roots sharing an entity key, omit one of the three pairwise identity witnesses and require refusal. Force partial candidate discovery with a low item or pair budget and require exit 19. Compare source and document SHA-256 before and after each route.
6. **T6 · Evidence.** Record reproducible CLI calls, exits, source hashes, decision and approval subjects, artifact hashes, expected and actual answers and per-group public verdicts. Run the new suite, affected consolidation and evaluator suites, strict components check, ordinary guards, and the full default pytest suite. Record failing nodes and verify new versus pre-existing failures at e4fdd810. The base has a previously reproduced archived-link failure and PyRel output pin mismatch. Keep any further failures visible in the phase record.

The private three-paper corpus is unavailable. The seven public analogues are the acceptance denominator. Each will have a separate private-replay entry marked unavailable. An unmet public positive keeps #379 open. The milestone close review and issue disposition follow the AC4 record.

## Proposed owner decision

Approve the fixture stories and expected outcomes in this spec as the implementation instrument. The phase exercises existing serialized formats and exit codes. The proposed alternative is to review committed fixture bytes before the acceptance driver is written. Use one independent Claude Opus review of the implementation diff, with no separate spec review. Any product defect that blocks a required positive should be reproduced and recorded against its source rule before changing the implementation.
