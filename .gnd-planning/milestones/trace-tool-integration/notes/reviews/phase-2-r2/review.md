All 35 SHA-256 hashes match the brief. HEAD is `3ca56358d1fd`. The supplied diff matches the working-tree diff, apart from the intentionally omitted historical review patch.

**Both C1 and C2 remain unmet.** Several of the twelve previous findings are only partially repaired.

## Findings

### F1 — High · Pending refusals omit existing consumers

`tests/test_trace_tool_compatibility.py:700–705`  
`tests/fixtures/trace-compatibility/v1/pending.json:155`

The pending-expectation test derives its required consumers exclusively from the CLI probe fixture. Consequently, `gnd evolve preview` and `gnd exp run` have no pending refusal expectation, despite being explicitly identified in the compatibility contract.

I executed the assertion against the committed ledger. It passed with both consumers missing.

The new statement at `docs/reference/trace-compatibility.md:197–198`, which says the ledger lists the refusals each tool owes, is therefore inaccurate.

### F2 — High · The upgrade gate accepts unrelated refusals

`docs/reference/trace-compatibility.md:165–171`

The instructions require testing unsupported commands before recreating the walk files. They also accept any refusal without requiring its cause to identify the unsupported trace rule.

A concrete counterexample is conformance. The retained evidence and `test_trace_tool_compatibility.py:338–349` establish that a changed model produces exit 13, `model-digest-mismatch`, even when conformance ignores the changed operation.

A user could therefore pass the upgrade gate through an unrelated digest refusal and subsequently use a consumer that silently ignores trace rules.

The gate must use valid inputs for the upgraded model and require a refusal naming the unsupported rule. This finding follows from source inspection and retained evidence.

### F3 — Medium · The PyRel exception remains incompletely qualified

`docs/reference/trace-compatibility.md:142–146`  
`src/gnd/export/emit.py:39–42`

The include-root exception has been repaired. However, unattended models also go through `load_model_bytes`, even when they have no includes.

Adding an unknown rule to an unattended model therefore triggers the shared validation path. The public table and its exception explanation should account for this second case.

Confirmed by source inspection.

### F4 — Medium · Successful vector reports can contain incorrect state and step numbers

`tests/test_trace_vectors.py:46–67`

The repaired assertion requires every operation to appear, but checks step indexes only when collecting non-passing findings. It also ignores `transition.computed_post`.

I evaluated `_observed` using `cancel-after-check` with successful report substitutes.

| Report mutation | Observed |
|---|---|
| Empty step list | Rejected |
| Zero-based step indexes | Accepted |
| Computed post-state still lists R01 as booked | Accepted |

A regression in plan report serialization could return incorrect event locations or a stale final state through both public entry points while passing this vector test. The legacy audit-report comparison does not establish the computed plan result.

### F5 — Medium · Verbalization can lose visible rules while passing its test

`tests/test_trace_tool_compatibility.py:165–193`

The new matcher checks parameters through canonical JSON. It also omits dynamic rules and frames entirely.

I evaluated the existing operation renderer with all thirteen expense operations and then removed portions of its output.

| Output mutation | Assertion |
|---|---|
| Original operation output | Passed |
| Remove all seven dynamic-rule and thirteen frame lines | Passed |
| Remove visible parameter descriptions | Passed |

A renderer regression could therefore hide rules that a reviewer needs to read while preserving enough canonical data to satisfy the test.

The parser also fails on the legal reading `Confirm canonical= current expense`. The renderer produces the reading, but the matcher raises `JSONDecodeError` because it splits at the first occurrence of ` canonical=`.

### F6 — Medium · Structured normalization leaks collision values and removes identifiers

`.gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py:61–76`

The original structured-binding example is repaired. However, `TransitionVerdict.value` explicitly carries the offending bound value for a create-freshness collision (`src/gnd/transition.py:607–610`).

I evaluated the revised normalizer with this payload:

```json
{
  "bindings": {"expense": 41},
  "kind": "create-freshness",
  "value": 41,
  "offending_facts": [
    {"fact_type": "recorded", "roles": {"value": 41}}
  ]
}
```

The binding was masked, but the collision value remained `41`, and the fact-type identifier became `<value>`.

This leaves fixture data exposed in one supported report field and removes evidence identifiers from another.

### F7 — Medium · The generated rules test accepts a crashed valid invocation

`tests/test_trace_tool_compatibility.py:281–291`

The malformed-binding invocation now establishes a genuine input-reading checkpoint. The valid invocation only requires that its output does not contain `refused`.

I executed the test body with its expected constants and three substituted process results:

- Incomplete arguments produce the expected usage message.
- Invalid bindings produce `transition:binding-type`.
- Valid arguments produce `Traceback: KeyError: state`, exit 1.

The test passed.

A generated program that crashes during valid plan processing can therefore satisfy the repaired test without reaching PyRel.

## Previous finding disposition

| Phase-2-r1 finding | Result |
|---|---|
| F1 · Pending expectations | Incomplete |
| F2 · Upgrade and rollback | Incomplete |
| F3 · Runnable missing-check example | Repaired |
| F4 · PyRel exception | Partially repaired |
| F5 · Future event expectations | Original counterexamples repaired |
| F6 · Missing step reports | Partially repaired |
| F7 · Public matrix comparison | Original counterexamples repaired |
| F8 · Duplicate reading renderer | Shared renderer adopted |
| F9 · Compact JSON | Original counterexample repaired |
| F10 · Verbalization completeness | Incomplete |
| F11 · Structured masking | Incomplete |
| F12 · Generated-program arguments | Incomplete |

## What I checked and found true

- All nine blind cases match the committed event sequences, initial populations and future verdicts.
- The revised future-expectation assertion rejects the contradictory results, incorrect event ID and invalid target-test name from the previous review. A missing result from a late check correctly remains a failure.
- All **70 retained CLI observations** match their fixture expectations.
- The tutorial parser discovers four runnable blocks, including the missing-submission refusal with exit 1 and checked stdout.
- Rollback now requires repeating the walk checks.
- The current public matrix assertion passes. Changing only its documented walk decision or adding a contradictory duplicate row causes rejection.
- The shared runtime decision owners remain the model declarations, `gnd.transition`, the CLI/Python transition path and the respective export consumers. No runtime source changed in this diff.

### Standing matcher checks

I also examined the changes to the section splitter, silence matcher and table reader.

- The extraction section splitter correctly retains inline `=== audit` text. A complete legal operation reading of `=== recorded ===` is mistaken for a new section and yields an empty operation block.
- The silence matcher catches compact `{"op":"record"}`. It misses the equivalent JSON string `{"op":"rec\u006frd"}`.
- Changing both the public-table fixture and the published wording to “Ignores the walk” passes their consistency assertion.

I have not promoted these three residual matcher limitations to separate findings because I did not establish a realistic GND runtime regression that would pass the affected checks.

## What I could not check

The read-only brief and the requirement to keep project test runs off this Mac precluded fresh CLI/Python executions, documentation builds, artifact regeneration and native-engine tests. I used isolated in-memory assertion probes, source inspection and retained evidence.

The milestone 19 source commit was unavailable in this checkout, so I could compare the blind cases with the vectors but could not independently revalidate their upstream provenance.

No files were changed.

VERDICT: CHANGES_REQUESTED