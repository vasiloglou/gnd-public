# Phase 2 · Vectors, migration and public documentation

## 1. Status

**Draft, not ruled.** December 23, 2026. Waiting for the coordinating session to confirm that milestone 19 has closed the phase that owns the labelled cases. Rows marked *(19)* depend on those labels and are not final. No file named here exists yet unless it is linked.

## 2. Provenance

[Plan r4](trace-tool-integration-plan.md) sections 2, 4, 5 and 9; the [compatibility contract](tool-compatibility.md) from phase 1. The labelled histories were read for planning on branch `claude/trace-policy-coverage-6a9b1e` (`notes/histories.json`, `reader-a.json`, `reader-b.json`). They were not copied.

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

Each folder `tests/fixtures/trace-compatibility/v1/<case>/` holds `model.orm.json`, `pre.pop.json`, `steps.json` and `vector.json`:

```json
{
  "vector_schema": 1,
  "id": "cancellation-other-reservation",
  "policy": "A cancellation needs an earlier check of the same reservation.",
  "events": [{"id": "e1", "step": 1}],
  "today": {"consumer": "gnd check", "exit": 0, "findings": []},
  "future": {
    "status": "pending",
    "owner": "trace-audit",
    "target_test": "tests/test_trace_audit.py::test_vector",
    "verdict": "fail",
    "event_ids": ["e2"],
    "reviewed_by": []
  }
}
```

`vector_schema` versions this test format only. It is not a public GND format and does not suggest a trace rule syntax. Event IDs live beside the walk because a step refuses an extra key today.

| Case | Shows | `today` | `future` |
|---|---|---|---|
| `expense-legacy` | An existing walk keeps its report | exit 0, version 7 | unchanged: same report |
| `cancellation-checked` *(19, H01)* | Check, then cancel the same reservation | run | pass |
| `cancellation-other-reservation` *(19, H06)* | The check was for another reservation. The reader label allows the cancellation on other evidence, so the vector must separate the narrow rule from the policy | run | to be labelled |
| `cancellation-late-check` *(19, H05)* | The check comes after the cancellation | run | to be labelled |
| `cancellation-stale-check` *(19, H07)* | The flight is replaced after the check | run | to be labelled |
| `read-after-write` | A read returns a value other than the one just written | the walk cannot carry a result: `transition:steps-shape` | fail at the read |
| `read-after-write-clean` | The read returns the written value | same | pass |

H02 (ambiguous) and H10 (unknown) stay out, as milestone 19 asks. A cancellation vector uses its label only after two independent readers agree.

**Status rule.** A `future` block leaves `pending` only in the milestone named as `owner`, in the change that runs it. The test fails if a pending block has no owner, target test or verdict.

**Independent review of expectations.** A reviewer in another tool gets the policy sentence, the walk and the events, without the expected verdict, and states a verdict. Disagreement is recorded and the case stays unlabelled.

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

Commands on the page use the `gnd-run` markers. For the coordinator: a navigation entry "Trace compatibility" under Reference, and a link from the docs index.

Skill texts to update if the review agrees: gnd-build, gnd-experiment, gnd-review and gnd-orm-core. Packaged skill manifests and both discovery roots change with them.

## 7. Decisions

| ID | Question | Proposed answer |
|---|---|---|
| D1 | May the vectors reuse milestone 19's text? | Copy the minimum with its digest and source path, after that phase closes |
| D2 | One narrow rule or the whole cancellation policy? | The narrow rule per vector. The whole policy stays in milestone 19 |
| D3 | Edit skill texts here or in the milestone that ships support? | In the shipping milestone. Phase 2 lists them |
| D4 | Fix G1 before the schema change? | Yes, as an issue proposed to the owner. It is a defect today |

## 8. Tests

| ID | Case | Expected |
|---|---|---|
| T1 | Every `today` block through the CLI | Recorded exit and findings |
| T2 | The same through `gnd.api.transition` | Equal report |
| T3 | `expense-legacy` against the fixture walk | Equal bytes of input, version 7 |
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

Corpus first: the vectors and their narrated expectations are ruled before the reader is written, because expected verdicts are the contract that milestones 21 and 22 implement.
