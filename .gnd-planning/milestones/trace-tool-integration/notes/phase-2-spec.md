# Phase 2 · Vectors, migration and public documentation

## 1. Status

Ruled December 23, 2026 under `auto=true` ([ruling](phase-2-gate.md)). The coordinating session confirmed that milestone 19's labelled cases are final.

## 2. Provenance

[Plan r4](trace-tool-integration-plan.md) sections 2, 4, 5 and 9; the [compatibility contract](tool-compatibility.md) from phase 1. The labelled cases come from milestone 19 at commit `e99eb108954975ed6a5baf076af5863854e94d20`, folder `.gnd-planning/milestones/trace-policy-coverage/notes/`:

| File | SHA-256 |
|---|---|
| `histories.json` | `bf296508da07f3c06db63e23825ed2475ac14af0538fc09ca75f78727a4e82ce` |
| `reader-a.json` | `770f29e9ad2197e94e932a033b882f861b204ab1209137ad7b2be209499b2a70` |
| `reader-b.json` | `6e1fed96bb10c01bf01b0f66e4126b982a3ba922b802eaf384facae77a4e365f` |
| `policy-map.md` | `465017ff66f0f1a287919ad2370990c3e4af3de215ca272baea83b5a19d522d8` |

Two labels matter and must not be mixed. The **strict witness** asks whether an earlier successful `check_no_flown` covers the same reservation and its current flights. The **policy decision** asks whether the airline policy allows the cancellation on any evidence. H05, H06 and H07 have no strict witness, and both readers still allow the cancellation, because the reservation details already show that no flight was flown.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan C2 | Versioned cancellation, read-after-write and legacy vectors with expected reports | §6 vectors, T1 to T4 |
| Plan C2 | Future expectations reviewed independently, with target test, pending until run | §6 status rule, T5 |
| Plan C2 | Passing refusal tests; gaps pinned with a pending refusal | Phase 1 table, T6 |
| Plan C3 | Public guide, matrix, diagram, upgrade and rollback, explicit refusals, reference updates | §6 documentation, T7 |
| Plan §5 | List of affected skills, navigation entries for the coordinator | §6 documentation |
| Contract | The schema change and the refusals land together | §6 upgrade order |
| Contract | Pyrel rules programs, Lean, Soufflé and PyRel engines were not run | Stated in the public matrix |

## 4. Standing rules

1. Totality and 2. input caps: the vector reader is test code over trusted files.
3. Validation order: the guide states the observed order: model, population, steps shape, digests, bindings, coverage, rules.
4. One walk over all kinds: one matrix source. The public table is checked against `consumers.json`, not written twice by hand.
5. One home: the public guide owns user-facing wording after phase 2. The contract keeps the evidence.
6. Measure: every "today" expectation is produced by a run.

## 5. Goal

`uv run pytest -q tests/test_trace_vectors.py` exits 0 with every `today` expectation run and every `future` expectation reported as pending. The strict documentation build and link check exit 0.

## 6. Design

### Vectors

`tests/fixtures/trace-compatibility/v1/vectors.json` holds everything: `vector_schema: 1`, the source commit and digests, four small models, and the cases. `legacy-report.json` beside it holds the normalized report of the existing expense walk.

Each case has `steps`, `events` (an ID, a step number and the observed result, or `null` when none was seen), and three expectations:

| Field | Meaning |
|---|---|
| `today.plain` | The walk on a model without any history rule. Shows what GND says when the rule is not written down |
| `today.bookkeeping` | The same walk on a model that records each check as a fact and requires that fact later. Shows what an author can do now |
| `future` | Status `pending`, owner, target test, verdict and event IDs for the milestone that ships trace rules |

In the bookkeeping model the caller types the observed result into the step's bindings. GND checks a claim there, not an observation.

| Case | History | Strict witness | Policy decision | plain | bookkeeping | future |
|---|---|---|---|---|---|---|
| `cancel-after-check` | H01 | present | allow | 0 | 0 | pass |
| `cancel-check-result-missing` | H03 | unknown | allow | 0 | 3, the step cannot be written | unchecked |
| `cancel-check-too-late` | H05 | absent | allow | 0 | 1 | fail |
| `cancel-other-reservation-checked` | H06 | absent | allow | 0 | 1 | fail |
| `cancel-flight-changed-after-check` | H07 | absent | allow | 0 | 1 | fail |
| `cancel-check-found-flown` | H09 | absent | deny | 0 | 1 | fail |
| `read-returns-written-value` | none | present | n/a | 0 | 0 | pass |
| `read-returns-other-value` | none | absent | n/a | 0 | 1 | fail |
| `read-result-missing` | none | unknown | n/a | 0 | 3 | unchecked |

