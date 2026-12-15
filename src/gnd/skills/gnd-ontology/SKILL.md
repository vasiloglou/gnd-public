---
name: gnd-ontology
description: Use for one growing ontology across documents, including questions about what to do next within an ongoing corpus run. Review within-model redundancy, act on shape and kind reports, pause at early or scheduled checkpoints and resume after reviewed keep or authorized apply. Early review is due when several readings share role players or entity types outnumber fact types. Verify on held-out data. For independent roots use gnd-merge. For a fixed model use gnd-populate.
---

# Grow one shared ontology

For a request limited to redundancy inside one grown model, start with the [single-model consolidation procedure](../gnd-consolidate/SKILL.md#discover-correspondences). Return the requested review or proposal. Corpus growth starts with the ordered training documents, one authored root, and a separate held-out document. Bind each input to its ID and content digest. Check for overlap by digest, including under a different filename, before admitting a held-out result.

## Document rounds

1. Follow the [unattended growth procedure](../gnd-model-from-text/references/unattended-growth.md) for one document at a time. Bind additive proposals to the current root. Growth replies supply located samples for new declarations. A standalone author's computed-head claims and a fixed-model extraction have their own population contracts.
2. Inspect shape and kind reports before the next proposal. For each shape match compare the source meanings and choose reuse, keep distinct with a reason, or nominate for consolidation. Record how flagged kinds were handled. Preserve prior evidence and qualified meanings.
3. After a completed round, persist the ordered completed document IDs and digests, resulting model digest, last reviewed document count, and any pending checkpoint with its reason in the host's durable run evidence. The default interval is ten completed documents since the last reviewed checkpoint. Review sooner when several candidate fact types share role players or the entity-type count exceeds the fact-type count. Record a host-selected interval at the start of the run.
4. At a due checkpoint, pause before another growth round and review the whole model. A skipped or overdue checkpoint leaves the run incomplete. Use the single-model consolidation procedure for located decisions. Apply only with scoped authorization. A declined proposal leaves a pending decision unless the reviewer explicitly chooses to keep the existing declarations. Record a reviewed keep or a completed authorized apply, its bound input and resulting digest, and the reviewed document count.
5. On resume, match the ordered input prefix and current model digest to the host record. Resolve an interrupted apply against its existing journal before advancing. A mismatch requires reconciliation. A pending checkpoint resumes review. A completed checkpoint resumes at the first unprocessed document. Reopening the same record must neither repeat an applied decision nor count a document twice.

For pair-overlap evidence from discovery, use [learn](../gnd-learn/SKILL.md). For a specific edit to an existing model use [change](../gnd-change/SKILL.md).

## Frozen-model verification

At the end of training, review any documents added since the last checkpoint before freezing the final model. A reviewed decision on a continuing entity-count imbalance satisfies that trigger until the counts cross back and diverge again. After consolidation, populate the fixed authored root with the [document extraction operation](../gnd-populate/SKILL.md). Freeze the reviewed model digest for held-out extraction. Keep the held-out document out of training, revision and checkpoint choices. Report the verification band and retain its bundle, population and sidecar.

Report two fractions with counts. For the first, divide grown fact types supported by at least two distinct training documents by all grown fact types at the freeze. Count each fact type once and exclude seed-only declarations. For the second, divide verified held-out rows landing in fact types already supported by a training document by all verified held-out rows. Bind support to the frozen root and its source evidence. Report an unavailable ratio for a zero denominator. Report an unsuccessful extraction separately. A paused or unverified run cannot claim completion.

## Specification mode

Use this mode when the corpus is a specification written to answer a known set of questions, and the model is done when it answers them. The [question specification](../gnd-question-spec/SKILL.md) supplies the needs file and the closed vocabularies before the first round. The rounds are the document rounds above, with four differences.

1. **Start from the needs.** Give the needs file to `gnd ontology run init --needs`. Before the first round, `gnd needs check`, `gnd needs review` and `gnd catalogue check` exit 0 on the vocabulary model of the specification. After the checkpoint decisions, the first two run again on the grown model.
2. **Stop on a gap.** A reply that cannot place a passage reports a `specification_gap` in place of a guess. `gnd ontology run round` records the round as held, and the run waits for an amended document and a rerun. Never fill a gap from general knowledge.
3. **Keep the open questions.** Each question a reply asks stays listed in the gap report until a resolution answers it or keeps it with a reason.
4. **Confirm at the checkpoint.** The checkpoint packet lists the proposed rules. `gnd ontology run decide` confirms, changes or rejects each one. A rule nobody decided stays proposed and is not relied on.

Six design checks decide whether the model is ready. Each has a command, and none is a matter of opinion.

| Design check | Command | Held when |
|---|---|---|
| Each answer has one grain, and its parts join | `gnd needs check` | a need fails |
| A value the questions fix is in its closed list | `gnd needs review` | a value is outside its list |
| A closed list has a definition for each value | `gnd catalogue check` | a value lacks one |
| A thing has an identity, a figure has one home, a required part has a rule | `gnd ontology gap-report` | an item is uncleared |
| Fact types that overlap are consolidated, tied by a rule or kept with a reason | `gnd ontology run checkpoint` | a family has no outcome |
| Rules are confirmed by a reviewer | `gnd ontology run decide` | the packet lists a pending rule |

A family that should be one thing is consolidated with the [restructuring](../gnd-consolidate/references/restructuring.md) decision of the consolidation procedure. A family that is rightly two things is kept, with the reason, in the keeps file.

`gnd ontology run readiness` gives the result. Report its headline: how many needs pass, how many items are uncleared, how many families lack an outcome and whether the checkpoint is held. Report the document-support count and the kind grades as diagnostics only. They describe the growth, and they do not say whether a question can be answered. [examples/specification_replay.py](examples/specification_replay.py) runs one small made-up run through every step with the commands: the three entry checks on the specification, one round, the decisions, the checks on the grown model, the gap report and the readiness report.

`gnd ontology run init|round|status|checkpoint|readiness` keep the run evidence of step 3 and apply the due rule, and `gnd ontology gap-report` lists what a model still leaves open; the [run format](references/run-format.md) defines their files. The [host replay example](references/host-replay.md) gives executable checkpoint decisions and both count calculations for a host that already has verified evidence.
