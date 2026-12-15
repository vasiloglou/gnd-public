# Build a model from questions

A marina asks how many distinct vessels used each pier. Five North moorings
belong to four vessels because Gull visited twice. Both South moorings
belong to different vessels. Check the rows the model can store, the evidence
the reviewer needs and the answers to those two cases separately.

!!! info "Files on GitHub"
    The [replay script](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-ontology/examples/specification_replay.py)
    runs the shop and marina examples. The [run format](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-ontology/references/run-format.md)
    describes the files each step reads and writes.

## Try the offline examples

Use the Python environment where GND is installed. From a fresh project
directory run these commands to create two workspaces outside the installed
skills. Stay in the project root because the skill directories are symlinks.
The examples supply their own documents and prepared replies.

```sh
gnd install --project --symlink
gnd doctor --project
python .codex/skills/gnd-ontology/examples/specification_replay.py "$PWD/hire"
python .codex/skills/gnd-ontology/examples/specification_replay.py "$PWD/marina" --marina
```

Each replay prints commands and exits to stderr, leaves its files in the
workspace and prints the final readiness JSON to stdout. Omit the workspace
to use a temporary directory. The shop checks the vocabulary and catalogue,
grows a model and tests weekly hires. The marina begins at growth and
deliberately tries an unsuitable need after review. Both replays expect a
wrong answer to fail before the correct cases pass.

## 1. Write the question specification

Use `gnd-question-spec` to name each stored part, its type, the grain of a
row, parameters and fixed values. Give each closed list a catalogue of
definitions. For an unnamed event use an identifier the source supplies,
or a combination it establishes as unique. Vessel and berth alone cannot
distinguish repeat visits. Ask for the missing evidence before assigning a key.

Run the entry checks on the reviewed vocabulary. These commands use the
shop files from the replay.

```sh
cd hire
gnd needs check vocabulary.orm.json needs.json
gnd catalogue check vocabulary.orm.json
gnd needs review vocabulary.orm.json needs.json
cd ..
```

Fix any failed check and repeat until all three pass. The last check
catches a fixed value outside its closed list. A growth reply carries
declarations and located samples but no catalogue reference population.
Keep the reviewed definitions and pin the population separately if the
grown model needs it.

## 2. Grow from documents and handle a gap

Use specification mode in `gnd-ontology`. The following commands show how
the replay creates the run. For a new run, start in a separate workspace
with the input documents, replies, needs and an empty unattended root.
Here is its shape. Replace the digest with the SHA-256 of the original
document bytes.

```yaml
version: 5
model_id: urn:example:marina
source:
  kind: prose
  mode: unattended
  reviewer: none
  documents:
    - {sha256: SHA256_OF_REQUESTS_MD, label: requests.md}
object_types: []
fact_types: []
```

The interval counts completed documents. Review earlier if status requests
it. The first reply reports a located `specification_gap` about repeat
visits. Record it without a proposal, preview or apply.

```sh
gnd ontology run init run.json --model model.orm.yaml --document requests.md --needs needs.json --interval 2
gnd evolve from-reply model.orm.yaml gap.reply.json --document requests.md --proposal-id gap --actor agent:grower --at 2026-12-14T09:00:00Z --out gap.proposal.json --round-file gap.round.json
gnd ontology run round run.json --reply gap.reply.json --round gap --round-file gap.round.json
gnd ontology run status run.json
```

Expect `held`, no proposal file and the original model digest. The amendment
identifies each mooring by its register entry. Use the same IDs as the
vocabulary. Apply a proposal only after reviewing its preview.

```sh
gnd evolve from-reply model.orm.yaml register.reply.json --document register.md --proposal-id register --actor agent:grower --at 2026-12-14T09:00:00Z --out register.proposal.json --round-file register.round.json
gnd evolve preview model.orm.yaml register.proposal.json --workspace . --records records --policy additive --out register.preview.json
gnd evolve apply model.orm.yaml register.proposal.json --preview register.preview.json --workspace . --records records --policy additive
gnd ontology run round run.json --reply register.reply.json --round register --round-file register.round.json --proposal register.proposal.json --rerun-of gap --amended-document register.md --amends requests.md
gnd ontology run status run.json
```

