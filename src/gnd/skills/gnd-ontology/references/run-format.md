# The run record, the checkpoint packet and the gap report

This page is the normative home of six formats: the run record `gnd-run-v1`, the status
report `gnd-run-status-v1`, the checkpoint packet `gnd-checkpoint-packet-v1`, the gap report
`gnd-gap-report-v1`, the resolutions file `gnd-resolutions-v1` and the readiness report
`gnd-readiness-v1`. The commands that read and write them are
`gnd ontology run init|round|status|checkpoint|readiness` and `gnd ontology gap-report`.
The rule that says when a review is due is the one the [skill](../SKILL.md) states under
"Document rounds"; the commands apply it and add nothing to it.

Every file here is JSON, read under a cap of 4194304 bytes, with a closed set of keys. A
file that does not read, an unknown key or a value of the wrong kind exits `3` and writes
nothing. A missing file exits `66`. A file that cannot be written exits `74`.

## The run record

A run record sits in the run's directory. Every path in it is relative to that directory,
uses `/`, and stays inside it; the commands refuse a symbolic link at any step from the
run's directory down to the file.

| Key | Meaning |
|---|---|
| `format` | `gnd-run-v1` |
| `model` | `path` of the authored root, `sha256_at_init` when the run began, and optional `rekey_history` for recorded key changes |
| `interval` | completed documents between two reviews; default 10 |
| `needs` | optional path of the run's needs file |
| `document_type` | optional id of the object type that stands for a source document |
| `documents` | the ordered inputs: `id` (the file name), `path`, `sha256`, and `amends`, the id of the document an amended one replaces, or null |
| `rounds` | one entry per recorded round, in order |
| `checkpoints` | one entry per recorded review |

A round entry holds `round` (its id), `document`, `reply_sha256`, `outcome` (`applied` or
`held`), `model_sha256` (the root's digest after the round), `reused` (the `object_types` and
`fact_types` the reply named and the model already had), `host_drops` (the entries the
translation dropped, each with `kind`, `id` and `reason`), and `open_questions` (each with
`note`, `quote` and an optional `step`). A held round also holds `specification_gap`, with its
`note` and the located `span`. A rerun holds `rerun_of`, the id of the held round it answers.
Every round entry holds `excess_entities`, the state of the entity-count signal after it.

Recording a round or a review after a key change saves `model.rekey_history`.
It lists the SHA-256 digests of the completed re-key and undo entries in
journal order, each serialized as canonical JSON. The verified history must
start with this sequence. New decisions may extend it.

**Reader compatibility.** The format remains `gnd-run-v1`. This reader
accepts older records without `model.rekey_history` and checks the available
journal. Applying a re-key leaves the run record unchanged. The next
recorded round or review saves the history, including any undo. Older
readers that only recognize `path` and `sha256_at_init` reject the updated
record with `run.model: has unknown keys rekey_history` (exit `3`).

Upgrade every reader and writer that shares the run before the first
re-key. If you need to return to an older version, restore a complete
pre-re-key copy of the run directory, including the model and its evidence.
Removing the field would discard the check for lost or replaced history.

A record states a history that can have happened, and one that cannot is refused: a document
has at most one applied round, a rerun names an earlier held round that no other round has
answered, and a checkpoint counts no more documents than have an applied round and no fewer
than the checkpoint before it.

A checkpoint entry holds `documents_reviewed`, `model_sha256` and `excess_entities`, the
state of the entity-count signal when the review was recorded.

`gnd ontology run init RUN --model MODEL --document FILE ...` writes a new record and refuses
an existing one. `gnd ontology run round RUN --reply REPLY --round ID [--proposal FILE]
[--round-file FILE]` records one round after its proposal was applied; the reply is read
again, so a reply that `gnd evolve from-reply` refuses is refused here. An applied round
names its proposal with `--proposal`: the proposal's id is the round's, it starts from a
model digest at the end of the recorded changes, and the model as it is must be the one the proposal
makes, including any later recorded decisions or consolidations. For a growth reply
that appends samples, the proposal's `sample_document` and the added citations
must match the digest of the registered document. A model changed
any other way is never recorded as a round's; a held round names no proposal. A document is counted once. A reply that
declares a specification gap is recorded as `held`, and the model must not have moved. A
later round answers it with `--rerun-of ID`; a later reply about the held document itself is
recorded only that way. `--amended-document FILE --amends ID` admits the amended document a
rerun cites.