H02 (ambiguous) and H10 (unknown) are left out. H04 and H08 add no strict-witness case. `vector_schema` versions this test format only. It is not a public GND format and suggests no trace rule syntax.

**Status rule.** A `future` block leaves `pending` only in the milestone named as `owner`, in the change that runs it. The test fails if a pending block has no owner, target test or verdict.

**Independent review of expectations.** The phase reviewer first labels every case from `notes/phase-2-blind-cases.json`, which holds the rule, the events and nothing else, and only then opens the vectors. The six cancellation cases also have milestone 19's frozen strict label. A case on which these disagree stays unlabelled.

### Upgrade and rollback order

1. Add an explicit refusal with a named cause to every consumer that is not in the must-support set. `uses_temporal` is the existing pattern: temporal models are refused consumer by consumer.
2. Extend the model schema and the supporting commands in the same release.
3. Convert each phase 1 row by updating its A and B expectations.

Rollback: an older GND refuses a model with trace rules at the shared schema (exit 3), except `gnd export pyrel` (gap G1), which accepts it. Models and walks without trace rules need no change in either direction. Reports 7, 8 and 9 keep their shape.

### Documentation

| Page | Change |
|---|---|
| `docs/reference/trace-compatibility.md` | New: what is supported today, the matrix, the diagram, refusals with their messages, upgrade, rollback, pending cases |
| `docs/assets/trace-evidence-flow.svg` | New: the evidence path, with a text equivalent on the page |
| `docs/reference/capabilities.md` | A row that says trace rules are not supported, with a link |
| `docs/reference/python-api.md` | A receipt is evidence and not permission |
| `docs/reference/formats.md` | The two step numbering bases |
| `docs/guides/data-and-transitions.md` | A link from the walk section |
| `docs/compatibility.md` | One sentence next to the temporal list |

The page has one runnable example that shows a plan refused for a missing check, with `gnd-run` markers and the packaged approvals example or inline files. For the coordinator: a navigation entry "Trace compatibility" under Reference, and a link from the docs index.

Skill texts to update if the review agrees: gnd-build, gnd-experiment, gnd-review and gnd-orm-core. Packaged skill manifests and both discovery roots change with them.

## 7. Decisions

Rulings are delegated, December 23, 2026.

| ID | Question | Ruling |
|---|---|---|
| D1 | May the vectors reuse milestone 19's text? | Only action order, results and labels, reduced to the fields a rule needs, with the source commit and digests |
| D2 | One narrow rule or the whole cancellation policy? | The narrow rule. Each vector also states the policy decision, so nobody reads a missing check as a wrong cancellation |
| D3 | Edit skill texts here? | No. Phase 2 lists them. The milestone that ships support edits them |
| D4 | Fix G1 before the schema change? | Recommended in the guide's upgrade order. The issue draft waits for the owner |
| D5 | Target tests for pending cases | `tests/test_trace_audit.py`, a proposed name. Milestone 21 may rename it and updates the vector in the same change |

## 8. Tests

| ID | Case | Expected |
|---|---|---|
| T1 | Every `today` expectation through the CLI | Recorded exit and findings (step, rule, verdict) |
| T2 | The same through `gnd.api.transition` | Equal report |
| T3 | The expense walk against `legacy-report.json` | Equal normalized report, version 7 |
| T4 | A walk step with a result key | Exit 3, `transition:steps-shape` |
| T5 | Every `future` block | Owner, target test and verdict present; no pending case counted as passed |
| T6 | Phase 1 table | Still passes |
| T7 | Public matrix against `consumers.json` | Same rows and decisions; build, links and tutorial tests exit 0 |

Commands are in plan section 9, with the guard list from the project rules.

## 9. Out of scope

Evaluating a trace rule, choosing its syntax, repairing G1 to G6, the end-to-end tutorial, and edits to shared navigation.

## 10. Size

dvt-estimate {"source":[0,0],"tests":[120,260],"fixtures":[300,900],"generated":[0,0]}

## 11. Approval instrument

Corpus first: the table in section 6 is the narrated answer key. Its exits and verdicts are ruled here, before any vector is run.
