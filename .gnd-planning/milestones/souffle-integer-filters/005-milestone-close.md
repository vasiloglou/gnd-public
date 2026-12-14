---
milestone: souffle-integer-filters
station: milestone-close
skill: dvtm:process-milestone
scope: milestone-close
date: '2026-12-13'
gates:
  - command: gnd validate model.orm.yaml
    exit: 0
    output: 'OK: model.orm.yaml is a valid GND ORM model'
    note: duration
  - command: gnd export souffle model.orm.yaml base.pop.json --raw --out bundle --json
    exit: 0
    output: '{"version": 1, "kind": "souffle-export-result", "exit_code": 0, "status": "exported", "reason": null, "assurance": "none", "counts": {"fact_types": 2, "clauses": 1, "input_rows": 2, "encoded_cells": 6, "emission_visits": 100}}'
    note: duration
  - command: gnd export souffle-verify bundle --json
    exit: 0
    output: '{"version": 1, "kind": "souffle-export-result", "exit_code": 0, "status": "verified", "reason": null, "assurance": "none", "counts": {"fact_types": 2, "clauses": 1, "input_rows": 2, "encoded_cells": 6, "emission_visits": 100}}'
    note: duration
  - command: gnd export souffle-run bundle --executable souffle --raw --json
    exit: 0
    output: '{"item_is_long": [[{"primitive": "String", "value": "a"}]]}'
    note: duration, extensions field only
  - command: gnd validate model.orm.yaml
    exit: 0
    output: 'OK: model.orm.yaml is a valid GND ORM model'
    note: order
  - command: gnd export souffle model.orm.yaml base.pop.json --raw --out bundle --json
    exit: 0
    output: '{"version": 1, "kind": "souffle-export-result", "exit_code": 0, "status": "exported", "reason": null, "assurance": "none", "counts": {"fact_types": 2, "clauses": 1, "input_rows": 2, "encoded_cells": 6, "emission_visits": 50}}'
    note: order
  - command: gnd export souffle-verify bundle --json
    exit: 0
    output: '{"version": 1, "kind": "souffle-export-result", "exit_code": 0, "status": "verified", "reason": null, "assurance": "none", "counts": {"fact_types": 2, "clauses": 1, "input_rows": 2, "encoded_cells": 6, "emission_visits": 50}}'
    note: order
  - command: gnd export souffle-run bundle --executable souffle --raw --json
    exit: 0
    output: '{"item_is_long": [[{"primitive": "String", "value": "a"}], [{"primitive": "String", "value": "b"}]]}'
    note: order, extensions field only
  - command: uv run pytest -q tests/test_souffle_integer_filters.py tests/test_public_souffle_input_contract.py tests/test_public_souffle_successors.py tests/test_guarded_membership.py::test_finite_exporters_refuse_guarded_membership_explicitly tests/test_guarded_disjunction.py::test_unsupported_exports_refuse_disjunction_by_name --tb=short
    exit: 0
    output: 37 passed, 59 deselected in 4.02s
  - command: uv run pytest -q -m derivation_oracle tests/test_souffle_integer_filters.py --tb=short
    exit: 0
    output: 59 passed, 22 deselected in 6.55s
  - command: uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit: 1
    output: 1 failed, 936 passed, 2 deselected in 541.06s (0:09:01)
    note: Reference closure encountered a link while its close ruling was still being drafted.
  - command: uv run pytest -q tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short
    exit: 0
    output: 1 passed in 21.15s
    note: Rerun once the ruling target was present.
  - command: PYTHONPATH="$scratch/src" uv run python .gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal_order.py --original-src "$scratch/src"
    exit: 0
    output: 20 refusal checks passed with empty file sets
    note: git archive of src/gnd from 91edba82, as in refusal-order.md
  - command: uv run python .gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal_order.py
    exit: 0
    output: 20 refusal checks passed with empty file sets
  - command: uv run ruff check .gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal_order.py
    exit: 0
    output: All checks passed!
  - command: uv run ruff check
    exit: 1
    output: Found 116 errors.
  - command: uv run ruff check --output-format concise
    exit: 1
    output: Found 116 errors.
    note: Byte-identical to the owner's accepted baseline.
  - command: <plugin>/bin/dvt-python scripts/components_index.py changed --base main --strict
    exit: 0
    output: 'changed against origin/main (69abaff): 158 file(s) differ; 0 to fix, 0 warning(s), 0 to reread'
    note: After recording the panel and before writing the ruling.
  - command: <plugin>/bin/dvt-python <plugin>/skills/process-milestone-phase/scripts/review_tool.py status .gnd-planning/milestones/souffle-integer-filters/notes/reviews
    exit: 1
    output: "unreviewed: docs/guides/exports.md (changed since .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1 read 0a3a2af9ca31)\nunreviewed: docs/runtimes/souffle.md (changed since .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1 read 780b8119c5f7)\nunreviewed: src/gnd/export/souffle_integer.py (changed since .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF1-r4 read 550840ea4da9)\nunreviewed: tests/test_souffle_integer_filters.py (changed since .gnd-planning/milestones/souffle-integer-filters/notes/reviews/phase-SF2-r1 read 0750108ad780)"
  - command: uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/request.json --out .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/run --reviewer-timeout 600 --overall-timeout 900
    exit: 0
    output: '{"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.2","outcome":"quorum-established","quorum_met":true,"request_kind":"spec-results-delta","request_sha256":"e6aeadd7d22f28a8c5663663ff278525e95ad25dc6feb07aee49bdc2f086e45c","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"success"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"success"}],"run_directory":".gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/run","run_sha256":"b54e6935bc3d023708847bc33a356acdda40eb7f6d71497e02b1b8ba775660c6","schema_version":1,"successful_reviewer_ids":["claude","codex","qwen","kimi","glm"],"tool":"gnd"}'
  - command: uv run gnd review finalize .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/run .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/synthesis.json --out .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/PANEL-REVIEW.md
    exit: 0
    output: '{"advisory":true,"agreed_concern_count":3,"command":"review finalize","divergent_concern_count":2,"gnd_version":"0.7.2","outcome":"quorum-established","prioritized_fix_count":5,"quorum_met":true,"report_path":".gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/PANEL-REVIEW.md","required_successes":3,"run_sha256":"b54e6935bc3d023708847bc33a356acdda40eb7f6d71497e02b1b8ba775660c6","schema_version":1,"successful_reviewer_ids":["claude","codex","qwen","kimi","glm"],"synthesis_sha256":"bd6d11fda08175cf5e9d0301162511a07f8ef37a7200afd0fc71d6ee9d968158","tool":"gnd"}'
  - command: <plugin>/bin/dvt-python <plugin>/skills/commit-checks/scripts/check.py --root . --staged
    exit: 0
    output: component index exited 0
    note: Recorded staged check for the panel evidence in 88d72a38.
  - command: 'ruling: delegated (auto=true) approved .gnd-planning/milestones/souffle-integer-filters/notes/close-ruling.md sha256 f0092b14a6105372623ba7f0296dd283f22ef7a01764051dbcd08de42081f7d4'
    exit: n/a -- ruling
    output: "2026-12-13. Delegated approval (auto=true) under the owner's process-milestone request for souffle-integer-filters and the confirmations in notes/auto-intake.md. Accept SF1 and SF2 for local milestone close with the five decisions below. Keep PR #432 in draft. No merge, release or certification."
