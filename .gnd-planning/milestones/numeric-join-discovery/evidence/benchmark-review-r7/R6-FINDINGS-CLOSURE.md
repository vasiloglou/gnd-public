# R7 review of four r6 findings

Claude, Codex and GLM independently judged all four findings closed in the written design. Codex and GLM approved r7. Claude requested revision for one additional recovery case. Three of six seats returned valid, complete reviews, meeting the quorum of three. [Finalized panel report](PANEL-REVIEW.md) · [Prior r6 findings](../benchmark-review-r6/R6-ASSESSMENT.md)

| R6 finding | Why r7 closes it |
|---|---|
| Freeze order | A registry receipt identifies the code, installable distribution, generator, oracle, grader and comparison rules before an independent custodian draws the cases. A later signature cannot legitimize an earlier draw. A post-draw repair requires a new freeze and disjoint draw. |
| Same-case installed command | NJ4 runs the frozen installed command on all 216 NJ3 fixtures, including the four refusals. It seals its own outputs and checks its rules against the identical replay facts. A command that drops a required fifth predictor fails on the wide case. Skipping the case withholds release. |
| Descriptive timing | The supervisor supplies evidence of normal completion or termination and enforces 30 seconds and 512 MiB across the process tree. Correct completions receive the same grade with missing or noisy descriptive telemetry. A stopped or unverified invocation is incomplete. Any independently confirmed mismatch remains on record. |
| Z3 timeout rule | Even repeated timeouts or memory stops go to NJ1 for diagnosis. Reopening NJ2 needs a named missing rule, concrete joined facts, baseline identity and result, expected support, independent valid and violating replay, and a reason a solver-free extension is insufficient. Opening an experiment and shipping a dependency require separate decisions. |

The plan specifies the gates, and the NJ1 spec gives the development cases. The r7 manifest, owner signoff, blind run and installed-command comparison remain pending. [Reviewed plan](../benchmark-review-r7-inputs/numeric-join-discovery-plan.md) · [Reviewed NJ1 context](../benchmark-review-r7-inputs/phase-NJ1-spec.md)

## One remaining recovery question

Suppose the frozen code reports no rule on a case where the oracle proves there is one. A second reservation on fresh cases could pass without exposing the same defect. R7 preserves the failed observation, but its release decision does not explicitly carry that known failure across reservations for the same code. Claude suggested binding the confirmed error to the frozen policy identity until a repair, new freeze and fresh draw. An external interruption with no confirmed error can follow the existing recovery procedure. The text could also say when a resource-limit stop permits recollection after diagnosis. This was one reviewer’s hardening finding, anchored to §9. [Review and cited repair](PANEL-REVIEW.md)

## Evidence

The plan and full NJ1 spec were supplied to all seats, including the zero-tool seat. The before/after plan digest and separate spec checks matched. Capability probes fail closed and the fixed model profiles were used. The reviewers ran in a disposable clone. GND verifies the reviewed bytes and does not enforce read-only CLI execution. Claude and GLM use different models through the same CLI. [Rubric](request.json) · [Provenance](provenance.json)

Qwen exceeded the reviewer deadline. Gemini returned no JSON object. Kimi’s response contained unread lines and failed validation. The three failed responses contributed no findings. All successful opinions were complete. The panel and finalization both exited 0. Finalization accounted for one individual concern, zero agreed concerns and one cited repair. [Sealed run](panel-run/run.json)
