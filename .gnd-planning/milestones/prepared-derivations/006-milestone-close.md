---
milestone: prepared-derivations
station: milestone-close
scope: milestone-close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
  - command: "python3 scripts/components_index.py changed --base b6e27ecb --strict"
    exit: 0
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
  - command: "uv run pytest -q tests/test_derivation_covers.py tests/test_derivation_rule.py tests/test_exact_numeric_aggregates_phase1.py tests/test_incremental_extensions_review.py tests/test_incremental_session_measurement.py tests/test_m3_extension_preparation.py tests/test_package_description.py tests/test_v61_phase2_api.py tests/test_v70_phase3_opaque.py tests/test_v70_phase3_redaction.py tests/test_v70_phase4_fixpoint.py tests/test_v70_phase4_runtime.py tests/test_prepared_derivations.py::test_raised_json_limit --tb=short"
    exit: 0
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/request.json --out .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 16
  - command: "uv run python tools/run_gnd_review_panel.py .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/request.json --out .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/panel-run --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "uv run gnd review finalize .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/panel-run .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/synthesis.json --out .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/PANEL-REVIEW.md"
    exit: 0
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/prepared-derivations/notes/close-ruling.md sha256 016990c106997d15d1d2264dc02b2d83bb1a84a389b60e102ae3f8f7fb45532d"
    exit: "n/a -- ruling"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Separate owner selection for historical or census claims
  reason: Focused checks cover the changed runtime and consumers.