The amendment clears the wait. Status still lists `requests.md` for growth.
Repeat translation, preview, apply and recording with `requests.reply.json`
and round ID `requests`, omitting the three rerun and amendment flags.
Status now calls for review.

## 3. Review the evidence

```sh
gnd ontology run checkpoint run.json --out packet-before.json
gnd ontology run decide model.orm.yaml --decisions decisions.json
gnd ontology gap-report run.json
```

A held checkpoint still writes its packet. The gap report flags
each item that needs a decision. Decide each pending rule on the
current root. The following file excerpts show the shapes. Copy real IDs
and digests from the current packet and include every reviewed entry.
The replay retains complete files. See the [formats reference](../reference/formats.md)
for the decision options and file contracts.

**decisions.json** binds the review to the root before the change.

```json
{"format":"gnd-decisions-v1","root_sha256":"<model_sha256>",
 "decisions":[{"proposal":"<proposal>","decision":"confirm","modality":"alethic"}]}
```

**resolutions.json** records why a key is sound. Repair other gaps or
document each resolution, including any open question.

```json
{"format":"gnd-resolutions-v1","open_questions":[],
 "kept":[{"kind":"name-keyed-entities","item":"mooring","reason":"Each visit has a unique register entry."}]}
```

```sh
gnd ontology gap-report run.json --resolutions resolutions.json
gnd ontology run checkpoint run.json --out family.json --resolutions resolutions.json
```

The gap report is now clear. The checkpoint is still on hold. Inspect the
family's members and owners in the refreshed packet. Consolidate duplicates,
link related facts by a confirmed rule or explain why the meanings differ.

**keeps.json** uses the current group and evidence. Decisions can move
members to an include and invalidate earlier evidence.

```json
{"format":"gnd-finder-keeps-v1",
 "keeps":[{"group_id":"<group_id>","evidence_sha256":"<evidence_sha256>",
           "reason":"The berth requested can differ from the berth actually occupied."}]}
```

```sh
gnd ontology run checkpoint run.json --out packet.json --resolutions resolutions.json --keeps keeps.json --record-review
gnd ontology run status run.json
```

Record a clear review only. Check that status says `verify` after both documents.

## 4. Check storage and readiness

From the completed `marina` workspace, compare the two needs on the grown
model. The count lives in the derived fact `pier_vessel_count`. A needs
binding cannot contain `aggregate`.

```sh
gnd needs check model.orm.yaml computed.needs.json
gnd needs check model.orm.yaml needs.json --population accepted.json
gnd needs review model.orm.yaml needs.json
gnd ontology run readiness run.json --resolutions resolutions.json --keeps keeps.json
```

The first command distinguishes unchecked needs from outright failures.
The computed need blocked readiness even after the checkpoint cleared. In `unchecked.json`, the one unchecked need is already
included in the one failed need. The replay replaces that need with
`rows.needs.json` at the run's registered path `needs.json`. The last three
commands pass. The seven rows follow vessel, mooring, occupied berth and
pier. The population option shows **all** parameter values. Select a
specific pier in a case.

## 5. Check answers and scores

Use `gnd-question-rules` with independent expected rows. Write a fresh
accepted view and keep the raw extraction for measurement.

```sh
gnd accept model.orm.yaml raw.pop.json --view checked.json
gnd rules check model.orm.yaml questions.rules.yaml --population checked.json --cases wrong.cases.json
gnd rules check model.orm.yaml questions.rules.yaml --population checked.json --cases questions.cases.json
gnd score model.orm.yaml --rules questions.rules.yaml --cases questions.cases.json --expected raw.pop.json --extracted raw.pop.json --scoring scoring.yaml --needs needs.json > measured.json
gnd ontology run readiness run.json --resolutions resolutions.json --scores measured.json
gnd ontology run readiness run.json --resolutions resolutions.json --keeps keeps.json --scores measured.json
```

Continue only if acceptance produced the view. The wrong North expectation
of five fails. Inspect the case outcome to distinguish a wrong count from
an unavailable answer. North four and South two pass.
Both checks leave readiness unchanged.

The clean scoring control uses the same raw fixture twice. For real
measurements supply separate expected and extracted populations. The score
is historical. Even with six perfect grades, omitting the family keep
blocks readiness. Restoring it clears the hold.
