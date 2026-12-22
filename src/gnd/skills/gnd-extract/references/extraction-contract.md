# The extraction contract

Normative reference for [`../SKILL.md`](../SKILL.md). The verifier checks the sidecar, source bindings and population header. The extractor judges fit, and the host records its growth decisions.

## 1. The two files you write

| Path | Content | Loaded by |
|---|---|---|
| `extracted.population.json` | one population, raw JSON, conforming to `<stem>.projection.schema.json` | the population loader, then the checker |
| `extracted.population.extraction.json` | the extraction sidecar (§3) | `gnd verify MODEL POPULATION --artifacts DIR`, before it composes the checker |

The default sidecar location is the population path with its suffix replaced by `.extraction.json` — `extracted.population.json` → `extracted.population.extraction.json`. `gnd verify --sidecar PATH` overrides it.

Copy the bundle’s header template verbatim. Verify accepts another spelling or a renamed byte-identical copy of the model. It selects the unique bundle index with that model digest, checks the included bytes and projection, and validates the complete population header using the recorded extraction-time path. Roots that declare includes or reference populations retain the model loader’s safe-path rules. When more than one index matches, supply a bundle directory containing the intended index.


The population file itself carries **no** provenance. The interchange format is frozen; provenance lives in the sidecar, which is why the sidecar is mandatory rather than decorative.

## 2. Raw JSON, written by a file-writing tool

The output must be the JSON document and nothing else:

- No ```` ``` ```` fences, no `json` language tag, no leading or trailing prose.
- No comments — JSON has none, and a `//` line makes the file unparseable.
- No trailing commas, no `NaN`, no `Infinity`.
- UTF-8, and a trailing newline is fine.

Emit it with a file-writing tool, not by printing it into a reply for a human to save. A population that exists only as text in a conversation has not been extracted.

**A parse failure is exit 3 (`ill_formed`), with `extraction.state` staying `ran`.** It is never repaired by hand. Re-emit the whole file.

The two fields answer different questions, and this is the distinction to branch on:

| field | question it answers | a fenced or unparseable population |
|---|---|---|
| `extraction.state` | did the handoff happen at all? | `ran` — you did write a file |
| exit code / `outcome` | is the result acceptable? | `3` / `ill_formed` — it is not |

`state: failed` is reserved for the SIDECAR going wrong — absent, invalid, unbound to the population, or carrying a gamed header. A population that exists but will not load is a band outcome, not a failed handoff.

*(Corrected 2026-08-13, owner decision, UAT item 2. This section previously assigned the `failed` state to a parse failure, which the shipped code does not do — measured live in plan 06, deferred-items FINDING 2, where the prior wording is recorded verbatim. Nothing ever looked green under either reading, since both exit 3; the risk was an agent branching on the wrong field. The old sentence is deliberately not reproduced here: a shipped skill should teach current behaviour, and a refuted claim quoted inside the file an agent reads is one skim away from being followed.)*

## 3. Sidecar fields

Fields are required unless marked optional. The loader forbids unknown fields (an unexpected key is a rejection naming the key), requires every digest, and refuses any path that is absolute or contains `..` — under both POSIX and Windows path rules, because this file crosses machines.

| Field | Type | Value |
|---|---|---|
| `schema_version` | integer | Write `2`. Readers also accept closed v1 sidecars without feedback. |
| `feedback` | object | Required in v2. Supply both arrays as described in §3a. |
| `population` | string | RELATIVE path to the population, resolved against the sidecar's own directory (typically `extracted.population.json`) |
| `population_sha256` | string | `shasum -a 256` of the population bytes |
| `model` | string | the model reference as an opaque ID string — recorded, never dereferenced |
| `model_sha256` | string | `shasum -a 256` of the model file |
| `value_lists` | optional boolean | Copy true from a disclosed bundle index. Absence denotes a legacy or blind extraction. Verification rejects a sidecar whose disclosure flag disagrees with the supplied bundle. Disclosed bundles serialize the same projection schema as compact JSON, so the required projection digest binds the mode even if the sidecar omits the flag. Blind fidelity checks the sidecar, the supplied bundle and the recorded digest. For extractions generated before mode-specific digests, an omitted flag leaves the original disclosure mode unknown. |
| `projection_sha256` | string | `shasum -a 256` of `<stem>.projection.schema.json`; also readable from `<stem>.artifacts.json` |
| `document` | string | RELATIVE path to the document the facts were read from (typically `document.md`) |
| `document_sha256` | string | `shasum -a 256` of the document bytes |
| `skill` | string | `gnd-extract` |
| `skill_version` | string | the version of this skill you are running |
| `executing_model` | string | your own model ID string, truthfully — the full identifier the runtime reports, never a family label |

