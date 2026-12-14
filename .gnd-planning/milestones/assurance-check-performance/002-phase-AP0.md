---
milestone: assurance-check-performance
station: phase-AP0
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-AP0
date: 2026-12-13
gates:
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short # pre-repair"
    exit: 1
    output: "25 failed, 5 passed in 18.87s"
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short"
    exit: 0
    output: "30 passed in 40.42s"
  - command: "uv run python .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl"
    exit: 0
    output: ""
  - command: "wc -l .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl"
    exit: 0
    output: "      22 .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl"
  - command: "uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I tools/measure_assurance_check.py --route direct --mode installed --count 2 --profile"
    exit: 0
    output: "\"roster_total\": 2"
  - command: "uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I tools/measure_assurance_check.py --route session --mode installed --count 2 --profile"
    exit: 0
    output: "\"roster_total\": 2"
  - command: "review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1 --reviewer claude --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED"
  - command: "review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2 --reviewer claude --wait"
    exit: 0
    output: "VERDICT: APPROVE"
  - command: "uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py"
    exit: 0
    output: "230 passed in 139.63s (0:02:19)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 478.06s (0:07:58)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "uv run ruff check tools/measure_assurance_check.py tests/test_assurance_check_measurement.py .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py"
    exit: 0
    output: "All checks passed!"
  - command: "dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main"
    exit: 1
    output: "not installed in this clone"
  - command: "dvt-python skills/components/scripts/components_index.py changed --base e41250cf --strict"
    exit: 0
    output: "changed against e41250cf (e41250c): 25 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "coders check --base 4d30b321 --pending ap0-message"
    exit: 0
    output: "check: 7 commit(s) checked after 4d30b321, 0 refused"
slow_cadence:
  command: 'uv run pytest -q -m "evidence or census"'
  trigger: explicit owner request or separately scoped CI
  reason: the current behavior checks cover the affected paths without replaying unrelated history
evidence:
  - path: .devtools/ontology-policy.json
    sha256: 3a1079abff74559414632ae443afbd6d873b6276612ad7d4d6bc5467537ea4d2
  - path: .gnd-planning/milestones/assurance-check-performance/001-plan-gate.md
    sha256: e2b6bf58ec46822a949c4fdfc985d70e3bb4957bd6cabb4253e95dae9e91d2f7
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/.gitignore
    sha256: aa9adb63213f35070d57775f0c8b2f2f1a54ccf2b3677848a269d26923fe0715
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/baseline.jsonl
    sha256: 977d0dad4f489602d90cfa4e529475afff56e3fc53d38428eaf13389544d6ac0
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/isolated-baseline.jsonl
    sha256: a3e587d1d5bce6e301b3476c35b08c1abf1a5023d3a3f21c95258e6b71131483
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/readiness.json
    sha256: 73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py
    sha256: 3c4671866c68eef56bb445558796231162747a2f69310dbf722f33490f69870f
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
    sha256: 39de1aa85eb305e2de488abc9b5f4138c8df0e1bda01256567fc3b5e4ef20a4b
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/wheel-check.jsonl
    sha256: 4feab67e983258df65ec71cba69b2f3f7c2048392d6dd0c757b9b1adc87d648e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/AP0-baseline.md
    sha256: fd24e952c130dd3a70850ba6fd6ce0f22a64408936e17da01d570953efe089c3
  - path: .gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md
    sha256: 65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/auto-intake.md
    sha256: f6e3588483c3087fb7585d7ec6974741a9680664d3a7c7328270b7b4e1d3712d
  - path: .gnd-planning/milestones/assurance-check-performance/notes/phase-AP0-spec.md
    sha256: c5b6901d066338a2bee220844b41e1ab7a0a0caaa99665905373502856005051
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/BRIEF.md
    sha256: 7b11f47a60f59052f7edeed055bc49a446b37092a0d358dc2b00b2f456bb7929
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/FINDINGS.md
    sha256: 2a8670d01bb603dde90b4d51a3935e51d543b6d6e0f25743b5a64cf7c328ea0b
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/brief.json
    sha256: 74d304cbaee9dc4d3192ba28bb0c0a54f4eb32bc2647ab3f11718ed0c03f4637
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/diff.patch
    sha256: d3c2b805aa224d48098b356bd3885c00e1bde9d144fac26064570c3764e605e2
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/review.md
    sha256: a3ad9a69a8dd4848cf76e20036ae5da2d33e99450132505f63d25645b1769652
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1/run.json
    sha256: 32f5e739b99dbafc54f7f7ce2970ff531b0b4d8e0bf078a9ecb8374bb152f236
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/BRIEF.md
    sha256: a9adf5bf3400e5187830af528bf001c28a1e7b63b681f077ce6e64b63fb11c1a
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/FINDINGS.md
    sha256: 36fc4f35d0f46fe82104edf86e66b0cefe089f4257391bd776c697bbc470c0d8
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/brief.json
    sha256: 77135cd87795987dd5b5747a03cbc1900a46f5abb744921f955e7d65a75c8684
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/diff.patch
    sha256: a2c713ca0fe2df7e1ed2ae296f4299dff572894df28e9b65b4d2bcca38905a93
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/review.md
    sha256: 4fb92f517b9cfe60e92dc4703e8c3aed59fc95b5f2ef6e3b0353f84f53994072
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2/run.json
    sha256: db55ae84e2efa305e0ea82d13853597fa2034f9621b9e9d5087ae996c0ad371e
  - path: dev/components/modules/tools.md
    sha256: 80c82b3d6025f9008830619dd8419459bee58ea08c8632b35357810fbcba2fc6
  - path: tests/support/public_release_fixture.py
    sha256: 00eafe89ca88c40b2ab9dbea5029d1c121d9d36517c56521ef0d5dc45e0b06ef
  - path: tests/test_assurance_check_measurement.py
    sha256: 4ed0feecdd755e536b1f30b5ccbb1dfad05eb8444e1dfb2cb267987e645fcdf1
  - path: tools/measure_assurance_check.py
    sha256: 2f901809939cdf30a623bc4dcd4ce647a1f84b660c38059906a5859bd2a82cd8
  - path: uv.lock
    sha256: 769eebd6a3150ebe9640a8b3cfdaec5ef6ad3cb0fefd6bfd663ff326ba1410b5
