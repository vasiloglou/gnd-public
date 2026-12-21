---
name: gnd-consolidate
description: Legacy consolidation entry. Use gnd-ontology for redundancy within one grown model and gnd-merge for independently authored roots, including a single verified union envelope. If the sources are unclear, use gnd to distinguish them before taking action.
---

# Consolidate ORM models

When invoked directly by its legacy name, tell the user once before proceeding: “Deprecated in GND 0.7.0: gnd-consolidate. Use gnd-ontology within one model or gnd-merge across independent roots for new requests.” Continue the requested operation with its existing checks. When another skill references this procedure internally, omit the notice.

For one root use the consolidation mode of [gnd-ontology](../gnd-ontology/SKILL.md). For independent roots use [gnd-merge](../gnd-merge/SKILL.md), including when a single file is their authenticated union. For an unspecified scope, [identify the source](../gnd/SKILL.md) first.

For multiple roots, run `gnd consolidate candidates A B [C ...] --inventory`. An authenticated union envelope can occupy the single file argument. Compare entities both within each root and across roots. In the inventory, each declaration retains its source-local ID and has a unique union alias. Use the aliases for members and citations. A local ID alone can denote different declarations in different sources. Follow the [multiple-source format](references/cross-model-inputs.md) for source binding and role proposals.

After publication, a request to check the merge or reason from it uses [merge sanity](../gnd-merge-sanity/SKILL.md) on the relevant premises. Keep the original models, includes, documents and receipt digest available for that check.

For a populated entity that needs a compound identifier, select `--rekey ENTITY`. For fact types that hold one event in parts, use `restructure` to introduce the missing entity type. For both actions the driver builds the proposal from the [reviewed decision](references/restructuring.md).

## Discover correspondences

Start with the model and any supporting documents the caller supplies. Run `gnd consolidate candidates MODEL --inventory`. Examine the full declaration inventory, including entities outside the finder’s existing groups. Compare writable root entities with other root entities and with entities from verified, pinned includes. Record comparisons between two included entities in open questions. Value types may explain a key and cannot be selected as entity members. For each entity determine what one individual denotes, its key and supertypes, and what its roles assert. Compare the source definitions, related readings and located examples. Different spellings can denote the same kind. Shared key encodings or a similar spelling alone give little evidence of identity.

Build the comparison list exclusively from the IDs under `eligible_nomination_members.root` and `eligible_nomination_members.read_only`. The built-in groups can also contain value types and fact types. Keep those groups in the ordinary review queue. A single-root nomination requires entity members. Across multiple roots, an equivalent group may instead contain only value types. Compare the documented meaning, units and scalar representation before proposing a shared value domain.

For each plausible match assess equivalence, a directed subtype, overlap, distinct meanings or uncertainty. Check every member of an equivalence group against its shared meaning and seek contrary evidence. In a subtype claim put the narrower member first and cite evidence for the direction. If the evidence establishes only a shared attribute, preserve uncertainty. Definitions can establish equivalence without a document when they give the same identity criterion in both directions. Different local key names or additional attributes do not by themselves distinguish individuals. Overlap, distinctness, uncertainty and subtype each require exactly two members. A chain of similar meanings cannot establish that its endpoints are equivalent.

Write the model-bound assessment file using the [nomination format](references/nominations.md). A saved file permits exact replay. The skill prepares this file when the caller starts with the model alone. Run the finder and decision driver with `--nominations nominations.json`. Supply each cited document using a separate `--document FILE`. Cite each member’s own declaration, a direct subtype edge, or a fact in which it plays or inherits a role. Include the physical locator when relying on a located passage. When documents are unavailable, use only independently sufficient declaration evidence or record uncertainty. Before submitting, check each group against the inventory. Every string in `members` must occur in the eligible lists and at least one must occur in the root list. Check that each citation's `member` belongs to that group, and copy exactly the three input fields from a located passage: `document_sha256`, `start`, and `end`. The finder supplies `excerpt_sha256` in the verified output. For a structured-output host use the schema in the nomination reference. Submit the produced file to the actual finder. If it refuses the file, correct the reported representation error and submit again before presenting a result. Remove ineligible proposals from the nominations file and leave them visible in the original inventory. Show the supporting citations, conflicts and proposed relation to the reviewer. Use a reviewed merge for equivalence or a directed subtype link for specialization. A pinned type can be the surviving member of a merge or the broader member of a subtype link. Every change must belong to the writable root. Any claim can be left separate. A previous leave remains visible as contrary evidence, including when its source is unavailable. For a contrary mutation, inspect the cited decisions and supply their IDs in `supersedes` with a nonempty `supersession_reason`. Preserve each step’s nominations, preview and decision for a multi-step replay, and rebind remaining assessments to the new model bytes after a mutation. A scan with incomplete coverage requires more budget before a decision.

A single-model `reading-substitution` group identifies two entity kinds in the same slot of otherwise identical forward readings. Its support counts distinct ordered templates with one player replaced. Each witness names the two facts and the slot. Repeating a generic reading contributes one vote. Entity types joined by such pairs form one group. When every reading involved already sits in one `reading-shape` group, that group lists the entity types under `substitutions` and no separate group is reported. Inspect the passages and fixed players before proposing a merge. A partial scan exits 19 and reports the item or pair limit; rerun with sufficient budget before deciding.

## Review a group

