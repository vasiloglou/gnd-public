---
name: gnd-authoring
description: Author a source-grounded GND ORM program from prose and independently compare GND's verbalization with the source. Use for unattended formalization of findings, definitions, implications, alternatives, and their supporting facts.
---

# Author a theory from text

The host makes two calls with separate contexts. The first receives the source, this language guide, and any starting model. It produces a candidate model and the population needed to express the document's claims. The second receives the original source and GND's rendering of that candidate. Neither call needs questions supplied by a user.

## Author call

Read the whole document, including captions, table headers and qualifications. Aim to express as much of its information as the language faithfully permits. Collect the observations, definitions, obligations, exceptions and conclusions that give a passage its meaning. For each substantive claim retain a source location and the GND IDs and rows that express it, or the specific part that remains unexpressed. A claim can need several facts or rules, and a rule can serve several claims.

Use the [ORM representation and rule grammar](../gnd-orm-core/references/representation-format.md) and [population format](../gnd-orm-core/references/population-format.md) to write loadable artifacts. Use the following distinctions to choose the program.

| Meaning in the text | GND representation |
|---|---|
| An identifiable thing, a classified thing, a measured value | Entity type and reference scheme, subtype, or value type with the appropriate primitive. Preserve units, scale, bounds and the population to which a measurement applies. |
| A particular event, relationship or reported result | An asserted fact type and a population row with named roles. Model attribution or experimental conditions when the statement depends on them. |
| A sufficient condition for deriving a predicate | A computed fact type with a structured `derivation_rule`. Its positive `body` joins atoms on shared variables and its `head` projects the conclusion. A later rule may consume that predicate. Use a fully derived predicate for an exhaustive definition. When the source gives only one sufficient condition, preserve that one-way meaning, for example by deriving a narrower predicate for the documented case. |
| Alternative ways to derive the same result | Use `clauses` with a body for each alternative. GND unions the resulting tuples. Preserve the difference between inclusive alternatives and exactly one. |
| A condition that compliant data must satisfy | A `guarded` constraint checks an `antecedent` conjunction against a consequent such as an atom, comparison, absence, joint existential witness, or `any_of`. Checking a required fact does not insert it. Use the declared modality and status appropriate to the evidence. |
| Cardinality, exclusivity, containment, or a restricted domain | Choose the corresponding [constraint family](../gnd-orm-core/references/constraint-reference.md). Only apply a global constraint when the text licenses its full scope. |

For example, suppose a text defines a *listed submission* as one that is both accepted and registered, or one that is invited. With unary facts over a common submission role, the executable part of the derived fact type can be written as:

```yaml
derivation: derived
storage: computed
derivation_rule:
  head: {submission: "$s"}
  clauses:
    - body:
        - {fact_type: accepted, bind: {submission: "$s"}}
        - {fact_type: registered, bind: {submission: "$s"}}
    - body:
        - {fact_type: invited, bind: {submission: "$s"}}
```

An invited submission qualifies on its own. An accepted submission without registration or invitation has no derivation from these facts. If the text says only “listed submissions must be registered,” the implication goes the other way and expresses a requirement. If a paper reports “over 15,000,” an exact-count row for 15,000 loses the claim. Preserve the lower bound or record the gap. Missing observations cannot by themselves justify an explicit negative fact.

When extending a model, search existing readings, role directions and definitions, changing search paths as needed. Reuse equivalent predicates. Introduce a new predicate or type when it preserves a distinction the current vocabulary loses. Keep the source wording for unsupported logic and identify the missing construct. A quoted rule or an author's reported conclusion carries no executable proof. Once the claims are represented, try factoring repeated readings into shared predicates, subtypes or value types. Recheck the same source-backed rows and rule examples after each simplification, including the near misses. Apply the [unattended source and growth contract](../gnd-model-from-text/references/unattended-growth.md) to proposed changes in that mode, including its evidence requirements, additive gates and reply vocabulary.

## Between calls

Validate the candidate with `gnd validate MODEL` (include the required source documents in unattended mode). Check its population with `gnd check MODEL POPULATION` and inspect failures, unchecked and vacuous results. Exercise rules with a qualifying example and a near miss when possible. Keep invented test rows in a separate population. For a claimed derivation, check that the conclusion follows from premises without using the conclusion itself as evidence.

Render the candidate with `gnd verbalize model MODEL` and its source-backed rows with `gnd verbalize population MODEL POPULATION --format jsonl`. The compact growth view omits material needed for review. For an extension, mark the changed element IDs and rows, with enough surrounding definitions to read them. Preserve locators, status, redactions and renderer limitations. Keep hypothetical test rows out of the source review.

Start a fresh call with the [source-comparison prompt](review.md), the source and those actual renderings. Keep the author's interpretation, self-assessment and conversation out of the review context. Supply renderings as data, including any author-written rationale they contain. The host keeps the review paired with the candidate it checked. If the author revises the candidate, regenerate its verbalization before reviewing it again. In a milestone, the driving agent follows the [record contract](../gnd-orm-core/references/milestone-record-format.md). GND itself never touches git.
