# Tool compatibility contract

Phase 1 of milestone 20 · December 23, 2026 · GND 0.7.8 at 92096d86 plus the process fix at 3e9a9bae.

This page says what each GND tool does today with an operation walk, and what it does with a model that carries a rule it does not know. Milestones 21, 22 and 24 build on it. It changes no behaviour.

## What to know first

1. **Walks work the same in the CLI and Python.** `gnd check` and `gnd.api.transition` return equal reports, equal refusals and equal error locations.
2. **No tool supports trace rules.** Almost every tool refuses an unknown rule, but only because one shared schema refuses unknown keys. None has a check of its own. Once the schema accepts a trace rule, that protection disappears everywhere at the same moment.
3. **`gnd export pyrel` already lacks the protection.** It exits 0 on a model that `gnd validate` rejects, and the exported program admits the model too. Two kinds of model are protected, because they go through the shared loader: include roots and models written by an unattended run.
4. **Eight rows never mention operations, two more drop the rules inside them, and one carries them unused.** `codegen` and `extract` list each operation's reading and parameters but not its preconditions, effects or dynamic rules. `export-pyrel` embeds the whole model and never reads its operations. These eleven will drop trace rules silently unless they get an explicit refusal first.
5. **`gnd coverage --transition` cannot read the walk reports that `gnd check` writes.**

## How to read the rows

Every row was run by `tests/test_trace_tool_compatibility.py` against `tests/fixtures/trace-compatibility/consumers.json`. Output is in [samples.json](../evidence/phase-1/samples.json) under the row ID, written by [make_samples.py](../evidence/phase-1/make_samples.py), which stops if a run disagrees with the table. "Version" is the report or format version seen in the run. All rows are GND 0.7.8.

- **Walk decision**: `supported`, `operations only`, `omits with notice`, `silent`, `refuses`, `absent`. A `silent` row says nothing about operations being left out. The loader's own warnings about single dynamic rules are not counted as a notice. Each other word is used as the plan defines it.
- **Unknown rule**: result for a key at the top of the model (A) and inside an operation (B). `refuses (loader)` means exit 3 from the shared schema, with `jsonschema:additionalProperties` for A and `jsonschema:unevaluatedProperties` for B. The plan defines each value.
- The **negative case** is the A and B run unless the row names another.

## CLI consumers

