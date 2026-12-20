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

Start with a [question specification](../gnd-question-spec/SKILL.md). Keep the document rounds and review triggers above. Use the [run format](references/run-format.md) for the record, packet, resolutions and readiness examples.

1. **Check the vocabulary.** Require `gnd needs check`, `gnd catalogue check` and `gnd needs review` to exit 0. Keep the catalogue with the reviewed vocabulary. Growth replies cite declarations and samples but carry no reference population. Pin a reviewed population separately where needed.
2. **Start and record rounds.** For example, run `gnd ontology run init run.json --model model.orm.yaml --document requests.md --needs needs.json --interval 2`. Use the existing IDs. If an unnamed event lacks a source key, request clarification with a located `specification_gap`. Record the held reply with `gnd ontology run round` without applying a proposal. Verify the model digest is unchanged.
3. **Resume from evidence.** Translate, preview and apply the amended reply. Record it with `--rerun-of gap --amended-document register.md --amends requests.md`. Follow `gnd ontology run status`. The original document can still need its own applied round.
4. **Review.** Read `gnd ontology run checkpoint` and `gnd ontology gap-report`. Each exits 1 while held. Use `gnd ontology run decide` to confirm, keep proposed or reject each pending rule. Run `gnd needs check` and `gnd needs review` again on the grown model. Resolve each gap, including open questions. Refresh the packet after decisions before copying family evidence.
5. **Record the review.** For a populated name-keyed entity that needs a compound identifier, use `--rekey ENTITY` in the [single-model driver](../gnd-consolidate/references/restructuring.md). For a family that describes one event in parts, use restructuring, tie members by a confirmed rule or keep distinct meanings with a reason. Supply `--resolutions` and `--keeps` as needed. Repeat the clear checkpoint with `--record-review`. Follow status until it says `verify`.

Read `gnd ontology run readiness` with the same evidence. Report passed and failed needs, the unchecked subset of failed, uncleared items, families without an outcome and the checkpoint hold. Document support and kind grades are diagnostics. For a computed question bind its input rows and put the calculation in a derived fact type. Use `gnd accept` to make a view and `gnd rules check` to check answers for individual case parameters. `gnd needs check --population` shows every parameter value. A historical `gnd score` report cannot clear a hold. See [question rules](../gnd-question-rules/SKILL.md).

Run [specification_replay.py](examples/specification_replay.py) with an empty workspace for tool hire or add `--marina` for the amendment, family review and distinct count. Both use prepared replies offline. The [host replay example](references/host-replay.md) covers checkpoint scheduling and both count calculations for a host that already has verified evidence.