evidence:
  - path: .devtools/ontology-policy.json
    sha256: 3a1079abff74559414632ae443afbd6d873b6276612ad7d4d6bc5467537ea4d2
  - path: .gnd-planning/milestones/souffle-integer-filters/001-plan.md
    sha256: 148d155e94861b816575411aad4d2cef051cec19518079fb25fc87bdf4162ca7
  - path: .gnd-planning/milestones/souffle-integer-filters/002-phase-SF1.md
    sha256: 26f89e6ecb4a5131a3d9e03bba5e2a5cdffb8c0d43ddd508a422b3e7d4739103
  - path: .gnd-planning/milestones/souffle-integer-filters/003-phase-SF2.md
    sha256: ac288c4e727a8d3d1f04d2ab66311a3970e2dcad8b1fc5d0386a518d21c2f5ff
  - path: .gnd-planning/milestones/souffle-integer-filters/004-panel.md
    sha256: 62c18b117643231a184ea8b134c2998933e63ab2569b4d973c4d20bb1467f1f4
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal-order.md
    sha256: 53f23dd535d0edfe0ea8b4d68695d7f54ad6d5a95d34e1874f9fb47d713afe4d
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal_order.py
    sha256: 04b93d928cf545c762688797ddcac77ce2707218ad3046d916d753fc80ea6f5d
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/PANEL-REVIEW.md
    sha256: d91d1ea3826ae755715257cf345ba2f6c8684f787265c3af2564ecd005484fdd
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/request.json
    sha256: 879b83f4098ccfed5d96663440064292ac911ce46f3c7bf6dd299b27ac78e1b2
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/run/run.json
    sha256: b54e6935bc3d023708847bc33a356acdda40eb7f6d71497e02b1b8ba775660c6
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/close-r1/synthesis.json
    sha256: c597ad029f8e8e46d1d657c3fdf3789efeacb6ee64008bdbadae94eaacab50d4
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/plan-r1/PANEL-REVIEW.md
    sha256: 9baae1d4e897d2a1b76278a245c5879afb5ed7b8e894527c1da5d957d7dfaeac
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/lint-baseline.txt
    sha256: 9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf1/verification-89e09907.md
    sha256: 8421cbb27398f7e4bc995e5827a372e4adaa15f2142d46fc0733f15496b6055b
  - path: .gnd-planning/milestones/souffle-integer-filters/evidence/sf2/verification-b1a2baec.md
    sha256: d458ba7d404c229471856a23f8f8c12ea27769d753954c7521e75d5a9da1d9f8
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/auto-intake.md
    sha256: ae96067a519bfc68745dd997427ab578636ac852abfa2c314bacbe7d42b94899
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/close-ruling.md
    sha256: f0092b14a6105372623ba7f0296dd283f22ef7a01764051dbcd08de42081f7d4
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF1-spec.md
    sha256: b41599493b8052ae54c931c4c8b23277948bbd4e25029bed93869a25197ab0bb
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-approval.md
    sha256: 0b968867d7434b1293b96af3ce4a42d051a9ae228b3c5d7530d8586e05ebfa63
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/phase-SF2-spec.md
    sha256: b94d01d826d455423e680a3057bff89e7b370e7b3a2feb48351a93a16c8f03ef
  - path: .gnd-planning/milestones/souffle-integer-filters/notes/souffle-integer-filters-plan.md
    sha256: 1ce76663f671e92af829f95f3c25246619f1d295f1ce8772b06ea92c52b17456
  - path: docs/guides/exports.md
    sha256: 4cefcd8c432c076c18928e8183936082a112e4081d7097f75143be73e2ba5b82
  - path: docs/runtimes/souffle.md
    sha256: a61f1144f6604b2e98fe206ec12f6625f4a15c517cce5a29c910ad0b515fea94
  - path: src/gnd/export/souffle.py
    sha256: c4d1726c4426850c77761c8aa1c26ffc4c86a275ee800bae2aa8aa049db3eaa4
  - path: src/gnd/export/souffle_integer.py
    sha256: 39c9509605e9c918a495cd49e7b5acf05654e079d91a87e41006ba2339f83fe5
  - path: src/gnd/export/souffle_runtime.py
    sha256: 8de395ceab954255ed915a2bb1361171fd0eb95d50eca1d5d96d6c7ee315a1f0
  - path: src/gnd/skills/gnd-export/references/export-contract.md
    sha256: 1b335ea9014bf0d7a5d062dcf609e2cab5ae0f7eb270f3d8d0eea106056051c6
  - path: tests/fixtures/souffle_integer/base.pop.json
    sha256: 74541fe00c51ba26aa199bcc63f3b2ae12f1c2ecd1f098fa0f9f7a4019e3b969
  - path: tests/fixtures/souffle_integer/model.orm.yaml
    sha256: 7cadd984bdaa8cc04023dd3ce3ccdbf99270cc321453fb52e98f6a7c6e7c2c12
  - path: tests/test_souffle_integer_filters.py
    sha256: 0ca3018913705a7a1192b5a7906f54009518d7587ca093e24fac8b2315870757