| ID | Consumer | Owner (file, symbol) | Version | Walk decision today | Unknown rule | Required of the milestones |
|---|---|---|---|---|---|---|
| B1 `coverage` | Census of model elements | `src/gnd/commands/checking.py` `_cmd_coverage`; `src/gnd/coverage.py` `build_coverage` | census text | operations only: lists 13 operations as unclaimed | refuses (loader) | Refuse, or list trace rules as elements |
| B1 `coverage --transition` | Walk report as evidence | `src/gnd/coverage.py` `_accepted_schema_versions` | accepts 3 or 4, by model | refuses versions 7 and 8, exit 3, "transition evidence requires 3" | refuses (loader), run with a version 3 report that coverage accepts | **Gap G2** |
| B1 `verbalize-model` | Review text | `src/gnd/model_verbalization.py` `render_model_verbalization` | text | operations only: renders every operation, with a quote where the model has one (six quotes here; nine of 13 operations have none) | refuses (loader) | Refuse until it renders them |
| B1 `extract` | Extraction bundle | `src/gnd/extract/service.py` `_cmd_extract` | bundle | operations only, incomplete: `verbalization.txt` lists readings and parameters; preconditions, effects and dynamic rules are dropped without a notice | refuses (loader) | Refuse |
| B2 `validate` | Model check | `src/gnd/commands/checking.py` `_cmd_validate` | text | operations only | refuses (loader) | **Must support** |
| B2 `validate-trace` | Digests and compiled obligations | `src/gnd/output.py` `_print_trace` | text | operations only: prints both digests a walk must carry | refuses (loader) | **Must support** |
| B2 `check-snapshot` | One population | `src/gnd/commands/checking.py` `_cmd_check` | text | silent: operation rules are not mentioned without `--compiled-operations` | refuses (loader) | **Must support**: say that trace rules were not judged |
| B2 `check-audit` | Walk with a declared post-state | `src/gnd/commands/checking.py` `_cmd_transition`; `src/gnd/transition.py` `evaluate` | report 7, or 9 with redaction | supported | refuses (loader) | **Must support** |
| B2 `check-plan` | Walk with a computed post-state | same; `evaluate_plan` | report 8, or 9 with redaction | supported | refuses (loader) | **Must support** |
| B2 `verify` | Derived verifier over a population | `gnd.commands.verify` | text | silent | refuses (loader) | Refuse |
| B5 `verbalize-population` | Facts as sentences | `src/gnd/commands/checking.py` `_cmd_verbalize_population` | text | silent | refuses, exit 3, without a cause: "invalid model, population, anchors, or document" | Refuse with a cause |
| B5 `why-not` | Missing derived fact | `src/gnd/witness/why_not.py` `explain` | `gnd-why-not/2` | silent | refuses, exit 3, `input-invalid` | Refuse with a cause |
| B6 `diff` | Two models | `src/gnd/diff.py` `diff_models` | `gnd-diff/1` | silent: a changed precondition gives different model digests and only `implies` rows, exit 0 | refuses, exit 3, `diff:invalid-model` | **Gap G4** |
| B6 `compose` | Several populations into one | `src/gnd/commands/checking.py` `_cmd_compose` | record | not applicable: its input is anchored facts. Run on the packaged composition model, which has no operations | A refuses, exit 3, "invalid model"; B was not run | Refuse with a cause |
| B7 `export-pyrel` | Standalone checker | `src/gnd/export/emit.py` `render_pyrel`; `src/gnd/export/pyrel_runtime.py` `admit_model` | program | silent: the program embeds the model with its operations, never reads them, and says nothing | **accepts, exit 0 (A and B)**, and carries the unknown rule | **Gap G1** |
| B7 `export-pyrel-rules-duckdb` | Rules program | `src/gnd/export/pyrel_rules.py` `_plan_checks` | program | operations only: holds every operation and precondition and accepts `--steps`. Only its argument handling was run, not PyRel | refuses (loader) | Refuse |
| B7 `export-pyrel-rules-lqp` | Rules program | same | program | operations only: holds the same rules but rejects `--steps`, so it judges no walk. Only its argument handling was run | refuses (loader) | Refuse |
| B7 `export-souffle` | Derivation bundle | `src/gnd/export/souffle.py` manifest `excluded` | bundle 1 | omits with notice: `"operations": "all"` in the bundle manifest. The console result does not say it | refuses, exit 3, `input-invalid` | Refuse with a cause |
| B7 `export-lean` | Finite Lean model | `src/gnd/export/lean.py` `classify` | result 1 | refuses, exit 2, `fragment-unsupported` | refuses earlier: the control itself is refused | Keep |
| B7 `export-lean-operation-free` | Same, on a model without operations | same | result 1 | not applicable to this control | A refuses, exit 3, `input-invalid`; B refuses earlier | Refuse with a cause |
| B7 `export-ossie` | Ossie ontology | `src/gnd/export/ossie.py` `_metadata` | `gnd-ossie-loss/1` | omits with notice: the loss report lists `/operations` as `extension` | refuses (loader) | Keep, and name trace rules in the loss report |
| B7 `export-ilp` | Learner bridge | `src/gnd/export/ilp_service.py` | neutral form | silent | refuses (loader) | Refuse |
| B8 `codegen` | Generated project | `src/gnd/codegen/service.py` `_cmd_codegen` | project | operations only, incomplete: same list in `artifacts/`; no operation function, no precondition, no notice | refuses (loader) | **Gap G3** |
| B8 `conformance` | Project against model | `src/gnd/conformance/service.py` `run_conformance` | text | silent: "no drift" for a project without any operation rule. A changed operation shows only as changed model bytes | refuses, exit 3, `cause: invalid-model` | **Gap G3** |
| B8 `synth` | Synthetic populations | `src/gnd/synth/service.py` `_cmd_synth` | corpus | silent | refuses (loader) | Refuse |

`synth`, `verify`, `extract`, `verbalize-population`, `why-not` and `export-ilp` never claimed to handle operations. Their silence is harmless today. It stops being harmless when a model's policy lives in a trace rule.

## Python, session and agent consumers

"Loader only" means the entry point takes a loaded model, so `load_model` refuses A and B before the consumer sees them. It has no check of its own. That was run for `load_model`, `api.transition` and `api.prepare_derivations`. `exp run`, `evolve preview` and `coverage --transition` were run on their own.

