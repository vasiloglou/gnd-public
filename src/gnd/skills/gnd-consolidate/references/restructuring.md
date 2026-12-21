# Restructuring a group of fact types

A restructuring replaces fact types that hold one thing in parts with an entity type for that thing. Use it when several fact types describe an event or an arrangement, each keyed by one of its participants, and the model has no entity type for the event itself. Two events that share the participant then cannot be told apart.

The decision is the fifth action of the single-model driver, `restructure`. The reviewer states the change, and the driver builds the proposal and the preview from it.

## The decision

A restructuring decision has the keys of every driver decision (`action`, `actor`, `model_sha256`, `group_id`, `evidence_sha256`) and a `restructure` body. It carries no `preview`, no `moves` and no supersession.

| Key of `restructure` | Required | Meaning |
|---|---|---|
| `entity` | yes | The entity type to introduce, as the model declares an object type |
| `object_types` | no | Other object types the new fact types need |
| `add` | yes | The fact types to add, as the model declares them. Each has a role the introduced entity type plays |
| `constraints` | no | Model-level rules, such as the rule that identifies the entity type. Each references an added or rewired fact type, or an object type the restructuring adds |
| `remove` | no | Members of the group to remove |
| `rewire` | no | Members that stay. Each entry names the `fact_type`, the `role` the introduced entity type plays from now on, the new `reading`, and optionally a new `role_name` |
| `row_mapping` | for populated members | One [assignment list and projection plan](#move-inline-samples) per removed or rewired fact type with inline samples |
| `proposal_id` | yes | The id of the proposal the driver builds |
| `requested_at` | yes | A time with a UTC offset |
| `rationale` | yes | Why the fact types are one thing |
| `accepted_blast_radius_sha256` | to apply | The digest the preview printed |

## What the driver checks

- The group is a group of fact types. A nominated group of fact types allows `leave` and `restructure`.
- Every removed or rewired fact type is a member of the group and is owned by the root. At least one member is removed or rewired, and none twice.
- Every added id is new to the model, and so is the id of every rule the decision adds. An id the model has stays taken even when its holder is removed.
- Each added fact type has a list of roles, and its rules are a list of rules. A misshapen declaration is refused.
- Each sample row of a removed or rewired member has an explicit event key. The driver builds the output samples. Leave sample rows and row bindings out of `add`.
- A removed member carries no confirmed rule. A proposed rule on it is dropped and named in the result.
- A removed or rewired member is not computed by a derivation rule, and no rule or derivation elsewhere in the model reads a removed member. Change or retire that rule first.
- No confirmed rule reads a rewired member. The rule was confirmed about the old role player, so it is decided again before the role changes its player.
- A rule on an added fact type, and a rule of the body, is not confirmed. A restructuring confirms nothing; the rules await a decision like any other.
- A role is renamed only when no rule and no other declaration reads the fact type.
- What a rule reads is what it references as a fact type or an object type. A quote or a rationale that spells an id reads nothing.
- No decision for another group is pending. A pending decision is recovered with its own `--group-id`.
- The pinned includes are unchanged, and the candidate model is valid.

Every source span of a removed fact type is kept on the introduced entity type, with the passages of a `missing_entities` proposal for the same id in the [nominations file](nominations.md). In an unattended model each added declaration cites its own span.

## Move inline samples

Suppose Acme issued 1 million shares in 2024 (O1) and 2 million in
2025 (O2). The dates and shares are in chronological order, but the
amounts raised appear as 30 million for 2025 followed by 10 million for
2024. Read the cited passages to assign the keys. If the evidence cannot
distinguish the events, leave the decision open.

Introduce `offering` with a text identifier. Each old fact has roles
`org` and `value`. Rewire the `org` role of `issued_on` and
`issued_shares` to the offering. Remove `raised`. Add
`offered_by(event, issuer)` and `proceeds(event, amount)`, where
`event` plays the new entity type. Put this field inside `restructure`.

```json
{
  "row_mapping": [
    {
      "fact_type": "issued_on",
      "assignments": [{"row": 0, "key": "O1"}, {"row": 1, "key": "O2"}],
      "project": [{"fact_type": "offered_by", "roles": {"issuer": "org"}}]
    },
    {
      "fact_type": "raised",
      "assignments": [{"row": 0, "key": "O2"}, {"row": 1, "key": "O1"}],
      "project": [
        {"fact_type": "offered_by", "roles": {"issuer": "org"}},
        {"fact_type": "proceeds", "roles": {"amount": "value"}}
      ]
    },
    {
      "fact_type": "issued_shares",
      "assignments": [{"row": 0, "key": "O1"}, {"row": 1, "key": "O2"}],
      "project": [{"fact_type": "offered_by", "roles": {"issuer": "org"}}]
    }
  ]
}
```

Each zero-based `row` addresses a sample in that fact at the reviewed
model digest. Assign each row exactly once. Use a nonblank string key
with no surrounding whitespace. Reuse it across facts for the same event.

Each `project` entry names an added fact with exactly one role played
by the new entity. The driver supplies that role from the key. Map each
other **destination role to its source role** with the same player type.
Project every role of a removed fact exactly once. For a rewire, project
only the displaced role. All other values stay in their rows.

By default, sources describing the same key in an added fact must agree on
the projected values. The three Acme links for O1 therefore produce
one row. The first citation binds that row in `sample_spans`. The fact's
`provenance.spans` retains all contributing citations. The preview and
journal list the destination row for each source row in `projected_rows`.
For example, `raised.offered_by` is `[1, 0]`. The evolution record retains
the original rows and their bindings.

Use proposed rules for the new facts and identifier. Review any external
reference population separately. This action changes only root-owned
inline samples and leaves standalone population files alone.

### Project several values for one event

Suppose the cited amounts are 30 million for O2 and two distinct tranches
of 10 and 5 million for O1. Replace the `raised` entry above with the
following mapping. Set `multiple` only on the projection into `proceeds`.

```json
{
  "fact_type": "raised",
  "assignments": [
    {"row": 0, "key": "O2"},
    {"row": 1, "key": "O1"},
    {"row": 2, "key": "O1"}
  ],
  "project": [
    {"fact_type": "offered_by", "roles": {"issuer": "org"}},
    {"fact_type": "proceeds", "roles": {"amount": "value"}, "multiple": true}
  ]
}
```

Check the preview for three proceeds rows, `(O2, 30)`, `(O1, 10)` and
`(O1, 5)`. In `projected_rows.raised`, expect `proceeds` to be `[0, 1, 2]`
and `offered_by` to be `[1, 0, 0]`. Each offering still has one issuer link.

Use `multiple: true` only when the evidence supports distinct values.
Every projection into that destination must agree on the choice. Omission
and `false` both require agreement on one tuple per event, even without a
uniqueness rule. A uniqueness rule on the event still forbids a second
distinct tuple. Changing the choice requires fresh approval.

Another citation of `(O1, 10)` points to proceeds row 1 and adds its
evidence to the fact. In multiple mode, the event and every projected role
must match to share a row. For a Decimal role, `"10"` and `"10.0"` share
a value, as do `"10/1"` and `"20/2"` for Rational. A String role keeps
these spellings distinct. The first spelling and row binding stay in place. To distinguish
two separate 10 million tranches of O1, include a tranche identifier in
the source and map it to a role in the destination.

### Confirmed value restrictions on empty facts

An existing model-wide rule allowing only EUR and USD for Currency already
covers a new `priced_in(Dispatch, Currency)` role. If the only affected
Currency facts are additions and no fact supplies a Currency value, the
ordinary restructuring approval suffices. Omitting `sample_population`
and writing `[]` have the same effect. The rule keeps its confirmation and
provenance. The checker still reports `vacuous`, which provides no evidence
of compliance and grants no new confirmation.

Any observed Currency values, including those on other facts, must pass
the rule. Unresolved dependencies still block the change. This exception
does not apply to confirmed rules on removed or rewired facts.

## Preview, then apply

```
python -m gnd.evolve.consolidation MODEL --group-id ID --decision FILE --preview-only
python -m gnd.evolve.consolidation MODEL --group-id ID --decision FILE
```

`--group-id` selects the group; without it the driver offers the first eligible one. Pass `--nominations` and `--document` as for the finder when the group is a nominated one.

`--preview-only` prints `reason: preview` and the `restructure` lists, and writes nothing: `introduced`, `added`, `removed`, `rewired`, `added_rules`, `dropped_proposed_rules`, `breaking`, `blast_radius_sha256` and `candidate_model_sha256`. Compare the lists with what was intended. A restructuring is always a breaking change, also when it only gives a role another player. To apply it, copy `blast_radius_sha256` into the body as `accepted_blast_radius_sha256` and submit the decision without `--preview-only`.

A completed restructuring is journalled with the same lists, the group it changed and the id of its proposal. The checkpoint packet of an ontology run reads that entry as the `consolidated` outcome of the family ([run format](../../gnd-ontology/references/run-format.md)). A refused decision exits 3 and writes nothing.

For the example, verify O1 has proceeds of 10 million and O2 has 30 million
by checking `row_mapping` and `projected_rows` before accepting. Changing
the mapping requires a fresh preview even if the resulting bytes match.
After interruption retry the same accepted decision and group. A completed
retry returns `already-completed`.

After the apply, bind each need that read a removed fact type to the new shape and run `gnd needs check`.

## Re-key a populated entity

Use `rekey` when the entity already exists and one text value no longer
identifies it. For example, East and West each have a division called
Corporate. Read the declarations, inline samples and their cited passages
to establish which division each row describes. If the evidence cannot
distinguish them, leave the gap open.

Before the first re-key, upgrade every tool that reads or writes this run.
The next recorded round or review adds `model.rekey_history`, which older
readers reject even after an undo. Keep a copy of the complete run
directory before re-keying if you may need to use an older version.

Select the entity before confirming any rule that would move it or its
facts to a reviewed include. This also applies at early checkpoints.
An earlier confirmation requires separate review at the owning model.
Select the entity directly, even if the finder has no pair to review.
Direct selection spends no pair budget. It charges the item budget for
declarations, roles, sample rows and any supplied nomination evidence.
Use a fresh proposal ID for every change, including a correction after undo.

```sh
python -m gnd.evolve.consolidation MODEL --rekey division
```

Copy the returned `model_sha256`, `group.group_id` and
`group.evidence_sha256` into a decision file. This example assumes that
the first row of each fact is about East and the second is about West.
Check the citations independently for each fact.

```json
{
  "action": "rekey", "actor": "agent:review",
  "model_sha256": "<model digest>", "group_id": "<group id>",
  "evidence_sha256": "<evidence digest>",
  "rekey": {
    "entity": "division", "name_fact": "has_label",
    "identifier": [
      {"fact_type": "ownership", "role": "owner"},
      {"fact_type": "has_label", "role": "value"}
    ],
    "mapping": [
      {"old": "Corporate", "new": "east-1", "at": [
        {"fact_type": "ownership", "row": 0, "role": "unit"},
        {"fact_type": "staffing", "row": 0, "role": "unit"}
      ]},
      {"old": "Corporate", "new": "west-1", "at": [
        {"fact_type": "ownership", "row": 1, "role": "unit"},
        {"fact_type": "staffing", "row": 1, "role": "unit"}
      ]}
    ],
    "proposal_id": "split-divisions", "requested_at": "2026-12-20T10:00:00Z",
    "rationale": "A division name is unique within an organization."
  }
}
```

- Each `new` string labels one instance across all its roles. For an
  unambiguous name, one entry such as `{"old":"Sales","new":"east-2"}`
  covers every occurrence. When splitting a name, assign every occurrence
  exactly once by fact, zero-based row and role. The driver preserves row
  order, other values and all original `sample_spans` bindings.
- Each identifier component names the partner role of a distinct binary
  fact. Each instance needs exactly one value for each component. The
  combination must be unique. To use the former name, give `name_fact` a
  fresh ID. The driver creates a fact with roles `subject` and `value`,
  taking one cited name per instance. If any source role for this entity
  is effectively redacted, the whole projected fact is redacted. Omit `name_fact` when the component
  facts already exist.
- The root must own the entity and every fact in which it plays. Subtype
  relationships, reference populations and confirmed rules affected by the
  change require separate review. The driver checks the inline samples and
  proposes preferred external uniqueness and any missing single-role
  uniqueness on the entity side of each component. These proposals start
  as deontic. The model must resolve the exact reviewed sequence of roles.
  Resolve any competing identifier or nested composite before retrying.
  Existing proposals stay pending. Separate population files stay unchanged.

```sh
python -m gnd.evolve.consolidation MODEL --decision decision.json --preview-only
```

Review the affected fact types, identifier, instance count and candidate
digest. After authorization, put the returned `rekey.blast_radius_sha256`
in `rekey.accepted_blast_radius_sha256` and run the same command without
`--preview-only`. Keep the journal and its evolution records beside the model. Refresh run status,
the checkpoint and any separate populations used to check the new keys.

In later rounds, reuse a mapped key only when the evidence identifies
that instance. For example, a row about West’s Corporate division uses
`west-1`. A row about a third organization’s Corporate division needs
its own ownership and name facts. A normal growth reply adds new fact
types and drops repeated declarations. For existing root-owned facts,
use [located sample appends](../../gnd-model-evolve/references/evolution-contract.md#additive-policy).
Submit the component rows and dependent observations in one additive
proposal, with a citation for each new row. Pass `--sample-document` to
both preview and apply. Record the resulting proposal with the document's
round. If a component belongs to a pinned include, defer the row for a
reviewed amendment at the owning model.

Growth and subsequent consolidation decisions must preserve the reviewed
component roles, their subject uniqueness and a distinct, complete tuple
for every instance. The same checks apply when decisions move rules into
the reviewed include and when a run records a round or checks an old model.
Subtype relationships involving a re-keyed entity still require separate
review. Growth refuses those links because an inherited compound reference
cannot be resolved. An older run with such a link stays held at review.

Review the key before confirming a rule that moves the entity. The reviewed
include must contain the identifying uniqueness. If the evidence supports
an alethic key, confirm the external rule and the component subject
uniqueness rules as alethic in the same decisions file so the relational
mapper can use them. If uncertain, defer the dependent confirmations.

### Undo a re-key

A standalone rejection of the sole identifier would leave the external
reference without a key. To withdraw the change, run `--rekey ENTITY` again
before confirming dependent rules. Copy the fresh digests into a new
`action: rekey` decision. Replace its entire `rekey` body with the following,
using `group.evidence.undo_proposal_id` from the selection and a fresh
proposal ID for the reversal.

```json
{
  "entity": "division", "undo_proposal_id": "split-divisions",
  "proposal_id": "restore-divisions", "requested_at": "2026-12-21T10:00:00Z",
  "rationale": "Recheck which organization each cited division belongs to."
}
```

Preview and authorize the reversal using the same steps as above. The
driver checks the recorded proposal, restores the original reference,
rows and component rules, and removes the generated identifier and any
projected name fact. The original data can again show the conflict that
prompted review. Unrelated decisions and pins stay in place. Changed
affected facts or rules require a separate review. Keep both journal
entries, refresh the checkpoint and use a new proposal ID for a corrected key.
