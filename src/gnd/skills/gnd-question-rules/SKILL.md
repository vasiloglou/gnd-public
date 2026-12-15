---
name: gnd-question-rules
description: Use to write answer rules for an existing GND model and check them against independent cases, including exact aggregates, ties and changing sets of entities. Use gnd-question-spec for the input needs of a question.
---

# Check the answers to a set of questions

Start with a model, a population and the questions in the author's words.
Give each question one rule entry. Keep the question even when it has no
dedicated need. A successful needs check establishes that inputs can be
stored. Test the answer separately.

1. Write the expected rows by hand on small, made-up cases. Vary one input at
   a time. Include a wrong answer, a missing input, a tie and an empty set
   where relevant. Keep expected rows independent of evaluated output.
2. Class the answer as `reported` when the rule simply reads stated values.
   Use `computed` for arithmetic, comparisons, exclusion or aggregation,
   including work done by a helper. Record an `inexpressible` reason when
   the language cannot implement the requested identity or calculation.
3. Follow the [rules and cases format](references/rules-format.md) and the
   [derivation language](../gnd-orm-core/references/representation-format.md).
   Give each projection its own column map. Use the same parameters throughout.
4. Run the command below. Inspect every difference and every untested question.
   Keep an unavailable or protected result open. Never adjust the answer key
   to match a run. Leave model and population unchanged.

## Answering from complete instances

Before answering from an extraction, run `gnd accept MODEL POPULATION --view FILE`
with a new output path. Inspect the [acceptance report](references/acceptance-format.md).
Use the new file with `gnd rules check --population` only if acceptance wrote it.
Keep the original for extraction measurements.

## Score an extraction

Choose source roles and a measure in the [scoring specification](references/scoring-format.md).
Keep the raw extraction for the command. It builds its own accepted view.
Supply `--needs` to measure explicit question links against the declared needs.
Use this clean control from the skill directory.

```sh
gnd score examples/model.orm.yaml --rules examples/questions.rules.yaml \
  --cases examples/questions.cases.yaml --expected examples/hires.pop.json \
  --extracted examples/hires.pop.json --scoring examples/hires.scoring.yaml
```

All six scores are one. Five hires count toward extraction. Four remain
for answering. Check the raw counts before interpreting a reduced fraction.

## Worked example

Run from this skill's directory with GND installed.

```sh
gnd rules check examples/model.orm.yaml examples/questions.rules.yaml \
  --population examples/hires.pop.json --cases examples/questions.cases.yaml
```

All six cases should pass. Follow the four questions in the [rules](examples/questions.rules.yaml)
alongside the [cases](examples/questions.cases.yaml).

- **Which tools are due?** `customer_has_tool_due` joins on the hire.
  H-5 has no stated due date, so only the saw appears for AC-30.
- **How much is owed?** `customer_owes` uses `fn: sum` over hire IDs.
  Two hires with equal charges both contribute.
- **How many tools?** `customer_has_number_of_tools` uses `fn: count`
  over the tool key. Repeated observations of one tool count once.
  For a key unique only within a parent, join the parent and group by it.
  Across parents, include every identifying component in the grain.
  An external surrogate alone cannot serve as a primitive aggregate key.
- **Who owes the most?** A set is a role in an asserted comparison fact.
  Each case supplies its own customers. Join the `fn: max` result back
  in `compared_customer_owes_most` to keep both AC-10 and AC-20 at 42.50.
  Removing AC-10 leaves AC-20 alone.

To see why the choice of population matters, run
`gnd accept examples/model.orm.yaml examples/hires.pop.json --view accepted.json`.
H-5 lacks a return date. AC-30 owes 27 on the full population and 18 on
the accepted view. The six supplied cases describe the full population.

For fastest relative growth, join the two periods for each candidate. With
positive starting amounts, compare the ratios by cross multiplication and
exclude a candidate only if another has a strictly greater ratio. Test a
pair where the larger absolute increase loses. Establish how to handle
zero or negative bases with the author before applying that rule.