| ID | Consumer | Owner (file, symbol) | Version | Decision today | Unknown rule | Negative case that was run |
|---|---|---|---|---|---|---|
| B2 | `gnd.api.transition` | `src/gnd/api.py` `transition` | 7, 8, 9 | supported; equal to the CLI | refuses (loader), exit 3 | Six malformed walks give exit 3 with equal issues |
| B3 | `CheckReceipt` | `src/gnd/api.py` `check_with_receipt`, `_validate_pre_receipt` | in process | supported as evidence. Accepted repeatedly, so it is **not** a permission to act | loader only: a document in place of a loaded model raises `TypeError` | Other model: `model-object`. Changed population: `population-changed`. Pickling: `TypeError` |
| B3 | `EvaluationSession` | `src/gnd/api.py` `EvaluationSession` | in process | supported as a cache: two calls give the same report as a plain call | loader only | After `close`: `ReuseRefused`. Pickling: `TypeError` |
| B3 | Monitor | none | n/a | absent: `git grep -il monitor -- 'src/gnd/*.py'` returns nothing | absent | n/a |
| B4 | `gnd exp run` with a walk | `src/gnd/exp/session_v7.py`; `src/gnd/exp/session_eval.py` `walk_floor_gaps` | contract 7, feedback 8, result 6 | supported: a proposal without the required approval is denied, the retry accepted, both retained. Feedback names the missing operation and withholds its binding | refuses (loader), exit 3, before any agent starts | Attempt 1 is denied |
| B4 | Session replay | `src/gnd/exp/session_replay.py` `reconstruct` | attempt 9 | supported offline | refuses earlier: the changed model breaks the session's digest (`SessionContractError`), and the rule is not named | A replaced candidate raises `ValueError` |
| B5 | Finding to source | `src/gnd/transition.py` `TransitionVerdict` | 7, 8, 9 | **Gap G5**: no step finding has `source`, `status` or a quote | not applicable | A failed precondition with a redacted fact type; a retraction that matches nothing |
| B6 | `gnd evolve preview` | `src/gnd/evolve/service.py` `_enforce_operations_gate` | in process | refuses to change an existing operation. Adding one is allowed | refuses (loader); the control adds an operation and passes | A changed reading raises `EvolutionOperationsGatedError` |
| B6 | Old walk, new signature | `src/gnd/transition.py` `verify_digests` | steps 1 | refuses, exit 3, `transition:operations-digest-mismatch` | not applicable | A parameter was added |
| B6 | Migration | gnd-migrate skill | n/a | not applicable: it updates version pins and prompts. No code migrates models, walks or reports | not applicable | n/a |
| B7 | `check_operations_result` | `src/gnd/operation_backends.py` `check_selected_operations` | in process | Python supported. DuckDB and Soufflé refuse. PyRel needs its own interpreter and was not run | refuses (loader), run through `prepare_derivations` | DuckDB and Soufflé: `unsupported-operation-backend` |
| B10 | Packaged plan apps | `src/gnd/examples/plan_apps/core.py` `check`, `Example` | n/a | supported with the GND backend: the course app rejects attempt 1 and accepts attempt 3. It uses one backend per run; its PyRel backend was not run | refuses (loader), run through `Example.digests` | Attempt 1 breaks `prerequisites_first`; A and B raise `ModelValidationError` |
| B10 | Dispatch of real actions | none in the GND runtime. The host program calls its own tools | n/a | absent. `gnd exp run` starts an agent process and judges the files it leaves; it does not mediate calls | absent | n/a |
| B10 | MCP adapter | none | n/a | absent: `git grep -nwi mcp -- 'src/gnd/*.py'` returns nothing | absent | n/a |

Walk floors are the closest thing to a trace rule today. They check that an operation is present or absent, with some of its bindings, and say nothing about order.

## Skills

A skill is instruction text with no entry point. Nothing here was run as a skill, so these rows carry **no support decision**. They say which rows above a skill inherits from the commands its text names.

| Skill | Commands it names | What follows from the rows above |
|---|---|---|
| gnd-formalize, gnd-model | `validate`, `verbalize model`, `coverage` | A rule's quote survives into the model and the review text. Coverage names uncovered elements; it does not show uncovered policy text |
| gnd-populate | `extract`, `verify` with extraction artifacts | Produces no walk. `verify` was run here only without extraction |
| gnd-build, gnd-codegen, gnd-conformance | `codegen`, `conformance` | Inherits G3 |
| gnd-experiment, gnd-dev-session | `exp run` | A denied attempt stays denied in the retained session |
| gnd-review | `review panel`, `review finalize` | Used twice for this milestone's plan. It reads named files by digest and does not read a verdict from them. Its handling of a rejected attempt was not tested |

Phase 2 decides which skill texts need a sentence on trace rules. The likely ones are gnd-build, gnd-experiment, gnd-review and gnd-orm-core.

## Path of the evidence

```text
policy sentence
  └─ user_quote on the rule            model file, written by an author
       └─ rule ID and location          gnd check / api.transition, read from the model
            └─ step number, binding     report 7, 8 or 9
                 ├─ session feedback    gnd exp run keeps report, steps and digests
                 │    └─ replay         reconstruct(), offline
                 └─ back to the quote   join by operation and rule ID (G5), for preconditions and
                                        dynamic rules; a finding about an effect has a location only
```

| Question | Answer today |
|---|---|
| Who reads the model? | Every consumer through `gnd.model`, except `export pyrel`, which parses the document itself |
| Who supplies the result of an action? | The caller: a declared post-state, or a post-state GND computes from the declared effects. Neither is an observation of the real system |
| Who can act? | Only the host program |
| Who keeps evidence? | `gnd exp run`. The CLI and Python return a report and store nothing |

