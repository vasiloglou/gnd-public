---
milestone: duckdb-derivations
station: phase-3
scope: phase-3
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "36 passed, 4 deselected in 52.09s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "154 passed, 36 deselected in 74.43s (0:01:14)"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 34.91s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "451 passed, 37 deselected in 251.87s (0:04:11)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 668.78s (0:11:08)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 94 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 6685c5571cc2f04de8e43490de42bd381802124a --strict"
    exit: 0
    output: "changed against 6685c5571cc2f04de8e43490de42bd381802124a (6685c55): 31 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 211.67s (0:03:31)"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 1.30s"
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
    output: "78 passed in 13.28s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: eeb10fc794de8fe2816a56c4180697081c1d925df4b4941e1bf9c87cc9c0b671
  - path: dev/components/graph.md
    sha256: 8b7ec03296e749a11aa682dbe94d7b143aabf2514fe8adaa64b21933bb98532f
  - path: dev/components/modules/_root.md
    sha256: b94f2c408a929877d6abc4a4598c0033882bafc4618b024dc85acd0e52d822ee
  - path: dev/components/modules/tools.md
    sha256: b0fe523d8cbacc7bf837378c18dbe970c7093265f18529e55017c1c72fb3aac5
  - path: docs/reference/duckdb-derivations.md
    sha256: 17d017d88e2ab2dc54c8df19a9b0859abde2605a90cf365657c5c8c64d23abbe
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: b9e69acba62636c86360ec57541479ccdc94e5cb7e2c08a76da48167b10feb85
  - path: src/gnd/derivation_backend_duckdb_recursive.py
    sha256: 8457b8749b70b83708ca26a02c3fba1baa80e4b85dd35ad60ab2d6e7501336c4
  - path: src/gnd/derivation_backends.py
    sha256: 6548ea35e8c768cf1d808a0de6e53978d84926992cdf1b9ad531fe1905530946
  - path: src/gnd/prepared_derivations.py
    sha256: 5eb53f4951f8949146a83d18bfbc9f43aa2ed8de90c1d646e2ca6dccf791d8f6
  - path: tests/fixtures/derivation_backends/duckdb/phase-3/dynamic-query-successor.json
    sha256: ee8e0e9acba2b3d2eec570b04e2b2a42f133d0100261255f606d1ba97dc58a09
  - path: tests/support/pyrel_application_successors.py
    sha256: 65078464550541393b45429de57affb5c4a63edf7ba5fc139b876c2745cc1a71
  - path: tests/test_duckdb_derivations.py
    sha256: 7fe12aa242e86a5ad3f972e0c10e182a732abbaf133b827973f08ad064e05bed
  - path: tools/gnd_layers.json
    sha256: 0d7f28cb7e2315528b691e6be22399b940411e1dc13946ae1e4ae08afd4dae1b
  - path: tools/measure_duckdb_derivations.py
    sha256: dc94ccd9999c493010bd519302f8d62baedfcd016b0f965b692c3d1dc148b326
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-3-gate.md
    sha256: e1a6ac91452d3bad0230c3760fd70d8d3362e3be99ab15d4227dc3d821321edc
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-3-spec.md
    sha256: cae50c906e3b0d281ddb3e2d5b0cbc213ab78385f25edad34bc2533b1c2a798f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/additional.txt
    sha256: 10ef67f61af29984cc0e89478c9f4ab23e9dd00650a78ac43a4c727efc48394c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/affected.txt
    sha256: 182dced0c8998c5b5c361cc6465778cb9aab277ac3666a080b374e8ddc890059
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/base.txt
    sha256: 0b82272703e3a438830ea398e5a3c82a906f55e1acbea1454272b016e76b4989
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/catalog.txt
    sha256: ec179a2783c5b7685057369472cad4f1cf1ec03b424a398930dd142f30345a6a
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/consumers.txt
    sha256: 0455dcb325a8f10cb347ab7a7ecf8f1f25cc962a2a780e66d024db07e626f9e3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/corpus.json
    sha256: f9895fc7dd22551094f75ea070ef9a70239d91860a2349efe08e733b9dee952d
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/corpus.txt
    sha256: ddd8a249db19df3774f5e6cfb9f05696fc6b0d782a663dcfb0554021dcd2a8f1
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/cost.json
    sha256: a0a0870cf7fe0bf2c7c6efc68e2a939a7d33d276201ab8ad5fd30ca56fd082d3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/direct.txt
    sha256: 86c2a2b38684bf5881aa4cd495b0f3dee835c99862222e6cbca6cfe359354e8d
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/guards.txt
    sha256: a62caef197aeb8f5fe8520bb3557c432cc753ddf921b8044d3990a0d127b2b74
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/large.json
    sha256: f49fdedb3a3b2d1bcd47fd70266b687d5b5d690df49eb1c28b0796175e1a7dc5
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/measurement.json
    sha256: 71d42b47f81eb831450c39943ce2dd7f938fa5b30175e778cbf5f9935d0d2ed9
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/measurement.txt
    sha256: e6e143f1941cef95235334bcdaedf24f742d5b76df97ef8a4196abd5c0ddfc49
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/native.txt
    sha256: a8ce66dd5514f52a72310c705f6c4098beeda15604cb5dc2913a06dd6741cc88
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/small.json
    sha256: ed9cbcb032e817af3ca228034d3acc64a82ed0d45c02947425a876d6af092197
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/sources.sha256
    sha256: 54c3c7bb19ce35e33fe70d98dd74f26e3166ad264179c9c304ceadeca18b0413
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/verification.json
    sha256: bc3b31f28aa5f37302e509421dc2e6177dc3f4bab8ebf0a5897edfc85f116834
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-3/workload.json
    sha256: 38e8ca51759214759f6bb291cfb26240176c80d028695df645c8262064590c41
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-3-refactoring.md
    sha256: 48107e8018ab4ddf1bfba63406251b0f904935d9023006fc52e8bbb9af2715ec
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/BRIEF.md
    sha256: 7b9b2519c09304c8074820cac0e16225ebf1cdd76faf9e70bf0f8bb6b10a9268
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/FINDINGS.md
    sha256: edaae80d7e8e773b8f459b3bd64a6a87aaf40c52becf9fd089ea13c862384046
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/brief.json
    sha256: 7bf31a4f33e867657d801395a550ec8b1b70dd0d9e77147dd9144181038382ef
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/diff.patch.gz
    sha256: 2c1a52eba42309fd1331341e985d63a38b8a942dff2f4fed77be347ee14ab450
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/review.md
    sha256: 1ec58a2a39d93f945734663e607abef04bdfdd8f9c6c8d0672aaed2a91541020
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-3-r1/run.json
    sha256: 4a2ad2380f58e3d40345257d66988cde834035334e87be5d3f835d3c0411a2d5
