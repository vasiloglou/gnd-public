# PyRel phase 6 · Recursive inputs and Integer ranges

Application revision bab717c8567d6601f8d00e573e11e21fb3bf2c91 implements the [round six repairs](../../notes/reviews/close-r6/FINDINGS.md) under the [phase decision](../../notes/phase-6-gate.md). The [owner amendment](../../notes/pyrel-derivations-plan.md) replaces the private target with relationalai 2.5.0 and DuckDB 1.5.6. The historic 1.30.1 and 1.5.5 tutorial environment is unchanged. Old misses, including the 5.0682-second attempt on the new pair, remain in the [earlier evidence](../phase-5/repair/results.md).

## F1 · Edge provenance

The four-edge copy previously returned ten rows while its recursive bound was zero. At 50 edges the compiler charged 50 in total, even though the asserted-edge formula alone charges 130,050. These are bounds, independent of actual optimizer operations. The compiler now verifies asserted edge ownership using the selected plan and the model. The five-line benchmark driver adjustment supplies the same fact declarations to the revised bound calculation. The focused cases cover derived and semiderived copies, renamed operands, cycles and inconsistent plans. Both public copy probes returned unsupported-feature with no rows. The four-edge Python answer retained ten rows. Asserted linear closure remains supported.

The first turn passed all native tests. Ten new default tests intercepted the process supervisor ahead of compilation. The next turn checks that unsupported inputs never start native evaluation while allowing the serial compiler to refuse. The [verification record](../phase-6/repair/verification.json) retains intermediate failures and actual measured turn counts.

## F4 · Empty Integer intersections

A disjoint join could feed an inverted interval into arithmetic. The two endpoint probes formerly produced an out-of-range lower or upper value, although the actual join was empty. The repaired proof rejects an empty intersection before arithmetic. The focused cases distinguish disjoint bounds from a valid shared endpoint and genuine overflow. This is a conservative private capability restriction.

## Measured workload on beast-3

[Small](../phase-6/repair/small.json) and [large](../phase-6/repair/large.json) each retain all 200 questions. The case statuses, refusal reasons and answer digests match phase 5. Each scale had 168 matches, 30 unsupported domain counts and two resource refusals. The predeclared 20 included five omitted heads. The 15 supported heads ran before coverage and in the later paired fresh runs. Median totals cover five small and three large repetitions. Times are in seconds.

| Base rows | First PyRel | Later PyRel median | Python median | Public calls | Compiler launches | Completed native batches | Deadline misses |
|---|---:|---:|---:|---:|---:|---:|---:|
| 6,200 | 1.6751 | 1.6853 | 0.2587 | 206 | 176 | 174 | 0 |
| 620,000 | 3.8225 | 3.8265 | 2.3592 | 204 | 174 | 172 | 0 |

All measured requests met both deadlines in this run. The five-second request clock covers startup, transfer, compilation, native evaluation and validation. End-to-end measurements include preparation and cleanup. The prior 8.86-second compatibility exercise ran during installation. Installed distribution checks run on each worker launch. Results cover lowercase JSON model paths on this host, with no cold installation, untagged JSON or YAML performance guarantee.

### Omitted timing heads

- q_join_00 · resource-limit
- q_join_01 · resource-limit
- q_aggregate_00 · unsupported-feature
- q_aggregate_01 · unsupported-feature
- q_aggregate_02 · unsupported-feature

### Supported timing heads

q_join_02, q_join_03, q_join_04, q_join_05, q_anti_00, q_anti_01, q_anti_02, q_anti_03, q_filter_00, q_filter_01, q_filter_02, q_filter_03, q_exact_00, q_exact_01, q_recursive_00

## Verification and decisions

Focused checks overlapped the small measurement on beast-3. The conformance payload builder found by the component search assembles reports and cannot prove edge provenance. Direct reads stayed at 304. The supervisor checked source hashes around both runs. Runtime paths are normalized. The verification file binds the raw and normalized ledger digests. Its focused command summaries overlap. Only byte-identical output to the [116 historical Ruff findings](../ruff-baseline.txt) was authorized. Strict component checks passed and the optional rules inventory is absent. The distinct private PyRel emitter remains responsible for compilation. The measured phase changes neither public registration nor the tutorial runtime.

Independent GLM-5.4 review approved. Four valid reviews are required on this candidate. Keep integration under #443.

## Scope of the comparison