evidence:
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/README.md
    sha256: 7180aa99a520bb7e41639b814f81cf091bfca9e1dcf79b5bf1ba8ae87ddde1fc
  - path: .gnd-planning/milestones/prepared-derivations/notes/auto-intake.md
    sha256: 5b0a3d62a20f5b2f3fd0682963447b796b8e72c1cdeb638c5c1dacf7d72f68ce
  - path: .gnd-planning/milestones/prepared-derivations/001-plan-gate.md
    sha256: bce5adbd3fab057ee2d10260bb414c30ca6047e9852708ecf0d81155fcf2e02c
  - path: .gnd-planning/milestones/prepared-derivations/002-phase-1.md
    sha256: 9db52fa7b146c583db66d65c55ce2ccd23b6f8bb595c1e0b710669c9ace40d7d
  - path: .gnd-planning/milestones/prepared-derivations/003-phase-2.md
    sha256: ef7c5713ea8e9ed61a04a8bed75f683f7248cf552ac50057eadec710d51d8470
  - path: .gnd-planning/milestones/prepared-derivations/004-phase-3.md
    sha256: c4d28a3827a1fbafec65b42ee52d14ff540b1bff231dcac546ee407ae56f0133
  - path: .gnd-planning/milestones/prepared-derivations/005-phase-4.md
    sha256: b2245ceb477cff3610620637c47af281d69ff0a8ac31fd64248894d530c4803c
  - path: .gnd-planning/milestones/prepared-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/additional.txt
    sha256: a86adb938307628d3067f4318afe640f459c9d2465b05c9371ecd353f0d48adb
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/affected.txt
    sha256: 788379ae2c2e53d30d750658727adbf8be8ce2bdb9834af64e0ecb1af30e9db6
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/base.txt
    sha256: 1a19ab3891b0c250c777bd1572929f989c4775ca85a07419c322facc5b51e5eb
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/catalog.txt
    sha256: f3114b85c4d25ac8a8fdb4cee2e56c1bac9d923bde74d475cb8df07efcbcd3c1
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/consumers.txt
    sha256: 15ec3a40bd84f22b3762098281b61ee18545ff8b5628f4db72cb7d5f7f17104a
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/direct.txt
    sha256: 81d203501fa922162de832ea309b5a604f1c64146ee0f50fc18df7b08756b732
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/guards.txt
    sha256: 098d36fc15bd11adc5f0a39b0144e4520a5ca0dedb0e6b96b877424a1f339e35
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/memory.md
    sha256: 87ec150de3cc98b1c84e7ee7f3c26fab1a6b594e09b917afabc0e0d3cbccc5ce
  - path: .gnd-planning/milestones/prepared-derivations/evidence/close/verification.json
    sha256: 2ada79de0bb41b4834db34c14f0c145a03edafb68d49d70ff5544a2e932faa93
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md
    sha256: 684cccd3ee110ba27f4724c1fc9d3e578ad18b8a1c8c1558c89a5cf81647ad9e
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/small.json
    sha256: 9f1412ca6a46d098e15a4a7cae50b4c84811d26c4b2fb27a7546b59a95bd9a4a
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/large.json
    sha256: 2d1f506f18c02ad7ae6b4914321591bc845abd9ceee1c1be58facd5c6804c087
  - path: tools/measure_prepared_derivations.py
    sha256: 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34
  - path: .gnd-planning/milestones/prepared-derivations/notes/close-delta.md
    sha256: 693dab66383ec3a8b25a04f1552846fc7175a3777962de2ac40943569429de66
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/BRIEF.md
    sha256: eb35a98da5292d7f018e9532da4c7b6fb20d2fe2d5ab7de04f4e689b4048fd02
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/FINDINGS.md
    sha256: 21f91f35835d0741ea0cb5e29af3e93812dacb4b867eeae45d551187a1695972
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/brief.json
    sha256: 0640bc9704cdb02bf432169c2bdd720ec8cbb06a961e6411ac32e6f0be6025f4
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/request.json
    sha256: 2ad572c41ae00b17b2ff52467b23c2fe363e75fe96be03b503d462385c46effe
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/responses/codex.json
    sha256: e260f371b5a2bddfbfc343e5ceaa51f0da38fd7690e27357fff13aaa54a1eff5
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/responses/qwen.json
    sha256: 4c274381ae2b368c4ed97a62a0f0544e38044745340507df1ac0270b3026938e
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/run-manifest.json
    sha256: daa39d4a7d1dc1955c9554aaf877742035cf34ee930a76a9c26d0ae64a9f20e1
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/BRIEF.md
    sha256: e8838c5b15073dcf8a07496ae4b9c8045c0c29e70777bbd11e5f5958cff1da66
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/FINDINGS.md
    sha256: d9bfa90eebbad8c1279de1630b63ac374c6750bb6e091d3536147dd4fa722c4e
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/PANEL-REVIEW.md
    sha256: 29d12cf2058f55b3cf4823493b531dc9f5c59debe29c14531a0dfcbb9856d479
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/brief.json
    sha256: d02dac153a5f3de6cb460dd3af450cbf0b0a1a227d8a4536d5a296fe41bb19cb
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/request.json
    sha256: 88f944194e5699a4613d4a894bd08692eff1d233c7c5fd48039d3f8f1b75ceb6
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/responses/codex.json
    sha256: 085635f7ad25e22ad6a72ab2b3405a863caf88fb12ffa2b43b9f87558a134164
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/responses/kimi.json
    sha256: 5820e7675f39ac0743b5fc63bf25ff73b1a5a8f1d44d955d9d8accb3ee2f6928
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/responses/qwen.json
    sha256: 3bcfcccf52425630d78b7f7e6541f807e0530fd8ac6ce03c0d3696d0e5cde2ed
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/run-manifest.json
    sha256: 7d64aeb4b0ac75fb610a302ac4efdb8a2be066347435cdc56d5d15923e256302
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/synthesis.json
    sha256: e5e2b1fea07f7d9b0fe2af3fbb50bcda6694a39996f1dd36328fe87a1eeffd9c
  - path: .gnd-planning/milestones/prepared-derivations/notes/close-sweep.md
    sha256: 46054a8cb93dca03eab688a7e7093ebd2e616692fcd371c11640d51c91a2f11d
  - path: .gnd-planning/milestones/prepared-derivations/notes/close-ruling.md
    sha256: 016990c106997d15d1d2264dc02b2d83bb1a84a389b60e102ae3f8f7fb45532d
  - path: .gnd-planning/milestones/prepared-derivations/notes/index.md
    sha256: 29a965ef042f5ee7c93c0f50b05a54b92905b3d17130e3a62710b71095a27217
---

# Prepared Python derivations · local close

2026-12-15 · Delegated (auto=true) approved. Accept C1 through C4 for the local prepared-derivations milestone on codex/prepared-derivations. The owner requested automatic processing for this milestone in the current conversation. The [intake](notes/auto-intake.md) records the scope. This ruling grants no publication or merge authority.

## Criteria and evidence

The [plan decision](001-plan-gate.md) binds revision 2 at 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e. The [record index](notes/index.md) links the retained history. Integrated verification ran at 0c7e9c03b23ae2bd9b6978d23b4a9dcd42034469. Only close evidence and decisions followed.

