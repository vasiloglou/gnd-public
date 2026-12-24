<!-- Edited by review_tool.py sanitize: 16 absolute path(s) replaced with <repo> or <home>. The reviewer's words are otherwise unchanged; run.json holds the SHA-256 of the original. -->
The second-round review found a valid call log that returns exit 70, a failed call that suppresses another call’s verdict, and a remaining path that treats provenance as a relation read. All 72 hashes matched the brief. All 68 sampled schema 1 CLI runs matched `556b13c3` byte for byte.

## Findings

**F1. A valid plan log can return exit 70.** Define `shelf_listing` as a projection of `stocked`, with no rule reading the projection. Supply a pre-population that covers only `stocked` and contains one row, then check an empty, complete schema 2 log without `--post`. The plan adds the derived row to its internal evaluation population while keeping `shelf_listing` outside coverage. The population loader rejects that internal document, and `gnd check` returns 70. Covering the projection allows evaluation. The original input should receive a judged report. [transition.py:2164](<repo>/src/gnd/transition.py:2164)

**F2. A failed write can still suppress an unrelated verdict.** Cover `stocked` in pre and post. A successful `stock("spruce")` with a matching declared post returns 0. Append `archive("spruce")` with outcome `failed`, where `archive` declares an effect only on the uncovered `archived` relation. The same audit now returns 3 with `transition:frame-coverage` and no verdict for `stock`. The frame-grading fix excludes failed effects, but the coverage gate still counts them. [trace_service.py:229](<repo>/src/gnd/trace_service.py:229) · [trace_service.py:274](<repo>/src/gnd/trace_service.py:274)

**F3. The dynamic coverage gate still mistakes provenance for a read.** Give `stocked` an inline uniqueness rule and define a dynamic projection `shelf_listing`. Check an empty, complete log over an empty population covering only `stocked`. Adding `provenance.extra.fact_type: shelf_listing` to the uniqueness rule changes exit 4 to exit 3 with `transition:dynamic-derivation-coverage`. The rule still reads only `stocked`. The repaired helper gate ignores the metadata, but the reused dynamic coverage gate recursively scans it. [transition.py:538](<repo>/src/gnd/transition.py:538)

**F4. A malformed number turns a proposed-call refusal into an exception.** With a version 6 model, call `api.transition` with a schema 2 log file and a valid `proposed` call. Replace an Integer binding in the file with the JSON number `1e9999`. With no proposal, the CLI returns exit 3 and says `nonfinite JSON number`. With the proposal, the API raises `ValueError: proposed applies to a call log` and returns no report. Dispatch loses the original parse diagnostic. [api.py:683](<repo>/src/gnd/api.py:683)

**F5. Schema 2 text output repeats an argument value.** Send `inspect("INPUT_MARKER_751")` with an alethic precondition requiring the item to be stocked, against an empty covered `stocked` relation. The CLI correctly exits 1, but prints `{'item': 'INPUT_MARKER_751'}` in the precondition message. The trace block omits the marker. Phase 1’s T9 also requires it to be absent from text output. [transition.py:989](<repo>/src/gnd/transition.py:989) · [phase-1-spec.md:85](<repo>/.gnd-planning/milestones/trace-audit/notes/phase-1-spec.md:85)

**F6. Refusals lose call IDs and can split a diagnostic across lines.** Record a succeeded outcome for call `mañana` with `{"all":["🍐","\udfff"]}` in a declared list result. Both output formats return exit 3, but the JSON issue omits `call_id` even though the event has one. Separately, an unknown result key `first\nsecond` inserts a literal newline into the text diagnostic, and the text renderer drops the call ID that JSON retained. The expected diagnostic identifies the call and renders the field on one line. [trace_log.py:127](<repo>/src/gnd/trace_log.py:127) · [trace_log.py:247](<repo>/src/gnd/trace_log.py:247) · [checking.py:290](<repo>/src/gnd/commands/checking.py:290)

**F7. The plan-app adapter raises on a valid version 7 call log.** Give `check_gnd` a version 7 model with a declared result and a valid empty schema 2 log. The transition API returns a judged report. The adapter then reloads the model in `_constraint_ids` and raises `TraceModelUnsupportedError` instead of returning its structured exit 3 refusal. The version 6 control returns its verdict, including exit 4 for a running write. [plan_apps/core.py:146](<repo>/src/gnd/examples/plan_apps/core.py:146) · [plan_apps/core.py:169](<repo>/src/gnd/examples/plan_apps/core.py:169)

