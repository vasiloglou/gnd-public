# Panel Review
## Summary
Four schema-valid successes. Qwen approved. Codex, GLM and Kimi requested evidence clarifications. Kimi was incomplete due to two preamble lines with both concerns retained. Claude and Gemini exited nonzero.
## MVP Triage
**1 of 5 retained concerns are blocking** (2 hardening, 2 completeness).
## Agreed Concerns
- **MEDIUM — Bind the Ruff exception**: Cite intake and the exact SHA-256 in the close evidence.
  - kimi:lint-gate-exit-1-baseline-asserted — .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun and closing note, lines 55-58 and 76 — The close requirement in the plan&\#x27;s dvt-close block names &quot;lint&quot;:&quot;uv run ruff check&quot;, and the results record &quot;$ uv run ruff check&quot; with &quot;exit 1&quot; and &quot;Found 116 errors.&quot;, justified only by &quot;Ruff alone has an owner-approved byte-identical baseline of 116 findings.&quot;
  - glm:close-ruff-baseline-uncited — .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun, ruff block \(lines 55-58\) and closing note \(line 76\) — The integrated rerun records &\#x27;$ uv run ruff check&\#x27; with &\#x27;exit 1&\#x27; and &\#x27;Found 116 errors.&\#x27; while the plan&\#x27;s dvt-close requirements list &quot;lint&quot;:&quot;uv run ruff check&quot; with no encoded exemption; the results justify it only as &\#x27;Ruff alone has an owner-approved byte-identical baseline of 116 findings.&\#x27; without citing the approving record or baseline digest inside the close evidence \(the approval and SHA-256 a228167e... live in notes/auto-intake.md, reached only via the plan header link &\#x27;\[Scope and review budget\]\(auto-intake.md\)&\#x27;\).
## Divergent Views
- codex:c2-mixed-limit-observation — .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at §2, Required observations from review — The plan requires: “Test complete and limited together.”
- kimi:identical-duration-two-suites — .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun lines 39-45 and Close observations after round one line 84 — The 74-test focused run is recorded as &quot;74 passed in 33.94s&quot; and the separate 78-test consumer run as &quot;78 passed in 33.94s&quot;; the supplement explains &quot;The two independent pytest processes ran concurrently. Each reported 33.94 seconds.&quot;, an identical-to-the-centisecond duration for two differently sized suites competing for the same CPUs.
- glm:phase2-fixture-overrun-unruled — .gnd-planning/milestones/derivation-backends/notes/close-delta.md at Phase 2 &\#x27;Added lines&\#x27; table and note \(lines 63, 66\) — The phase 2 table shows &\#x27;\| fixtures \| 0–0 \| 180 \| undefined \|&\#x27; against an original and applicable budget of 0–0, disclosed only as &\#x27;The unforecast fixture is the counted AST successor.&\#x27; with no ruling cited; results-r2.md likewise states &\#x27;The AST inventory fixture was additional scope within the mandatory RF6 guard. No allowance was added.&\#x27;
## Prioritized Fix Plan
1. **Show mixed budget behavior** — Exercise complete and output-limit in one request through both methods. \(supporters: codex\)
   - .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md at §2, Required observations from review — The plan requires: “Test complete and limited together.”
2. **Bind the Ruff exception** — Cite intake and the exact SHA-256 in the close evidence. \(supporters: kimi, glm\)
   - .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun and closing note, lines 55-58 and 76 — The close requirement in the plan&\#x27;s dvt-close block names &quot;lint&quot;:&quot;uv run ruff check&quot;, and the results record &quot;$ uv run ruff check&quot; with &quot;exit 1&quot; and &quot;Found 116 errors.&quot;, justified only by &quot;Ruff alone has an owner-approved byte-identical baseline of 116 findings.&quot;
   - .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun, ruff block \(lines 55-58\) and closing note \(line 76\) — The integrated rerun records &\#x27;$ uv run ruff check&\#x27; with &\#x27;exit 1&\#x27; and &\#x27;Found 116 errors.&\#x27; while the plan&\#x27;s dvt-close requirements list &quot;lint&quot;:&quot;uv run ruff check&quot; with no encoded exemption; the results justify it only as &\#x27;Ruff alone has an owner-approved byte-identical baseline of 116 findings.&\#x27; without citing the approving record or baseline digest inside the close evidence \(the approval and SHA-256 a228167e... live in notes/auto-intake.md, reached only via the plan header link &\#x27;\[Scope and review budget\]\(auto-intake.md\)&\#x27;\).
3. **Reconcile the inventory fixture** — Explain the 180 added lines under the mandatory RF6 check. \(supporters: glm\)
   - .gnd-planning/milestones/derivation-backends/notes/close-delta.md at Phase 2 &\#x27;Added lines&\#x27; table and note \(lines 63, 66\) — The phase 2 table shows &\#x27;\| fixtures \| 0–0 \| 180 \| undefined \|&\#x27; against an original and applicable budget of 0–0, disclosed only as &\#x27;The unforecast fixture is the counted AST successor.&\#x27; with no ruling cited; results-r2.md likewise states &\#x27;The AST inventory fixture was additional scope within the mandatory RF6 guard. No allowance was added.&\#x27;
4. **Check concurrent timings** — Compare the retained log bytes with both original outputs. \(supporters: kimi\)
   - .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md at Integrated rerun lines 39-45 and Close observations after round one line 84 — The 74-test focused run is recorded as &quot;74 passed in 33.94s&quot; and the separate 78-test consumer run as &quot;78 passed in 33.94s&quot;; the supplement explains &quot;The two independent pytest processes ran concurrently. Each reported 33.94 seconds.&quot;, an identical-to-the-centisecond duration for two differently sized suites competing for the same CPUs.
## Response Completeness
- codex: 1 concerns, response read complete.
- qwen: 0 concerns, response read complete.
- kimi: 2 concerns retained, 0 dropped, 2 preamble and 0 trailing lines ignored, 2 declared.
- glm: 2 concerns, response read complete.
- codex reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- codex reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md.
- codex reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- codex: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
- qwen reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- qwen reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md.
- qwen reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- kimi reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- kimi reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md.
- kimi reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- kimi: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
- glm reported reading .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md.
- glm reported reading .gnd-planning/milestones/derivation-backends/evidence/close/results-r2.md.
- glm reported reading .gnd-planning/milestones/derivation-backends/notes/close-delta.md.
- glm: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
