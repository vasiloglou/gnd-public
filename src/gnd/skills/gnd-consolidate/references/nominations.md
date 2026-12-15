# Entity nominations

An assessment file is a JSON object with `version` equal to 1, `model_sha256` over the exact authored bytes, and a `groups` array. For an empty list the ordinary discovery work and groups are unchanged. Unrecognized fields, stale model digests, invalid citations, repeated members and repeated member sets refuse the file. Choose every member from the finder’s `eligible_nomination_members` lists. Each group needs at least one root-owned entity. Verified pinned entities may participate as read-only members.

Each group supplies `members`, `relation`, a nonempty `rationale`, and `evidence`. An `equivalent` group has two or more distinct members. A `subtype` pair lists the narrower type first. The remaining binary relations are `overlap`, `distinct` and `uncertain`. Overlapping groups must give a consistent interpretation to each shared pair.

Each evidence entry supplies `member`, `declaration` and `bearing` (`supports` or `conflicts`). Cite at least one declaration for every member. A citation may select a located declaration span or sample span using `span` with `document_sha256`, `start` and `end`. Offsets are half-open. The finder resolves the locator against the model and binds its excerpt digest. Pass each cited file with `--document FILE` at discovery and decision time. The reader verifies the raw document digest, NFC text offsets, excerpt digest and attached distinct sample bindings. Each citation needs a structural connection to its member through identity, a direct subtype edge, or a fact role played or inherited by the member. Unrelated observations leave the claim’s evidence digest unchanged.

For example, two systems may use Fleet and Convoy for a group of vehicles, but only one may require a shared journey. Compare the membership definitions and cite the source of the journey condition before proposing a subtype. If the model records only the presence of vehicles, the interpretation is uncertain.

Write the assessment as follows, using actual IDs and the digest from the model being reviewed.

```json
{
  "version": 1,
  "model_sha256": "0123456789abcdef0123456789abcdef0123456789abcdef0123456789abcdef",
  "groups": [{
    "members": ["convoy", "fleet"],
    "relation": "uncertain",
    "rationale": "The readings establish vehicle membership. Neither reading states whether the vehicles travel together.",
    "evidence": [
      {"member": "convoy", "declaration": "vehicle_in_convoy", "bearing": "supports"},
      {"member": "fleet", "declaration": "fleet_has_vehicle", "bearing": "supports"}
    ]
  }]
}
```

A host with structured responses can generate the input schema from the same inventory it supplied for discovery. Save the finder’s `--inventory` output as `inventory.json` and run the following command. The schema constrains member IDs and binds the model digest. The finder verifies the meaning and ownership of each citation. When the evidence is a text passage, supply exactly the three locator fields in the schema.

```sh
python -c 'import json; from gnd.evolve.nominations import nomination_schema; print(json.dumps(nomination_schema(json.load(open("inventory.json")))))' > schema.json
```

The nominated signal has priority 90. Group identity uses sorted members. Reviewed evidence includes the relation, direction, citations and resolved model evidence. The journal also retains the explanation. A reworded explanation alone leaves an unchanged claim suppressed. A fresh citation or interpretation reopens it. The existing preview and acceptance process applies to every mutation.

## Fact types, missing entities and keeps

A group may instead name two or more fact types, with any relation except `subtype`. Every member is then a fact type. A citation connects to its member when it names the member itself or an object type that plays one of its roles. The finder reports such a group with kind `fact` and `allowed_actions` equal to `["leave", "restructure"]`: the members are never merged on a nomination, and a reviewed [restructuring](restructuring.md) may replace them. A group of entity types that permits only a leave carries a `leave_reason`.

The file may carry `missing_entities`, a list of proposals that the model lacks an entity type. Each gives an `id` that no object type, fact type, operation or rule of the model has, a `rationale`, the `roles` the entity would play (each named once) and `evidence`, a list of passages with `bearing` and a `span` inside a document passed with `--document`. The finder checks each span, adds its excerpt digest and repeats the proposals under `missing_entities` in its output. It adds nothing to the model. The schema that `nomination_schema` builds from the inventory admits groups of fact types and `missing_entities` as this section describes them.

A reviewer who has looked at a group and decided to leave it records a keep, so later runs do not report it again. The keeps file has the format `gnd-finder-keeps-v1` and is passed with `--keeps`:

```json
{"format": "gnd-finder-keeps-v1",
 "keeps": [{"group_id": "<the group's group_id>", "evidence_sha256": "<its evidence_sha256>", "reason": "why it stays"}]}
```

A kept group moves from `groups` to `kept`, with its `kind`, its `signal`, its members and the reason. When the group's evidence digest is no longer the one the keep names, the group is reported again with `keep_stale` set to true. A keep of a group the finder does not report has no effect. An invalid file exits `3`.