---

# Claim

Both public routes performed 200 producer walks for 200 warm checks without installed evidence. The authenticated fixture added one fingerprint walk per call. The replay exited 0.

## What shipped

The measurement tool separates timing from cProfile, attributes the actual
roster callers and checks every sample. The AP0 replay validates job labels,
complete reports, counters and installation. The tests compare varied inputs
and dirty and restored evidence against independent controls. The consumer
survey in [AP0-baseline](notes/AP0-baseline.md) identifies the report boundary.
The tools inventory was regenerated. The advisory policy is the owner-approved
change from fd1981fd. No runtime code changed. The tool is 206 lines versus
130 estimated, replay 69 and tests 282 versus 90. Validation and negative
controls account for the increase.

## Gate output (verbatim)

Selected output lines follow. The driver test commands give the equivalent local invocation for the reported summaries. Commands, exit codes and evidence hashes are in the header.

```text
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short # pre-repair
25 failed, 5 passed in 18.87s
exit 1
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short
30 passed in 40.42s
exit 0
$ uv run python .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl

exit 0
$ wc -l .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
      22 .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
exit 0
$ uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I tools/measure_assurance_check.py --route direct --mode installed --count 2 --profile
"roster_total": 2
exit 0
$ uv run --offline --no-project --python 3.13 --with get-nick-done==0.7.1 python -I tools/measure_assurance_check.py --route session --mode installed --count 2 --profile
"roster_total": 2
exit 0
$ review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r1 --reviewer claude --wait
VERDICT: CHANGES_REQUESTED
exit 0
$ review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP0-r2 --reviewer claude --wait
VERDICT: APPROVE
exit 0
$ uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py
230 passed in 139.63s (0:02:19)
exit 0
$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
937 passed, 2 deselected in 478.06s (0:07:58)
exit 0
$ uv run ruff check
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
exit 1
$ uv run ruff check tools/measure_assurance_check.py tests/test_assurance_check_measurement.py .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py
All checks passed!
exit 0
$ dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main
not installed in this clone
exit 1
$ dvt-python skills/components/scripts/components_index.py changed --base e41250cf --strict
changed against e41250cf (e41250c): 25 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
exit 0
$ coders check --base 4d30b321 --pending ap0-message
check: 7 commit(s) checked after 4d30b321, 0 refused
exit 0
```

