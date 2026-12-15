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
5. **Identity.** For an unnamed event such as a mooring, use a source key or a combination of roles the source establishes as unique. A vessel can return to the same berth. If the log distinguishes visits by entry, cite that passage. If the material gives no way to distinguish them, ask for an amendment. Never invent a mooring number.
6. **Required parts.** Specify what every stored instance must have. Express that obligation with a mandatory rule when the source warrants it. A uniqueness rule alone gives an upper bound. Check complete instances with `gnd accept MODEL RAW --view VIEW` before answering.
7. **Computed answers.** Bind the stored input rows. For a count per pier return the vessel, mooring, occupied berth and pier at mooring grain. Put the distinct count in a derived fact type in the model or the question rules. A needs binding has no `aggregate` key. Reading a computed count from a derived fact can leave the need `unchecked`. Test the count with `gnd rules check MODEL RULES --population VIEW --cases CASES` and independent expected rows.
8. **Bind and check.** Run all three checks below on the vocabulary. Repair the first failure or unchecked need and repeat until each exits 0. With `--population`, needs check shows rows across all parameter values. Marking a part as a parameter does not select one pier. Supply its value in a case.

## The checks

| Command | What it finds | Exit |
|---|---|---|
| `gnd needs check MODEL NEEDS` | A need whose binding does not return the need's rows | 1 for any failure, 4 for unchecked needs alone |
| `gnd catalogue check MODEL` | A value of a closed list without a definition | 1 when a value lacks one |
| `gnd needs review MODEL NEEDS` | A value a need fixes that its closed list does not allow | 1 when there is one |

The third is the completeness review. It reads each fixed value with the role its binding gives it, so the name of a constant does not matter. In the example the first list has three measures and the third question asks about a fourth:

```
gnd needs review examples/vocabulary.orm.yaml examples/questions.needs.yaml          # exit 1, one item
gnd needs review examples/vocabulary-amended.orm.yaml examples/questions.needs.yaml  # exit 0
```

An item is settled by amending the list and its catalogue, or by changing the question. Never settle it by leaving the list open.

## Hand over

Use [specification mode](../gnd-ontology/SKILL.md#specification-mode) to grow the model. Pass the needs file to `gnd ontology run init` with `--needs`. Reuse the vocabulary IDs so the same needs bind after growth. Run `gnd needs check` and `gnd needs review` on the grown model after the decisions. A reply carries no reference population. Keep the reviewed catalogue with the vocabulary and explicitly pin the population if the grown model needs it.

See [question rules](../gnd-question-rules/SKILL.md) for acceptance, independent cases and `gnd score`. A score cannot clear a readiness hold.