- [C1](002-phase-1.md) retains the 10 MiB default, permits an explicit allowance through 256 MiB and demonstrates refusal, exact-limit success and renewed default refusal at 10485761 bytes.
- [C2](003-phase-2.md) demonstrates one private model and population load, structural validation, marker verification and base construction across 100 requests. Disclosure is resolved per request.
- [C3](004-phase-3.md) preserves global dispatch, selects the dependency union and visits the shared diamond prerequisite once. Dropping an alternative edge loses a required answer.
- [C4](005-phase-4.md) demonstrates agreement for 200 questions at each scale. The [benchmark](evidence/phase-4/comparison.md) includes preparation and teardown. Its [memory clarification](evidence/close/memory.md) gives one peak for each process. All nine empty answers occur outside the timed set. Recalculation from all 32 raw samples confirms matching timed digests, 241 rows per sample, stage medians, p95 and process high-water values. Timing used one process. The four reference workers ran afterwards.

## Review and decision

The owner expressly allowed three valid responses for this close only and required clarification of process memory. The second full panel produced two complete approvals from Codex and Qwen and a partial revision request from Kimi. GND retained one hardening concern and dropped one malformed concern line. The memory clarification at 0ec3efcb reports one cumulative process peak per scale, 86.6 and 1926.8 MiB. The large run reached its peak by the first sample. No method-specific memory comparison is supported. The project’s four-reviewer rule remains unchanged for other work.

The [first attempt](notes/reviews/close-r1/FINDINGS.md) produced two valid responses and exit 16. The owner authorized a second full panel on the same evidence. Only the output-format reminder was added. The [report](notes/reviews/close-r2/PANEL-REVIEW.md) and [ledger](notes/reviews/close-r2/FINDINGS.md) cover the bound plan, comparison and delta. The [ruling](notes/close-ruling.md) is separate. The maintained GND full panel attempted six seats on five executables. GND requires three valid responses. The owner waived the higher project threshold for this close only. The xhigh request applies where supported. Artifact digests were unchanged. Vendor controls do not guarantee read-only execution.

Kimi reviewed the first three phase diffs. Its phase 4 attempt timed out. The owner selected GLM-5.4 through Z.AI for one additional phase 4 review. The phase opinions predate repairs. The shared status helper confirmed the four completed phase rounds after temporary decompression of their packets. Each maintained GND panel attempt has its own manifest. No shared coordinator or installed native attestation is claimed.

## Open-questions sweep

| Raised by | Question | Disposition |
|---|---|---|
| 001 and plan §9 | Which workloads fit one validated model and what speed did they achieve? | Closed by 005. The models share asserted types, stable identifiers and compatible coverage. The fixed batch took 0.0570 and 3.1160 seconds at the two scales, respectively, compared with 0.5922 and 51.7966 seconds for repeated loading. |
| 002 | Does preparation preserve the per-call allowance and bind the marker to the loaded model? | Closed by 003. Marker validation and the typed base run once per open. The replacement files affect only a fresh open. The explicit population limit leaves the model cap in place. |
| 003 · C3-opaque | Does an opaque claimed row affect its dependents? | Closed by 004. Capture sources before removing claims. The active result is withheld and the eligible sibling is complete. |
| 003 · cost-fixtures | Can a future change reuse the inventory work? | Closed here. The counted AST inventory needed 65 fixture lines against a 20-line estimate. Reuse the phase 2 delta computation and schema, estimate by changed expressions, and retain exact counts without copying the baseline or adding query exemptions. |
| 004 | Are all 200 answers compared independently of timing? | Closed by 005. Five paths agree at each scale. The timed cohort has the frozen 20 questions. |
| 005 | What explains the timing and what does it establish? | Closed here. The comparison combines setup reuse with input selection. The full batch needs all 22 derived heads in its model and skips 63 unused asserted tables. Phase 3 tests rule pruning separately. Prepared singles took 2.7683 seconds on that input. The comparison gives no estimate for incompatible schemas, the original reporter’s workload or a different engine. |

## Refuted premises and plan repairs

Retire the following assumptions with the evidence from the raising records. The approved plan remains at revision 2. No acceptance criterion changed.

- 002 found that population.label is an enum. The UTF-8 boundary control uses the opaque model header. Isolate the decoder test from the bundled schema read.
- 003 and 004 show why filtering claimed rows before inspecting opaque cells loses information. Use the original population for source detection.
- 004 documents the admission refusal for a derived aggregate domain. An asserted catalogue retains counts zero and two. Derived dependencies are exercised through the diamond, negation and recursion.
- 005 found extra recursive work in a pilot individual model. The final generator includes only required prerequisites. The pilot contributes no observations to the comparison.

