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
| `proposal_id` | yes | The id of the proposal the driver builds |
| `requested_at` | yes | A time with a UTC offset |
| `rationale` | yes | Why the fact types are one thing |
| `accepted_blast_radius_sha256` | to apply | The digest the preview printed |

## What the driver checks

- The group is a group of fact types. A nominated group of fact types allows `leave` and `restructure`.
- Every removed or rewired fact type is a member of the group and is owned by the root. At least one member is removed or rewired, and none twice.
- Every added id is new to the model, and so is the id of every rule the decision adds. An id the model has stays taken even when its holder is removed.
- Each added fact type has a list of roles, and its rules are a list of rules. A misshapen declaration is refused.
- A removed or rewired member holds no sample rows. A row of the new entity type needs a key the old rows do not hold, and placing it is a reviewer's work.
- A removed member carries no confirmed rule. A proposed rule on it is dropped and named in the result.
- A removed or rewired member is not computed by a derivation rule, and no rule or derivation elsewhere in the model reads a removed member. Change or retire that rule first.
- No confirmed rule reads a rewired member. The rule was confirmed about the old role player, so it is decided again before the role changes its player.
- A rule on an added fact type, and a rule of the body, is not confirmed. A restructuring confirms nothing; the rules await a decision like any other.
- A role is renamed only when no rule and no other declaration reads the fact type.
- What a rule reads is what it references as a fact type or an object type. A quote or a rationale that spells an id reads nothing.
- No decision for another group is pending. A pending decision is recovered with its own `--group-id`.
- The pinned includes are unchanged, and the candidate model is valid.

Every source span of a removed fact type is kept on the introduced entity type, with the passages of a `missing_entities` proposal for the same id in the [nominations file](nominations.md). In an unattended model each added declaration cites its own span.

## Preview, then apply

```
python -m gnd.evolve.consolidation MODEL --group-id ID --decision FILE --preview-only
python -m gnd.evolve.consolidation MODEL --group-id ID --decision FILE
```

`--group-id` selects the group; without it the driver offers the first eligible one. Pass `--nominations` and `--document` as for the finder when the group is a nominated one.

`--preview-only` prints `reason: preview` and the `restructure` lists, and writes nothing: `introduced`, `added`, `removed`, `rewired`, `added_rules`, `dropped_proposed_rules`, `breaking`, `blast_radius_sha256` and `candidate_model_sha256`. Compare the lists with what was intended. A restructuring is always a breaking change, also when it only gives a role another player. To apply it, copy `blast_radius_sha256` into the body as `accepted_blast_radius_sha256` and submit the decision without `--preview-only`.

A completed restructuring is journalled with the same lists, the group it changed and the id of its proposal. The checkpoint packet of an ontology run reads that entry as the `consolidated` outcome of the family ([run format](../../gnd-ontology/references/run-format.md)). A refused decision exits 3 and writes nothing.

After the apply, bind each need that read a removed fact type to the new shape and run `gnd needs check`.