## The status report

`gnd ontology run status RUN` prints `gnd-run-status-v1`: the model's digest now and the one
the record accounts for, the documents with `completed`, the rounds, `documents_completed`,
`documents_reviewed`, `held_rounds`, the `signals`, the `due` reasons and `next`.

Starting from the last applied round's digest (or the initial digest), follow
the checkpoints of the root's decision log ([decisions format](../../gnd-orm-core/references/decisions-format.md))
and completed decisions in the root's consolidation journal, including a
[restructuring or re-key](../../gnd-consolidate/references/restructuring.md). A journal entry counts
only for a completed mutation whose evolution record beside the journal states the same
proposal and the same two model digests. An undo may return to an earlier
digest. The run follows each recorded transition in order at most once.
The path must account for held rounds and the latest review since that
growth, and reach the end of any consolidation history it traverses.
Only the final digest is current. Restoring an intermediate model from a
backup requires reconciliation, even if that version once passed review.
If a decision backup remains or the root matches the input of a logged
decision that changed it, status reports `reconcile`. Retry `decide` with
the same decisions file before growing or recording another round. If the
root was restored from an older backup, restore the root, reviewed file
and decision log together from one known checkpoint.
Growth refuses a candidate that would recreate the exact input of a
decision that changed the root, such as re-proposing an identical rejected
rule. The current model stays usable. Revise the proposal before retrying.
A `leave` changes no model and accounts for no digest. A log or journal that does not read
accounts for nothing. If the first journal write stops before publication,
an empty directory or leftover staging files alone allow a retry. A missing
journal alongside evolution records requires restoration. If the journal is unreadable, a re-key or undo lacks
its matching evolution record, or the recorded history no longer matches,
status reports `journal_issue` and requires reconciliation even when a
later round accounts for the current model digest. Restore the journal and
its original records before resuming growth or recording a review.

| `next` | When |
|---|---|
| `reconcile` | the model digest is unaccounted for or the journal evidence needs repair |
| `incomplete` | more documents were completed since the last review than `interval` allows |
| `review` | a review is due; `due` gives the reasons |
| `held` | a held round waits for its rerun and no review is due |
| `verify` | every document has had its round and the last review covers them |
| `grow` | none of the above; `next_document` names the next input |

| `due` reason | When |
|---|---|
| `interval` | `interval` documents were completed since the last review |
| `shared-role-players` | a fact type of a document completed since the last review has the same role players as another fact type |
| `excess-entities` | entity types outnumber fact types, and the last review did not record that state |
| `end-of-documents` | no document is left to grow and none waits on a held round |
| `incomplete-identifier` | a re-keyed instance lacks a complete identifier or its entity now participates in an unsupported subtype relationship, even if an older run recorded a clear review |

## The checkpoint packet

`gnd ontology run checkpoint RUN --out PACKET [--resolutions FILE] [--population FILE] [--keeps FILE]
[--nominations FILE --document FILE ...] [--record-review]` writes `gnd-checkpoint-packet-v1`: `run_sha256`, `model_sha256`, `due`
(`next`, `reasons`, `held_rounds`), `finder` (the whole output of `gnd consolidate candidates`
for the root), `gap_report`, `pending_rules` (the rules that await a decision, as `gnd
ontology run decide` identifies them), `families`, `without_outcome` and `held`. A root that
is not unattended has no pending rules.

At every checkpoint, including an interval or early review, resolve name-keyed
entities **before** confirming rules that move them or their facts into the
reviewed include. Use the [re-key procedure](../../gnd-consolidate/references/restructuring.md)
while the root owns the declarations. Refresh the packet after applying or
undoing a key change. If a previous confirmation already moved a declaration,
review a separate amendment at the owning model and update the pin through
the authorized workflow. Do not edit a pinned file in place.

After a re-key, every inline occurrence must have a value for each identifier
component, including when the component facts move into a reviewed include.
The ordered roles must resolve to the reviewed key, each component must
remain functional, and distinct instances must have distinct tuples.
Growth checks this before publishing a proposal, additive preview and
apply repeat it, and recording a round verifies the resulting model.
Status repeats the check
and reports `identifier_issue` on failure. The checkpoint includes this
message under `due` and stays held, so readiness cannot pass. Review
the cited fact and its source before continuing. Undo cannot overwrite
later changes to affected facts.

