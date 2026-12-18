# Panel Review
## Summary
Five valid opinions. Qwen and Kimi approved. Codex requested a simultaneous memory reading, GLM requested worst observed times and Gemini identified conservative behavior on empty Integer joins. No wrong row was reported. Resolve the evidence and scope explicitly before the delegated decision.
## MVP Triage
**1 of 3 retained concerns are blocking** (2 hardening, 0 completeness).
## Agreed Concerns
None.
## Divergent Views
- codex:r7-cumulative-memory — .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md at §9, line 83 — The plan requires: &quot;Label process count and cumulative peak memory.&quot;
- gemini:empty-relation-zero-sentinel-interval-refusal — .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md at lines 91-97 \(src/gnd/derivation\_backend\_pyrel.py \_prove\_clause\) and lines 24-27 \(docs/reference/pyrel-derivations.md\) — The diff adds \`if variables\[value\]\[0\] &gt; variables\[value\]\[1\]:\` / \`\_refuse\(&quot;unsupported-feature&quot;\)\` and documents \`When several body atoms bind one Integer variable, their intervals must intersect before arithmetic or aggregate proof. A disjoint intersection is conservatively refused as \`unsupported-feature\`, even if the join would be empty.\` However, src/gnd/derivation\_backend\_pyrel.py line 367 still initializes empty base relations with \`role: \(min\(values\), max\(values\)\) if values else \(0, 0\)\`. Unlike the deferred non-empty disjoint case \(5 vs 7\), an empty base relation \`left=\[\]\` joined on \`$n\` with \`right=\[\(&quot;g&quot;, 5\)\]\` intersects fabricated \`\(0, 0\)\` with \`\(5, 5\)\` to \`\(5, 0\)\` and refuses \`unsupported-feature\` \(even when that join is one clause of a union whose second clause \`right\(g, n\)\` returns \`\[\(&quot;g&quot;, 5\)\]\`, and whereas \`right=\[\(&quot;g&quot;, -1\), \(&quot;g&quot;, 1\)\]\` compiles because it straddles 0\). Likewise, on a 100% empty population \(\`left=\[\]\`, \`other=\[\]\`\), two strata \`shifted\(g, n \+ 1\) :- left\(g, n\)\` and \`matched\(g, n\) :- shifted\(g, n\), other\(g, n\)\` intersect \`\(1, 1\)\` with \`\(0, 0\)\` and refuse \`unsupported-feature\`.
- glm:pyrel-close-r7-deadline-margin — .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md at line 3 and measured-workload table, lines 19-24 — The close record states &quot;Old misses, including the 5.0682-second attempt on the new pair, remain in the earlier evidence&quot; and &quot;All measured requests met both deadlines in this run&quot;, and the large-scale row reads &quot;\| 620,000 \| 3.8225 \| 3.8265 \| 2.3592 \| 204 \| 174 \| 172 \| 0 \|&quot;, a median roughly 24 percent under the five-second deadline. The earlier evidence it cites \(phase-5 repair results\) records &quot;The large first batch took 5.0682 seconds&quot;, &quot;The later large totals were 4.8448, 4.9982 and 4.8732&quot; and &quot;Host workloads differed&quot; on the same relationalai 2.5.0 / DuckDB 1.5.6 pair and beast-3 host, so the historically observed host-induced swing \(about \+32 percent over the current median\) exceeds the current margin, yet the summary reports only medians and a zero-miss count with no worst-case request duration or variance policy.
## Prioritized Fix Plan
1. **Measure process-tree memory** — Report sampled concurrent process-tree memory alongside the cumulative counters for each scale. \(supporters: codex\)
   - .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md at §9, line 83 — The plan requires: &quot;Label process count and cumulative peak memory.&quot;
2. **Document empty Integer operands** — Demonstrate the empty-side controls, identify the conservative interval assumption and delimit coverage. \(supporters: gemini\)
   - .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md at lines 91-97 \(src/gnd/derivation\_backend\_pyrel.py \_prove\_clause\) and lines 24-27 \(docs/reference/pyrel-derivations.md\) — The diff adds \`if variables\[value\]\[0\] &gt; variables\[value\]\[1\]:\` / \`\_refuse\(&quot;unsupported-feature&quot;\)\` and documents \`When several body atoms bind one Integer variable, their intervals must intersect before arithmetic or aggregate proof. A disjoint intersection is conservatively refused as \`unsupported-feature\`, even if the join would be empty.\` However, src/gnd/derivation\_backend\_pyrel.py line 367 still initializes empty base relations with \`role: \(min\(values\), max\(values\)\) if values else \(0, 0\)\`. Unlike the deferred non-empty disjoint case \(5 vs 7\), an empty base relation \`left=\[\]\` joined on \`$n\` with \`right=\[\(&quot;g&quot;, 5\)\]\` intersects fabricated \`\(0, 0\)\` with \`\(5, 5\)\` to \`\(5, 0\)\` and refuses \`unsupported-feature\` \(even when that join is one clause of a union whose second clause \`right\(g, n\)\` returns \`\[\(&quot;g&quot;, 5\)\]\`, and whereas \`right=\[\(&quot;g&quot;, -1\), \(&quot;g&quot;, 1\)\]\` compiles because it straddles 0\). Likewise, on a 100% empty population \(\`left=\[\]\`, \`other=\[\]\`\), two strata \`shifted\(g, n \+ 1\) :- left\(g, n\)\` and \`matched\(g, n\) :- shifted\(g, n\), other\(g, n\)\` intersect \`\(1, 1\)\` with \`\(0, 0\)\` and refuse \`unsupported-feature\`.
3. **Report the timing tails** — Compute worst observed native request and full batch timings and preserve historical misses. \(supporters: glm\)
   - .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md at line 3 and measured-workload table, lines 19-24 — The close record states &quot;Old misses, including the 5.0682-second attempt on the new pair, remain in the earlier evidence&quot; and &quot;All measured requests met both deadlines in this run&quot;, and the large-scale row reads &quot;\| 620,000 \| 3.8225 \| 3.8265 \| 2.3592 \| 204 \| 174 \| 172 \| 0 \|&quot;, a median roughly 24 percent under the five-second deadline. The earlier evidence it cites \(phase-5 repair results\) records &quot;The large first batch took 5.0682 seconds&quot;, &quot;The later large totals were 4.8448, 4.9982 and 4.8732&quot; and &quot;Host workloads differed&quot; on the same relationalai 2.5.0 / DuckDB 1.5.6 pair and beast-3 host, so the historically observed host-induced swing \(about \+32 percent over the current median\) exceeds the current margin, yet the summary reports only medians and a zero-miss count with no worst-case request duration or variance policy.
## Response Completeness
- codex: 1 concerns, response read complete.
- qwen: 0 concerns, response read complete.
- gemini: 1 concerns, response read complete.
- kimi: 0 concerns, response read complete.
- glm: 1 concerns, response read complete.
- codex reported reading .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md.
- codex reported reading .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md.
- codex reported reading .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md.
- codex: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- qwen reported reading .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md.
- qwen reported reading .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md.
- qwen reported reading .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md.
- gemini reported reading .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md.
- gemini reported reading .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md.
- gemini reported reading .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md.
- gemini: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- kimi reported reading .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md.
- kimi reported reading .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md.
- kimi reported reading .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md.
- glm reported reading .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md.
- glm reported reading .gnd-planning/milestones/pyrel-derivations/evidence/close/results-r7.md.
- glm reported reading .gnd-planning/milestones/pyrel-derivations/notes/close-delta-r7.md.
- glm: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
