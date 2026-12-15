# Choose a skill by goal

Start with the source you have and the result you want. If you need help choosing, ask `gnd` for a route. It recommends a workflow and stops. If your request already identifies an operation, enter that workflow directly.

| Goal | Entry point | First result or decision |
|---|---|---|
| Upgrade an existing repository to the goal-based skills | `gnd-migrate` | An inventory of pins and skill calls, reviewed replacements, and verification in the consuming repository |
| Choose a workflow | `gnd` | One recommendation, or a question if the source or goal is unclear |
| Formalize one paper on its own | `gnd-formalize` | A standalone ORM program and population compared with the source |
| Grow one vocabulary across documents | `gnd-ontology` | Reviewed additions and whole-model checkpoints |
| Specify the input facts a question needs | `gnd-question-spec` | Typed needs and a checked vocabulary |
| Check the answers a model returns | `gnd-question-rules` | Rules, independent cases and a report of answers and untested questions |
| Compare independent roots | `gnd-merge` | Inventory and preview, or a read-only trace through a published receipt |
| Extract or render with a fixed model | `gnd-populate` | Verified population and sidecar, or rendered document and manifest |
| Design, recover or adopt a model | `gnd-model` | Validated model with evidence appropriate to its source |
| Change an existing model | `gnd-change` | Digest-bound preview and impact before authorized publication |
| Learn rules or judge discovery evidence | `gnd-learn` | Scores, proposals or group judgements for review |
| Scaffold, generate, check drift or walk software stations | `gnd-build` | The requested station’s output. A drift check ends with the conformance result. |
| Initialize, run or close an experiment | `gnd-experiment` | A contract, retained session evidence or a closure decision |
| Obtain an advisory review | `gnd-review` | Findings from the selected full or light panel |
| Exchange a model or export proof artifacts | `gnd-export` | The selected export and its loss report or obligations |
| Look up ORM formats and provenance | `gnd-orm-core` | The defining reference |

## Moving existing prompts

For GND 0.7.0 and later, follow the guide to align runtime and plugin pins, choose installation scopes, verify the upgrade, and roll it back if necessary. [Repository upgrade guide](../upgrades/0.7.0.md).

From GND 0.7.0 or later, invoke `gnd-migrate` in the consuming repository to audit or apply the upgrade. If the repository still uses 0.6.x, point your agent at `src/gnd/skills/gnd-migrate/SKILL.md` in a checkout of the matching GND tag and ask it to audit the consuming repository. This lets you review the migration before changing its pins. Direct invocations of the 20 superseded names display a deprecation warning and continue. The export and ORM reference entries remain current.

All previous names remain available through the migration release. Existing prompts can keep using them. Retirement requires a separate decision. The mapping affects skill discovery. Existing CLI commands, helper paths, model files, receipts and exit codes keep their established meanings.

| Previous name | Entry point for a new prompt |
|---|---|
| `gnd-authoring` | `gnd-formalize` for a standalone document, `gnd-ontology` for a growing shared vocabulary |
| `gnd-model-from-text` | `gnd-model` for stakeholder dialogue, MVP-fast or one-shot design, `gnd-ontology` for unattended corpus growth |
| `gnd-model-from-code`, `gnd-adopt` | `gnd-model` for code recovery or for the additional GSD requirement mapping and validation |
| `gnd-consolidate` | `gnd-ontology` for redundant declarations within one model, `gnd-merge` for independently authored roots |
| `gnd-merge-sanity` | `gnd-merge` to trace the premises of a published merge |
| `gnd-extract`, `gnd-render-doc` | `gnd-populate` for document-to-population or population-to-document |
| `gnd-model-evolve` | `gnd-change` for a targeted edit |
| `gnd-induce`, `gnd-judge-fact-types`, `gnd-model-multivalued` | `gnd-learn` for rule proposals, duplicate judgements or multi-valued shapes |
| `gnd-new-project`, `gnd-codegen`, `gnd-conformance` | `gnd-build` at the requested station |
| `gnd-solve` | `gnd-build` for the software walk, `gnd` for route advice |
| `gnd-dev-session` | `gnd-experiment` |
| `gnd-review-panel`, `gnd-review-panel-light` | `gnd-review` with the selected profile |
| `gnd-export` | `gnd-export` |
| `gnd-orm-core` | `gnd-orm-core` |
| `gnd-update-review-panel` | Use the [repository maintenance procedure](https://github.com/vasiloglou/gnd-public/blob/aded50cd0c289e54f6424b419c8e92f99367e569/tools/review-panel-maintenance.md) from a GND checkout. The old inspection helper remains callable. |

## Examples

“Model our expense policy with me” starts stakeholder dialogue. “Grow one vocabulary across these expense reports” starts corpus growth. “Fill this fixed model from the next report” enters extraction. For a DDL schema, use the external `rai-orm-from-schema` modeler first, then import its ORM output with `gnd import rai-orm`.

“Review duplicate declarations in this ontology” starts a within-model review. “Compare these independently authored models” starts a cross-root inventory, even when both roots arrive in one authenticated union envelope. An approved preview and its recorded choices are required for publication.

“Check the generated project for drift” runs conformance and reports the differences. Regeneration requires its own request. “Close this experiment” reads retained evidence against the declared questions and preserves any nonaccepted session outcome.
