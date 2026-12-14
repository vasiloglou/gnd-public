---
milestone: assurance-check-performance
station: phase-AP2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-AP2
date: 2026-12-13
gates:
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py::test_generator_example --tb=short # before documentation"
    exit: 1
    output: "1 failed in 0.51s"
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py::test_generator_example --tb=short"
    exit: 0
    output: "1 passed in 1.24s"
  - command: ".venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short"
    exit: 0
    output: "36 passed in 66.88s (0:01:06)"
  - command: "uv run python .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl --candidate --reverse"
    exit: 0
    output: ""
  - command: "wc -l .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl"
    exit: 0
    output: "      22 .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl"
  - command: "uv run python - # order diagnostic in notes/phase-AP2-spec.md, stdout in evidence/AP2/order.jsonl"
    exit: 0
    output: "\"pair\": 11"
  - command: "review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1 --reviewer claude --wait"
    exit: 0
    output: "VERDICT: APPROVE"
  - command: "uv run pytest -q tests/test_assurance_check_measurement.py --tb=short"
    exit: 0
    output: "36 passed in 55.26s"
  - command: "uv run python tools/run_tutorials.py --group api"
    exit: 0
    output: "12 tutorial blocks passed"
  - command: "uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_incremental_sessions.py tests/test_release_docs.py tests/test_release_text.py tests/test_release_version.py tests/test_ossie_docs.py tests/test_il6_walk.py"
    exit: 0
    output: "604 passed in 506.11s (0:08:26)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 556.93s (0:09:16)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "uv run ruff check tests/test_assurance_check_measurement.py"
    exit: 0
    output: "All checks passed!"
  - command: "dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main"
    exit: 1
    output: "not installed in this clone"
  - command: "dvt-python skills/components/scripts/components_index.py changed --base efbc5027 --strict"
    exit: 0
    output: "changed against efbc5027 (efbc502): 9 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "coders check --base efbc5027 --pending ap2-message"
    exit: 0
    output: "check: 4 commit(s) checked after efbc5027, 0 refused"
slow_cadence:
  command: 'uv run pytest -q -m "evidence or census"'
  trigger: explicit owner request or separately scoped CI
  reason: the current behavior checks cover the affected paths without replaying unrelated history
