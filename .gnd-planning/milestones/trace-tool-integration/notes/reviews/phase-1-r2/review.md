## Findings

**F1 — High · One retained sample still fails the fixture comparison.**  
`evidence/phase-1/make_samples.py:30–32`, `evidence/phase-1/samples.json:618–632`, `tests/fixtures/trace-compatibility/consumers.json:409–413`

The generator checks the original output before truncating it. The retained `why-not/control` JSON ends midway through a string, before the expected `exit_code` field.

I applied the new `assert_expected` function to all 70 retained CLI cases. **69 passed. One raised `JSONDecodeError` at column 394.** The retained evidence therefore cannot establish C1.

**F2 — High · The extract and codegen checks accept missing readings, retained effects and explicit omission notices.**  
`tests/test_trace_tool_compatibility.py:160–165`, `notes/tool-compatibility.md:30,49`

The assertions search the combined output for the first parameter name of each operation. Those names reduce to just `expense`, `chain` and `first` across the 13 operations.

I evaluated both predicates against these alternate artifacts.

| Input variation | Observed | Required |
|---|---|---|
| Remove the entire `approve_expense` entry | Pass | Fail |
| Keep only the operations heading and `expense chain first` | Pass | Fail |
| Include the approval effects and an explicit omission notice | Pass | Fail |

The current renderer supports the documented readings and parameters. The regression checks cannot establish those claims or detect the stated omissions.

**F3 — High · The plain PyRel row contradicts the contract's definition of silence.**  
`notes/tool-compatibility.md:12,19,41`, `tests/fixtures/trace-compatibility/consumers.json:455–477`

The contract defines `silent` as mentioning no operation in output or files. Plain PyRel embeds the complete model in `MODEL_TEXT`, including operations. `src/gnd/export/emit.py:65–68` establishes this directly.

The fixture also omits `silent: true` for this consumer. I supplied an embedded expense model to the control predicate and it passed without inspecting the operations.

The distinction matters for G1. The program retains operations and unknown rules while failing to enforce them. The claim that nine consumers leave operations out is consequently inaccurate.

**F4 — High · The packaged plan-app row claims an execution that the phase never performs.**  
`notes/tool-compatibility.md:17,72`, `tests/test_trace_tool_compatibility.py:234–249`, `src/gnd/examples/plan_apps/core.py:265–268,455,484–490`

The phase test calls only `Example.digests()`. It never submits a walk, checks a verdict or publishes an accepted state.

The application also selects **one** backend per invocation, defaulting to GND. I evaluated its dispatch function with recording substitutes. Selecting `gnd` called only GND, and selecting `pyrel` called only PyRel.

The `supported` decision requires a documented walk run under the approved plan. The row currently implies both checks precede execution, and no corresponding walk sample exists.

**F5 — Medium · The silence check discards genuine omission warnings.**  
`tests/test_trace_tool_compatibility.py:148–157`, `evidence/phase-1/make_samples.py:30–32`, `notes/tool-compatibility.md:19,33,48`

The filter removes every line beginning with `WARNING at `, although the contract excludes only loader warnings about individual dynamic rules.

I added this line to the snapshot control output:

```text
WARNING at $.operations: Operations omitted [snapshot:omitted]
```

The predicate passed and the sample normalizer discarded the notice. A plain `Operations omitted` line correctly failed.

The operation-ID check also skips every identifier without an underscore. An ILP artifact containing `{"steps":[{"op":"record"}]}` passed even though `record` is the control model's actual operation.

**F6 — Medium · The verbalization row promises quotes that the control model lacks.**  
`notes/tool-compatibility.md:29`, `tests/test_trace_tool_compatibility.py:158–159`

The expense fixture contains 13 operations. Nine have no `user_quote` anywhere in their operation or obligation data. `flag_expense` is one example.

The renderer at `src/gnd/model_verbalization.py:489–530` renders the supplied operation and obligation data. It cannot emit a missing policy quote.

I supplied all 13 operation headers without their readings or quotes. The predicate passed. The row should distinguish rendering operations from preserving quotes where supplied.

**F7 — Medium · Completeness still does not cover the contract or retained evidence.**  
`tests/test_trace_tool_compatibility.py:168–175`, `notes/tool-compatibility.md:17,50,68,71–72`, `evidence/phase-1/samples.json:1528–1535`

The revised check detects deletion of a fixture consumer. It never reads the contract or samples.

I evaluated its assertions with empty contract and sample data, and separately with the `compose` A expectation removed. Both passed.

The retained evolution and prepared-backend evidence is a combined `3 passed` summary. It contains no individual verdicts or refusal reasons. The claimed changed-operation conformance result also has no corresponding run in the phase test. T9 and the per-row evidence obligation remain incomplete.

**F8 — Medium · The generated-program check mistakes an unused string for a supported option.**  
`tests/test_trace_tool_compatibility.py:213–225`, `notes/tool-compatibility.md:42–43`

The test searches every Python string constant for `--steps`. I supplied a syntactically valid program containing the expected operation and precondition declarations plus:

```python
unused = "--steps"
```

It had no argument parser or walk execution. The DuckDB predicate passed. The corresponding declarations alone passed the LQP predicate.

The current generated source supports the documented distinction, but this check cannot establish that the option is actually handled.

**F9 — Medium · Raw fixture bindings remain in the retained evidence.**  
`evidence/phase-1/make_samples.py:19–27,105–106`, `evidence/phase-1/samples.json:572–586`, `notes/phase-1-spec.md:21`

The population verbalization retains quoted expense IDs `41` through `45`, threshold `500` and reimbursement amount `900`.

I evaluated `mask` with quoted `'41'`, a different approver `'Zoë'` and a numeric expense value `46`. All survived. The existing fixture spelling `'alice'` was masked.

These are synthetic values. The defect is incomplete normalization against the approved requirement.

## What I checked and found true

- All 15 SHA-256 values match the brief. The baseline diff, excluding the archived round-one patch, matches the supplied patch exactly.
- All 24 fixture IDs appear in the contract. All 70 retained CLI exit codes agree.
- The repaired coverage and diff samples reach their intended decisions. Coverage rejects report versions 7 and 8 with the documented cause.
- The loader census includes the five previously omitted example modules. Both absence searches for monitor and MCP returned no matches.
- The shared extraction renderer emits readings and every declared parameter while withholding preconditions, effects and dynamic rules. Both extract and codegen reuse it.
- The six malformed walk samples agree with their retained Python issue paths and rule IDs. The effect finding correctly records a null obligation.
- The session samples show the missing approval, retry and accepted second attempt. The evaluation-session sample records two calls and cache hits.
- The repaired YAML mutation works with both single-quoted and double-quoted `travel`.
- Compact Lean, why-not and Soufflé refusal JSON passed the structured assertions. Moving the Soufflé exclusion under `included` failed.
- Removing the embedded PyRel B key, removing all precondition checks, deleting the model digest, retaining only one verbalization header, deleting the codegen fixture row and returning a failed diff command all triggered their respective repaired predicates.
- Reversing the session steps before filtering still removed the approval correctly. The revised setup no longer depends on its position.

## What I could not check

I kept project tests off this Mac and respected the read-only brief. I did not execute pytest, regenerate artifacts, run native engines or perform a fresh session replay. The alternate-input results above come from in-memory evaluation of the relevant assertion and normalization code, alongside inspection of the runtime source and retained evidence.

No files were changed.

**VERDICT: CHANGES_REQUESTED**