A family is a group of fact types that overlap: one the finder reports with the signal
`role-players` or `contained-parts`, or one a nomination names. A group the finder reports
by wording alone is not a family. The packet's finder reads the whole vocabulary of the root,
with the fact types of its pinned includes. A group whose members are all in pinned includes
is reported with `leave` as its only action, and it is a family like any other. A nominated
group is read from the `--nominations` file, with the documents it quotes. Each row of
`families` holds `group_id`, `signal`, `members` and one `outcome`.
For every active family, `owners` maps each member id to `root` or the
loader's logical include identifier, such as `includes[confirmed]`. Nested
includes use the logical id sequence, for example `includes[["base","terms"]]`.
These names identify declarations without exposing host paths. Active groups
awaiting review carry `evidence_sha256`. Historical consolidation rows have
no current ownership map. A reviewer must resolve confirmed dependencies
before restructuring a member they reference.

The packet reports the following outcomes.

| `outcome` | When | Also in the row |
|---|---|---|
| `consolidated` | a completed decision of the root's consolidation journal changed the group, the journal entry is one the record accounts for, and the finder no longer reports the group. Its members may be gone from the model, so the journal is where it is read | `into`, `decision` |
| `tied by a rule` | a confirmed rule references two or more members as fact types, or the derivation rule of one member reads another. A quote or a rationale that spells a member's id references nothing | `rule` |
| `kept with a reason` | the `--keeps` file holds the group with its present evidence | `reason` |
| null | none of the above | `keep_stale` when a keep was given for other evidence |

`without_outcome` counts the rows whose outcome is null. A proposed rule ties nothing, and
neither does a rule on one member alone.

The packet is `held` while the gap report has an uncleared item, a family has no outcome
or a re-keyed instance has an incomplete identifier. The command then exits `1` and prints
the items, counts and review reasons. Otherwise it exits `0`.
`--record-review` appends a
checkpoint entry to the record and is refused while the packet is held. The packet is
written first: a packet that cannot be written records no review. `--out` may not name the
run record, a file the record names or an input of the command. A run whose `next` is
`reconcile` gets no packet.

The `excess-entities` reason is due while entity types outnumber fact types and no review
has seen that. A recorded review that saw the imbalance covers it only while it lasts: once
a later round leaves the counts level, a new imbalance is due again.

## The readiness report

`gnd ontology run readiness RUN [--resolutions FILE] [--population FILE] [--keeps FILE]
[--nominations FILE --document FILE ...] [--kind-report FILE ...] [--scores FILE]` prints `gnd-readiness-v1`. It builds the checkpoint packet, without
writing it, and runs the round-trip check of the [needs format](../../gnd-orm-core/references/needs-format.md)
over the run's needs file.

| Key | Meaning |
|---|---|
| `ready` | true when at least one need is present, every need passes and the checkpoint is clear |
| `headline.needs` | `status` (`checked`, or `no needs file`), and counts `total`, `passed`, `failed` and `unchecked` |
| `headline.uncleared` | the gap report's uncleared count |
| `headline.families_without_outcome` | the packet's `without_outcome` |
| `headline.checkpoint_held` | the packet's `held` |
| `needs` | each need with its `outcome` |
| `diagnostics.document_support` | `fact_types`, and how many are `cited_by_two_documents` and `cited_by_no_document` of the run |
| `diagnostics.kind_grades` | for each `--kind-report` file, the entity types it grades: `report`, `id`, `evidence_grade` |

With `--scores`, the optional `scores` field holds a checked historical
[score report](../../gnd-question-rules/references/scoring-format.md).
The packaged readiness policy receives only need outcomes and the checkpoint hold.

