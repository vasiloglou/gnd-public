# Panel Review
## Summary
Five valid independent reviews. Codex approved. Four requested revisions. An independent legal-model probe confirmed a refusal-priority defect when overflowing Integer operations coexist with large join work. Keep the milestone open until repairs and measurement evidence are reconciled.
## MVP Triage
**1 of 7 retained concerns are blocking** (3 hardening, 3 completeness).
## Agreed Concerns
- **MEDIUM — Process and memory observation**: Separate cumulative counters cannot establish concurrent memory usage or process counts.
  - qwen:close-r10-process-census-labeling — .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at Section 9, measurement paragraph — Use five paired samples at small scale and three at large scale. Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.
  - glm:close-r10-process-census-gap — .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at §9 measurement paragraph \(line 87\) — &quot;Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.&quot;
## Divergent Views
- gemini:sf-preflight-overflow-and-render-order — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at lines 30-32 \(docs/reference/souffle-derivations.md diff\) — The updated reference claims: &quot;Filter operand, type and operator eligibility is checked before projected input and join work limits, so an unsupported filter retains its unsupported-feature refusal at either scale.&quot;
- gemini:sf-projection-unverified-plan-roles — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 12 \(Independent phase 6 review dispositions, Id 2\) — Disposition 2 marks Finding 2 not reproduced: &quot;The private preparation probe changed a base value role name. Source projection rejected it as malformed-result; the normal validated model succeeded. A direct caller bypassing projection could invoke the helper with an incomplete role map.&quot;
- gemini:sf-public-support-omits-role-types — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 13 \(Independent phase 6 review dispositions, Id 3\) — Disposition 3 states: &quot;The supervisor built valid models with 1,024 and 1,025 clauses using distinct Integer thresholds. The over-budget supported case refused resource-limit through both preparation and the public prepared route. Substituting a permitted String filter outside the Soufflé fragment in the last clause produced unsupported-feature through both routes.&quot;
- kimi:r10-delta-file-reconciliation — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 3 and the diff header at line 19 — The delta claims &\#x27;Changes to source, benchmark, tests and reference since 7c7de0e904fcc38c69c61fbe5099311ab2a4305e&\#x27; with &\#x27;The full independent patch digest is 677b12bf2c732ae34672376078af68bb97febf72763858fbd9a07f5d834a0e90&\#x27;, yet the diff that follows contains exactly 8 files \(docs/reference/souffle-derivations.md, src/gnd/derivation\_backend\_souffle.py, src/gnd/derivation\_backend\_souffle\_projection.py, src/gnd/export/souffle.py, src/gnd/export/souffle\_integer.py, tests/fixtures/derivation\_backends/souffle/phase-6/dynamic-query-successor.json, tests/support/pyrel\_application\_successors.py, tests/test\_souffle\_derivations.py\) and no benchmark hunks despite the &\#x27;benchmark&\#x27; category in the heading.
- glm:close-r10-benchmark-overlap — .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md at workload answer paragraph \(line 13\) — &quot;Median timings below pool individual eligible requests over five small and three large repetitions. Other checks overlapped the benchmark.&quot;
## Prioritized Fix Plan
1. **Range proof and work limits** — Use the same supported-type, literal and range validation before the work bound within the bounded native input scope. \(supporters: gemini\)
   - .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at lines 30-32 \(docs/reference/souffle-derivations.md diff\) — The updated reference claims: &quot;Filter operand, type and operator eligibility is checked before projected input and join work limits, so an unsupported filter retains its unsupported-feature refusal at either scale.&quot;
2. **Public plan preflight** — Exercise typed unsupported conditions under the compile budget and integrate the support check before resource refusal. \(supporters: gemini\)
   - .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 13 \(Independent phase 6 review dispositions, Id 3\) — Disposition 3 states: &quot;The supervisor built valid models with 1,024 and 1,025 clauses using distinct Integer thresholds. The over-budget supported case refused resource-limit through both preparation and the public prepared route. Substituting a permitted String filter outside the Soufflé fragment in the last clause produced unsupported-feature through both routes.&quot;
3. **Private plan role identity** — Validate the private role roster and ordered types against source declarations, including empty relations. \(supporters: gemini\)
   - .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 12 \(Independent phase 6 review dispositions, Id 2\) — Disposition 2 marks Finding 2 not reproduced: &quot;The private preparation probe changed a base value role name. Source projection rejected it as malformed-result; the normal validated model succeeded. A direct caller bypassing projection could invoke the helper with an incomplete role map.&quot;
4. **Process and memory observation** — Measure the two scales with a process-tree observer that follows child sessions and label its measurement limits. \(supporters: qwen, glm\)
   - .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at Section 9, measurement paragraph — Use five paired samples at small scale and three at large scale. Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.
   - .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at §9 measurement paragraph \(line 87\) — &quot;Label process count and cumulative peak memory. Preserve raw samples. No speed claim for omitted cases.&quot;
5. **Timing overlap** — Label the affected timing table or repeat without concurrent tests. \(supporters: glm\)
   - .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md at workload answer paragraph \(line 13\) — &quot;Median timings below pool individual eligible requests over five small and three large repetitions. Other checks overlapped the benchmark.&quot;
6. **Delta scope** — Enumerate all changed paths, their ownership and whether the driver inputs changed. \(supporters: kimi\)
   - .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md at line 3 and the diff header at line 19 — The delta claims &\#x27;Changes to source, benchmark, tests and reference since 7c7de0e904fcc38c69c61fbe5099311ab2a4305e&\#x27; with &\#x27;The full independent patch digest is 677b12bf2c732ae34672376078af68bb97febf72763858fbd9a07f5d834a0e90&\#x27;, yet the diff that follows contains exactly 8 files \(docs/reference/souffle-derivations.md, src/gnd/derivation\_backend\_souffle.py, src/gnd/derivation\_backend\_souffle\_projection.py, src/gnd/export/souffle.py, src/gnd/export/souffle\_integer.py, tests/fixtures/derivation\_backends/souffle/phase-6/dynamic-query-successor.json, tests/support/pyrel\_application\_successors.py, tests/test\_souffle\_derivations.py\) and no benchmark hunks despite the &\#x27;benchmark&\#x27; category in the heading.
## Response Completeness
- codex: 0 concerns, response read complete.
- qwen: 1 concerns, response read complete.
- gemini: 3 concerns, response read complete.
- kimi: 1 concerns retained, 0 dropped, 1 preamble and 0 trailing lines ignored, 1 declared.
- glm: 2 concerns, response read complete.
- codex reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- codex reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md.
- codex reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md.
- qwen: 0 of 1 concerns anchor a verbatim quotation in the artifact bytes.
  - unanchored: close-r10-process-census-labeling
- gemini reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- gemini reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md.
- gemini reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md.
- gemini: 3 of 3 concerns anchor a verbatim quotation in the artifact bytes.
- kimi reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- kimi reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md.
- kimi reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md.
- kimi: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- glm reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- glm reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r10.md.
- glm reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r10.md.
- glm: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
