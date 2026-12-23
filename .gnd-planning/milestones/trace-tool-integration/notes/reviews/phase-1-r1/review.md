## Findings

**F1 — High · The retained evidence contradicts the compatibility contract.**  
`evidence/phase-1/samples.json:6–40,589–627,1357–1369` and `notes/tool-compatibility.md:27–28,39`

The saved coverage and diff runs stopped at filesystem checks before exercising the claimed behavior.

| Probe | Expected | Recorded |
|---|---|---|
| Coverage control | 0 | 74, symlink refusal |
| Coverage A and B | 3, schema refusal | 74, symlink refusal |
| Diff control | 0 | 3, `diff:model-symlink` |
| Diff A and B | 3, invalid model | 3, `diff:model-symlink` |
| Coverage transition | 3, report version refusal | 74, symlink refusal |

I compared all 68 CLI expectations against the retained streams. Eight lack the expected exit or text, including two truncated samples. The source supports the coverage version mismatch, but the retained run never reached it.

Reproduce by comparing the corresponding JSON entries with `consumers.json`. Regenerate the evidence using resolved paths and verify the recorded causes.

**F2 — High · Multiple consumer decisions lack independent evidence.**  
`notes/tool-compatibility.md:17,56–83` and `tests/test_trace_tool_compatibility.py:263–303`

The Python and session table has no unknown-rule decision column. The retained samples contain no receipt, prepared-backend, session, replay, evolution or redacted-finding results. `EvaluationSession` is only constructed and pickled. Its caching behavior is never exercised.

The skill rows also lack the promised separate observations. For example, `src/gnd/skills/gnd-populate/SKILL.md:8` directs verification with extraction artifacts, while the fixture explicitly disables extraction. The review row has no review execution. Composition and migration have no B6 observations.

Reproduce by enumerating the sample keys and searching the test for these entry points. Removing `EvaluationSession.transition` would leave its new test unaffected. C1 remains incomplete.

**F3 — High · The loader census misses five direct callers.**  
`notes/tool-compatibility.md:125–138`

A search for direct `load_model` and `load_model_bytes` calls outside `src/gnd/model` found 48 modules. Five are missing from both the assignments and exclusions.

- `src/gnd/examples/literature/assertion_admission.py:290`
- `src/gnd/examples/literature/interop.py:103`
- `src/gnd/examples/literature/lineage_run.py:183`
- `src/gnd/examples/literature/revision.py:82`
- `src/gnd/examples/plan_apps/core.py:49`

The last omission is material. `core.py:156–159,214–225` checks proposed walks through Python and generated PyRel programs. A future schema change could affect this consumer without triggering any compatibility review.

Reproduce with `rg -l '\b(load_model|load_model_bytes)\(' src/gnd -g '*.py'` and compare the results against the census.

**F4 — High · The silence and generated-program assertions allow behavior changes to pass.**  
`tests/test_trace_tool_compatibility.py:118–130,141–147` and `tests/fixtures/trace-compatibility/consumers.json:444,471,498,652`

I evaluated the assertion predicates in memory against these alternate outputs.

| Input variation | Predicate result | Required result |
|---|---|---|
| Snapshot output adds `Operations omitted` | Pass | Fail |
| Generated project adds `submit_expense_to_workday` alone | Pass | Fail |
| PyRel B embeds the unmodified control in `MODEL_TEXT` | Pass | Fail |
| LQP output contains an operation dictionary but no plan checks | Pass | Fail |
| Validate trace loses `model_digest` | Pass | Fail |
| Verbalization contains only the first operation header | Pass | Fail |

The PyRel admission test calls the imported helper on the original document. It cannot detect a generated program that strips the unknown key during export. Inspect the generated Python through `ast`, verify the embedded document, and exercise admission on that document. Check all declared operation IDs and omission notices.

**F5 — Medium · The completeness test cannot detect missing evidence or consumers.**  
`tests/test_trace_tool_compatibility.py:133–138`

Removing the entire `codegen` row still satisfies every completeness predicate. The boundary assertion checks only that supplied IDs belong to the allowed set. The test never reads the contract or samples.

This also explains how F1 survives the proposed T9 guard. Reproduce by evaluating the three assertions with `codegen` removed. They all pass.

**F6 — Medium · The diff test accepts a failed command as proof of silence.**  
`tests/test_trace_tool_compatibility.py:231–235`

The JSON invocation discards the exit code and stderr. The actual retained `diff/control` failure has empty stdout. Both negative substring assertions pass on that output.

