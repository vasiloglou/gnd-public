# Premise probes for the phase 1 spec

December 23, 2026, at 92096d86 source bytes (GND 0.7.8), macOS. Read-only runs into a scratch folder that is not retained, so these are leads for phase 1 and not C1 evidence. Phase 1 repeats them and keeps the samples. The model is the expense fixture unless stated.

| Consumer | Observation | Exit |
|---|---|---|
| `gnd check --pre --steps --post` and `gnd.api.transition` | Equal JSON payloads, report version 7. Without `--post`, both give equal version 8 payloads. | 0 |
| `gnd check`, wrong binding type | `$.steps[1].bindings.expense`, `transition:binding-type`. Step locations count from 1. | 3 |
| `gnd check`, missing binding | `$.steps[1].bindings`, `transition:bindings-mismatch` | 3 |
| `gnd check`, undeclared operation | `$.steps[2].op`, `transition:unknown-operation` | 3 |
| `gnd check`, extra key on a step | `$.steps[0]`, `transition:steps-shape`. This layer counts from 0. | 3 |
| `gnd check`, steps in reverse order | Fails on per-step preconditions. No finding names order itself. | 1 |
| `gnd check`, changed operation signature | `transition:operations-digest-mismatch` | 3 |
| Unknown key, top level or in an operation: `validate`, `validate --trace`, `check`, `coverage`, `verbalize model`, `codegen` | Refused by the shared loader, `jsonschema:additionalProperties` or `jsonschema:unevaluatedProperties` | 3 |
| Unknown key in an operation: `export ossie`, `export pyrel --rules duckdb` | Refused; layer not yet identified | 3 |
| Unknown key, either place: `gnd export pyrel` | **Accepted without a warning.** The key is copied into the program's embedded model text. Whether the program refuses when run is not known. | 0 |
| `gnd coverage --transition` on a report `gnd check` wrote | **Refused:** the report has version 7 and coverage requires 3 for this model. | 3 |
| `gnd codegen` | Writes a project and names none of the 13 operations. No warning. `gnd conformance` then reports no drift. | 0 |
| `gnd conformance` after any byte change to the model | Reports drift. The digest covers raw bytes, so this does not show that conformance understands operations. | 13 |
| `gnd export ossie` | The ontology does not name operations; the loss report lists them with disposition `extension`. | 0 |
| `gnd export souffle`, `gnd export lean` | `input-invalid` on this fixture, before any operation check. A different input is needed to reach the operation check in `src/gnd/export/lean.py` and the `excluded.operations` entry in `src/gnd/export/souffle.py`. | 3 |
| Walk floors in the session contract (`walk_floor_gaps`) | Read in code only: required and forbidden operations by presence, without order. The closest existing feature to a trace rule. | not run |

The step index difference (0 in the shape layer, 1 in the binding layer) matters to anyone who maps an error back to an event.