The headline reports storage readiness. `failed` equals `total` minus
`passed`. Its `unchecked` subset counts needs whose own outcome is
`unchecked`. One pass, one unchecked need and one other failure give
`total` 3, `passed` 1, `failed` 2 and `unchecked` 1. With no needs file
all four counts are zero. An empty needs list is invalid input (exit 3).
A clear checkpoint alone cannot establish readiness or answer correctness. The diagnostics say how the
growth went: a fact type that one document cites, or an entity type a kind report grades
`insufficient`, is not a failed need and does not make a run unready. A `--kind-report` file
is a preview that holds a `kind_report`, or a kind report itself. A run without a needs file
is never ready. The command exits `0` when the run is ready and `1` when it is not.

### Readiness examples

From the project root after installing the skills, use a fresh workspace
outside the skill directories. A symlinked skill points into the package.

```sh
python .codex/skills/gnd-ontology/examples/specification_replay.py "$PWD/marina" --marina
```

Compare these snapshots under `marina/` for the same model and recorded review.

| Evidence | Needs passed | Failed | Of those unchecked | Checkpoint held | Readiness exit |
|---|---:|---:|---:|---|---:|
| `unchecked.json`, computed count in the need | 0 | 1 | 1 | no | 1 |
| `ready-before.json`, input rows in the need | 1 | 0 | 0 | no | 0 |
| Same rows and `--scores scores.json`, omit `--keeps` | 1 | 0 | 0 | yes | 1 |

From that workspace reproduce the last result, then supply both files.

```sh
gnd ontology run readiness run.json --resolutions resolutions.json --scores scores.json
gnd ontology run readiness run.json --resolutions resolutions.json --keeps keeps.json --scores scores.json
```

The second command exits 0. Compare `wrong.json` and `correct.json` for
the separate answer checks. The North count of five fails even though
the run is ready. Four passes because two visits belong to one vessel.

## The gap report

`gnd ontology gap-report RUN [--resolutions FILE] [--population FILE]` prints
`gnd-gap-report-v1` and exits `1` while an item is uncleared. The report holds `kinds`, the
total `uncleared`, the `unchecked` kinds and `resolutions_without_item`. Each kind holds a
`status`, its `items`, their `count` and how many are `uncleared`. An item holds `item` and
`cleared`, and the `reason` that cleared it.

| Kind | An item is |
|---|---|
| `unclosed-text-types` | a text value type a need fixes or joins on, in a positive or a negated atom, with no value list, that is not the key of an entity type |
| `name-keyed-entities` | an entity type identified by one text value, `name_type`, with no passage that states the key apart from the entity's own passage. With a population, `candidate_collisions` lists, for every role the entity type plays in a fact type of two or more roles, each instance that the rows relate to more than one partner (what the other roles hold) unless a uniqueness rule covers that role alone or keys the fact type from the other side by omitting that role |
| `unconstrained-fact-types` | an asserted fact type that no rule names |
| `constants-named-in-fact-types` | a candidate: a fact type that a need returns a value from while a constant of that need, listed under `constants`, restricts no role. Either the fact type's name or reading carries the constant's meaning, or the need's binding has left the constant out. The report reads no names: a reviewer decides which, and clears the item with a reason when it is the second |
| `needs-with-unused-constant` | a need with a constant that no atom of its binding uses |
| `open-questions` | an open question of a recorded reply, named `ROUND#N` |
| `figures-without-document-link` | a fact type that a need with constants returns, none of whose entity types plays a role beside `document_type` in any fact type |

The four kinds that read needs are `unchecked` when the run names no needs file, and the
last one is `unchecked` when it names no document type. An unchecked kind holds no items and
does not hold a checkpoint; the report says so in `unchecked`.

## The resolutions file

| Key | Meaning |
|---|---|
| `format` | `gnd-resolutions-v1` |
| `kept` | entries of `kind`, `item` and `reason`: the item is kept as it is, for the reason given. Not for open questions |
| `open_questions` | entries of `round`, `question` (its position in the reply, from 0), `status` and `reason` |

The statuses are `resolved by a change`, `kept with a reason` and
`sent back as an amendment`. An entry that matches no item of the report is listed in
`resolutions_without_item` and clears nothing. A resolution clears a gap item
only. A family keep needs its own reason and matching evidence. Stale evidence
leaves the family open unless a rule ties it.

## Limits

A quote is located in at most 1000000 search steps per reply, where every search for one
match of a quote is a step. The run record, the resolutions file and the population are each
at most 4194304 bytes; a command that would write a larger record refuses and leaves the
record as it was.
