---
milestone: prepared-derivations
station: phase-4
scope: phase-4
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short"
    exit: 0
    output: "186 passed in 15.35s"
  - command: "uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "184 passed in 80.79s (0:01:20)"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "866 passed in 181.44s (0:03:01)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 238.59s (0:03:58)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6e27ec): 123 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base b40431aa --strict"
    exit: 0
    output: "changed against b40431aa (b40431a): 25 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_package_description.py tests/test_v61_phase2_api.py tests/test_incremental_session_measurement.py tests/test_m3_extension_preparation.py --tb=short"
    exit: 0
    output: "55 passed in 2.14s"
  - command: "uv run python tools/measure_prepared_derivations.py --scale small --out small.json"
    exit: 0
    output: "{\"scale\": \"small\", \"complete\": true, \"threshold_met\": true, \"output\": \"small.json\"}"
  - command: "uv run python tools/measure_prepared_derivations.py --scale large --out large.json"
    exit: 0
    output: "{\"scale\": \"large\", \"complete\": true, \"threshold_met\": true, \"output\": \"large.json\"}"
  - command: "uv build --wheel --out-dir \"$build\""
    exit: 0
    output: "get_nick_done-0.7.4-py3-none-any.whl ff789534593e690fe92a3759334dc5fb5ae3a7e3e109a816ee2d137011034e27"
  - command: "env/bin/python -I prepared_derivations.py \"$base/recursive.orm.yaml\" \"$base/recursive.pop.json\" reaches"
    exit: 0
    output: "[{\"fact_type\": \"reaches\", \"rows\": [{\"source\": \"A\", \"target\": \"B\"}, {\"source\": \"A\", \"target\": \"C\"}, {\"source\": \"B\", \"target\": \"C\"}], \"status\": \"complete\"}]"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/modules/tools.md
    sha256: 672313a507e4b3467c964b47274638305e2331c34b927b48c1808c90d8ecbce9
  - path: docs/reference/python-api.md
    sha256: e371bd7da637d5bb2081630a795f662321f35a63ac9f0c696ed0c5560c6c1440
  - path: docs/release-notes.md
    sha256: 4266b960185671361a87ec2c62ea6155b1f77a789129193069dcaf72838cc2a0
  - path: examples/prepared_derivations.py
    sha256: 509f2db3fa42787f4b23afa5cbcbd5ca76ae005f7a084cb026d834b7b1f13519
  - path: tests/test_prepared_derivations.py
    sha256: aca1dcb1982b029922749cfe76c9b2e72a9aca87843d73e7fdba858ec4852ed3
  - path: tools/measure_prepared_derivations.py
    sha256: 76619981d85e0bf8855fb1521ec70e7afe766e8de90db3d207703e05ba525e34
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-4-gate.md
    sha256: 083f07037c7684d5a8fdd52f6f0f05926b41044575b5cd355132918512711d29
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-4-spec.md
    sha256: c3dadaeb607bda0c9fb548d454cb629c9c541fb03ee5ce561c859a29f3789349
  - path: .gnd-planning/milestones/prepared-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/additional.txt
    sha256: ec1894c68ad2562cdc07101d105a5c176ed647affc7ca4831a57fb28e632c5e5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/affected.txt
    sha256: af7edbaf07ca222a091eb01c1305af75f88f6753380771442170dd8163fb998d
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/base.txt
    sha256: 34d607a23b4cefd3ec2cc3b8220f927f97915222dcac13bb2d9d63e4b2d52fe8
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/baseline.txt
    sha256: 7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/catalog.txt
    sha256: 9f1e4fc05f5fc3592b145213b5a8e4421fecc56e8733445c0dc290e603f8e20a
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md
    sha256: 684cccd3ee110ba27f4724c1fc9d3e578ad18b8a1c8c1558c89a5cf81647ad9e
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/consumers.txt
    sha256: 155dafdaaae4e892aed9684f48d4f8518fad91687f49f7c097abd543ebea585f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/cost.json
    sha256: c016d92940c67fd465557318fd57c0f87a30a93002c7262ea547c110be213ac6
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/direct.txt
    sha256: 6f78de278bec3051d4d806da14cbb0abf2028011405e085309f8257f9c8f6a11
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/guards.txt
    sha256: 1cf943af1509e2bde196e19cfc854e36f18fc066184da9ee51ebf788ef78cc25
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/large.json
    sha256: 2d1f506f18c02ad7ae6b4914321591bc845abd9ceee1c1be58facd5c6804c087
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/small.json
    sha256: 9f1412ca6a46d098e15a4a7cae50b4c84811d26c4b2fb27a7546b59a95bd9a4a
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-4/verification.json
    sha256: a6a5f37de118fe42574313692e9bebbefe528afb80a6e1a27337d54574d04f15
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-4-refactoring.md
    sha256: 0d9b8e9013400699fe834382bd38ef907a946ebb15c8ff2c74a3edc83cd464c6
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-4-progress.md
    sha256: 672f14388f666c168604ade6354cc248c9f427c99ac05ee553d1cea87edd058f
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r1/BRIEF.md
    sha256: 99b1de29138aca20c795c4ad0a9b8f3a238e7328dcd2339fa12c3fb223fb2b38
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r1/FINDINGS.md
    sha256: f3c03ea713b094f517fc36acb1b5a81dc6af69a2a13f9aacd61ba64f0c42b2dc
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r1/brief.json
    sha256: a324abdbf72448f86cd828bbd5879e110761b44ec6e1fb251f2e5123ab6bdca3
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r1/diff.patch.gz
    sha256: ddf92c24c0abfdf914aa287866ff904a1c66a58421613c0cfebc9c4487de434c
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r1/run.json
    sha256: 90d80c48f7bdfd719a9ba5e632928bfdce2ee88ba9890273c5ebebf48935d4cb
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/BRIEF.md
    sha256: b1db8031c6a1a445a932b1be5b253585c6fd5c174a4723889ae49ea05e57a1f7
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/FINDINGS.md
    sha256: 8fa1bc4e3e005dd1ebe686bc89298d55f2894c8d1b36523b6bd6013d1a3ab6e2
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/brief.json
    sha256: 902df33909c5b880c52b3d3229be1f25e48de6f1ac6a9802ec7cb17bf8a45a4b
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/diff.patch.gz
    sha256: 46afa043f5b3eb9fade30dcb60cf7fc13bf84a601a10bd2c3b952590d580be24
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/review.md
    sha256: e5830d1aa9eba0627c5a1ff71314b7d86132b6764eda4b08266d25be2e8b0715
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-4-r2/run.json
    sha256: ba5eaa818d52957f53ead19a838903eaee520fbb3d448c054abfd890d5b88dc7