Shape:

```json
{
  "schema_version": 2,
  "feedback": {"unplaced": [], "stretched": []},
  "population": "extracted.population.json",
  "population_sha256": "…",
  "model": "full_vocabulary.orm.yaml",
  "model_sha256": "…",
  "projection_sha256": "…",
  "document": "document.md",
  "document_sha256": "…",
  "skill": "gnd-extract",
  "skill_version": "1",
  "executing_model": "…"
}
```

**The digest IS the binding.** `gnd verify MODEL POPULATION --artifacts DIR` recomputes all four digests from the population, model, bundle projection, and sidecar-relative document, then compares them. A sidecar written before a final edit, or copied from a previous run, does not bind — and a handoff that does not bind is not a handoff.

Digests are computed AFTER the last write to each file. Write the population, then digest it, then write the sidecar.

## 3a. Feedback evidence

Write one observation for each unplaced claim and one for each stretched row. Assign stable nonblank IDs unique across both arrays within the document. Keep an ID when other records are withheld. Include only the keys below.

| Record | Fields |
|---|---|
| `feedback.unplaced[]` | `id`, `span`, and a nonblank `note` explaining what is missing. Optionally include `nearest` with an existing `fact_type` ID and a nonblank `reason` explaining why it fails to fit. |
| `feedback.stretched[]` | `id`, `span`, nonblank `note` explaining the compromise, existing `fact_type`, zero-based integer `row_index`, and `row_sha256`. Mark each row at most once. |
| `span` | `document_sha256` of the full original bytes, integer `start` and `end`, and `excerpt_sha256`. Decode strict UTF-8, normalize to NFC, select code points in the half-open interval, and hash the selected nonempty text encoded as UTF-8. |

Use lowercase hexadecimal SHA-256 throughout. A span-bearing document must fit the 10 MiB anchor limit. Empty feedback requires no text decoding. For a stretched row, select `facts[fact_type][row_index]` in the original population order. Use GND's lossless JSON reader and canonical row encoding, which includes a trailing newline. For example, with the original population bytes in `raw`:

```python
from decimal import Decimal
from gnd import input_policy
from gnd.artifacts import canonical_json_bytes, sha256_hex

row = input_policy.loads(raw, parse_float=Decimal)["facts"][fact_type][row_index]
row_sha256 = sha256_hex(canonical_json_bytes(row, exact_numbers=True))
```

An empty collection is `{"unplaced":[],"stretched":[]}`. A verified v2 report gives `extraction.feedback.status` as `recorded`, with integer `unplaced_claims` and `stretched_rows`. A verified v1 report gives `unknown` with both counts null. Older v0.6.6 readers refuse v2. Counts describe what the extractor recorded. Establishing coverage of the document requires a separate inventory.

## 4. The header comes from `header_template`

`<stem>.artifacts.json` carries a `header_template` object. Copy it into the population's `population` block verbatim:

```json
"header_template": {
  "covers": ["assignment_has_hours", "…", "project_ran_from_date_to_date"],
  "model": "tests/fixtures/models/full_vocabulary.orm.yaml",
  "source": "agent-output"
}
```

`model_id` appears in the template when the model declares one; copy it if present, and never invent it if absent.

Fields you must not author, and what `gnd verify` does if you do:

| Field | Owner | On disagreement |
|---|---|---|
| `covers` | derived from the model — asserted and legacy-opaque fact-type ids included, structured-derived ids excluded, sorted; see the [normative extraction consequence](../../gnd-orm-core/references/population-format.md#deterministic-document-extraction-covers) | `extraction:header-mismatch`, exit 3, state `failed` |
| `source` | fixed at `agent-output` for an extraction | same |
| `model` | the model reference the bundle was built from | same |
| `model_id` | the model's own declaration | same |

`covers` is a **completeness claim**, not a summary of what you found. Shortening it to the fact types you extracted would convert every missed fact type into an unexamined one, and the population would score as vacuously fine. That is the specific gaming path this rule closes.

## 4a. The optional guideline file

`gnd extract MODEL --out DIR --guidelines` adds `<stem>.guidelines.md` and records its SHA-256 under
`artifacts` in `<stem>.artifacts.json`. Without the flag the bundle is byte-identical to a bundle
made before the flag existed. No consumer verifies the guideline digest; the claim is that it is
**recorded**. Read the guideline only when `<stem>.artifacts.json` lists it, and only after its
SHA-256 matches the index: a flag-free re-extract into the same directory leaves an older guideline
file in place, unlisted. This section is the layout's one normative home; `gnd.extract.guidelines`
implements it.

- A fixed header: derived mechanically, constraint-blind, and "extract what the document says,
  even when it breaks a rule".
- One `## Fact type` heading per fact type, carrying its id in backticks, in model order; then
  `- Reading:`, `- Inverse reading:` when declared, and `- Same role players as:` naming every
  other fact type with the same role-player signature (the shape rule of the evolution contract's
  "Shape report").
- One `### Role` heading per role, carrying its name in backticks, in role order; then
  `- Object type:` (name, id, kind); one line per present description core key (`summary`, `row`,
  `source`, `notes`); for an entity `- Identified by:` (the value of its value type, a composite
  reference, or no printable reference value); `- Primitive:` when one resolves.
  For Decimal roles, this line shows how to quote both fractional and whole values
  as JSON strings, such as `"12.5"` and `"12"`.

No constraint is read except the external uniqueness that **is** an entity's composite reference
scheme, and value constraints are omitted. So adding, removing or changing **any other**
constraint leaves the file's bytes unchanged; an external uniqueness that anchors on an entity
changes only that entity's `- Identified by:` line. **A description is the modeller's prose and can
restate a rule** (for example "an order has exactly one amount"), and the guideline repeats
descriptions as written, escaped onto one line. Read it as guidance about meaning, never as a rule
to enforce while extracting. No description, reading or name can start a heading. The file is
plain text in Markdown layout: raw HTML in a description is not escaped, so read the file as
text and do not render it.

## 5. Failure semantics

| What happened | Machine-readable form | Exit | What you do |
|---|---|---|---|
| The population file does not parse | population fails to load | 3 | re-emit the whole file (§2); never hand-repair |
| The sidecar is absent | `extraction:sidecar-missing`, state `failed` | 3 | write it; absence is a FAILURE, never a skip |
| The sidecar has an unknown field, a missing digest, or an unsafe path | `extraction:sidecar-invalid`, state `failed` | 3 | fix the sidecar against §3 |
| A recorded digest does not match the file bytes | `extraction:binding-mismatch`, state `failed` | 3 | recompute digests after the last write and rewrite the sidecar |
| An observation has an invalid source span, nearest fact, row locator or row digest | `extraction:feedback-invalid`, state `failed`, with the entry path | 3 | reopen the indicated passage or row and regenerate the sidecar against its bound inputs |
| The header disagrees with the model | `extraction:header-mismatch`, state `failed` | 3 | re-copy `header_template` verbatim (§4) |
| The checker found an alethic violation | verdicts on the checker channel, state `ran` | 1 | REPORT IT — the document describes a world that violates the model; to list the failing constraints and their rows, see [Reading a failed verification](https://vasiloglou.github.io/gnd-public/guides/documents/#reading-a-failed-verification) |
| The population is vacuous | state `ran` | 2 | report it; a document that supports no facts is a finding |
| The checker could not decide | state `ran` | 4 | report it |
| Everything held | state `ran` | 0 | report it |

The three states are `ran`, `skipped` and `failed`. **`skipped` is written only by the intentional opt-out `gnd verify --no-extraction`** — you never write it, and a missing file never produces it. A measurement that did not happen must not read as green.

Exit 0 with state `ran` is **checker acceptance**, not proof of faithfulness. A hallucinated, well-shaped, conforming population exits 0. That is a real extractor error and it is exactly what `gnd fidelity` exists to measure; nothing in a `verify` payload speaks to it, and no rate ever appears there.

## 6. What is out of scope

- **Verifier-guided repair** — re-reading the verdict and adjusting facts until the population passes. Deferred by name to EXP-02. It makes the extraction a function of the checker and destroys the independence the measurement rests on.
- **Choosing the header.** §4.
- **Calibration.** The round trip measures the round trip; recall is flattered because a renderer authored the ground truth. `gnd fidelity` reports `calibration.state: "uncalibrated"` and `publishable: false`, and emits no interval at all while that holds. Do not present a fidelity number as a quality claim.

When explicitly selected, saved source opinions use the separate [judgment contract](../../gnd-dev-session/references/judgment-contract.md); source hashes do not establish truth or grant assurance.


### String vocabulary disclosure

Use `gnd extract MODEL --out DIR --value-lists` for assisted extraction of coded facts. Each indexed prose file carries a dictionary keyed by type ID. The strict vocabulary intersects directly targeted, confirmed, alethic type-wide String enumerations. Type-wide lists also apply when housed on a fact type. Once an all-string enumeration declares the vocabulary, other eligible lists, including mixed lists, narrow it to their common string members. Lists on supertypes narrow an already declared subtype vocabulary. An empty intersection is explicit. Proposed and deontic all-string declarations each get their own line under the declared type, labelled with status, modality and constraint ID (or positional reference for an unnamed constraint). For a model with includes, the location addresses the resolved model in the indexed `*.flat.orm.json` file. For a top-level location, prefix `constraints[i]` with `$.` to find its `composed_address` in the indexed `*.flattening.json` file. For a fact-local location such as `fact_types[my_fact].constraints[i]`, find the fact with ID `my_fact` in the flat model's `fact_types` array. Use its zero-based position `j` to look up `$.fact_types[j].constraints[i]`. The matching `origins` entry gives the source and its original address. Conflicting declarations remain separate. A JSON string array preserves exact spelling. Projection and verification accept the same inputs in either mode. Preserve a literal supplied by the document even when it lies outside the displayed vocabulary.

The index records `"value_lists": true` when requested, including an empty dictionary. Absence means blind. During blind fidelity work omit the flag and reject any index declaring disclosure before reading prose. Consume only artifacts listed by the current index with matching digests, including when an output directory has been reused.

## 7. Next growth round

1. Run `gnd verify MODEL POPULATION --artifacts DIR --format json`. Read the validated v2 sidecar when the report gives recorded feedback. Preserve the checker verdict separately. Reopen the bound original document and population. For each ID, read its source passage using §3a. For a stretched observation also look up its exact emitted row and compare its role values to that passage.
2. Decide separately for each observation. An unplaced accelerator-count claim might justify adding a run/count fact. A row that packs a dataset into a metric can justify adding a run/dataset/metric/value fact with distinct roles. Record a reason for each deferral so a later grower can reopen it by sidecar digest and observation ID.
3. Use the normal growth proposal writer to build one EvolutionProposal containing a separate ADD operation for each selected observation. Give each new declaration a source-supported sample row. Put the observation span in `after.provenance.spans` and cite it for that sample in `after.provenance.sample_spans` as `{"row": 0, "span": …}`. If every observation is deferred, save the dispositions and end the handoff.
4. Validate the proposal's exact candidate text against the source, then preview in the workspace containing the source. In this example the existing population has rows for `run_metric_value`. Supply `--populated` for each existing populated fact type.

   ```sh
   gnd validate candidate.orm.yaml --document document.txt
   gnd evolve preview model.orm.yaml proposal.json --workspace . --records records --out preview.json --policy additive --populated run_metric_value --sample-document document.txt
   ```

5. Save a host-authored JSON trace beside the round evidence. Record `sidecar_sha256` and an `observations` array. Each entry carries its `observation_id`, original `span`, and either a `deferred` reason or the preview's `operation_id`, target `fact_type`, and operation `after_sha256`. For a stretched row add a `row` object with `population_sha256`, `fact_type`, `row_index` and `row_sha256`. For a nonempty proposal record its `proposal_id` and the digest of its exact file bytes as `proposal_file_sha256` at the top level. Recompute file digests at every replay. Join each operation back to the preview and candidate, checking that its target, declaration digest, declaration span and sample span identify the recorded change. This trace lives outside the proposal and the extraction sidecar.
