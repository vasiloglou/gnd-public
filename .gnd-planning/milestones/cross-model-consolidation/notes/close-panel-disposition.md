# Disposition of the first milestone close panel

Codex approved. Claude, Qwen and GLM requested revisions. All four received the same three named artifacts at `67ca0834`. Gemini returned no JSON and Kimi exhausted its seven-day quota. The historical report preserves all seventeen findings. The checks below followed that review. [Panel](../013-panel.md) · [Validated synthesis](close-review-r1.md).

| Panel finding | Evidence and ruling |
| --- | --- |
| Claude 1, reused museum vocabulary | Confirmed. The two CC2 museum trials repeat a vocabulary already used by CC1 v4. They count as successful cross-file replays only. The follow-up uses original CC2 instructions with a new two-root, model-only ceramics vocabulary and a separately committed key. |
| Qwen 1, #372 edition, identifier and abstentions | Both final CC1 document trials explicitly classified Edition and Work as distinct, recovered all three Work/Publication/Paper pairs and excluded all four local key types. The single-root reader’s value-type injection test requires exit 3. The nine final CC1 trials made 21 assessments including one explicit `uncertain`, on the ambiguous intake/registry pair. The record lists all claims and work per run. |
| Qwen 2, reviewer selection | The owner explicitly named Fable 5.2 high. Fable is the model invoked through Claude Code, the selected terminal tool. The full diff review used a fresh session with a read-only file tool. The follow-up used another fresh session with no tools and reviewed only the repair. The phase ruling relies on both exact review subjects and the post-repair gates. The fidelity sessions used Claude Sonnet 4.6 and remain separate. |
| Claude 2, proposal-wrapper coverage | The blind artefacts, including all official renderings, are pinned. The fresh decision IDs in the reviewed-proposal wrapper are checked against its approval subject. Comparing the entire wrapper after normalising decision IDs remains an open hardening task for publication tests. The historical measurement decision, original approval and original receipt remain archived. |
| Claude 3, Qwen 4, GLM 1, archive and test provenance | Compared eight historical route, receipt and blind-basis files at `1d7557a2` and `24926b11`. Each pair is byte-identical. Both heads used the same 22-file required test selection. Four additional test cases explain the increase from 1,029 to 1,033 executed, comprising the two modalities of the scope guard, composed mutation and a linked parent. The earlier 1,088 passes belong to an earlier selection and code version. The later extended selection executed 1,150 tests and is recorded separately. |
| Claude 4 and Qwen 6, #365 original prose | The original fixture passes model-level publication and recovery. Its prose-fidelity claim fails for the missing B memberships. The positive measurement, type and direct-provenance claims belong to the separately approved fixture. The source roster and disjointness questions remain documented limits. |
| Claude 5 and Qwen 7, commands and outcomes | The original fixture, saved-approval replay, per-route ordinary checks and exact program version are identified below. On GND 0.6.0 all four routes publish the same model and population digests and pass ordinary checking and two-document validation. |
| Claude 6, unsupported zero-shot Recall join | On each of the four published destinations, projection follows each source occurrence into its actual target rows. Filtering those answers for a single occurrence carrying zero-shot, Recall and Bench2 yielded zero, as expected. |
| Qwen 3, work counters | With the documented role proposals and source texts each route completed at 755 items and 19 pairs. Reducing either ceiling by one returned exit 19. The stored counters on the leave replay count the actual completed decision in its own ledger. Transport and logical byte refusals before discovery are recorded separately. |
| Qwen 5, interrupted stage | The partial-stage control restarts with the same approved transaction, deliberately leaves its unverifiable private stage in place, publishes via a fresh stage and verifies exactly one completed receipt after two recoveries. The publisher provides no automatic garbage collection for that residue. This operational limit is recorded in the phase ruling. |
| Qwen 8, reference types and corpus failures | The reference-value merge regression checks the referring entity scheme and its inherited variants. The dedicated rerun includes the malformed identifier, root-to-seed leave and interruption controls. The two historical standalone rule-verbalization failures reproduced at `bee0334e`. They are carried as an open item for the rule-verbalization maintainer. No owner waiver is claimed. |
| Qwen 9, persisted leaves | Replayed a leave in the same fresh ledger across A+B, B+A and both encodings. Each route had zero re-offers of the left group, one stored leave, and the same evidence digest. The root-to-seed regression separately verifies both encodings and the reviewed successor. |
| Qwen 10, union form | The third semantic input form in the plan is a version 2 origin-carrying union. The reference form names the original inputs. The inline form embeds the original bytes. A+B and B+A exercise the separate-input form in each order. |

