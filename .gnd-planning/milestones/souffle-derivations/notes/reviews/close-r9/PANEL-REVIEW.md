# Panel Review
## Summary
Four valid opinions. Three requested revision and one approved. Follow-up reproduced a refusal priority defect. Keep qualification open pending repair. Residual hardening remains distinct from the supported-case results.
## MVP Triage
**0 of 11 retained concerns are blocking** (11 hardening, 0 completeness).
No blocking concern was reported. Every retained concern leaves the reviewed work demonstrably doing what it claims, so the next instrument is implementation rather than another round.
## Agreed Concerns
- **MEDIUM — Group identity and scheduler assumptions**: A group may disappear between a probe and signal. Parent loss and other schedulers remain outside the evidence.
  - codex:group-id-reuse — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at lines 300–316 — The cleanup code checks \`\_group\_exists\(group\)\` and then separately calls \`os.killpg\(group, signal.SIGTERM\)\` or \`os.killpg\(group, signal.SIGKILL\)\`. The old group could disappear and its numeric ID be reused between those operations.
  - glm:glm-r9-supervision-residuals — .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md at Process supervision, final paragraph — These checks do not establish behavior under every scheduler or after loss of the parent itself.
- **MEDIUM — Removal failure**: A private root may survive a failed removal. The preserved earlier failure can obscure cleanup diagnostics.
  - codex:cleanup-failure-artifacts — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at lines 342–346 and 405–407 — \`private.cleanup\(\)\` failure sets \`failed = True\`; the caller raises \`close-failure\` only when \`completed\` is true.
  - glm:glm-r9-private-dir-retention — .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at Section 2, Proposed contract — Use a private directory and the existing explicit verification and executable checks. Remove artifacts on failure and success.
- **LOW — Private capability tags**: Source identity does not prove that a caller supplied the right kind tags.
  - codex:private-clause-kind-tags — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at lines 107–124 — The source check compares \`clause.source\_rule\` and \`clause.rule\` with expected clauses but contains no comparison of \`clause.kinds\`.
  - glm:glm-r9-forged-kind-tags — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at Phase 5 · independent GLM-5.4 review, findings table row 1 — \| 1 \| Forged private clause kind tags \| yes \| hardening \| deferred \| — \| On beast-3 removing the reverse branch kind left the complete four-row result and bound of four unchanged. The capability loop uses tags but \_work\_bound reads actual atoms and aggregates. The normal builder assigns tags. Track private tag consistency under \#443 integration. \|
- **MEDIUM — Worker double fault**: Close can replace a compile or execution refusal in the worker. The parent cleanup behaves differently.
  - gemini:worker-close-overwrites-prior-refusal — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at lines 242-250 and 405-407 — In \`\_worker\`, \`except BackendRefused as error:\` records \`failure = error.reason if error.reason in \_WORKER\_REFUSALS else &quot;execution-failure&quot;\`, but the \`finally\` block catches \`BaseException\` from \`adapter.close\(\)\` and unconditionally assigns \`failure = &quot;close-failure&quot;\`, unlike parent \`execute\` which checks \`if \(close\_failed or cleanup\_failed\) and completed: raise BackendRefused\(backend, &quot;close-failure&quot;\)\`.
  - glm:glm-r9-worker-close-masks-refusal — .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md at Round nine · interpretation and outstanding risks, private probes paragraph — A worker close error during a compile refusal hides the original reason and still returns no payload.
## Divergent Views
- gemini:cleanup-worker-startup-setsid-race — .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md at lines 233-236 and 292-341 — In \`\_worker\`, supervision starts with \`if root is not None:\` followed by \`os.setsid\(\)\` and \`group\_ready.set\(\)\`, while \`\_cleanup\_worker\` computes \`group = \(process.pid if group\_ready is not None and group\_ready.is\_set\(\) else None\)\` once before \`if process.is\_alive\(\): process.terminate\(\)\` and \`process.join\(...\)\`. If a short deadline expires during spawn initialization before \`group\_ready.set\(\)\`, \`group\` is frozen to \`None\`; if the worker enters \`os.setsid\(\)\`, sets \`group\_ready\`, and forks a descendant during the join window before \`process.kill\(\)\`, \`\_cleanup\_worker\` skips both \`os.killpg\(group, signal.SIGKILL\)\` and \`while \_group\_exists\(group\):\` prior to \`private.cleanup\(\)\`.
- gemini:preflight-where-and-kind-precedence — .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at lines 9 and 64 — Line 9 requires &quot;Preserve token encoding, refusal precedence and exact signed bounds.&quot; and line 64 requires &quot;Keep work exhaustion distinct from unsupported operands.&quot;
- gemini:work-bound-integer-number-domain-split — .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at line 35 — Line 35 requires: &quot;Conservatively bound raw join, count helper and recursive work from input cardinalities and finite domains before launch. Report the proved upper bound as intermediate\_rows and refuse unproved bounds.&quot;
## Prioritized Fix Plan
1. **Unsupported filters under high work** — Use the same capability rules as the renderer before estimating work and exercise both refusal paths. \(supporters: gemini\)
   - .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md at lines 9 and 64 — Line 9 requires &quot;Preserve token encoding, refusal precedence and exact signed bounds.&quot; and line 64 requires &quot;Keep work exhaustion distinct from unsupported operands.&quot;
## Response Completeness
- codex: 3 concerns, response read complete.
- qwen: 0 concerns, response read complete.
- gemini: 4 concerns, response read complete.
- glm: 4 concerns, response read complete.
- codex reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- codex reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md.
- codex reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md.
- codex: 3 of 3 concerns anchor a verbatim quotation in the artifact bytes.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md.
- qwen reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md.
- gemini reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- gemini reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md.
- gemini reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md.
- gemini: 4 of 4 concerns anchor a verbatim quotation in the artifact bytes.
- glm reported reading .gnd-planning/milestones/souffle-derivations/notes/souffle-derivations-plan.md.
- glm reported reading .gnd-planning/milestones/souffle-derivations/evidence/close/results-r9.md.
- glm reported reading .gnd-planning/milestones/souffle-derivations/notes/close-delta-r8.md.
- glm: 1 of 4 concerns anchor a verbatim quotation in the artifact bytes.
  - unanchored: glm-r9-private-dir-retention, glm-r9-forged-kind-tags, glm-r9-supervision-residuals
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
