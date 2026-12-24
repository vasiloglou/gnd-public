# Offline trace audit and completion obligations

Draft r4 · December 23, 2026 · [Milestone 21](https://github.com/vasiloglou/gnd-public/milestone/21) · [Issue #476](https://github.com/vasiloglou/gnd-public/issues/476) · [Interface contract](trace-interface.md) · [Permissions](auto-intake.md). Draft r1 (December 13) is in history at e7549599. r2 (a05c08e1) had one record per call; its panel run was stopped before any result, because milestone 22's [needs](trace-interface.md#answers-to-milestone-22) changed the format. The panel reviewed r3; r4 repairs its [findings](reviews/plan-r1/FINDINGS.md). The owner delegated `auto=true` and selected the light panel.

GND can check a session of tool calls today, but it cannot record what each call returned, and it has no rule that spans several calls. This milestone adds both: a call log format, three kinds of trace rule, and an offline check in `gnd check` and Python. Every other GND tool refuses a model with these features and says why.

## 0. Binding design rules

Preserve three-valued verdicts, source, status, modality and provenance. Keep reports redacted by default. Use the existing readers and `ModelIndex`. Preserve legacy inputs, reports and refusal order. Apply the [project rules](../../../../.claude/skills/process-phase/references/project.md), including section 0 there, and the [contribution rules](../../../../CONTRIBUTING.md).

The [interface contract](trace-interface.md) is the one home of formats, verdict rules and the Python interface. This plan does not repeat them.

## 1. Scope, sources and authority

[#425](https://github.com/vasiloglou/gnd-public/issues/425) and [Soteria v1](https://arxiv.org/pdf/2611.17880v1) motivate the work. #476 holds the completion criteria. Two closed milestones set the scope:

**Milestone 19** ([close](../../trace-policy-coverage/005-milestone-close.md), [ruling](../../trace-policy-coverage/006-cabin-ruling.md)) measured three gaps:

| Measured gap | Answer here |
|---|---|
| One call's result cannot be marked unknown without making every such call undecided | Each call has its own outcome and result. An unsettled one clouds only what it could have changed. |
| A session that follows the policy exits 4 when a rule uses a computed helper | A trace rule needs no helper relation, so a compliant session exits 0. Snapshot rules with helpers keep today's exit code. *Corrected December 24, 2026:* such a session exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start. |
| A helper treats the facts it reads as complete | A trace rule that reads a fact type outside `covers` is `unchecked`. A call log whose population does not cover a helper's inputs is refused. The same holds for a precondition of a listed call. Plain snapshot checks and schema 1 walks are unchanged. |

**Milestone 20** ([contract](../../trace-tool-integration/notes/tool-compatibility.md)) fixed first-release support: `gnd check`, `gnd validate` and the Python API. It also found 11 rows that would drop trace rules silently once the schema accepts them.

## 2. Design

### Decisions

| Decision | Reason | Rejected |
|---|---|---|
| The shared loader refuses version 7. Supported callers use a second entry point, `load_trace_model`. | One rule covers the 25 consumers on milestone 20's list and any tool written later. A forgotten tool refuses instead of dropping a rule. | A check in each consumer: safe only where someone remembered it |
| `TraceModel` holds a `Model` and the rules; it is not a `Model` | A loaded trace model handed to another tool fails by type | A new field on `Model`: every consumer that takes a loaded model would ignore it |
| Rules live in the model, not in a separate policy file | Quote, status and modality stay with the other rules, and milestone 20's consumers expect them there | A separate file: a tool given only the model could not know that a policy exists |
| Model `version: 7`, `steps_schema: 2`, report 18 as a wrapper | Older GND versions refuse them by number. The inner report stays the existing one. | Extending the existing versions in place |
| A separate `trace_rules_digest` | Same treatment as operations: a changed rule is named as the cause | Folding rules into `model_digest` |
| Three rule types | Each is needed by a labelled case in the shared vectors or by #476's completion criterion. State facts carry the rest. | A temporal logic |
| `invalidated_by` and `released_by` are required | See section 10 | Guessing from effects |
| Separate `call`, `outcome` and `end` events | Every prefix is a legal log, a crash leaves the call on record, and an unknown outcome can be settled later | One record per call: it has no way to show a running call |
| A call is judged on what was known when it was sent | The gate's answer and the audit's answer are the same, and evidence that arrived later does not excuse a call | Revising findings when an unknown call is settled |
| One evaluator, `TraceSession`, used by batch and by call | The offline and call-by-call answers cannot differ | Two evaluators |

Trace rules are not snapshot constraints, so they do not join `gnd.constraint_families.FAMILIES`. They get their own closed table of three rule types with the same shape: one entry per type, no per-type copies of the witness, unknown-value and bounding logic.

### Gaps from milestone 20

| Gap | Decision | Reason |
|---|---|---|
| G1 `export pyrel` accepts invalid models Not taken | Fixed outside this milestone and merged into the integration branch at 524e35ca. Phase 1 takes that merge first. |
| G2 `coverage --transition` refuses the reports `gnd check` writes | Taken, phase 3 | Small, and assigned here. It accepts walk reports 7, 8 and 9. Report 18 is refused by name, since coverage refuses trace models. |
| G4 `gnd diff` ignores operations ([#490](https://github.com/vasiloglou/gnd-public/issues/490)) | Not taken | `gnd diff` refuses trace models here, so no trace rule change can be missed. Reporting operations changes a public format for models without traces and needs its own compatibility decision. |
| G6 two step numbering bases | Taken for call logs, phase 1 | Schema 2 counts events from 1 and names the call. The inner report counts its own steps, and each call says which one it is. Schema 1 keeps both bases, because its output is pinned. |

## 3. Baseline, dependencies and artifact homes

Baseline e7549599, GND 0.7.8. Milestones 19 and 20 are closed. Milestone 22 plans against the contract; 24 will read `cause`, `evidence` and rule IDs.

| Artifact | Home |
|---|---|
| Format, loader and rule validation | `src/gnd/schema/orm-meta.schema.json`, `src/gnd/schema/call-log.schema.json` and their synced copies; `src/gnd/trace_model.py`. The schema 1 file stays as it is, so its messages do not change. |
| Evaluator and session | `src/gnd/trace.py` |
| Log reader | `src/gnd/trace_log.py` |
| Report assembly | `src/gnd/trace_service.py`, called from `gnd.api` and through it from `gnd.commands.checking` |
| Expected verdicts | `tests/fixtures/trace-audit/cases.json`, `labels.json`; the shared vectors stay in `tests/fixtures/trace-compatibility/v1/` |
| Tests | `tests/test_trace_audit.py` and siblings named `tests/test_trace_audit_*.py` |
| Evidence | `evidence/phase-N/` in this milestone |

New modules enter `tools/gnd_layers.json` and `dev/components/`. A changed function that is pinned by digest gets a recorded source successor.

## 4. Obligations and phase ownership

| Phase | Deliverable | Exit evidence |
|---|---|---|
| 1 · Call log and refusals | Version 7 with operation `results`; `load_trace_model`; the refusal in every other reader; schema 2 logs, `proposed`, digests, report 18, state checks over a log, numbering | **C1** · Legacy walks replay byte for byte. Each refusal in sections 1 and 2 of the contract has a case, including every way to write a rule wrongly. Missing, `false`, `null` and `[]` give different records. Two equal calls stay two. Every prefix of a log is accepted. State checks resume from the right state after a settled call, and never after two overlapping writes. **C2** · Every consumer on milestone 20's list, and every reader that parses a model itself, refuses a version 7 model with exit 3 or its listed form, and names the cause. |
| 2 · Rules over several calls | The three rule types, `TraceSession`, `check_trace`, verbalized rules in `gnd validate --trace` | **C3** · The nine shared vectors and the labelled cases match in the CLI, in `api.transition` and in `TraceSession`. They cover wrong object, stale evidence, repeated writes, interruption, repeated finish, partial history, overlap on both sides of a trigger, release, and an outcome after the end. **C4** · On generated small histories, with overlaps and unsettled calls, the evaluator equals a simple exhaustive one. For `requires-earlier` and preconditions, a proposed call gets the same findings as in every longer log; the other two rules are pending for it. Event by event and whole-log evaluation agree. And a long history with repeated keys stays inside its time bound. |
| 3 · Documentation and coverage input | Guide, reference pages, upgrade notes; gap G2 | **C5** · Every documented command ran and printed what the page shows. **C6** · `gnd coverage --transition` accepts the walk reports `gnd check` writes and keeps their rule IDs. |

dvt-obligation {"id":"C1","producer":"phase-1","consumer":"phase-2"}
dvt-obligation {"id":"C2","producer":"phase-1","consumer":"phase-2"}
dvt-obligation {"id":"C3","producer":"phase-2","consumer":"phase-3"}
dvt-obligation {"id":"C4","producer":"phase-2","consumer":"phase-3"}
dvt-obligation {"id":"C5","producer":"phase-3","consumer":"phase-3"}
dvt-obligation {"id":"C6","producer":"phase-3","consumer":"phase-3"}

The `exp run` refusal belongs to milestone 22 on milestone 20's list. The shared loader gives it here already, so phase 1 tests it. Milestone 22 documents it.

## 5. Documentation and compatibility

The milestone cannot close without C5. Phase 3 delivers:

- `docs/how-to/audit-tool-calls.md`: write a log, write a rule, read the report, use it in CI and in Python.
- `docs/reference/formats.md`, `python-api.md`, `capabilities.md`, `trace-compatibility.md`, the exit code table, and `representation-format.md` in the packaged skill for the new format.
- Upgrade notes: nothing to do for existing models and walks; how to move a model to version 7; which tools then refuse it; how to go back.
- Three limits the guide and the exit code reference must state: a compliant session with a snapshot rule over a computed relation still exits 4, so read the verdict of each rule; `max_work` does not bound the snapshot checks; a log with uncovered inputs is refused. *Corrected December 24, 2026:* such a session exits 0 if `covers` lists the computed relation and its inputs, with their rows at the start. Raised by 004-phase-3.md.
- A short Credits section and release note text for [Soteria](https://arxiv.org/abs/2611.17880): what the rule forms owe to it and what is GND's. Only claims checked against the paper.
- One sentence in the affected packaged skills, where they would otherwise mislead.

The coordinating session owns `PROJECT.md`, `docs/index.md`, the navigation in `zensical.toml` and the release notes. Phase records list the entries it needs.

## 6. Risks and controls

| Risk | Control |
|---|---|
| A tool drops trace rules silently | The loader refuses by default, and C2 runs every listed consumer |
| Unknown data becomes a pass or a failure | Three-valued logic in one place; labelled cases for each source of unknown; the exhaustive comparison |
| The rule author forgets an invalidating call | `invalidated_by` is required, `gnd validate --trace` prints it in words, and the guide shows the wrong pass that an empty list allows |
| Labels follow the implementation | Labels are committed before any checker exists. A second reader who sees only the contract and the cases labels them again. |
| Legacy output changes | Byte comparison of reports 7, 8 and 9 against the baseline commit |
| Long logs | Index by object, reuse equal results, and one work limit that ends in `unchecked` |
| A message shows a private value | Trace messages are built from IDs only; a test puts a marker value in every argument and result and searches all output |

## 7. Exclusions

Live execution, blocking a call, a proxy or adapter (milestone 22); repair feedback (24); translating policy text into rules (23); counting rules, time and arbitrary temporal formulas; changes to snapshot rules or helper relations; causal claims from equal values. The contract's section 6 lists the unsupported rule forms.

## 8. Execution and approval

`auto=true` covers the plan, spec and close rulings. The light panel reviews the plan and the close, one round each; three valid reviews are enough, by the owner's ruling. Each phase diff gets one read-only Codex review with an unseen legal input, plus at most one after a blocking fix, and the record says it was one reviewer. Claude writes all code. Token capture is checked before each phase starts and after its turn ends.

Component admission exited 2 with `ambiguous_scope` and was not passed; the owner allowed the milestone to proceed. Work stays local: no push, pull request, GitHub post, merge, release, certification or paid live-model run.

dvt-plan-review {"driver":"claude","decision":"owner selected","rounds":[1],"budget":1,"stop":"Stop after round 1; below three valid responses ask the owner"}

## 9. Verification

For each phase keep inputs, expected and observed results, commands, revision and discrepancies.

- Every phase: its direct tests, `uv run pytest -q tests/test_public_transition_trace.py tests/test_transition_report.py tests/test_public_transition_walks.py tests/test_trace_tool_compatibility.py tests/test_trace_vectors.py tests/test_trace_policy_baseline.py --tb=short`, the guard list in the project rules, `uv run python scripts/test_affected.py`, `uv run ruff check` compared with the 116 findings on main, and `python3.13 scripts/components_index.py changed --strict`.
- Phase 3 adds `uv run --group docs zensical build --strict`, `uv run python tools/check_docs.py site`, and `uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short`.

Close requires C1 to C6, the panel, a separate ruling and a sweep of every open question.

dvt-close {"phases":["phase-1","phase-2","phase-3"],"questions":["Which mutations invalidate each kind of evidence and which read discharges a repeated write?"],"requirements":{"exit":"uv run pytest -q tests/test_trace_audit.py tests/test_public_transition_trace.py tests/test_transition_report.py tests/test_trace_vectors.py --tb=short"},"slow":{"command":"uv run pytest","trigger":"Integrated main CI or separately requested suite diagnosis","reason":"Use affected checks and focused regressions during development"}}

## 10. Decisions for the owner's review

All were made under the delegation on December 23, 2026, choosing the cautious answer.

| Question | Answer |
|---|---|
| Which mutations invalidate evidence? | Exactly those the rule lists under `invalidated_by`. The key is required, so an author must decide. State conditions under `current` catch a changed fact without a list. |
| Which read discharges a repeated write? | A read after the write, of the same object, with the required result. Each write has its own obligation. A later write ends an earlier obligation only when `released_by` says so. |
| What does an aborted or out-of-budget session mean for open obligations? | Undecided, exit 4. Neither compliant nor a violation. |
| What does a log without an end return when something is pending? | Exit 4. Offline, a crashed session looks the same as a running one, and undecided is not compliant. |
| May a partial history pass? | Only when no missing call could change the answer. |
| Is a session over after one timeout? | No. Checks resume when the call is settled. Two overlapping writes do end them. |
| Is an attempted call judged when it failed? | Yes for `requires-earlier`: the rule is about making the call. |
| Can a later event change a finding? | No. `requires-later` is pending until decided, and an outcome after the end changes nothing. |
| Two calls overlap. Which came first? | Unknown, wherever the order matters. |
| May other tools read a version 7 model that declares results but no rules? | No. One simple rule: version 7 is read only by check, validate and Python. |