[Per-route checks, counters, unchanged archives and CC1 decisions](../evidence/close-controls/post-panel-checks.json) · [Phase and guard results](../evidence/CC3/verification.json) · [Exact byte boundaries](../evidence/CC2/byte-boundaries.json).

## Reproduction

On the topic branch use the source fixtures in `.gnd-planning/milestones/cross-model-consolidation/evidence/CC2/issue-365`. Run these four public discovery commands from that fixture directory. The same four routes were replayed on the repaired implementation.

```sh
gnd consolidate candidates A.json B.json --mappings role-proposals.json --document A.txt --document B.txt
gnd consolidate candidates B.json A.json --mappings role-proposals.json --document A.txt --document B.txt
gnd consolidate candidates union-reference.json --mappings role-proposals.json --document A.txt --document B.txt
gnd consolidate candidates union-inline.json --mappings role-proposals.json --document A.txt --document B.txt
```

The route test creates the review directory, submits the accepted role bindings and identity choices, saves each destination approval, withholds and cross-checks approvals, then publishes each route from its saved ledger. The recovery test restarts against the same approved destination. Their ordinary entry point is executable from the repository root.

```sh
python -m pytest -q tests/test_consolidation_publication.py::test_every_route_needs_a_destination_approval tests/test_consolidation_publication.py::test_recover_only_exact_atomic_publication
```

For a prepared review directory and its destination-specific authorization, run the driver from the fixture directory, substituting the exact prepared paths. Use the input route for which the destination was approved.

```sh
python -m gnd.evolve.consolidation A.json B.json --review-dir "$REVIEW" --mappings role-proposals.json --document A.txt --document B.txt --publication-choices "$CHOICES" --destination "$DEST" --approve "$APPROVAL"
python -m gnd.evolve.consolidation A.json B.json --review-dir "$REVIEW" --mappings role-proposals.json --document A.txt --document B.txt --publication-choices "$CHOICES" --destination "$DEST" --publish
python -m gnd.evolve.consolidation A.json B.json --review-dir "$REVIEW" --mappings role-proposals.json --document A.txt --document B.txt --publication-choices "$CHOICES" --destination "$DEST" --recover
gnd check "$DEST/model.orm.json" "$DEST/population.json" --format json
gnd validate "$DEST/model.orm.json" --require-documents --document A.txt --document B.txt
```

## Results after the panel

The code, fixtures, and key for the fresh trial were pinned before the first submission. Two independent Claude Sonnet 4.6 high sessions each recovered the three expected equivalence pairs and returned zero false equivalences. The finder and decision driver both exited 0 in each trial. The first session proposed one relation and used 691 items and 19 pairs. The second proposed four relations and used 712 items and 22 pairs. The inputs were presented in opposite orders. These are independent proposals, so their discovery work can differ. The earlier museum replays remain historical. [Frozen key and inputs](../evidence/close-controls/basis.json) · [Submissions and grades](../evidence/close-controls/blind-results.json).

The named reference-type, identifier, root-to-seed and recovery controls reported 11 passed. In the leave replay the single stored decision charged 719 items and 19 pairs. The mapped scan used the separate 755/19 budget on all four routes. The supplemental failures and the unnormalized proposal wrapper are carried to the rule-verbalization and publication maintainers, respectively. [Measured outcomes](../evidence/close-controls/post-panel-checks.json).
