# Multiple source models

Give the finder the original model paths in any order. All roots must use compatible pinned seed declarations. Use `--inventory` to obtain the complete source table, including the origin, kind, local ID and alias of each declaration, each named role position, and original row and span coordinates. Inventory declarations retain their authored local references. Resolve those references using the same source root or its verified include. Equal local names across roots may refer to different objects.

A JSON union has exactly five fields. Set `format` to `gnd-consolidation-union`, `version` to 2, and supply `roots`, `pins` and `origin_table`. Each root or pin entry gives its raw `sha256` and either a confined relative `path` or strict canonical `base64` of its exact bytes. Copy the entire derived origin table from separate-root discovery. The reader verifies all payloads and independently reconstructs the table. An inline union with no external population dependencies can move to a new directory.

For entity assessments use the finder’s `subject` verbatim with `version` 2 and the `groups` list described in the [nomination reference](nominations.md). Use the qualified aliases in every member and declaration field. A citation must resolve in that member’s source, or a seed it includes. Supply each cited physical document using `--document`. The inventory-generated nomination schema covers both formats. Read the declaration definitions, named role positions, direction, and identifying evidence even when the built-in reading comparison proposes no match. A shared primitive type alone cannot identify individuals.

For fact correspondences, examine each source occurrence separately. Identify the actor, other participants, result and every supplied qualifier. Inspect explicit inverse-template role names. Record which roles share a meaning, which name a distinct qualifier of the same observation, and which need more evidence. Source observations with identical scalar values may have different contexts.

## Proposed fact mappings

Pass a JSON file with `--mappings FILE`. Its top-level fields are `version` (2), `subject` (copied from discovery), and `mappings` (an array). Each mapping supplies a `target` fact name, a `rationale`, a `players` dictionary mapping target role names to qualified player aliases or proposed new names, and at least two distinct `sources`. Each source names its qualified `fact` and gives a `roles` dictionary keyed by that fact’s local role names. Use one of the following choices for each role.

| Disposition | Fields and interpretation |
|---|---|
| `role` | Name the `target` role of the general result. |
| `qualifier` | Name the `target` qualifier attached to this source occurrence’s result. |
| `drop` | Supply a `rationale` describing what the proposed change would lose. |

An optional source `restriction` gives its local `role` and the qualified alias of a declared `subtype`. Read the proposed selected rows, residual rows, scope status, and carried facts before recording a choice. An empty checked extension preserves every row under the original fact. An unavailable predicate leaves the choice unresolved. Publication requires a separate reviewed destination preview.

## Shared review directory

Run `python -m gnd.evolve.consolidation A B --review-dir DIR` and supply the same nominations, mappings and cited documents used for discovery. The output gives the ledger identity, current head, exact subject, selected group and contrary decisions. Use `--group-id ID` to inspect a particular group, including a prior leave. To record a decision, copy `ledger`, `head`, `subject`, `group_id` and `evidence_sha256` into a JSON file and add `actor` and `action` (`leave` or `accept-correspondence`). Pass the resulting file with `--decision FILE`. Reusing the directory shares decision history across input forms. Retain it when a source grows. Accept a source replacement by submitting the proposed context with `action` set to `bind-successor`, the removed digest as `predecessor`, the new digest as `successor`, and an actor and rationale. Carrying a previous choice still requires matching semantic evidence.

To supersede contrary leaves, enumerate their decision IDs in `supersedes` and explain the changed interpretation in `rationale`. To approve proposed general players when the source types do not already establish them, copy the mapping’s `players` dictionary into `approved_players` and explain each choice. An accepted correspondence records the reviewer’s interpretation. Source files remain immutable throughout this review.

## Publish the reviewed correspondences

Run the same decision driver with the roots or union, review directory, mappings and source documents. Add `--destination OUT --preview` to inspect the proposed files, effects and approval subject. The preview returns the exact file contents and their SHA-256 digests. Check the origin table, each carried fact, source-specific rules, residual rows and each result's qualifiers. A protected source rule can require retaining a role proposed for removal. Resolve that conflict before approving a drop. For a reviewed identification, pass `--publication-choices FILE` on each invocation. Its JSON fields are `version` (1), `subject`, `identity_pairs`, `same_results` and `lift_constraints`. An identity pair gives `left`, `right` and a rationale. Each endpoint names the root digest in `origin`, qualified `fact`, zero-based `row` and source `role`. A shared result lists its source row coordinates. A wider constraint names its mapping target, one fact and constraint index per source, and the rationale for the broader scope.

Copy the exact `approval_subject` into a JSON file and add the delegated reviewer's `actor` and `scope`. Supply that file with `--approve FILE`. Run `--publish` to install the complete model at the approved fresh destination. Each input order, envelope and output path requires its own preview and approval. After an interruption, use `--recover` with that destination and review directory. The receipt identifies the approved output bytes. The origin and occurrence tables and per-source views allow each passage to be checked against actual target rows. In each source directory, `model.txt` uses the source vocabulary, `published-model.txt` shows the destination declarations and population within that source’s scope, and `population.json` verbalizes recovered rows. The full merged rendering includes every attributed observation. Exact key collisions in a common target scheme require a reviewed identity pair. Distinct keys in distinct schemes stay separate.

Apply the [independent source comparison](../../gnd-authoring/review.md) to the complete merged rendering and every source projection. With model-only inputs, report the model checks and leave textual fidelity unassessed.
