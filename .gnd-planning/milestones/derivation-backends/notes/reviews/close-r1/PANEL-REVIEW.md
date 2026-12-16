# Panel Review
## Summary
Codex and Qwen requested dispatch and declaration evidence. Kimi returned one retained timing concern with a preamble. Claude, Gemini and GLM exited nonzero. The GND runtime minimum was reached. This round falls below the project requirement of four complete reviews.
## MVP Triage
**1 of 3 retained concerns are blocking** (1 hardening, 1 completeness).
## Agreed Concerns
None.
## Divergent Views
- codex:c2-spy-dispatch-coverage — .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at §2, Required observations from review — The plan requires: &quot;Test zero budget, exact aggregates and mixed opaque and semiderived requests through a spy.&quot; The directly relevant API tests use the spy for zero budget, but exercise exact and opaque or semiderived cases separately through Python; they do not show the other two requested spy observations.
- qwen:c1-missing-mandatory-observations-shuffle-manifest — .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at section 9, Verification and closure, C1 row — &quot;Include exact limits and shuffled declarations. Verify materialized case IDs against the manifest.&quot;
- kimi:close-evidence-duplicated-duration — .gnd-planning/milestones/derivation-backends/evidence/close/results.md at Integrated rerun, lines 39-45 — Two different pytest commands are recorded with byte-identical durations. The first command runs six test modules and records &quot;74 passed in 33.94s&quot;; the second, different command \(tests/test\_prepared\_derivations.py tests/test\_public\_api.py tests/test\_rf7\_review\_regressions.py\) records &quot;78 passed in 33.94s&quot;. Two suites with different file sets and different test counts finishing in the same time to the hundredth of a second is implausible, and the close verification record \(evidence/close/verification.json, checks entries 1-2\) repeats the same identical pair, so at least one recorded duration is a copied value rather than the measured output of its command.
## Prioritized Fix Plan
1. **C2 does not demonstrate dispatch behavior for two required routes** — Exercise an exact aggregate and a mixed opaque and semiderived request through the injected spy; assert selected-backend execution or safe refusal, with no Python fallback, and record the outcomes. \(supporters: codex\)
   - .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at §2, Required observations from review — The plan requires: &quot;Test zero budget, exact aggregates and mixed opaque and semiderived requests through a spy.&quot; The directly relevant API tests use the spy for zero budget, but exercise exact and opaque or semiderived cases separately through Python; they do not show the other two requested spy observations.
2. **Two mandatory C1 observations from plan section 9 \(shuffled declarations; manifest case-ID verification\) have no recorded evidence** — Record a shuffled-declaration rerun of the frozen C1 corpus \(same cases with declaration order permuted, same expected statuses\) and an explicit check that materialized case IDs match the corpus manifest, or obtain a scope ruling that narrows plan section 9 and state the limitation in close-delta.md. \(supporters: qwen\)
   - .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at section 9, Verification and closure, C1 row — &quot;Include exact limits and shuffled declarations. Verify materialized case IDs against the manifest.&quot;
3. **Close evidence records two different pytest commands with identical durations** — Re-run the second command \(or consult its captured log\) and record its actual duration in results.md and verification.json, so each close check&\#x27;s recorded output is the genuine output of that command. \(supporters: kimi\)
   - .gnd-planning/milestones/derivation-backends/evidence/close/results.md at Integrated rerun, lines 39-45 — Two different pytest commands are recorded with byte-identical durations. The first command runs six test modules and records &quot;74 passed in 33.94s&quot;; the second, different command \(tests/test\_prepared\_derivations.py tests/test\_public\_api.py tests/test\_rf7\_review\_regressions.py\) records &quot;78 passed in 33.94s&quot;. Two suites with different file sets and different test counts finishing in the same time to the hundredth of a second is implausible, and the close verification record \(evidence/close/verification.json, checks entries 1-2\) repeats the same identical pair, so at least one recorded duration is a copied value rather than the measured output of its command.
## Response Completeness
- codex: 1 concerns, response read complete.
- qwen: 1 concerns, response read complete.
- kimi: 1 concerns retained, 0 dropped, 5 preamble and 0 trailing lines ignored, 1 declared.
- codex reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- codex reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results.md.
- codex reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- codex: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- qwen reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- qwen reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results.md.
- qwen reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- qwen: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- kimi reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- kimi reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results.md.
- kimi reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- kimi: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