---

# C4 · Measured Python comparison

Both measurement commands exited 0. All 200 heads matched at each scale and the median prepared batch took less time than repeated loading for the fixed 20. The focused commands exited 0. Repository Ruff exited 1 with the approved identical baseline reproduced in a detached checkout at b40431aa.

## What shipped

The measurement runner creates the frozen workloads, computes independent answers, times four arms and records hashes, latency samples, wall time and process RSS. The public example batches requested heads and uses an explicit byte allowance. The Python reference links to the measured table. The release note is local. A wheel installed in an isolated environment returned the three expected reaches pairs with the example under Python isolated mode.

The [comparison](evidence/phase-4/comparison.md) shows the full table, stage medians, raw samples, interpretation and limits. The large population has 620000 rows across 73 asserted types. All individual references use the entire population and only necessary derived prerequisites. Neither timing nor correctness depends on a production dataset. Separate controls observed output-limit and term:float-overflow.

## Independent review

One reviewer is one reviewer. Kimi reached its 600-second limit with no verdict. The owner authorized a single additional GLM-5.4 attempt through Z.AI. Its [opinion](notes/reviews/phase-4-r2/review.md) requested changes. The [eight dispositions](notes/reviews/phase-4-r2/FINDINGS.md) cover model scope, timing, negative controls, reporting, documentation and reproducibility. GLM reviewed the draft before the repair and the final measurements. Decompress diff.patch.gz in each round folder to recover the original packet. Only local checks covered the repairs before close review.

