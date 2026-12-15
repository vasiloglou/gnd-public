# Phase 3 · GLM dispositions

The [inspection](review.md) covers the [packet](brief.json) for patch
`9f6eb2148f169aee484c6fae8dc2b554d78602f5e5c54d6b667af39afe0c5b27`.
One valid pass, no blocking findings, no revision or second round.
Execution and corroboration are local.

1. Reproduced ENOSPC after ten bytes on an exclusive staging write. Exit
   74 preserved each original file and left one partial temporary sibling.
   Retain the identity guard. Filesystem maintenance owns safe collection
   and secondary cleanup diagnostics before the next staging change.
2. The cleanup race test exercises publication followed by a changed
   backup. Exit 74 permits retry or restoration. Exit 3 on a different
   backup protects the owner's bytes. Improve the distinction in future
   maintenance of recovery diagnostics.
3. Keep a common restoration message for unverifiable state. The chained
   cause retains detail. No required action depends on that distinction.
4. The finder draws active members from the composed fact types. Include
   provenance carries a logical origin and local declarations use root.
   The mixed and pinned tests exercise these invariants. No valid input
   producing a missing member was identified.
5. The existing cross-include refusal and
   `test_d3_keeps_and_rejections_alone_need_a_reviewed_file_first` run in G1.
6. `test_p3_grow_again_after_rejection` uses the real from-reply, preview
   and apply calls in tests/support/oq_run.py. G1 passed.
7. The phase record supplies the measured timings and follow-up.
8. Interrupted checkpoint two after writing the log. On resumption,
   changed the log to owner bytes immediately after the reviewed write.
   Exit 74 preserved that edit and the original root and left the reviewed
   bytes equal to their pre-retry value.
