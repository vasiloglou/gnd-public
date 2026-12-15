---
name: gnd
description: Use for choosing between workflows when the user asks which skill fits, or when source or goal is missing. Recommend the destination and stop. For a vague gnd-solve request ask whether they want route advice or execution of the software station walk. For ambiguous text or consolidation requests distinguish dialogue from corpus growth, or one model from independent roots. How-to questions about an identified operation belong directly to its owning skill (including schema import in gnd-model), including checkpoint questions in gnd-ontology.
---

# Choose a GND workflow

Identify the source and the desired result from the request. If both are known, name the destination and operation. A routing question ends with that recommendation. If information is missing, ask only for the distinction that changes the operation. Keep files and external services untouched while waiting for the answer.

| Source and requested result | Destination |
|---|---|
| Existing GND repository upgrading its dependencies, plugin pins or skill prompts to 0.7.0 | [Migrate the repository](../gnd-migrate/SKILL.md) |
| One paper, a standalone formal account of its claims | [Formalize](../gnd-formalize/SKILL.md) |
| Many documents, one shared vocabulary, or redundant declarations within one grown model | [Grow or consolidate an ontology](../gnd-ontology/SKILL.md) |
| Questions to turn into typed input needs | [Write the specification](../gnd-question-spec/SKILL.md) |
| An existing model and expected answers to check | [Write and test question rules](../gnd-question-rules/SKILL.md) |
| A fixed model and a document to extract, or a population to render | [Populate or render](../gnd-populate/SKILL.md) |
| Independently authored roots to compare, a verified union envelope, or a published merge whose premises need tracing | [Merge](../gnd-merge/SKILL.md) |
| Design an ORM model with stakeholders (guided, MVP-fast prototype, or one-shot), recover one from code, adopt GSD requirements, or translate a database schema via external rai-orm-from-schema and gnd import rai-orm | [gnd-model](../gnd-model/SKILL.md) |
| Preview or apply a targeted change to an existing model, including rename, deletion and include re-pin | [gnd-change](../gnd-change/SKILL.md) |
| Score rules against labels, discover candidate constraints or overlap in data, judge whether shape matches duplicate existing fact types, or model multi-valued groups | [gnd-learn](../gnd-learn/SKILL.md) |
| Scaffold GND planning, generate project files, check generated code for drift against a model, or execute the full software station walk | [gnd-build](../gnd-build/SKILL.md) |
| Initialize a data-driven experiment, run a bounded session, interpret its evidence or close the experiment | [gnd-experiment](../gnd-experiment/SKILL.md) |
| Run the explicitly selected advisory review of a plan, experiment outcome or spec/results/delta bundle | [gnd-review](../gnd-review/SKILL.md) |
| Interchange or format reference | [Export](../gnd-export/SKILL.md) or [ORM reference](../gnd-orm-core/SKILL.md) |

For “consolidate my work”, establish whether the declarations belong to one model or several independent roots. For “model from text”, distinguish stakeholder dialogue from corpus growth. For “use solve”, distinguish advice about the next step from executing the software walk. A single file containing a verified union can represent several independent roots.