The owner accepted only the pre-existing 116 Ruff diagnostics verified in a
throwaway checkout of e41250cf. The full output matches SHA-256
`a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`
byte for byte. The raw log is private and outside Git. The owner authorized
manual checks for the missing hook. Source scope and exclusions remain
unverified under the advisory policy. No component rule file is configured.

## Implementation coverage

Entry and completed checks exited 0 for each listed driver turn. The private
journal uses phase-0 for AP0. The command was `usage_capture.py check --repo . --milestone assurance-check-performance --phase phase-0 --harness codex --session SESSION`,
then the same command with `--completed RUN`. Session and run IDs, traces
and the journal stay outside history. All listed counters have zero unknown
rows and no trace issues. Reasoning output is included in output. These
figures exclude orchestration and independent reviewers.

| Turn | Observations | Fresh input | Cache read | Cache write | Output | Reasoning |
|---|---:|---:|---:|---:|---:|---:|
| probe | 2 | 9650 | 31488 | 0 | 67 | 0 |
| ap0-repair | 33 | 50071 | 2146816 | 0 | 16907 | 7346 |

## Measurements and review

Use [the new replay](evidence/AP0/reverified-baseline.jsonl) for AP2 in
place of both historical series. At 81bb99a6 the src/gnd tree was
018db34cde07e91feb1355168cbf2500d2aa5e3e, identical to 69abaffb.
The lock and fixture matched that commit as well. The measured files were
committed and remained clean across the run. The Python 3.14.7 default
direct and session medians were 37.045 and 53.827 ms. The §11.2 thresholds
are the exact minima in the file (30.514 and 35.435 ms rounded). Synthetic
medians were 215.823 and 210.618 ms. Other host workloads were running.
Retain all batches, including the slow first pair. Each profile excludes
the cold call and warm-up. Both 30 and 200 call profiles showed one producer
walk per call. Three available calls made six walks and no full load per
route. The two wheel probes on Python 3.13 confirmed the workload and report.
The 0.7.1 wheel is not the timing comparison.

Claude Code was the single reviewer in each round. [Round 1](notes/reviews/phase-AP0-r1/FINDINGS.md)
confirmed the timing arithmetic but reproduced four blockers. The initial
affected selection reported 205 passed and the guards 937 passed, 2 deselected.
The measured repair at 9b91c222 added discriminating tests and fixed the
inventory. [Round 2](notes/reviews/phase-AP0-r2/FINDINGS.md) checked both
claims, the frozen-reader control, caller collisions and profiles. The status
check initially refused the F3 commit field, then exited 0 with 37ff5f86.
The parent ran the real replay. The reviewer did not time it. The results
are subsequent evidence. Preserve the exact review patch, including its blank
context line. The hook exception, admission and failed attempts are detailed
in [intake](notes/auto-intake.md). Counted commit checks begin at the resumed
branch tip 4d30b321. Original implementation and earlier attempts were
unmeasured. The probe verifies capture only.

## Refactoring review

Executed shared row validation for child and parent, keeping timing outside it.
The caller table uses profiler identities. No deferred production refactor.

## Boundary

A single reviewer supplies no panel decision. No speedup, public behavior
change, certificate or independent wheel provenance is established. A clean
input check outside the harness is necessary. Saved origins are relative,
with no operator home in the measured rows.

## Open questions

- AP1 owns the zero-walk target and retention of binding on transports (r1 F6).
- AP2 owns separate cold, warm-up and measured denominators and the paired gate.
- Future standalone measurement-tool maintenance owns automated dirty-tree
  refusal and external origin redaction outside the documented invocation
  (r2 F1 and F4). Verify inputs and retained paths manually in this milestone.

## Refuted premises

The original mutation case could pass a frozen reader and old replay rows
lack new fields. The round ledgers and replacement replay cited above resolve
these defects without changing the plan's thresholds.
