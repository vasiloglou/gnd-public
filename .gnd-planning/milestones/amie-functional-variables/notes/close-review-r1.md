# Panel Review
## Summary
Five valid opinions established quorum. Claude and Qwen requested explicit negative control outcomes and revision binding. Qwen also requested a link from the close record to both documentation changes. Codex, Gemini and Kimi raised no concerns. The GLM response was malformed.
## MVP Triage
**1 of 5 retained concerns are blocking** (2 hardening, 2 completeness).
## Agreed Concerns
- **HIGH — Measure receipt-bound second-row refusal for a body-only variable, record other negative outcomes and restore the original bytes.**: Measure receipt-bound second-row refusal for a body-only variable, record other negative outcomes and restore the original bytes.
  - claude:negative-controls-outcome-unstated — .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraph 3 — &quot;Empty input, a body-only ID, a nonexistent ID, -27, padding, incorrect case/spacing syntax and incorrect reported support are subject to their original parse or admission rules.&quot; This sentence does not say what was observed \(refusal, unparsable, exit 3\). Refusing body-only and absent numeric IDs is also the new extension rule in D1, not an &\#x27;original&\#x27; rule. tests/test\_ilp\_amie.py:681 and :701-715 show these cases parametrized with an expected &\#x27;unparsable: no rule&\#x27; for empty input.
  - qwen:af1-bodyonly-id-refusal-unmeasured — .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md at section &\#x27;Change and scope&\#x27;, paragraph 1 — States as public behavior: &\#x27;Other signed or padded tokens, out-of-alphabet IDs and new IDs for absent or body-only variables are refused.&\#x27; The body-only half of this claim carries no measured observation in the bound results.
- **MEDIUM — Relate the tested parser and verified phase inputs to the exact close revision using Git object identity.**: Relate the tested parser and verified phase inputs to the exact close revision using Git object identity.
  - claude:test-revision-binding — .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraphs 4 and 7 — &quot;On ebae32f3 the selected suite ... passed 181 tests&quot; and &quot;reported \*\*873 passed, 2 deselected in 268.08s \(0:04:28\)\*\* at the repaired parser and inventory revision ebae32f3&quot;. The workspace snapshot shows the branch head at 6a06e676, two commits after ebae32f3 \(bebcf8b7, 8e1bf670, 6a06e676\). The results do not state that those commits leave src/ and tests/ unchanged.
  - qwen:af1-close-revision-unbound — .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraph 4 — &\#x27;On ebae32f3 the selected suite of AMIE parse/import, constants, IH1 counting, IL6 documentation and RF6 query-policy checks passed 181 tests with one default-lane exclusion in 46.81s.&\#x27;
## Divergent Views
- qwen:af1-bridge-reference-update-unrecorded — .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md at section 3 &\#x27;Dependencies and homes&\#x27; — &\#x27;Update \`docs/how-to/compare-ilp-learners.md\` and the ILP bridge reference.&\#x27;
## Prioritized Fix Plan
1. **Measure receipt-bound second-row refusal for a body-only variable, record other negative outcomes and restore the original bytes.** — Measure receipt-bound second-row refusal for a body-only variable, record other negative outcomes and restore the original bytes. \(supporters: claude, qwen\)
   - .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraph 3 — &quot;Empty input, a body-only ID, a nonexistent ID, -27, padding, incorrect case/spacing syntax and incorrect reported support are subject to their original parse or admission rules.&quot; This sentence does not say what was observed \(refusal, unparsable, exit 3\). Refusing body-only and absent numeric IDs is also the new extension rule in D1, not an &\#x27;original&\#x27; rule. tests/test\_ilp\_amie.py:681 and :701-715 show these cases parametrized with an expected &\#x27;unparsable: no rule&\#x27; for empty input.
   - .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md at section &\#x27;Change and scope&\#x27;, paragraph 1 — States as public behavior: &\#x27;Other signed or padded tokens, out-of-alphabet IDs and new IDs for absent or body-only variables are refused.&\#x27; The body-only half of this claim carries no measured observation in the bound results.
2. **Relate the tested parser and verified phase inputs to the exact close revision using Git object identity.** — Relate the tested parser and verified phase inputs to the exact close revision using Git object identity. \(supporters: claude, qwen\)
   - .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraphs 4 and 7 — &quot;On ebae32f3 the selected suite ... passed 181 tests&quot; and &quot;reported \*\*873 passed, 2 deselected in 268.08s \(0:04:28\)\*\* at the repaired parser and inventory revision ebae32f3&quot;. The workspace snapshot shows the branch head at 6a06e676, two commits after ebae32f3 \(bebcf8b7, 8e1bf670, 6a06e676\). The results do not state that those commits leave src/ and tests/ unchanged.
   - .gnd-planning/milestones/amie-functional-variables/notes/close-results.md at paragraph 4 — &\#x27;On ebae32f3 the selected suite of AMIE parse/import, constants, IH1 counting, IL6 documentation and RF6 query-policy checks passed 181 tests with one default-lane exclusion in 46.81s.&\#x27;
3. **Identify the bridge reference and worked-example changes that implement the documentation deliverable.** — Identify the bridge reference and worked-example changes that implement the documentation deliverable. \(supporters: qwen\)
   - .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md at section 3 &\#x27;Dependencies and homes&\#x27; — &\#x27;Update \`docs/how-to/compare-ilp-learners.md\` and the ILP bridge reference.&\#x27;
## Response Completeness
- claude: 2 concerns, response read complete.
- codex: 0 concerns, response read complete.
- qwen: 3 concerns, response read complete.
- gemini: 0 concerns, response read complete.
- kimi: 0 concerns, response read complete.
- claude reported reading .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md.
- claude reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-results.md.
- claude reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md.
- claude: 2 of 2 concerns anchor a verbatim quotation in the artifact bytes.
- codex reported reading .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md.
- codex reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-results.md.
- codex reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md.
- qwen reported reading .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md.
- qwen reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-results.md.
- qwen reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md.
- qwen: 3 of 3 concerns anchor a verbatim quotation in the artifact bytes.
- gemini reported reading .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md.
- gemini reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-results.md.
- gemini reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md.
- kimi reported reading .gnd-planning/milestones/amie-functional-variables/notes/amie-functional-variables-plan.md.
- kimi reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-results.md.
- kimi reported reading .gnd-planning/milestones/amie-functional-variables/notes/close-delta.md.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
