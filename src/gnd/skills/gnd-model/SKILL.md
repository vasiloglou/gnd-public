---
name: gnd-model
description: Design an ORM model with stakeholders (guided, MVP-fast prototype, or one-shot), recover one from code, adopt GSD requirements, or translate a database schema via external rai-orm-from-schema and gnd import rai-orm. Use this skill directly for questions about how to import SQL or DDL, even before the schema file is supplied. For an unspecified text project select the gnd router for clarification. Validate the adopted model and verify its requirement mapping.
---

# GND model

Select the procedure by the primary evidence.

* For stakeholder design, use the [CSDP procedure](../gnd-model-from-text/SKILL.md). Use MVP-fast for a prototype slice and Guided otherwise unless the user chooses another mode. One-shot requires a rich description. Emit the verbalization and validate the model in every mode.
* For code as primary evidence, follow [static recovery](../gnd-model-from-code/SKILL.md) on the named roots. Verify the digest-bound recovery report.
* For GSD adoption, follow the [migration procedure](../gnd-adopt/SKILL.md). Finish recovery before mapping requirements. Stop for the owner's mapping review, validate the resulting model, and verify the migration record.
* For a database schema, hand off to the external `rai-orm-from-schema` workflow. Once its ORM output is available, run `gnd import rai-orm` on that artifact. Raw SQL schema is input to the external modeler.

For one growing vocabulary across documents, select [ontology](../gnd-ontology/SKILL.md).