The synthetic generator contains 200 named cases and 49 distinct rule definitions. Eight core relations together have 120 rows. Only two queries use the expanding archive tables. These counts establish synthetic coverage only. They do not predict downstream business coverage or production latency.

## Which local runtime pair and rule combinations produced complete typed relations?

The isolated relationalai 2.5.0 and DuckDB 1.5.6 pair passed the native matrix including projection, joins, union, covered negation, Integer filtering, grouped selection, duplicate-proof distinct count (two), signed sum (23), min (7), max (9), and linear reach over asserted edges in both directions with cycle and empty controls. The additional four-edge chain with a same-shape asserted sibling gave ten matching pairs. Plain disjoint inputs (5) and (7) refuse conservatively, while touching intervals compile. The thirty domain counts and both growing archive joins remain excluded. No acceleration or universal five-second guarantee is claimed.

Round six F1 and F4 received code changes and regressions. The approved phase 6 amendment addresses F2. The fixed head list and timings address F3 and F5. F6 on other input formats remains a performance limitation for integration under #443. F7 is checked against the original baseline below.

## Focused exit checks on beast-3

    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    exit 0 · 24 passed, 102 deselected in 30.56s

    $ uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
    exit 0 · 1 passed in 2.29s

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    exit 0 · 201 passed, 78 deselected in 9.17s

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    exit 0 · 78 passed in 5.69s

    $ uv run python scripts/test_affected.py
    exit 0 · 620 passed, 25 deselected in 80.36s (0:01:20)

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    exit 0 · 940 passed, 2 deselected in 150.09s (0:02:30)

    $ uv run ruff check
    exit 1 · Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).

    $ python3 scripts/components_index.py changed --base main --strict
    exit 0 · changed against main (b6a9f88): 209 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py changed --base 01fbebf1ba797419d70ecb37183062af57f7ced2 --strict
    exit 0 · changed against 01fbebf1ba797419d70ecb37183062af57f7ced2 (01fbebf): 14 file(s) differ; 0 to fix, 0 warning(s), 0 to reread

    $ python3 scripts/components_index.py --check --strict
    exit 0 · (no output)

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    exit 0 · 204 passed, 1 deselected in 49.85s

## Evidence digests

- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/large.json · 11ea4988c86a17170607bbacce5125b50e839ef6cdd058f0ae835eaab1b9021c
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/results.md · b7a97469ae91a6992668b880054f58cbd5c79aab83fd83467aea1a854a4821bd
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/small.json · 3b76ffb909af760a84b2940a43bef1cacdbc42cd0eafbc2b6dba6ab39d4afadb
- .gnd-planning/milestones/pyrel-derivations/evidence/phase-6/repair/verification.json · 475eca9e30088eb78a77bb874c079ffd4027ddbfe76c95a727d8d31e92ea6963
- .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt · a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
- .gnd-planning/milestones/pyrel-derivations/notes/phase-6-gate.md · ca7d83f146a5d4f95e7863a9900f303d04b98a7ddf97f62d5a506db5c94d63b5
- .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/review.md · 29f19e02d67930e11d182830451dc6ff2e99e0fec334c396efe9427863ebc14b
- .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-6-r1/FINDINGS.md · 8c3c68268d2cc7e9bc221a4732c480f342aa412e198f865e31b2f03a1d97bf33
- .gnd-planning/milestones/pyrel-derivations/notes/reviews/close-r6/FINDINGS.md · 94660f1d1c82d596968ef15fd394bb7b8c6bfbb30ff52e6525b2ba4c3b5ef7b4

## Record audit

- .gnd-planning/milestones/pyrel-derivations/001-plan-gate.md at 314f949759e7 · 8 references verified at recording, 1 superseded.
- .gnd-planning/milestones/pyrel-derivations/002-phase-1.md at 4298fe42a75c · 37 references verified at recording, 9 superseded.
- .gnd-planning/milestones/pyrel-derivations/003-phase-2.md at d975034a5ea2 · 40 references verified at recording, 11 superseded.
- .gnd-planning/milestones/pyrel-derivations/004-phase-3.md at ae3bd4104f15 · 36 references verified at recording, 9 superseded.
- .gnd-planning/milestones/pyrel-derivations/005-phase-4.md at 759d4bd60761 · 36 references verified at recording, 8 superseded.
- .gnd-planning/milestones/pyrel-derivations/006-phase-5.md at 90d42920c526 · 35 references verified at recording, 8 superseded.
- .gnd-planning/milestones/pyrel-derivations/007-phase-6.md at df9cb656815d · 35 references verified at recording, 0 superseded.
