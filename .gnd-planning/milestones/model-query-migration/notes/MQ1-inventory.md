# MQ1 inventory and proposed routes

The [occurrence register](../evidence/MQ1/occurrences.tsv) has one row per observed source occurrence. Each row gives its normalized expression, zero-based UTF-8 column, one-based line, owner, enclosing expression, historical reason, representation and candidate route. Rebuild from the MQ1 source revision with `.venv/bin/python .gnd-planning/milestones/model-query-migration/evidence/MQ1/inventory.py <output.tsv>`. The generator uses the existing exact policy for admission and separately locates source coordinates. CSV quoting preserves multiline expressions. The baseline JSON compares canonical sorted counts at the planning and execution revisions.

The qualified controls evaluate each actual caller expression in isolation. The public verbalization test also runs its normal entry point. Ordered roles preserve identity for a nonempty list and allocate a fresh fallback when the field is absent, null or empty. Required reference facts preserve the required key, duplicate IDs, order and object identity. The typed IR lookup preserves the first insertion position and the last row object's identity for a repeated ID. The model verbalizer sorts equal IDs stably. Returning a set, copying a live list, making a required key optional, selecting the first duplicate or sorting the declaration roles changes at least one observed result.

| Candidate | Occurrences |
|---|---:|
| Ordered declared roles | 61 |
| Required reference facts | 3 |
| Typed IR fact map | 2 |
| Verbalization fact traversal | 1 |
| Retain or revisit in MQ2 | 284 |

The policy inventory covers static expressions with the exact RF6 grammar. Its dynamic inventory is separately checked by the ordinary RF6 guard. Neither scanner resolves a dynamically computed key's meaning. Source coordinate drift is explicit at MQ2 and the historical register stays tied to its pre-migration commit. A proposed route is a candidate for MQ2, subject to its own dependency, cold-import and consumer checks.
