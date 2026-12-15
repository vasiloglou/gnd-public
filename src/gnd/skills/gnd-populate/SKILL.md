---
name: gnd-populate
description: Use when filling a fixed ORM model from one source document, verifying a held-out population, or rendering a population into text for round-trip measurement. For adding vocabulary across documents use gnd-ontology. For standalone source formalization use gnd-formalize.
---

# Populate a fixed model or render its population

**Document to population.** Follow the [extraction procedure](../gnd-extract/SKILL.md#workflow) against the supplied authored root, including its pinned includes. Use the extraction bundle's header template and sidecar contract. Write asserted rows supported by the document. Structured-derived results come from evaluation. Run `gnd verify MODEL extracted.population.json --artifacts DIR` and report its actual exit band. Keep unplaced claims and stretched-row feedback for the host. Changing vocabulary requires a separate growth decision.

For assisted extraction, use `gnd extract MODEL --out DIR --value-lists`.
Read each [catalogue](../gnd-orm-core/references/catalogue-format.md)
definition, alias, exclusion and example before assigning a value. Keep
the source wording when the catalogue offers no match. Omit `--value-lists`
for blind fidelity work.

**Population to document.** Follow the [rendering procedure](../gnd-render-doc/SKILL.md#workflow) to produce the text and document manifest, then run its doccheck. A request for round-trip measurement can use that document as input to extraction in an independent context. Keep the generating population and expected answers out of that extraction context.