---

# Phase 3 · Recursive SQL and measured performance

See [plan](001-plan-gate.md), [spec](notes/phase-3-spec.md), [decision](notes/phase-3-gate.md) and [refactoring](notes/phase-3-refactoring.md). Keep #443 open.

## DuckDB measurements

The private DuckDB 1.5.5 adapter matched all 200 questions at each scale on beast-3. All 20 fixed questions were timed. The ordered answer digest agreed across all four arms on each scale. See the [small](evidence/phase-3/small.json) and [large](evidence/phase-3/large.json) reports, [workload](evidence/phase-3/workload.json) and [source digests](evidence/phase-3/sources.sha256). Each repeat used the same 20 questions.

| Rows | Paired repeats | Warm DuckDB evaluation | Prepared Python evaluation | Fresh DuckDB total | Prepared Python total | Python singles total |
|---|---:|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.0852 | 0.0305 | 0.985 | 0.483 | 0.572 |
| 620,000 | 3 | 0.1121 | 1.0593 | 8.123 | 5.107 | 4.753 |

All times are medians in seconds. Warm DuckDB took about one ninth of prepared Python evaluation time at 620,000 rows. At 6,200 rows Python was faster. Fresh DuckDB was slower at both scales. The five-second evaluation deadline excludes document preparation. Memory samples are cumulative process readings. The separate prefix probe first favored DuckDB at one question at both scales. On small inputs it favored Python at 16 and 20, so the first win gives no general crossover threshold. The large probe favored DuckDB at all six measured sizes. Results are workload-specific and may reflect concurrent host load.

## Scope and limitations

C1–C3 cover private SQL execution on a snapshot with a bounded exact fragment and binary linear recursive closure. Cases include a diamond, cycles, an empty relation, a negative higher stratum and incomplete closure refusal. The two original runs refused 19 String-comparison joins each. Only the final complete runs support the measured comparison. The recursive worker now cleans up its accumulation table on refusal. SQL collection and validation timings are recorded separately. Hidden start-up and group costs matter for fresh queries. Exact width, arithmetic and unsupported-shape limits remain in docs/reference/duckdb-derivations.md.

The benchmark and API controls use explicit private registration. The default name is still reserved. No integrated registration, publication, universal performance claim or certification follows from this isolated branch. The owner retains the combined admission decision under #443. Phase reviews refer to earlier candidates, including the pre-repair C3 packet.

## Review and usage

[GLM-5.4](notes/reviews/phase-3-r1/review.md) approved the earlier static packet with findings. The [ledger](notes/reviews/phase-3-r1/FINDINGS.md) covers the original findings, the runtime cycle, String comparisons and a new lint finding. The benchmark was run after the repair, outside that review. The patch is retained as gzip. Initial RF1 and RF8 failures both identified the reverse adapter import. Preserve the exact historical Ruff output and manual staged checks approved for this phase. The controller confirmed 51 observations on implementation and 24 on repair, without trace issues.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `b8e18715fc4b40a46785abb2391883a1f4723afa` and the tested candidate was `b2487c67d30ec1cd3c1806b620726bffbca646c1`. The original and applicable spec digest was `cae50c906e3b0d281ddb3e2d5b0cbc213ab78385f25edad34bc2533b1c2a798f`. The ruling digest was `e1a6ac91452d3bad0230c3760fd70d8d3362e3be99ab15d4227dc3d821321edc`. [Paths and counts](evidence/phase-3/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 200–1000 | 711 | 0.71 |
| tests | 180–800 | 379 | 0.47 |
| fixtures | separate | 53 | n/a |
| generated | 0–180 | 29 | 0.16 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    36 passed, 4 deselected in 52.09s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    154 passed, 36 deselected in 74.43s (0:01:14)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 34.91s
    exit 0

    $ uv run python scripts/test_affected.py
    451 passed, 37 deselected in 251.87s (0:04:11)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 668.78s (0:11:08)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 94 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 6685c5571cc2f04de8e43490de42bd381802124a --strict
    changed against 6685c5571cc2f04de8e43490de42bd381802124a (6685c55): 31 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 211.67s (0:03:31)
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 1.30s
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 13.28s
    exit 0

## Open questions


C2 per-group DDL is measured in both reports. General mixed-failure ordering needs integrated verification before release. Keep four valid close reviews and leave #443 open.
