# Decisions on proposed rules

**Normative.** This page is the one home of the decisions file
(`gnd-decisions-v1`), the decision log (`gnd-decision-log-v1`), the report
(`gnd-decide-report-v1`) and what `gnd ontology run decide` does with them.
The reader is `gnd.decisions`.

An unattended model may only *propose* rules: each constraint it owns has
`status: proposed`. A proposed rule warns and never blocks. An owner decides
each proposed rule at a checkpoint: **confirm** it, **keep** it proposed with
a reason, or **reject** it. `gnd ontology run decide ROOT --decisions FILE`
applies those decisions.

## Proposal ids

Every proposed rule the root owns belongs to one *proposal*, named by a
proposal id:

- the rule's own `id` when it has one;
- otherwise `rule-` and 16 hexadecimal digits of the SHA-256 of the canonical
  JSON of its *host* and its *claim*.

The host is `model` for a rule in the root's top-level `constraints`, else
the fact type the rule is on (inline, or attached under
`fact_type_constraints`). The claim is every field of the rule except
`source`, `status`, `modality`, `rationale` and `provenance`. A rule whose
claim changes gets a new id. Two rules with one host and one claim are one
proposal: they say the same thing, and a decision on the proposal decides
both. Confirming it writes one confirmed rule and removes both from the
root.

A rule's own `id` names it for as long as the root keeps the id. A keep is
bound to the claim as well: when a kept rule's claim changes under the same
`id`, the keep no longer stands and the rule is pending again.

## The decisions file

YAML or JSON, at most 1 MiB, read by the guarded reader of data files.

| Key | Required | Content |
|---|---|---|
| `format` | yes | `gnd-decisions-v1` |
| `root_sha256` | yes | The SHA-256 of the root's bytes the decisions were taken on, lowercase hexadecimal |
| `decisions` | yes | A list of 1 to 1000 decisions |

Each decision:

| Key | Required | Content |
|---|---|---|
| `proposal` | one of the two | A proposal id |
| `rule` | one of the two | A locator: a mapping whose optional `host` and whose other keys must equal the rule's fields, and must match exactly one proposal of the root. Values are equal when they are the same JSON: `true` is not `1`, and `1` is not `1.0` or `"1"`. It may not name `source`, `status`, `modality`, `rationale` or `provenance`. `host` is a fact type id, or `model` for a rule of the model itself; a root in which a fact type named `model` holds rules is refused, since the word could then mean either |
| `decision` | yes | `confirm`, `keep` or `reject` |
| `modality` | for `confirm` only | `alethic` or `deontic` |
| `reason` | for `keep`; optional for `reject`; not for `confirm` | A text of at most 2000 characters |

```yaml
format: gnd-decisions-v1
root_sha256: "…"
decisions:
  - {rule: {host: model, type: value, object_type: term}, decision: confirm, modality: alethic}
  - {proposal: rule-80879c22eddedf99, decision: keep, reason: "a loan may have no due date yet"}
  - {rule: {host: loan_by_member, type: uniqueness}, decision: reject}
```

A file is refused (exit 3) when it has an unknown key, names no proposal or
several, decides one proposal twice, holds text that UTF-8 cannot carry, or
was taken on other bytes than the root now holds.

## What decide does

The root must be a valid model whose `source.mode` is `unattended`.

**Confirm.** The rule moves to the *reviewed file* with `source:
user-supplied`, `status: confirmed` and the decided modality. Its provenance
keeps the rule's `spans` and gains `added_at_step: checkpoint-N` and
`proposal`. What the rule constrains moves with it, because an included file
must validate on its own:

- the fact type of an inline rule, and the object types and fact types any
  confirmed rule names in its claim: under `object_type`, `supertype`,
  `subtypes`, `object_types`, `fact_type` or `fact_types`, at any depth. A
  name under the rule's `provenance` is not part of its claim;
- then everything those need, to a fixed point: the object types that play a
  moved fact type's roles or objectify it, the fact types its derivation
  reads or its `depends_on` lists, and each moved object type's reference
  value type and supertypes.

A rule that needs an element named in some other way is not moved wrongly:
the result would not validate, and the decide is refused.

Only elements the root owns move. Another proposed rule on a moved fact type
stays the root's own, attached under `fact_type_constraints`. A rule attached
to a fact type of another include cannot be confirmed here. Nor can a rule
whose moved elements need an element of another include: the reviewed file
would not validate on its own, and the decide is refused with nothing
written.

