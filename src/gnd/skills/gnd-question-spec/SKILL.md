---
name: gnd-question-spec
description: Use when a set of questions must be turned into a typed specification before a model is grown or reviewed. Write each question as a need, close the vocabularies the questions fix and give each value a definition, and review the result for a value no closed list allows. For growing the model from that specification use gnd-ontology. For a single edit to a model use gnd-change.
---

# Turn questions into a typed specification

A specification says what the model must answer before any document is read. It has two files: a needs file, in the [needs format](../gnd-orm-core/references/needs-format.md), and a vocabulary model that holds the closed lists with a definition for each value, in the [catalogue format](../gnd-orm-core/references/catalogue-format.md). The worked example in [examples/](examples/questions.needs.yaml) holds three questions about the figures of made-up firms.

## Procedure

1. **One need for each question.** Write the question's template in words. A part is one thing a row of the answer holds. Mark the parts the question supplies as parameters. Give the same thing the same part name in every need, and two things two names.
2. **Grain and rows.** Name what one row of the answer is about, and say whether one instance of the question yields one row or many. Two needs with different grains mean different things, even when their parts have the same names.
3. **Givens as constants.** A value the question fixes and does not ask for, such as the measure it is about, is a constant of the need. Write the value the vocabulary will hold, not the question's wording of it.
4. **Closed vocabularies.** For each kind of constant write a value type and one value constraint that lists every value. Give each value a definition, and where they help an alias, an exclusion and an example, as rows of the catalogue's fact types. A list is closed when a value outside it is an error and not a new value.
5. **Identity.** For each entity type a part names, say what identifies one instance: its reference mode, or the roles that together identify it. An event that several facts describe, such as a purchase with a date, a seller and a price, is an entity type of its own.
6. **Required parts.** Say which parts every row must hold. A required part becomes a mandatory rule of the model; an optional one does not.
7. **Computed answers.** Where an answer is computed from stored facts, such as the latest period or a sum, write the rule in the binding and keep the stored facts as they are stated.
8. **Bind and check.** Bind each need to the vocabulary model, then run the three checks below. Stop on the first that fails and amend the specification. Growth starts only when all three exit 0.

## The checks

| Command | What it finds | Exit |
|---|---|---|
| `gnd needs check MODEL NEEDS` | A need whose binding does not return the need's rows | 1 when a need fails |
| `gnd catalogue check MODEL` | A value of a closed list without a definition | 1 when a value lacks one |
| `gnd needs review MODEL NEEDS` | A value a need fixes that its closed list does not allow | 1 when there is one |

The third is the completeness review. It reads each fixed value with the role its binding gives it, so the name of a constant does not matter. In the example the first list has three measures and the third question asks about a fourth:

```
gnd needs review examples/vocabulary.orm.yaml examples/questions.needs.yaml          # exit 1, one item
gnd needs review examples/vocabulary-amended.orm.yaml examples/questions.needs.yaml  # exit 0
```

An item is settled by amending the list and its catalogue, or by changing the question. Never settle it by leaving the list open.

## Hand over

Give the needs file to `gnd ontology run init --needs`. The run grows its model from the specification documents, which state the vocabulary in words. The grown model uses the ids of the vocabulary model, so the same needs file binds to it and the first two checks run on it again after the checkpoint. The [specification mode](../gnd-ontology/SKILL.md#specification-mode) of gnd-ontology grows the model from there, and its gap report reads the same needs file.

For an existing model, use [question rules](../gnd-question-rules/SKILL.md) when the author asks to test answers against independent cases.
