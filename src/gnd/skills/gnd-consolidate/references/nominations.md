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