An external entity needs its identifier in the reviewed file. Decide the
identifying uniqueness together with any confirmation that moves the entity.
Defer those confirmations while the identifier is pending. Rejecting the
sole identifying rule alone would leave a dangling external reference.
For a re-keyed entity, each component fact must retain a uniqueness rule
on its subject. Rejecting the last such rule is refused even when the
external identifier has already moved to the reviewed file.
For a mistaken re-key, [undo the change](../../gnd-consolidate/references/restructuring.md#undo-a-re-key)
before confirming dependent rules, then refresh the decisions file.

**Keep.** The rule stays proposed in the root. The reason is logged. A kept
rule is no longer pending; a later decisions file may still decide it.

**Reject.** The rule is removed from the root. The log keeps its claim and
any reason. Growth does not consult the log for suppression. A later reply
can propose the same claim again. No entry is added to `rejected_proposals`.

**The reviewed file** is `<stem>.confirmed.orm.json` beside the root, where
`<stem>` is the root's file name without its model suffix. It is a version-4
model with `source: {kind: prose, mode: confirmed-rules, reviewer: owner}`.
The root includes it by pin under the id `confirmed`; the tool writes the
pin and raises the root's version to 5 when it is lower. A later decide adds
to the file: the rules and elements already there keep their content and
order. Only the file of the log's latest checkpoint is added to: an include
named `confirmed` with other bytes, a file at the reviewed file's name that
the log does not record, a log of another reviewed file, and a symbolic link
at the root's, the reviewed file's or the log's name are each refused, and
nothing is overwritten.

**The decision log** is `<stem>.decisions.json`:

| Key | Content |
|---|---|
| `format` | `gnd-decision-log-v1` |
| `include` | `{id, path}` of the reviewed file |
| `checkpoints` | One entry per decide, numbered from 1: `checkpoint`, `root_before`, `root_after`, `reviewed_sha256`, and `decisions`, each with `proposal`, `host`, `decision`, the rule's claim under `rule`, and `modality` or `reason` where given |

**Order and safety.** Before anything is written the new root and the new
reviewed file are composed and validated under staging names beside the
root, with every other include and reference file read where it is, and the
new log is read back by the log's own reader. A refusal exits 3 and changes
nothing. Then the log, the reviewed file and the root are each replaced
atomically, in that order, and each only if it still holds the bytes that
were read: a file that changed meanwhile stops the decide (exit 74). On a write failure,
rollback restores only files that still match what this call wrote. The root and the
reviewed file are written as compact JSON, as `gnd evolve apply` writes a
model; a root that holds a value JSON cannot carry, such as a bare YAML
date, is refused. A checkpoint of keeps alone leaves the root's bytes. A
first checkpoint must confirm at least one rule: the log pins a reviewed
file.

**A decide that was stopped.** Retry with the same decisions file. Before
replacing the log, the command saves the original log, reviewed file and
root in one temporary sibling named `.<root filename>.decide`. The limits
are 8 MiB for the log, 10 MiB each for the two model files and 1 KiB for
the sizes and SHA-256 digests. Keep this file private like the models.

The retry checks the original root against the decision digest and the old
reviewed bytes against its pin. It composes the original model and derives
and validates the proposed files again. The live files must match an exact
prefix of the ordered replacements, including absence before creation.
Only the remaining writes run. If all three files already match, the retry
removes the backup and returns the original report without another log entry.
The command also checks identities before each write and before cleanup.

If recovery cannot verify those bytes, preserve any edits separately. Restore
the root, reviewed file and log together from one known checkpoint, setting
aside the recovery file. Before the first confirmation the reviewed file
and log are normally absent. For an older interrupted checkpoint without a
backup, restore the reviewed bytes the old root pins. Never change the pin
to fit an unexpected file. A retry of an interrupted first confirmation
can reuse an existing reviewed file only when the decision reproduces
both that file and its log exactly.

Afterwards a changed or missing reviewed file makes `gnd validate ROOT` exit
3, and a growth proposal that changes the pin is refused with
`evolve:unattended-repin`.

## The report

One JSON object on standard output, `gnd-decide-report-v1`:

| Key | Content |
|---|---|
| `checkpoint` | The checkpoint's number |
| `pending_before`, `pending_after` | Proposals of the root without a standing keep, before and after |
| `decisions` | Per decision: `proposal`, `host`, `decision`, and `modality` or `reason` |
| `moved` | The `fact_types` and `object_types` moved to the reviewed file |
| `reviewed` | `path`, `sha256` and `confirmed_rules`, the number of confirmed rules the file now holds |
| `root` | `sha256_before` and `sha256_after` |
| `log` | The decision log's file name |

| Exit | Meaning |
|---|---|
| 0 | The decisions are applied |
| 3 | The decisions file, the log or the root is refused, or the result would not validate. Nothing is written |
| 66 | A file is missing |
| 74 | An I/O error or concurrent edit. Preserve edits and retry with the same input if the backup remains |