evidence:
  - path: .gnd-planning/milestones/assurance-check-performance/001-plan-gate.md
    sha256: e2b6bf58ec46822a949c4fdfc985d70e3bb4957bd6cabb4253e95dae9e91d2f7
  - path: .gnd-planning/milestones/assurance-check-performance/002-phase-AP0.md
    sha256: 197c8399f1fd5f97e876350ddc9f02f10b64d85dd6b7d6918f7a83d3967651b9
  - path: .gnd-planning/milestones/assurance-check-performance/003-phase-AP1.md
    sha256: 7d1eca718e3e174d4b0cc430fb47af3ffa6ef6cdc5563943dd224b011a61587f
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py
    sha256: 3c4671866c68eef56bb445558796231162747a2f69310dbf722f33490f69870f
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP0/reverified-baseline.jsonl
    sha256: 39de1aa85eb305e2de488abc9b5f4138c8df0e1bda01256567fc3b5e4ef20a4b
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP1/profiles.jsonl
    sha256: a61ba34f5cede90ba02deec3bbd3b9907159d032bc5b7d774ab67215a577dc82
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl
    sha256: 0aac87b776819458d4d25887b4e53de074659d4cbfc19e79fa997e9209404e54
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP2/order.jsonl
    sha256: 437754812d8d48f26fb24671b89e5757324abacb39c6dcecf14efbdfe1b45b0b
  - path: .gnd-planning/milestones/assurance-check-performance/evidence/AP2/readiness.json
    sha256: 73fcd566c2e18292949cf5f43b136b87375bb9489d3be4928e0189777de72c4a
  - path: .gnd-planning/milestones/assurance-check-performance/notes/AP2-results.md
    sha256: ebc34da641d9b77cd0eea1988f78d70055fcfa7fbd68e8063f7a70ec83d0cb95
  - path: .gnd-planning/milestones/assurance-check-performance/notes/assurance-check-performance-plan.md
    sha256: 65516c26fc81e546a98b86c5a4e605b2c9aaa47be13f002ae90e4d41b0f55a5e
  - path: .gnd-planning/milestones/assurance-check-performance/notes/auto-intake.md
    sha256: f6e3588483c3087fb7585d7ec6974741a9680664d3a7c7328270b7b4e1d3712d
  - path: .gnd-planning/milestones/assurance-check-performance/notes/phase-AP2-ruling.md
    sha256: 7cafe38aad4080eac96700f59081329feaafccfb7bc4559f05a948f01f04d981
  - path: .gnd-planning/milestones/assurance-check-performance/notes/phase-AP2-spec.md
    sha256: f5f71cb635c27156e322d8dc625c958d7e6401d4954c93e9e2a96699e30c58b8
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/BRIEF.md
    sha256: 422d7e7bafcf5369ffafbbec2fcec75fe2dfa31e912c7f54be8b04b240abd69a
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/FINDINGS.md
    sha256: 5661695347ed2b792df845ecfa4609cbe678e88bedb21f84992dca0784ce72dc
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/brief.json
    sha256: ee0da8f7a7fc5eaaf1225329c92e023b545a538828e327a38ebae5ea93efa712
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/diff.patch
    sha256: e6d4eb9f03d5d4f2ac6cc3847bb3fceb21d965ede5b598eefaed47ed27e48d81
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/review.md
    sha256: aa12c0349436c35a5405354b795cc5b6d405d949af96c1023b494df26d03c236
  - path: .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1/run.json
    sha256: 8b035f6a1fc4c55195aff8c68c730508dbf9dc613687b0b309689c61ffe5c7b1
  - path: docs/reference/python-api.md
    sha256: 707ef493e8b21b5b6e73bcde7e7da1632bd64adf08446d266c4dc666ccfc0dca
  - path: docs/release-notes.md
    sha256: 2d1892d5ec2926c8aa4a6147d53224c2cdb2144bd053f98b3bebd661e8e367f5
  - path: src/gnd/api.py
    sha256: 154b5c66ba7ea0f1259f3db54a5cb1ea6bfea1bb6f8d639d0b4240ce1fc1fc61
  - path: src/gnd/assurance/core.py
    sha256: bfca209003ea6dd1438e1815714aac93dc40e9377aa47596bf1c6e226f866a54
  - path: src/gnd/checking_service.py
    sha256: 42e698ed0e7c91973f5e780ff5ab61041afca9bc5a107fa6a80a98d9ab153568
  - path: tests/support/public_release_fixture.py
    sha256: 00eafe89ca88c40b2ab9dbea5029d1c121d9d36517c56521ef0d5dc45e0b06ef
  - path: tests/test_assurance_check_measurement.py
    sha256: dd5486a2e66e50643c00644384f52e9074b497470450f31dc5325bd637224225
  - path: tools/measure_assurance_check.py
    sha256: 2f901809939cdf30a623bc4dcd4ce647a1f84b660c38059906a5859bd2a82cd8
  - path: uv.lock
    sha256: 769eebd6a3150ebe9640a8b3cfdaec5ef6ad3cb0fefd6bfd663ff326ba1410b5
---

# Claim

The replay exited 0. For each ordinary route the largest candidate warm batch mean was below the smallest baseline mean. The authenticated installation had slower median warm checks in these runs.

## What shipped

