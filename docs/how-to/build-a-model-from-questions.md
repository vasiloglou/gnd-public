# Build a model from questions

Use this when you know the questions a model must answer and you have, or can write, the text that says what the answers mean. The work has three parts: write the questions as a typed specification, grow the model from the specification text, and read the readiness report.

Each step names the skill that carries the procedure. The commands are the checks a person or an agent runs along the way.

## 1. Write the question specification

The `gnd-question-spec` skill turns each question into a need: the parts of a row of the answer, what one row is about, and the values the question fixes. It also closes the vocabularies those values come from and gives each value a definition.

```
gnd needs check vocabulary.orm.yaml questions.needs.yaml
gnd catalogue check vocabulary.orm.yaml
gnd needs review vocabulary.orm.yaml questions.needs.yaml
```

`gnd needs review` reports a value a question fixes that its closed list does not allow. Amend the list, or change the question, until all three exit 0.

## 2. Grow the model from the specification

The specification mode of the `gnd-ontology` skill reads one document at a time. The documents say in words what the vocabulary model declares, and growth declares it again from the text, so that each declaration cites its passage. Use the ids of the vocabulary model, so that the same needs file binds to the grown model.

The run starts from an empty root that names the first document:

```yaml
version: 5
model_id: urn:example:my-model
source:
  kind: prose
  mode: unattended
  reviewer: none
  documents:
    - {sha256: SHA256_OF_THE_DOCUMENT, label: 01.md}
object_types: []
fact_types: []
```

Each round turns a reply into a proposal, previews it, applies it and then records the round:

```
gnd ontology run init run.json --model model.orm.yaml --document spec/01.md --needs questions.needs.yaml
gnd evolve from-reply model.orm.yaml round-01.reply.json --document spec/01.md --proposal-id round-01 --actor ACTOR --at TIME --out round-01.proposal.json --round-file round-01.round.json
gnd evolve preview model.orm.yaml round-01.proposal.json --workspace . --records records --policy additive --out round-01.preview.json
gnd evolve apply model.orm.yaml round-01.proposal.json --preview round-01.preview.json --workspace . --records records --policy additive
gnd ontology run round run.json --reply round-01.reply.json --round round-01 --proposal round-01.proposal.json --round-file round-01.round.json
gnd ontology run status run.json
```

`gnd ontology run round` records a round whose proposal was applied; it refuses when the model is not the one the proposal gives. A reply that cannot place a passage reports a specification gap. That round is recorded as held, with no proposal, until the document is amended. `gnd ontology run status` says what is due next.

## 3. Review at the checkpoint

```
gnd ontology run checkpoint run.json --out packet.json --resolutions resolutions.json --keeps keeps.json
gnd ontology run decide model.orm.yaml --decisions decisions.json
```

After the decisions, run `gnd needs check` and `gnd needs review` again, on the grown model.

The packet lists the proposed rules, the gap report and the families of fact types that overlap. Confirm, change or reject each rule. Clear each gap-report item by repairing the model or by keeping it with a reason. Give each family an outcome: consolidate it, tie it with a confirmed rule, or keep it with a reason. Fact types that hold one event in parts are consolidated with a restructuring decision, which the consolidation procedure describes.

## 4. Read the readiness report

```
gnd ontology run readiness run.json --resolutions resolutions.json --keeps keeps.json
```

The run is ready when every need passes and the checkpoint is not held; the command then exits 0. The headline gives the counts. The diagnostics below it describe how the growth went and do not decide readiness.

The file formats are defined on the pages the [formats reference](../reference/formats.md) lists. The `gnd-ontology` skill ships a small replay of the whole procedure, `examples/specification_replay.py`.
