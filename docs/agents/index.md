# Skills + Python: who does what

**GND is skills plus Python code.** The skills tell a coding agent, such as Claude Code
or Codex, what to produce. The Python runtime checks what it produced. Neither half
trusts the other: a skill never declares its own work correct, and the checker never
writes your model or your application.

<a id="the-agent-never-delivers-prose-as-the-result"></a>

## What GND checks

For workflows that produce artifacts, the runtime checks the result. The router and reference library answer questions directly. Choose a workflow in the [goal-based catalog and migration table](skill-migration.md).

| Artifact | What it is | Checked by |
|---|---|---|
| `model.orm.yaml` | the executable ontology: object types, fact types, constraints, operations | `gnd validate` |
| `population.json` | facts the agent produced: recommendations, extracted records, a state | `gnd check`, `gnd verify` |
| `plan.steps.json` | a sequence of operations the agent proposes to execute | `gnd check --pre --steps` |
| `session.contract.json` | what counts as acceptance for a bounded agent session | `gnd exp validate`, `gnd exp run` |
| `proposal.json` | a requested change to the model | `gnd evolve preview` |
| extraction sidecar, document manifest | provenance for facts read from, or written into, documents | `gnd verify`, `gnd doccheck` |
| generated project | model-derived tools plus your extension code | `gnd conformance` |

GND checks these with its own deterministic engine, which is portable native Python
and needs no database or service. For recursive analysis, proofs or relational queries,
`gnd export` hands the same model to [Soufflé](../runtimes/souffle.md),
[Lean](../runtimes/lean.md) or [PyRel](../runtimes/pyrel.md). Exported PyRel programs run
locally on DuckDB; Snowflake execution is not yet supported by gnd export.

<a id="every-skill-by-outcome"></a>

## Established workflows and their outputs

For an existing repository moving to the goal-based skills, start with `gnd-migrate`. The examples below use established names. Superseded skills display a warning when invoked directly. The [goal-based catalog](skill-migration.md) includes formalization, corpus growth and cross-root merges.

| Ask your agent to… | Skill | It writes | Then GND runs | The exit that matters |
|---|---|---|---|---|
| Model a new domain through a guided dialogue | `gnd-model-from-text` | `model.orm.yaml`, `model.verbalization.txt` | `gnd validate` | 0 valid, 3 invalid |
| Recover a model from an existing codebase | `gnd-model-from-code` | model, verbalization, `model.recovery.json` | `gnd recovery verify` | 0 every claim verified |
| Migrate a GSD project's requirements | `gnd-adopt` | recovered model + `model.migration.json` | `verify_migration.py` | 0 every requirement accounted for |
| Open GND planning in a repository | `gnd-new-project` | `.gnd-planning/PROJECT.md` | none | |
| Generate the project and write the extension | `gnd-codegen` | derived tools + extension files | `gnd codegen`, `gnd conformance` | 11 refused overwrite, 13 drift |
| Check a generated project against its model | `gnd-conformance` | `conformance.json` evidence | `gnd conformance` | 0 aligned, 13 drift |
| Run a bounded agent session until the checker accepts | `gnd-dev-session` | `SPEC.md`, `session.contract.json`, conclusions | `gnd exp run`, `gnd exp close` | 0 accepted, 15 not accepted, 14 open |
| Change a rule, rename or delete an element | `gnd-model-evolve` | `proposal.json` | `gnd evolve preview`, `apply` | 13 published but a project drifts |
| Measure raw extraction and accepted answers | `gnd-question-rules` | expected facts, extraction, selectors, rules, cases and optional needs | `gnd score` | 0 measured, 1 evidence withheld |
| Identify incomplete subjects before answering | `gnd-question-rules` | population and optional accepted view | `gnd accept` | 0 report complete, 1 requested view withheld or limit reached |
| Check answers independently of input needs | `gnd-question-rules` | rules and cases | `gnd rules check` | 0 all covered and passing, 1 incomplete or wrong |
| Turn a set of questions into a typed specification | `gnd-question-spec` | needs file, closed vocabularies with a catalogue | `gnd needs check`, `gnd catalogue check`, `gnd needs review` | 0 complete, 1 failed check, 4 unchecked needs alone |
| [Grow from a specification](../how-to/build-a-model-from-questions.md) | `gnd-ontology` | run record, decisions and checkpoint packet | `gnd ontology run readiness` | 0 ready, 1 missing or nonpassing needs or held checkpoint |
| Extract facts from a document | `gnd-extract` | `extracted.population.json` + sidecar | `gnd verify` | 0–4 verdict bands |
| Render a document from facts | `gnd-render-doc` | `document.md` + manifest | `gnd doccheck` | 0 obligations met |
| Judge whether induced fact types duplicate existing ones | `gnd-judge-fact-types` | `duplicates` judgements file | `gnd discover --duplicate-judgements`, `gnd evolve preview` | 3 a refused verdict |
| Model multi-valued induced attributes | `gnd-model-multivalued` | `shapes` judgements file | `gnd discover --shape-judgements`, `gnd evolve preview` | 3 a refused verdict |
| Score rules against labels, discover rules, round-trip a learner or miner, re-check | `gnd-induce` | evolve proposals, measure and discover reports | `gnd measure --labels`, `gnd discover`, `gnd export ilp`, `gnd import ilp-rules`, `gnd import mined-rules`, `gnd check` | 3 a named refusal |
| Export to Soufflé or Lean, or build a witness | `gnd-export` | export bundle, witness certificate | `gnd export … -verify`, `gnd replay` | 0 replayed |
| Check an inference against the pre-merge models and text | `gnd-merge-sanity` | scoped finding with source coordinates and passages | bundled row trace helper | 2 row contradiction, 3 unresolved trace |
| Get an independent multi-model review | `gnd-review-panel`, `gnd-review-panel-light` | `review-request.json`, `synthesis.json` | `gnd review panel`, `finalize` | 16 below quorum |
| Walk the whole loop, station by station | `gnd-solve` | station records | `gnd solve` | 17 walk halted |
| Look up the format, constraints or verbalization | `gnd-orm-core` | none (reference library) | | |
| Update the review panel's CLIs and models | `gnd-update-review-panel` | adapter changes (maintainers) | tests | |

