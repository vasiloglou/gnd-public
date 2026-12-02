---
name: gnd
description: Use for choosing between workflows when the user asks which skill fits, or when source or goal is missing. Recommend the destination and stop. For a vague gnd-solve request ask whether they want route advice or execution of the software station walk. For ambiguous text or consolidation requests distinguish dialogue from corpus growth, or one model from independent roots. Questions about what happens inside an identified workflow belong to that workflow, including checkpoint questions in gnd-ontology.
---

# Choose a GND workflow

Identify the source and the desired result from the request. If both are known, name the destination and operation. A routing question ends with that recommendation. If information is missing, ask only for the distinction that changes the operation. Keep files and external services untouched while waiting for the answer.

| Source and requested result | Destination |
|---|---|
| One paper, a standalone formal account of its claims | [Formalize](../gnd-formalize/SKILL.md) |
| Many documents, one shared vocabulary, or redundant declarations within one grown model | [Grow or consolidate an ontology](../gnd-ontology/SKILL.md) |
| A fixed model and a document to extract, or a population to render | [Populate or render](../gnd-populate/SKILL.md) |
| Independently authored roots to compare, a verified union envelope, or a published merge whose premises need tracing | [Merge](../gnd-merge/SKILL.md) |
| Stakeholder dialogue, recovered code, or GSD requirements | [Model from text](../gnd-model-from-text/SKILL.md), [recover from code](../gnd-model-from-code/SKILL.md), or [adopt](../gnd-adopt/SKILL.md) |
| A database schema | Start with external schema-to-ORM modeling, then import its RAI ORM output with `gnd import rai-orm` |
| A specific edit to an existing model | [Model evolution](../gnd-model-evolve/SKILL.md) |
| Labelled examples, pair overlap, or multi-valued discovery groups | [Induce](../gnd-induce/SKILL.md), [judge fact types](../gnd-judge-fact-types/SKILL.md), or [model multivalued groups](../gnd-model-multivalued/SKILL.md) |
| A software station walk or one specific step | [Solve](../gnd-solve/SKILL.md), [new project](../gnd-new-project/SKILL.md), [code generation](../gnd-codegen/SKILL.md), [experiment](../gnd-dev-session/SKILL.md), or [conformance](../gnd-conformance/SKILL.md) |
| Export, format reference, or external plan review | [Export](../gnd-export/SKILL.md), [ORM reference](../gnd-orm-core/SKILL.md), [full review](../gnd-review-panel/SKILL.md), or [light review](../gnd-review-panel-light/SKILL.md) |

For “consolidate my work”, establish whether the declarations belong to one model or several independent roots. For “model from text”, distinguish stakeholder dialogue from corpus growth. For “use solve”, distinguish advice about the next step from executing the software walk. A single file containing a verified union can represent several independent roots.