Use a terminal in the model's workspace. Run `gnd consolidate candidates MODEL` to inspect all seven signals and their evidence. Use `python -m gnd.evolve.consolidation MODEL --minimum-score 85 --max-decisions 20` to get the next eligible group. Keep the score threshold across the run. Discovery defaults to 20,000,000 charged items and 1,000,000 distinct name pairs. A complete search exits 0 even if it finds no groups. Exit 19 means discovery stopped at its item or pair budget. Read the JSON reason and the warning on stderr. Partial groups are sorted by score and group ID, and unseen groups can rank higher. The decision driver selects a group only after a complete search. Its partial report gives the configured limits, work charged to completed decisions and the allowance available when the current scan started. Increase the limiting option and repeat the command to continue. For each member, search the authored model for role and constraint references, then read the cited documents at their normalized character offsets and verify their excerpt digests.

When the answer is `needs-decision`, copy the exact `model_sha256`, `group.group_id` and `group.evidence_sha256` into a JSON decision with a named `actor`. Choose one action.

- `leave` records the reviewed evidence. It becomes eligible again if its evidence changes.
- `merge` removes a duplicate and keeps a selected survivor. Repoint all referencing roles and rewrite their readings. When merging reference value types, redirect each dependent entity’s `reference.value_type` to a surviving group member. Preserve every other field of each dependent entity. For each removed fact, append its observations to the surviving fact with their original spans, remapping row indices. Include every required operation in one proposal.
- `demote-to-row` replaces a type with a located observation in a surviving fact. Preserve its original support and review the references and constraints affected by the removal.
- `link-subtype` adds a subtype relationship between selected members. Supply the model's inheritance declaration and check both reference schemes.

- `restructure` introduces a missing entity. For populated facts, assign each row to an instance in [`restructure.row_mapping`](references/restructuring.md#move-inline-samples) and review the driver's preview. Use `rekey` when the entity already exists. Both actions build their own proposals.

For `merge`, `demote-to-row` or `link-subtype`, prepare one proposal and run the ordinary evolution preview. Inspect the complete candidate, verbalization and blast radius. Include the reviewed preview object in the decision's `preview` field. For a breaking change it must contain acceptance of the exact blast-radius digest. The proposal's audit actor must match the decision. For each deleted sampled fact add a `moves` entry with `source`, `target` and a total `roles` mapping from each old role name to its surviving role. The transfer check compares typed rows and their original spans as multisets.

The terminal can create the accepted preview with the installed Python API. After inspecting the preview, provide its exact report digest in `accepted_digest`. Use the same workspace, model and linked-project paths used to produce the reviewed preview.

```python
from gnd.evolve import EvolutionService, read_evolution_proposal_document

proposal = read_evolution_proposal_document(proposal_json)
service = EvolutionService(model_path=model_path, evidence_root=records_dir, allowed_project_root=workspace)
reviewed = service.preview(proposal, accepted_blast_radius_sha256=accepted_digest)
decision["preview"] = reviewed.model_dump(mode="json")
```

Run `python -m gnd.evolve.consolidation MODEL --decision decision.json` with the same budget options. On `completed`, check the conformance exit and load the next group. At 550,000 charged items per scan, 20,000,000 items cover about 36 such decisions. Use the reported counts for the actual model. The model directory holds the durable journal under `.gnd-consolidation`. Keep it together with the model. After interruption rerun the command without a decision to finish the pending action. Repeating the same completed decision returns its ID. Stop on `decision-limit`, `items-limit`, `pairs-limit`, `no-eligible-group`, a refusal, or a group for which the reviewer needs more evidence. The workflow never touches git.

## Installed example

Save the following model as `codes.json` in an empty directory.

```json
{"version":1,"object_types":[{"id":"code","kind":"value","primitive":"Integer"}],"fact_types":[{"id":"shown","reading":"{Code} is visible","roles":[{"object_type":"code","role_name":"code"}]},{"id":"listed","reading":"{Code} is visible","roles":[{"object_type":"code","role_name":"code"}]}]}
```

Run the following in that directory. It reviews one group and records a leave. The final command asks for a different unresolved group.

```sh
python -m gnd.evolve.consolidation codes.json > next.json
python -c 'import json; r=json.load(open("next.json")); g=r["group"]; print(json.dumps(dict(actor="example-reviewer",action="leave",model_sha256=r["model_sha256"],group_id=g["group_id"],evidence_sha256=g["evidence_sha256"])))' > decision.json
python -m gnd.evolve.consolidation codes.json --decision decision.json
python -m gnd.evolve.consolidation codes.json
```

The journal writer uses a POSIX directory lock and descriptor-relative publication. A model edited before its pending proposal was staged retires that intent with `superseded-before-publication`. Inspect the new model and request a fresh decision. If evolution had already staged evidence before a divergent edit, reconcile its immutable proposal and pending state before proceeding. Preserve each removed declaration's source spans and every citation for each moved row. A changed predicate requires separate review; consolidation preserves existing constraints.

Each discovery call enforces its item and pair limits. The journal accumulates work for completed decisions. Repeated read-only probes each do work and leave the durable counter unchanged. A decision may modify selected declarations, references to a removed object as described under `merge`, and declared row-transfer destinations. Put unrelated edits in a separate evolution proposal.


A `contained-parts` group scores 80. It holds the fact types with one set of two or more role players, listed under `parts`, and every fact type whose role players include that set and more. Read it as a question: do the parts repeat what the wider fact type says? Pass reviewed keeps with `--keeps`, as the [nomination format](references/nominations.md) describes. The `identical` fact signal scores 100 when the instantiated forward reading and ordered role players match exactly. Loose reading-shape and role-player groups score 90 and retain their existing IDs. A partial discovery run can leave higher-ranked candidates unseen. Inspect the readings and intended relations before choosing an action.