Each skill's `SKILL.md` is in the
[packaged skill directory](https://github.com/vasiloglou/gnd-public/tree/main/src/gnd/skills).

## Follow the skills through one application

The PyRel tutorials put four of these skills in order on one small app, with
the prompt beside the checkpoint it produces and the `gnd` command that checks
it. The agent's proposals are checked by a PyRel program GND generates from the
same model.

| Step in the chapter | Skill | BookRec | Expense |
|---|---|---|---|
| Write the rules, read them three ways | `gnd-model-from-text` | [chapter 7, step 3](../bookrec/07-native.md#3-the-rules-three-ways) | [chapter 4, step 3](../expense/04-native.md#3-the-rules-three-ways) |
| Generate the project, write the extension | `gnd-codegen`, `gnd-conformance` | [chapter 7, step 2](../bookrec/07-native.md#2-set-up-the-project-and-check-both-environments) | [chapter 4, step 2](../expense/04-native.md#2-set-up-the-project-and-check-both-environments) |
| Put an agent in the loop | `gnd-dev-session` | [chapter 7, step 5](../bookrec/07-native.md#5-an-agent-in-the-loop) | [chapter 4, step 5](../expense/04-native.md#5-an-agent-in-the-loop) |
| Change a rule | `gnd-model-evolve` | [chapter 7, step 7](../bookrec/07-native.md#7-change-a-rule-without-touching-the-query) | [chapter 4, step 7](../expense/04-native.md#7-change-a-rule-without-touching-the-query) |

## Why this works with smaller models

A deterministic checker turns "is this right?" from a judgment into a lookup. A cheap
model's plan is checked exactly like a frontier model's: a wrong one is rejected and
retried within a budget you set, and never trusted. A rule-level failure comes back
with the operation, the step and the outcome; it never contains the expected answer.

We recorded this. On one task, Claude Code, Codex and five hosted models of 8B to 24B were accepted
on their first attempt. Of the four models that did not always succeed first time, only
2 of 12 sessions were accepted on attempt 1 but 7 of 12 within three attempts, and a 3B
model never converged, which the checker reported as `stagnation` and `budget-exhausted`
instead of passing a bad plan. See [recorded agent sessions](recorded-sessions.md) for
the evidence and its limits. Cost is a separate question that we did not measure.

A [development session](dev-session.md) runs that loop with explicit limits and
explicit outcomes. The agent can be Claude Code, Codex, any command you declare, or any
OpenAI-compatible endpoint, including a small hosted or local model.

## Same checks from Python

Your application calls the same checker in-process through `gnd.api`. It has eleven
stable functions; the ones an agent loop uses most are:

| Function | Use it to |
|---|---|
| `api.validate(model)` | reject a malformed model before use |
| `api.check(model, population)` | check facts an agent or application produced |
| `api.transition(model, pre, steps, post=None)` | check a plan, or audit a walk with its claimed post-state |
| `api.verbalize(model, population)` | turn facts into sentences for a person or an agent |
| `api.diff(model_a, model_b)` | compare two versions of the rules |
| `api.witness(...)` / `api.replay(...)` | produce and independently replay a derivation witness |

See the [Python API reference](../reference/python-api.md) for signatures and runnable
examples.

## Make each handoff explicit

A skill can recommend another skill and cite its evidence, but it does not invoke the
sibling automatically. A passing check is not permission to change a model, and a drift
finding is not permission to regenerate code. State the next action you want and the
artifact it should use. Authorization you already gave for a named scope still applies;
the workflow should not invent another gate merely because a tool returned.

`gnd solve` is a separate command harness. It runs a selected sequence of CLI stations
with its own gating and log, but it does not author the model or implement your
application. See [the station walk](../walkthrough.md).

GND verifies the output, never the producer. A live agent or review session depends on
your configured tool and credentials. The tutorials need neither. A saved transcript
demonstrates its historical run only; replaying saved data does not imply a new provider
call.