**F8. The public in-memory reader still has a version 7 bypass.** `Model.model_validate_json` refused the version 7 control. Passing the same document to `Model.model_validate` with `context={"gnd.model loader": True}` returned a plain `Model`, which `api.verbalize_rules` accepted at exit 0. The loader exception depends on a caller-settable context flag, so the ordinary reader boundary can still admit a model whose trace declarations it cannot represent. [documents.py:87](<repo>/src/gnd/documents.py:87)

**F9. Changing only the model version can change validation issues.** Take the unattended conforming fixture, remove the source span from `order_no`, and use version 6 with no includes, reference populations or fact-type attachments. Both `gnd validate` and `gnd check` return exit 3 with `semantic:unattended-u4` and `unattended:flat-without-root`. Set only the version to 7 and both commands drop the second issue. The positive and negative snapshot verdicts matched in the valid models I sampled. [model/__init__.py:331](<repo>/src/gnd/model/__init__.py:331)

**F10. Contract r5 leaves two reason-code choices unresolved.** In `result-matches-state`, a trigger with an explicit `unknown` outcome is unsettled at end under the earlier text. The new `trace:unsettled-call` clause says “without an outcome,” leaving that case without an explicit reason. In `requires-earlier`, take a matching witness, a settled invalidator that overlapped it, and another possible invalidator still unsettled when the trigger is sent. Row 211 permits `trace:overlapping-calls` or `trace:unsettled-call` without choosing between them. Both cases can produce different finding bytes from implementations that agree on the verdict. I checked these against the contract and answer key. The evaluator does not exist yet. [trace-interface.md:169](<repo>/.gnd-planning/milestones/trace-audit/notes/trace-interface.md:169) · [trace-interface.md:200](<repo>/.gnd-planning/milestones/trace-audit/notes/trace-interface.md:200)

## What checked out

I reproduced all eight first-round failure patterns against `bfafa517^` and reran them against the reviewed revision.

| Prior finding | Independent check on the repair |
|---|---|
| F1 | A failed deontic writer inserted before an alethic stock write left the frame failure at exit 1. Settling the deontic write as succeeded changed the verdict to exit 0. The coverage variant exposed current F2. |
| F2 | A low surrogate inside a list result returned exit 3 at the result field. Valid Unicode and a 1,001-digit Integer were judged. Diagnostic gaps remain in current F6. |
| F3 | Unicode whitespace in imported `artifact` and `reviewed_in` was refused at the corresponding provenance field. Nonblank evidence validated. |
| F4 | An uncovered declared post was refused, and covering its projection inputs allowed judgment. Nested provenance metadata still reached the separate complete-history gate in current F3. |
| F5 | A version 6 running stock call produced exit 4 and `trace:awaiting-result` in the plan app. The version 7 variant exposed current F7. |
| F6 | The JSON constructor refused version 7. The shared loader, `gnd verbalize model`, and the raw Lean and Soufflé renderers also refused. The public validation-context variant exposed current F8. |
| F7 | A new snapshot model with a `Duration` role validated at versions 3–7. Across versions 1–6, changing eligible valid controls to version 7 preserved both a passing and a failing uniqueness verdict. |
| F8 | CRLF appended to `pre_digest` or `operations_digest` was refused at shape validation before digest comparison. Each produced two identical shape diagnostics. |

The replay probe also confirmed the contract’s call-time rule. A read sent while a write was unsettled kept its unknown start state after that write failed. The next write started known and applied. The `$result.` selector, literal-only `when.match` guard, `current` binding check, and borrowed provenance-path remapping produced the expected diagnostics for an undeclared result, a trigger variable, a list used as a scalar, and blank imported evidence.

The sampled paths reuse the bounded JSON reader, shared primitive predicates, transition evaluator and model provenance checks. The coverage failures occur where the call-log service invokes legacy gates over declarations that differ from the effects it actually replays.

## Verification limits

The new inputs ran through the CLI or public API using in-memory file contents to honor the read-only brief. The baseline comparison covered model versions 1–6, report versions 7, 8, 9 and 11, and both text and JSON. I did not run the full consumer suite, live experiment execution, or external solver engines. The r5 findings are specification checks.

VERDICT: CHANGES_REQUESTED