---

# Soufflé Integer filters · Local milestone close

Both planned phases are complete for [issue 417](https://github.com/vasiloglou/gnd-public/issues/417).
The issue's duration predicate returned only `a`. Its plain comparison
returned `a` and `b`. The [delegated ruling](notes/close-ruling.md)
accepts the limits below for [draft PR #432](https://github.com/vasiloglou/gnd-public/pull/432).

[Plan gate](001-plan.md) · [Compiler and offline checks](002-phase-SF1.md) ·
[Native parity and documentation](003-phase-SF2.md) ·
[Independent close panel](004-panel.md) · [Close decision](notes/close-ruling.md)

## Gate output (verbatim)

    37 passed, 59 deselected in 4.02s
    59 passed, 22 deselected in 6.55s
    1 failed, 936 passed, 2 deselected in 541.06s (0:09:01)
    1 passed in 21.15s
    20 refusal checks passed with empty file sets
    20 refusal checks passed with empty file sets
    Found 116 errors.

The front matter records the commands, exits and result lines. The two
CLI runs used separate empty directories with the [issue population](../../../tests/fixtures/souffle_integer/base.pop.json).
The first used the [original fixture](../../../tests/fixtures/souffle_integer/model.orm.yaml).
The second replaced only the predicate with `$b >= $a`. The run entries
retain the extensions field only. The native executable matched
[the SF2 digest](evidence/sf2/verification-b1a2baec.md#native-checks).

The focused and native runs used `8edf9477`. The guard list began on that
revision, after the last SF2 edits. During the run the panel evidence and
close control were added. The reference check reached the link to
`notes/close-ruling.md` before the target existed. It was rerun after
the target was written. All 937 selected checks now have passing results across the run and retry.
The product, test suite and public documentation are unchanged since
`b1a2baec`. The first SF2 guard run began before those final edits.

## Independent review and separate ruling

The full panel reviewed the original plan, SF1 record and SF2 record.
Five of six reviewers returned complete responses and recommended revision.
Gemini exited 1. The [validated synthesis](evidence/close-r1/PANEL-REVIEW.md)
reports 9 hardening and 4 completeness concerns, none blocking. It provides
an advisory assessment. The sweep below covers all five recommendations.

> 2026-12-13. Delegated approval (auto=true) under the owner's process-milestone request for souffle-integer-filters and the confirmations in notes/auto-intake.md. Accept SF1 and SF2 for local milestone close with the five decisions below. Keep PR #432 in draft. No merge, release or certification.

The [delegated scope and five decisions](notes/close-ruling.md) bind
the prior records, post-review changes and refusal control by digest.
The original [plan](notes/souffle-integer-filters-plan.md) and
[SF1 spec](notes/phase-SF1-spec.md) still match gate 001. The
[SF2 spec](notes/phase-SF2-spec.md) matches its [ruling](notes/phase-SF2-approval.md).

## Exit criteria

| Requirement | Evidence and result |
|---|---|
| Issue 417 | The two-row reproduction exports, verifies and runs. Elapsed time of at least 3000 ms returns only a. Comparing end with start returns a and b. The order control also excludes a reversed span. |
| Exact computations | SF2 T1–T3 used Soufflé 2.5, 64-bit, on macOS. Six operators and four functions ran on two populations. Every public derived head, row and primitive matched the exact evaluator, including empty and fixed-input cases. No unavailable head was accepted. Counts, recursion, joins and negation have separate controls. |
| Refusals and compatibility | A failed proof of signed bounds returns exit 2 when reached. Exceeding compilation work refuses at 4. All 36 files in four legacy bundles matched. The rehashed program substitution failed at 3. A filtered witness fails at 2, even through a dependency. An unrelated positive proof replayed at 0. |
| Public guidance | [The runnable example](../../../docs/runtimes/souffle.md#filter-spans-by-elapsed-time) shows the 3000 and 2999 ms boundary. The [guide](../../../docs/guides/exports.md) and [contract](../../../src/gnd/skills/gnd-export/references/export-contract.md) describe the fragment. Both tutorial selections and the rendered site passed. |
| Review and acceptance | [Plan gate](001-plan.md), [SF1](002-phase-SF1.md), [SF2](003-phase-SF2.md) and the [advisory close review](004-panel.md) are separate records. The ruling below applies to the named milestone only. |

## Open-questions sweep

| Source | Disposition |
|---|---|
| Plan §§0, 2, 10 and gate 001 · Integer terms and ranges | Closed by SF1 D1–D2 and SF2 T2. The four functions are `add`, `sub`, `neg` and `abs`. The inclusive range is −2⁶³ through 2⁶³−1 at every intermediate. Time and distance must already be modeled as Integer units. Date, Duration and approximate arithmetic stay outside the new filter fragment. |
| [Plan review](evidence/plan-r1/PANEL-REVIEW.md) · Count domains, width, helpers and old bundles | Closed by the column bounds, full nonnegative signed count interval and numeric decoding of validated tokens. No extra helper relation or public column was added. The separate filter support profile retains the manifest and token encoding. Older verifiers refuse it. |
| Plan review · Unreviewed linked spec, fixture identity and parity | The original panel covered the plan alone. Gate 001 and the SF2 ruling cover their own specification bytes. SF2 verifies the named issue and dispatch inputs with an independent evaluator, including composed rules. This does not extend the panel opinion to either spec. |
| Plan review and SF1 · Witness support, disclosure and tampering | Closed by SF1 admission and SF2 T4–T5. The CLI withholds extensions and executable identity by default. A raw bundle contains the source values. Verification reproduces the retained bytes. |
| SF1 · Native comparison, references, composition and documentation | Closed by T1–T6 in [SF2](003-phase-SF2.md), including both recursion and negation. |
| Issue 417 and both phase records · Membership | Retain exit 2, `membership-unsupported`. A future proposal for membership lowering belongs to the export maintainer. No expansion was approved here. |
| Issue 417 and both phase records · Skipping guarded constraints | Retain exit 2, `guarded-disjunction-unsupported`, for guarded `any_of`. The export maintainer owns any separate proposal for explicit constraint projection and disclosure. No silent omission or new switch. |
| Both phase records · Capture, review, ownership, hooks and lint | Accepted as limited evidence under the linked ruling. The repository owner retains responsibility for the source-scope inventory and ordinary hook installation beyond SF1 and SF2. No continuing waiver. |
| Close review 004, recommendation 1 · Changes after review | Accept the independent review gap for exactly the [four listed digests](notes/close-ruling.md#exact-review-boundary). The guard list, native cases and offline cases have been rechecked. No continuing exception. |
| Review 004, recommendation 2 · Competing refusals | Confirmed and accepted. [Twenty checks per revision](evidence/close-controls/refusal-order.md) pin which error is reached first. The work ceiling can precede an unsupported operand. |
| Review 004, recommendation 3 · Unresolved scope | Decisions on both related requests appear above. The export maintainer owns the deferred public reference wording at the next guide update. |
| Review 004, recommendation 4 · Test order | Accept the eleven reconstructed failures in [SF1](002-phase-SF1.md#measured-criteria) in place of evidence that a failing test commit preceded the compiler. The original commit contained both. |
| Review 004, recommendation 5 · Capture | Retain the gap. SF1 says “This establishes coverage for the recheck only. The earlier gap remains.” |

## Refuted premises and refactoring review

SF1 found that direct equality could create cyclic aliases and that
linear output length did not bound optimizer work. Its repairs compile
equality as two ordered comparisons and charge arithmetic expansion,
predicate interaction and recursive specialization. SF2 found that a
common input substitution could fool both calculation paths. It pinned
expected comparison rows independently. These repairs preserve the approved
Integer behavior. Neither phase requested a plan repair.

The close control refuted unchanged diagnostic precedence for overlapping
failures. Plan §2 said “Preserve existing refusal reasons outside this
change.” Decision 2 accepts a narrow exception for work exhaustion during
filter compilation. At 35 visits the two-row String equality returns exit 4.
At 36 it returns exit 2. An earlier costly operand can also exhaust the
default budget. Neither result produces files. Retain the reviewed plan
and its original digest. This ruling changes no numeric threshold.

Both phases executed refactors. SF1 shared the profile, write and byte
verification checks. SF2 reused public parity and reference
builders. Neither phase deferred a refactor.

## Assurance and review boundaries

- The owner's acceptance applies only to the 116 Ruff diagnostics with
  concise-output SHA-256 `9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987`.
  Ruff still exits 1. The same bytes were reproduced at both phase starts.
- Ownership remains unverified under the approved advisory policy because
  source scope and exclusions are missing. The owner granted Git hook
  exceptions to SF1 and SF2 only. The staged checks were run manually.
- The original SF1 implementation has a capture gap. Its measured recheck
  had 61 observations. SF2 had 107. The observer reported no unknown
  counters or trace issues for those completed turns. These counts do not
  supply the missing earlier observations.
- Each phase used one independent Claude reviewer. The SF1 review loop
  exceeded its convergence stop before resumption. The twelve SF1 and
  three SF2 findings have recorded repairs. Review status exits 1 because
  the compiler, guide, runtime tutorial and filter tests changed after
  their last independent readings. The close panel assessed the plan and
  records, with no claim of a fresh diff review on those four files.
- Conservative intervals can refuse safe correlated inputs and the work
  limit cannot guarantee a wall-clock bound. These results cover the
  tested platform and inputs. They confer no new constraint verdict or
  proof support. The full default suite belongs to the main push. No
  certification, merge, release or publication was performed.
