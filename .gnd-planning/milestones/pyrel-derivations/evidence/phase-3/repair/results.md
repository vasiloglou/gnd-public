# PyRel repair candidate

**Qualification remains blocked.** Both drivers exited 1. The first small batch timed out. All four large batches exceeded the five-second total, including the first batch. Both scales retained 200 individual questions, with 168 matching Python, 30 unsupported aggregate questions and two resource refusals. No fallback supplied an answer.

| Asserted rows | First 15-head total (s) | Later paired runs | Later median PyRel total (s) | Later median Python total (s) | Misses including first |
|---:|---:|---:|---:|---:|---:|
| 6,200 | 5.287, timeout | 5 | 4.214 | 0.482 | 1 of 6 |
| 620,000 | 7.957 | 3 | 8.308 | 3.833 | 4 of 4 |

The small-run timeline shows 5.13 seconds between the first program build start and model creation, including runtime imports. The child emitted response_written 6.33 seconds after controller_launch. The outer request had already timed out. There were 174 worker response writes and 173 controller output reads. The caller refused the result. This is evidence of late child work. A future repair needs to supervise descendants and clean up temporary files when the parent times out. The timeline alone cannot establish a permanent leak.

On the large first batch, preparation took 3.777 seconds and evaluation including cleanup took 4.180 seconds. All three later batches returned correct answers but exceeded five seconds in total. The current preparation and execution costs preclude a general speed or deadline claim. No deadline adjustment, qualification waiver or further implementation turn was authorized. F1 and F2 remain open. The interim run used earlier source bytes and is excluded from these final figures.

## Changes against the fifth review

- F1 and F2. The driver measures the first comparable batch before coverage and retains end-to-end and evaluation times. The five-second qualification includes preparation. A public evaluation can complete successfully yet miss that overall target. The first trial of the earlier revision also timed out on the small scale. Its first large batch took 5.64 seconds including 3.05 seconds of preparation. No sample was substituted for those misses.
- F3. The native count test uses three proof paths, two sample identifiers and a single shared operand value. Both private and public queries exercise a count-two filter. This specific grouped count does not establish support for the entire aggregate corpus.
- F4 and F5. Operator and recursion checks run before dispatch. Two early tests built invalid source documents and were replaced with legal, unsupported requests. Reversed and renamed linear closures that initially refused now pass. The driver records process attempts, returns, input reads and successful answers separately. Structural estimates are labeled separately. The first module invocation of the interim benchmark failed before measurement due to the corpus import. The documented script invocation ran, and the final import test covers both forms.
- F6. The counted query inventory now covers the new term and recursive accesses. The identical lint exception is recorded below.

The capability matches with conformance reporting and inheritance validation concern report construction and assurance records. Neither can replace typed projection compilation or the isolated worker protocol. No shared engine registration changed.

## Verification and remaining decisions

The [verification record](verification.json) binds the candidate `97224f2ded2fdd8bdc3cd964d6a74719433ac8ed`, the focused tests before and after each edit, and the final checks. The labels red and green identify test stages. The actual outcomes include intermediate failures. The owner approved three measured work turns and one qualification. All four completed. The supervisor regenerated the component and RF6 inventories, including exact occurrence counts. The prior inventory and query ceilings remain in force.

The [small](small.json) and [large](large.json) ledgers use the fixed 200-question generator on beast-3. Other jobs ran concurrently, so timing comparisons apply to these runs only. The launcher checked all tracked src and tools files before the runs and after each scale and compared them with the local source. The ledgers use $RUN and $RUNTIME for private directory prefixes when present. The verification record retains the raw and normalized digests. The scale commands use the isolated project interpreter with the candidate source first on the import path.

The [repair gate](../../../notes/phase-3-gate.md) permits the byte-identical pre-existing Ruff output only. The 116 findings reproduced with SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The strict component checks passed. The optional project rules check exited 2 because dev/components/rules.json is absent. It did not run. Manual staged checks passed for the candidate.

The [fifth panel](../../../notes/reviews/close-r5/FINDINGS.md) reviewed earlier code. Independent review of this diff and four valid reviews of the updated close evidence remain pending. This note records a local candidate only. Backend admission, integration and closure of #443 remain outside this decision.