The test-first run returned three failures and 50 passes without the new tool. The initial guard run had 936 passes, two deselections and one failure for the pending report link. The repair controls returned seven failures and 51 passes before the tool changes and 58 passes afterwards. The phase-4 implementation and repair completed with 42 and 41 observations, respectively, without reported trace issues. Readiness exited 1. The owner approved the phase-4 missing-hook exception with manual staged checks. Reachability was disabled.

## Gate output (verbatim)

See [verification](evidence/phase-4/verification.json), the individual logs and the [Ruff output](evidence/ruff-baseline.txt).

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short
    186 passed in 15.35s
    exit 0

    $ uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short
    184 passed in 80.79s (0:01:20)
    exit 0

    $ uv run python scripts/test_affected.py
    866 passed in 181.44s (0:03:01)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 238.59s (0:03:58)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6e27ec): 123 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base b40431aa --strict
    changed against b40431aa (b40431a): 25 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_package_description.py tests/test_v61_phase2_api.py tests/test_incremental_session_measurement.py tests/test_m3_extension_preparation.py --tb=short
    55 passed in 2.14s
    exit 0

    $ uv run python tools/measure_prepared_derivations.py --scale small --out small.json
    {"scale": "small", "complete": true, "threshold_met": true, "output": "small.json"}
    exit 0

    $ uv run python tools/measure_prepared_derivations.py --scale large --out large.json
    {"scale": "large", "complete": true, "threshold_met": true, "output": "large.json"}
    exit 0

    $ uv build --wheel --out-dir "$build"
    get_nick_done-0.7.4-py3-none-any.whl ff789534593e690fe92a3759334dc5fb5ae3a7e3e109a816ee2d137011034e27
    exit 0

    $ env/bin/python -I prepared_derivations.py "$base/recursive.orm.yaml" "$base/recursive.pop.json" reaches
    [{"fact_type": "reaches", "rows": [{"source": "A", "target": "B"}, {"source": "A", "target": "C"}, {"source": "B", "target": "C"}], "status": "complete"}]
    exit 0

## Refactoring review

[Decisions](notes/phase-4-refactoring.md) cover the independent oracle, shared projection and retained dependency closure.

## Added lines

The base was `8f6f7c1ea250f46bc977627f63a80c0e1e39afdd` and the tested candidate was `f62b2fe2309e22773d215f75893c5e17216ca1bc`. The original and applicable spec digest was `c3dadaeb607bda0c9fb548d454cb629c9c541fb03ee5ce561c859a29f3789349`. The ruling digest was `083f07037c7684d5a8fdd52f6f0f05926b41044575b5cd355132918512711d29`. [Paths and counts](evidence/phase-4/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 400–900 | 802 | 0.89 |
| tests | 75–240 | 197 | 0.82 |
| fixtures | 0–20 | 0 | 0.00 |
| generated | 0–100 | 37 | 0.37 |

## Refuted premises

All 20 initial individual models included both shared rules. A pilot on 773 rows showed the filter model included an unrelated recursive calculation. The final individual model generator prunes unused prerequisites before timing, with an explicit regression. No final timing was used to choose questions or modify the implementation.

## Boundary

Only the 20 preselected questions have repeated end-to-end timing. The 200-question results are correctness comparisons. RSS is cumulative for the timing process. The workload has many unrelated asserted rows and several repeated rule forms. No performance or compatibility claim transfers to arbitrary models, other backends or the reporter's data.

## Open questions

- Close must reconcile the workload and speed question with the actual comparison and its scope.