Require successful execution, parse the JSON, and inspect the relevant report fields. Otherwise a regression that breaks JSON diff entirely can satisfy this test.

**F7 — Medium · The step finding claim overstates the available rule identity.**  
`notes/tool-compatibility.md:64,89–97` and `src/gnd/transition.py:605,1034–1056`

`TransitionVerdict.obligation` is optional. A `retract-target` finding supplies a locator without an obligation ID.

A concrete input is `clear_tags` with `expense: 44` against the clean expense pre-state. The operation is declared at `v2_expense.orm.yaml:896`, and expense 44 has no tags. The retract branch produces a finding for `$.steps[1].effects[0].retract` without an obligation. An existing example of this finding shape appears in `tests/fixtures/pyrel-rules-plans/expected.json:1415–1423`.

The documented join by operation and obligation ID cannot recover every finding's source. Limit that claim to the finding families that carry an obligation.

**F8 — Medium · The stale-receipt mutation depends on YAML quoting.**  
`tests/test_trace_tool_compatibility.py:276–280`

Changing the valid population spelling from `tag: "travel"` to `tag: 'travel'` preserves the population. The literal replacement then returns unchanged text. The test supplies the original population and incorrectly expects `population-changed`.

I reproduced the unchanged replacement in memory. Mutate the parsed population through its existing reader and verify that the intended fact changed.

**F9 — Medium · Structured output checks depend on formatting.**  
`tests/test_trace_tool_compatibility.py:121–130` and `tests/fixtures/trace-compatibility/consumers.json:374–396,501–525,528–552`

Compact serialization of the saved Lean and why-not refusal objects preserves every field but fails the expected substring. A compact Soufflé manifest containing `{"excluded":{"operations":"all"}}` also fails. Conversely, the same formatted value under `included` passes the manifest predicate.

Parse the JSON and assert `reason`, `status` and `excluded.operations` at their actual locations.

**F10 — Medium · Retained samples contain raw bindings despite the phase requirement.**  
`evidence/phase-1/samples.json:395,1239,1329,1348–1351`

The samples retain approver names, expense identifiers, malformed binding values and computed facts. The phase specification explicitly requires samples without raw bindings. These are synthetic fixtures, so I found no evidence of real personal-data disclosure. The evidence still fails the stated normalization requirement.

## What I checked and found true

- All seven SHA-256 values match the brief. The supplied patch matches the four reviewed files against `76333aca1668fd0866dfd89ab4e122a1d8dfc4b4`.
- All 23 CLI fixture IDs appear in the contract. The fixture defines 68 control and unknown-rule cases.
- **Plain PyRel export accepts both probes.** The retained control, A and B runs exit 0. `export/emit.py:52–68` embeds the document, and `export/pyrel_runtime.py:994–1077,1882–1884` admits it without checking those unknown fields. The corresponding validate probes exit 3.
- Both digests in the retained `validate --trace` output match the clean walk. The modified-operation probe recomputes its operations digest.
- The six retained malformed walks have the documented exit and locations. The shape and binding layers use different numbering bases.
- Receipt identity and population checks agree with `api.py:236–252`. Replay checks candidate inventory, reconstructed feedback and terminal evidence. Session versions agree with `exp/session_profile.py:45–46`.
- Coverage selects its frozen transition report version through `coverage.py:439–452,977,1076`. The reported incompatibility with versions 7 and 8 follows from that code.
- Soufflé declares the operation exclusion in its manifest. Lean rejects operation-bearing models during fragment classification. Its A and B samples actually show earlier input validation, which should be distinguished from the control's fragment refusal.
- The source supports the precondition-specific finding and redaction explanation. The expense model carries the cited quote on `pre_approved`.
- The standing matcher checks included the alternate outputs in F4 and F9, the missing fixture row in F5, empty diff stdout in F6, alternate YAML quoting in F8, and reversing the session steps before the `[1:]` slice. The latter retains the approval, showing that the setup depends on fixture order.

## What I could not check

The automated approval request for SSH access to beast-3 failed. I kept Python tests off this Mac as instructed. The alternate-output checks were in-memory evaluations of the assertion predicates. I did not execute pytest, native engines, the generated PyRel program or a fresh session replay.

An additional one-line change to `notes/auto-intake.md` appeared during review. I excluded it from the named patch review. All seven requested hashes remained unchanged. I made no filesystem changes.

**VERDICT: CHANGES_REQUESTED**