## Refactoring review

002 shared bounded reading and limit resolution. 003 shared opaque propagation and separated snapshot projection from checker observation. 004 reused the existing strata and completed the selective path requested in 003. 005 reused the dependency walk and kept the comparison oracle separate. No deferred refactoring remains.

## Gate output (verbatim)

The [ledger](evidence/close/verification.json) retains the first nine entries. The two panel attempts, finalization and ruling follow. Counts overlap. The owner allowed only byte-identical [Ruff output](evidence/ruff-baseline.txt) at a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. No lint findings were added. Manual staged checks covered the approved hook exceptions.

### Gate 1 · Exit 0

    186 passed in 40.89s

### Gate 2 · Exit 0

    184 passed in 74.07s (0:01:14)

### Gate 3 · Exit 0

    866 passed in 161.68s (0:02:41)

### Gate 4 · Exit 0

    937 passed, 2 deselected in 248.42s (0:04:08)

### Gate 5 · Exit 1

    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

### Gate 6 · Exit 0

    changed against origin/main (b6e27ec): 134 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

### Gate 7 · Exit 0

    changed against b6e27ecb (b6e27ec): 134 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

### Gate 8 · Exit 0

    (no output)

### Gate 9 · Exit 0

    279 passed in 10.17s

### Gate 10 · Exit 16

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"inconclusive-below-quorum","quorum_met":false,"request_kind":"spec-results-delta","request_sha256":"060ad6dbfe7bc83031dd63c68a693ac53987dae1bf21ae4694e8338a6f10b72a","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"malformed"},{"reviewer_id":"glm","status":"nonzero"}],"run_directory":".gnd-planning/milestones/prepared-derivations/notes/reviews/close-r1/panel-run","run_sha256":"daa39d4a7d1dc1955c9554aaf877742035cf34ee930a76a9c26d0ae64a9f20e1","schema_version":1,"successful_reviewer_ids":["codex","qwen"],"tool":"gnd"}

### Gate 11 · Exit 0

    {"advisory":true,"attempted_reviewer_ids":["claude","codex","qwen","gemini","kimi","glm"],"command":"review panel","gnd_version":"0.7.4","outcome":"quorum-established","quorum_met":true,"request_kind":"spec-results-delta","request_sha256":"fe1cb20fcaa5d7abef2ad44b8fd3c912e2e618e95ea3d27e0a5b78145a8080e3","required_successes":3,"reviewed_artifacts_unchanged":true,"reviewer_effort":"xhigh","reviewer_statuses":[{"reviewer_id":"claude","status":"nonzero"},{"reviewer_id":"codex","status":"success"},{"reviewer_id":"qwen","status":"success"},{"reviewer_id":"gemini","status":"nonzero"},{"reviewer_id":"kimi","status":"success"},{"reviewer_id":"glm","status":"nonzero"}],"run_directory":".gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/panel-run","run_sha256":"7d64aeb4b0ac75fb610a302ac4efdb8a2be066347435cdc56d5d15923e256302","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi"],"tool":"gnd"}

### Gate 12 · Exit 0

    {"advisory":true,"agreed_concern_count":0,"command":"review finalize","divergent_concern_count":1,"gnd_version":"0.7.4","outcome":"quorum-established","prioritized_fix_count":1,"quorum_met":true,"report_path":".gnd-planning/milestones/prepared-derivations/notes/reviews/close-r2/PANEL-REVIEW.md","required_successes":3,"run_sha256":"7d64aeb4b0ac75fb610a302ac4efdb8a2be066347435cdc56d5d15923e256302","schema_version":1,"successful_reviewer_ids":["codex","qwen","kimi"],"synthesis_sha256":"c3f442e2af3d01c297bbf037f964e165444f10b4f046c40008ffceb2f95c7ef7","tool":"gnd"}

### Gate 13 · Ruling

    2026-12-15 · Delegated (auto=true) approved. Accept C1 through C4 for the local prepared-derivations milestone on codex/prepared-derivations. The owner requested automatic processing for this milestone in the current conversation. The [intake](auto-intake.md) records the scope. This ruling grants no publication or merge authority.

## Boundary

This local result covers the Python path for one validated model at a time. No historical suite, certification, other engine, downstream throughput, push, pull request, GitHub milestone change, merge or publication is claimed.

## Open questions

None.
