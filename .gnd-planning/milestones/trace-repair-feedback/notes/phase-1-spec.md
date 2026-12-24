# Phase 1 · Sourced hints, repeats and incomplete attempts

Draft r3 · December 23, 2026 · awaiting the ruling that follows the plan gate.

## 1. Goal

A host program can turn a failed check into hints that cite the policy, see that a rule keeps failing, and read an unfinished session without mistaking its best attempt for a success. Discharges C2 of [the plan](trace-repair-feedback-plan.md).

## 2. Provenance

Plan r3 sections 0, 2, 3, 7 and 9. Baseline e7549599. Code read: `exp/session_eval.py` (`TransitionStepFeedback`, `best_key`, `normalized_verifier_signature`), `exp/session_replay.py` (`_feedback`, `reconstruct`), `exp/session_records.py`, `transition.py` (`TransitionVerdict`, `_evaluate_step`), `redaction.py`, `disclosure.py`.

## 3. Obligations

| Source | Obligation | Tests |
|---|---|---|
| C2 | Stable ranking on ties | Existing rank tests, T8 |
| C2 | Closed feedback and report bytes unchanged | T5, T9 |
| C2 | No value and no foreign rule reaches a candidate | T4, T5 |
| C2 | A repeated failure is found when the candidate changes | T7 |
| C2 | An incomplete attempt stays rejected | T8 |
| Milestone 19 | The missing payment method comes before its balance | T6 |
| G5 | Step findings gain source, status and quote; effects say what they lack | T2, T3 |

## 4. Standing rules

1. Totality: `build_hints` is total over arbitrary JSON. Anything that is not a readable GND report raises `HintError`, never a traceback of another kind.
2. Work: one pass over the findings with a rule lookup table. A timed test covers 20,000 findings.
3. Order of checks: disclosure mode, audience, report shape, model digest, operations digest, declared order, finding contents. Pinned by tests that break two at once.
4. One walk: every finding kind goes through one function, so a new kind fails loudly instead of being dropped.
5. One home: the reference page owns the wording. The modules cite it.
6. Measured: the join uses the operation and rule ID in the report, never the locator text.

## 5. Design

### Hints

```python
build_hints(report, model, *, audience, first=None) -> dict
render_hints(document) -> str
```

`report` is the JSON document of `gnd check`. `first` maps a rule ID to the rule IDs that must be repaired before it. An unknown ID or a cycle is refused. For a candidate, a prerequisite with another owner is dropped; an error for that audience never says which rule was hidden.

```json
{"format": "gnd-repair-hints/1", "audience": "candidate", "model_digest": "sha256:…", "report_sha256": "…", "exit_code": 1,
 "hints": [{"key": "constraint:a10", "state": "violated", "modality": "alethic", "where": {"family": "snapshot"},
            "basis": "rule", "rule": "a10", "source": "explicit", "status": "confirmed",
            "quote": "Gift card payments must not exceed available balance.", "remedy": null,
            "repair_first": ["constraint:a09"]}]}
```

- `where` holds the family and, for a step, its number and operation. Nothing else.
- `key` names what failed and leaves out the step number, so it stays the same when a plan moves.
- `quote` is `provenance.user_quote` when it is a string. `remedy` is the declared text. Neither is invented; both can be null. `render_hints` says "no remedy is written in the model" instead of filling the gap.
- A constraint without an ID uses its report address or position.
- Hints for snapshot constraint checks and derivation findings. Findings about computed relations carry the relation's name and `basis: "derivation"`.
- `exit_code` repeats the report's own code. An empty list with code 1 renders as "the check did not pass, and there is no hint for you". A report that holds only input errors has code 3 and no hints.
- A compiled operation rule is joined through `compiled_entries(model)`, which lists its exact locator. A snapshot report that contains one is refused, because it carries no operations digest.

### Repeats

`repeated_failures(documents, *, threshold=2)` takes hint documents in attempt order, `None` for an attempt that was not evaluated, and returns for each current violation the number of failures in a row and the first attempt of that run. All documents must share a model digest and audience.

### Incomplete attempts

`describe_run(experiment_root, run_id)` replays a version 7 or 8 session with `reconstruct`, then returns the disposition, `accepted`, the attempt count, the best attempt with its candidate digest, and that attempt's hints for the operator. It checks that the run and its directories exist before opening the store, because the store creates missing ones. Older contracts, tampered evidence, an uncommitted launch and unpublished state are refused with a reason. The terminal result must agree with the replay: same best attempt, and `accepted` only if the last attempt passes its contract. A session without a result has disposition `null` and `accepted: false`. It writes nothing.

## 6. Tests

`tests/test_repair_hints.py`, `tests/test_incomplete_attempt.py`.

| ID | Case |
|---|---|
| T1 | All failing cases of `cases.json`: hint rules equal the listed `fails`, and every quote equals the model's |
| T2 | Precondition and dynamic-rule findings carry their own rule's source, with the same rule ID used in two operations |
| T3 | Create, retract, assert, frame and compiled findings: basis and nulls as the plan states |
| T4 | A marker in every value slot of real reports appears nowhere in the document or its text |
| T5 | Candidate audience refuses transition reports and omits a reference-owned rule, also when a candidate rule declares it as its prerequisite; a report that fails only on that rule does not look like a pass; customer mode refuses |
| T6 | `a10_unknown_card` names `a09` before `a10`; without a declaration nothing is claimed |
| T7 | A rule failing on three different candidates is found; undecided and unevaluated attempts neither add nor clear |
| T8 | An exhausted session with a tie: best is the earliest, rejected stays rejected, changed evidence, an edited result, an uncommitted launch and an unknown run are refused, no file or directory changes |
| T9 | Report bytes from the CLI and session feedback bytes are the same with the modules imported and used |
| T10 | Hostile JSON, wrong or missing digest, an operation edited after the report, refusal order, the timed case |

Gates: these two files, the plan's section 9 selection, the structure guards, affected tests, the component index and `ruff check`.

## 7. Documentation

A section in `docs/reference/python-api.md`, a row in `formats.md` and `capabilities.md`. The guide is phase 2.

## 8. Size and stops

About 350 lines of product code and 400 of tests. Stop and tell the coordinating session if a file outside plan section 3 must change, or if any existing report or feedback byte moves.

## 9. Out of scope

The trial, a command, transition hints for candidates, model syntax.
