# Panel Review
## Summary
Codex and Qwen approved. Kimi found C1 through C4 supported and requested clearer presentation of cumulative process memory. Three valid responses meet the runtime threshold. The project normally requires four. Claude and GLM failed during startup and Gemini exited nonzero.
## MVP Triage
**0 of 1 retained concerns are blocking** (1 hardening, 0 completeness).
No blocking concern was reported. Every retained concern leaves the reviewed work demonstrably doing what it claims, so the next instrument is implementation rather than another round.
## Agreed Concerns
None.
## Divergent Views
- kimi:PD-CLOSE-01 — .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md at Latency and memory, lines 31-42 — The section states verbatim: &quot;RSS is the cumulative high-water mark of the timing process at sampling, in MiB. It includes earlier arms and excludes the later reference workers.&quot; Yet the per-arm table reports &quot;Peak RSS observed, MiB&quot; as 86.6 on all four small rows and 1926.8 on all four large rows \(lines 35-42\). In the cited raw evidence \(large.json samples\[0..3\]\), repetition 0 runs cold first, and cold alone had already reached 2020442112 bytes \(1926.8 MiB\) before combined or either prepared arm ran; because ru\_maxrss is monotonic, the later three rows inherit cold&\#x27;s watermark rather than observing their own peak. In small.json the watermark rises from 89030656 \(cold\) to 90669056 \(combined\) to 90750976 \(prepared\_singles\) and then stays flat. close-delta.md line 40 explicitly asks reviewers to check &quot;the meaning of the memory measurements&quot;. Discriminating legal input: run the same frozen 620,000-row 20-question workload with arm order rotated so prepared\_batch runs first in repetition 0 \(or sample each arm in a fresh single process\). prepared\_batch loads one 31.7 MB population and only reachable base relations, so its own process peak is far below 1926.8 MiB, yet the current cumulative per-arm column still prints 1926.8 MiB whenever cold ran earlier.
## Prioritized Fix Plan
1. **Separate cumulative memory from per-arm latency** — Show the process high-water mark once per corpus and identify the first observation of the maximum. Leave per-arm memory unclaimed. \(supporters: kimi\)
   - .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md at Latency and memory, lines 31-42 — The section states verbatim: &quot;RSS is the cumulative high-water mark of the timing process at sampling, in MiB. It includes earlier arms and excludes the later reference workers.&quot; Yet the per-arm table reports &quot;Peak RSS observed, MiB&quot; as 86.6 on all four small rows and 1926.8 on all four large rows \(lines 35-42\). In the cited raw evidence \(large.json samples\[0..3\]\), repetition 0 runs cold first, and cold alone had already reached 2020442112 bytes \(1926.8 MiB\) before combined or either prepared arm ran; because ru\_maxrss is monotonic, the later three rows inherit cold&\#x27;s watermark rather than observing their own peak. In small.json the watermark rises from 89030656 \(cold\) to 90669056 \(combined\) to 90750976 \(prepared\_singles\) and then stays flat. close-delta.md line 40 explicitly asks reviewers to check &quot;the meaning of the memory measurements&quot;. Discriminating legal input: run the same frozen 620,000-row 20-question workload with arm order rotated so prepared\_batch runs first in repetition 0 \(or sample each arm in a fresh single process\). prepared\_batch loads one 31.7 MB population and only reachable base relations, so its own process peak is far below 1926.8 MiB, yet the current cumulative per-arm column still prints 1926.8 MiB whenever cold ran earlier.
## Response Completeness
- codex: 0 concerns, response read complete.
- qwen: 0 concerns, response read complete.
- kimi: 1 concerns retained, 1 dropped, 0 preamble and 0 trailing lines ignored, 2 declared.
  - position 3 \(2525 bytes\): line is not a JSON object
- codex reported reading .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md.
- codex reported reading .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md.
- codex reported reading .gnd-planning/milestones/prepared-derivations/notes/close-delta.md.
- qwen reported reading .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md.
- qwen reported reading .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md.
- qwen reported reading .gnd-planning/milestones/prepared-derivations/notes/close-delta.md.
- kimi reported reading .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md.
- kimi reported reading .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md.
- kimi reported reading .gnd-planning/milestones/prepared-derivations/notes/close-delta.md.
- kimi: 1 of 1 concerns anchor a verbatim quotation in the artifact bytes.
## Advisory Boundary
This panel is advisory only; no changes were applied to reviewed artifacts.
Qwen was handed the complete digest-checked artifact bytes in its prompt. The other reviewers were given artifact paths and digests and read the files themselves. For those reference-delivered seats, this run establishes what was offered and that the files did not change while it ran; it does not establish what each reviewer read. Cited evidence is evidence of engagement, never of complete reading.