The [Python reference](../../../docs/reference/python-api.md#check-a-stream-of-populations)
shows a generator over two loaded approvals states. The test executes the
fenced block and checks complete results, iteration and cleanup, including
an interrupted session. The release note describes the default behavior and
links to the example. The [paired results](notes/AP2-results.md) include
every batch, cold calls and denominators. There was no change to the AP1
runtime or measurement tool. Documentation added 51 lines versus 40
estimated, and tests added 45 and removed 1 versus 35 estimated.
The [ruling](notes/phase-AP2-ruling.md) covers both the original comparison
and the separate order diagnostic. Admission 03492be45bb492befa78d89581b8490d273ea3b2dfc9baa78ffcd67394cb5056
exited 0 with the existing advisory warning.

## Gate output (verbatim)

Selected output lines follow. Commands, exit codes and evidence hashes are in the header.

```text
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py::test_generator_example --tb=short # before documentation
1 failed in 0.51s
exit 1
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py::test_generator_example --tb=short
1 passed in 1.24s
exit 0
$ .venv/bin/python -m pytest -q tests/test_assurance_check_measurement.py --tb=short
36 passed in 66.88s (0:01:06)
exit 0
$ uv run python .gnd-planning/milestones/assurance-check-performance/evidence/AP0/replay.py .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl --candidate --reverse

exit 0
$ wc -l .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl
      22 .gnd-planning/milestones/assurance-check-performance/evidence/AP2/candidate.jsonl
exit 0
$ uv run python - # order diagnostic in notes/phase-AP2-spec.md, stdout in evidence/AP2/order.jsonl
"pair": 11
exit 0
$ review_tool.py run .gnd-planning/milestones/assurance-check-performance/notes/reviews/phase-AP2-r1 --reviewer claude --wait
VERDICT: APPROVE
exit 0
$ uv run pytest -q tests/test_assurance_check_measurement.py --tb=short
36 passed in 55.26s
exit 0
$ uv run python tools/run_tutorials.py --group api
12 tutorial blocks passed
exit 0
$ uv run python scripts/test_affected.py tests/test_assurance_check_measurement.py tests/test_v63_phase2_cache.py tests/test_incremental_sessions.py tests/test_release_docs.py tests/test_release_text.py tests/test_release_version.py tests/test_ossie_docs.py tests/test_il6_walk.py
604 passed in 506.11s (0:08:26)
exit 0
$ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
937 passed, 2 deselected in 556.93s (0:09:16)
exit 0
$ uv run ruff check
Found 116 errors.
[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
exit 1
$ uv run ruff check tests/test_assurance_check_measurement.py
All checks passed!
exit 0
$ dvt-python skills/commit-checks/scripts/install.py --phase-readiness --root . --target main
not installed in this clone
exit 1
$ dvt-python skills/components/scripts/components_index.py changed --base efbc5027 --strict
changed against efbc5027 (efbc502): 9 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
exit 0
$ coders check --base efbc5027 --pending ap2-message
check: 4 commit(s) checked after efbc5027, 0 refused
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
journal uses phase-2 for AP2. The command was `usage_capture.py check --repo . --milestone assurance-check-performance --phase phase-2 --harness codex --session SESSION`,
then the same command with `--completed RUN`. Session and run IDs, traces
and the journal stay outside history. All listed counters have zero unknown
rows and no trace issues. Reasoning output is included in output. These
figures exclude orchestration and independent reviewers.

| Turn | Observations | Fresh input | Cache read | Cache write | Output | Reasoning |
|---|---:|---:|---:|---:|---:|---:|
| ap2-work | 14 | 29662 | 2551680 | 0 | 6913 | 3750 |

## Measurements and criteria

The full [results](notes/AP2-results.md) give provenance, commands, all raw
paths and the §11 calculations. The original-state reports across both
default APIs retained their complete baseline hash. On an authenticated
installation, the source roster digest changed. Substituting only that field
in a copy reproduced the old report hash. The public and full-service calls
agreed on both populations in both modes, including 61 uncovered IDs.
Profiles preserved every requested sample. Producer walks per 200 warm
default calls on each route went from 200 to zero. On available evidence
every warm call still made a producer and a fingerprint walk.

| Route | Default warm median in ms, baseline → candidate | Ratio | Maximum candidate < minimum baseline in ms | Available medians in ms |
|---|---|---|---|---|
| Direct | 37.045 → 9.537 | 3.884× | 9.850 < 30.514 | 215.823 → 286.993 |
| Session | 53.827 → 24.250 | 2.220× | 24.645 < 35.435 | 210.618 → 260.840 |

Both comparisons were made before rounding. The first call and one
warm-up were excluded from the 200-check and three-check warm means in
each fresh process. Retain all five default and three synthetic timing
batches per route per revision and the independent 30, 200 and three
call profiles. The original plan gate made 5–6 ms a comparison point.
Neither default median reached it. The authenticated control slowed by
71.170 and 50.221 ms per check. A supplemental alternating order probe
found report-only slower in two of 12 shared-process pairs. It cannot
explain the public difference. No available-mode speedup is claimed.

## Independent review

[Claude Code](notes/reviews/phase-AP2-r1/review.md) approved 9be470e1
after checking the 11 named files, arithmetic, example, scanner counts and
absent report parity. The [ledger](notes/reviews/phase-AP2-r1/FINDINGS.md)
addresses both comments. The two slower report-only calls came second in
pairs 2 and 6. Position effects cannot be separated here. The reviewer did
not rebuild the available control or run the broader suites. The parent ran
those checks. The four phase-round ledgers returned status 0 together.

## Reproducing the additional parity check

Run the following input with `uv run python - .gnd-planning/milestones/assurance-check-performance`
from the repository root. The probe exited 0 and produced the four
report hashes in the results table. It never modifies a recorded report.

```python
import json,sys
from pathlib import Path
from importlib.resources import files
from tempfile import TemporaryDirectory
from unittest.mock import patch
from copy import deepcopy
from contextlib import ExitStack
sys.path[:0]=['tests','tools']
from support.public_release_fixture import synthetic_release
from measure_assurance_check import digest
from gnd import api,checking_service
from gnd.assurance import _wire
b=Path(sys.argv[1])
def rows(s):
 return [json.loads(line) for line in (b/s).read_text().splitlines()]
old=rows("evidence/AP0/reverified-baseline.jsonl")
new=rows("evidence/AP2/candidate.jsonl")
package=files("gnd")
model=api.load_model(package/'examples/approvals/model.orm.yaml')
pops=[api.load_population(package/'examples/approvals'/name,model=model) for name in ('state.pop.yaml','claimed-post.pop.yaml')]
session=api.EvaluationSession(model)
for mode in ('installed','available'):
 with ExitStack() as stack:
  if mode=='available':
   root,_=synthetic_release(Path(stack.enter_context(TemporaryDirectory())),package)
   stack.enter_context(patch('importlib.resources.files',lambda name:root if name=='gnd' else files(name)))
  for i,pop in enumerate(pops):
   direct=api.check(model,pop)
   reuse=session.check(pop)
   fresh=checking_service.run_check(model,pop).payload
   assert fresh==direct==reuse
   assert bool(fresh['assurance']['scope_digest'])==(mode=='available')
   print(mode,i,'direct=session=fresh',digest(fresh),'uncovered',len(fresh['assurance']['uncovered_applicable_scope_ids']))
   if i==0:
    assert {r['report_sha256'] for r in new if r['mode']==mode}=={digest(fresh)}
    projected=deepcopy(fresh)
    if mode=='available':
     assert projected['assurance']['production_roster_digest']==_wire.production_identity()
     projected['assurance']['production_roster_digest']=next(r for r in old if r['mode']==mode)['assurance']['production_roster_digest']
    assert {r['report_sha256'] for r in old if r['mode']==mode}=={digest(projected)}
    print('baseline projection',digest(projected))
session.close()
```

## Refactoring review

No further refactor needed. The example reuses public loaders and both
check routes. Its test uses the repository Markdown reader and fresh service.
The timing runner and fixture were reused unchanged. No deferred source
refactor, new dependency, schema, import home or cache.

## Boundary

One phase reviewer is one reading. The machine was shared. The measured
speedups apply to the stated workload and interpreter and establish no
universal latency ceiling. The synthetic fixture authenticates no proved
rows. Nothing here publishes a release, certifies a package, establishes a
provider result or waives the separate close panel and decision.

## Open questions

Close must disposition the residual cost on authenticated installations,
the issue's reference estimate and the AP0 standalone tool limitations.