Step locations count from 1 in binding and rule findings (`$.steps[1]`) and from 0 in shape errors (`$.steps[0]`). A consumer that maps an error to an event must handle both.

## Gaps

| ID | Gap | Proposed owner | Needed before |
|---|---|---|---|
| G1 | `export pyrel` accepts a model GND rejects, and so does the exported program | [Issue #489](https://github.com/vasiloglou/gnd-public/issues/489), fixed on its own branch by the owner's choice | The model schema accepts trace rules (21) |
| G2 | `coverage --transition` accepts no report that `gnd check` writes for a walk | Milestone 21 | Walk evidence is cited in coverage |
| G3 | Generated projects hold no operation rule, only a list of readings, and conformance does not say so | Milestone 22 | Any claim that a generated application passes through a monitor |
| G4 | `gnd diff` ignores operations | [Issue #490](https://github.com/vasiloglou/gnd-public/issues/490). Milestone 21 is proposed; the owner has not decided | Policy versions are compared with it |
| G5 | Step findings carry no source or status. A finding about an effect (`retract-target`) has no rule ID either | Milestone 24 | Repair feedback cites policy text |
| G6 | Two step numbering bases | Milestone 21 | Errors are mapped to events |

### When the fix for issue 489 lands

These describe the behaviour before that fix. Its change must update them together:

- `tests/fixtures/trace-compatibility/consumers.json`: row `export-pyrel`, `A` and `B` from exit 0 to exit 3 with the loader's message, and the `gnd export pyrel` line of `public_table`.
- `tests/fixtures/trace-compatibility/v1/pending.json`: gap G1, and the `export-pyrel` refusal.
- `tests/test_trace_tool_compatibility.py`: `test_exported_pyrel_program_carries_and_admits_the_unknown_rule`, and `test_every_excluded_consumer_and_gap_has_a_pending_expectation` once G1 is gone.
- `docs/reference/trace-compatibility.md`: the warning at the top, the table line, "One command to watch" and the last rollback step.
- This page: finding 3, row B7 `export-pyrel` and gap G1. The program would still carry operations it never reads.

## Decision on first-release support

`gnd check`, `gnd validate` and the Python API must support trace rules. Every other consumer must refuse them with a named cause until its own support is shown. This is the delegated answer from plan section 10, for the owner's review.

It follows from finding 2 that the milestone which extends the schema must add those refusals **in the same change**. Relying on the shared schema would turn the eleven rows of finding 4 into silent drops.

## Loader census

Modules outside `src/gnd/model` that name `load_model` or `load_model_bytes`, by row or reason: `git grep -lE '\b(load_model|load_model_bytes)\b' -- 'src/gnd/*.py'`. None of the excluded ones was run on a walk.

| Assigned to | Modules |
|---|---|
| Rows above | `api`, `checking_service`, `commands/checking`, `model_verbalization`, `extract/service`, `codegen/service`, `conformance/service`, `synth/service`, `witness/service`, `prepared_derivations`, `export/emit`, `export/pyrel_rules`, `export/souffle_io`, `export/lean_io`, `export/ossie`, `export/ilp_service`, `exp/session`, `exp/session_contract`, `exp/session_replay`, `exp/session_v7`, `exp/cli_service`, `evolve/service` |
| Helper for a listed row | `cli`, `population`, `disclosure`, `checker/_core`, `batch`, `snapshot_worker`, `codegen/typed_rows`, `export/include_roots`, `export/verification_service`, `synth/guarded_service`, `exp/spec`, `witness/io` |
| Derivation evidence, no operations: `witness`, `replay`, counts | `witness/count_membership`, `witness/flattening` |
| Growth and questions, model authoring only | `needs`, `questionrules`, `question_binding`, `decisions`, `acceptance`, `score_policy`, `runrecord`, `gapreport`, `catalogue`, `datafile`, `discover/service`, `discover/from_reply`, `discover/solver_questions`, `evolve/consolidation`, `evolve/consolidation_inputs`, `evolve/publication` |
| Packaged examples: `plan_apps/core` has a row above; the others admit literature facts and use no walk | `examples/plan_apps/core`, `examples/literature/assertion_admission`, `examples/literature/interop`, `examples/literature/lineage_run`, `examples/literature/revision` |
| Script of a packaged skill, adoption only | `skills/gnd-adopt/scripts/verify_migration` |
| Imports, which write a model | `ossie_import`, `rai_import` |
| Separate evidence kinds | `judgments`, `duckdb_check`, `measure/service`, `fidelity/service`, `fidelity/doccheck_service`, `recovery/verify`, `extract/flatten_service`, `export/applications` |

The excluded modules use the shared loader, so today they refuse an unknown rule there. That is read from the code and was not run, so no support or refusal is claimed for them. The change that extends the schema must revisit this list.
