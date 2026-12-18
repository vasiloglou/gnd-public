---
milestone: duckdb-derivations
station: phase-4
scope: phase-4
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "53 passed, 8 deselected in 10.92s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 0.29s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "158 passed, 53 deselected in 30.73s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 11.27s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "455 passed, 54 deselected in 105.67s (0:01:45)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 299.42s (0:04:59)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 136 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base a94caee670f46af973353b169dba19a56a0c05da --strict"
    exit: 0
    output: "changed against a94caee670f46af973353b169dba19a56a0c05da (a94caee): 13 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 115.29s (0:01:55)"
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
    output: "78 passed in 5.41s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: f15ef333dcd423c8b9305e4dcbcb4bfede4e4c8e2ed5f18cb510ded712ca970a
  - path: dev/components/modules/_root.md
    sha256: 2ca6c870dd41d05d69297d1eff84ae0ec6440147abae9fae1c61530f96a11061
  - path: dev/components/modules/tools.md
    sha256: 6ed14372a71a9f760107fa0379979942a3240fe8f103354743bcd6044cef821d
  - path: docs/reference/duckdb-derivations.md
    sha256: f18b9725eb69a3b521cf117beda04d0993adae3f71c6fd2c012a060bdda18233
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: 35f4df363bf0beb1d2406cf1a03c49975ec786eac4b0b7280dc84480eddc9240
  - path: src/gnd/derivation_backend_duckdb_numeric.py
    sha256: e23e563aecad2f30fa8b64a23f37b2df73072f048c7f9541408ff4e7905ebadc
  - path: src/gnd/derivation_backend_process.py
    sha256: ba351ac6aab3581e4db65e0122c7899ceeed6ba190affdbc87bfc84dc765152b
  - path: tests/fixtures/derivation_backends/duckdb/phase-4/dynamic-query-successor.json
    sha256: 4fb3c7bd9e05c655eacc83f7b6a3f3cad118c3942567ed042d6a8088d3e0115f
  - path: tests/support/pyrel_application_successors.py
    sha256: ea313740686c4c6a9a1ed8ef0f57d8bfe629e6c5464f5a74a4c2ccb51d28a0b0
  - path: tests/test_duckdb_derivations.py
    sha256: c7e686f5e4f07464bf2b539136d83c1b302af416ecac46cd0b1566700da8f450
  - path: tools/measure_duckdb_derivations.py
    sha256: 5cebe7e7c29952ed8fbb97326eb33fb9948e18e11c067aecb3ccf849893638be
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-4-gate.md
    sha256: b29337deaa792bb187a288fc0643ab8b8f0944797587015e4168ef50aaec05e0
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-4-spec.md
    sha256: 8660dd9bdc17e7bd8d188e4771e66596939b38fdf326b372645d893f10ca6322
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/additional.txt
    sha256: b3b0f94367a160635522cc353471406651a14999eddd1750319976fb9ed5ed69
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/affected.txt
    sha256: 5daf49d6a681aec09caae8d4f38fdb4ebef503ac5036c9953ca4fe45e4f74646
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/base.txt
    sha256: 525948eb1823fc6f559a12eb08d1c348c4589156018fb97de49c8af73de10606
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/catalog.txt
    sha256: 5b1fa5b55a57ed100dca8983e04430241b5d44de1bc5f1b9a77d352dc4190036
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/consumers.txt
    sha256: da1e5c48b4cb3f9ec195fa8a81f40c55ed02cad4b24ddcc1258185819118d4c2
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/corpus.txt
    sha256: 904845bf0de226543f0980dd9076ffa3937e5cac3e71a845a5ae970a19fc96be
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/cost.json
    sha256: 5a193ab52f39bd0703f6c0b2a044c081634453fdeceb6b8cde427ea43df9fa0c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/direct.txt
    sha256: 645751c68a05fc30d7af650ffbab5a9c83cd75e3e0f2291d35770d486cf2c297
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/guards.txt
    sha256: deaf6536f637a7ffa1b815cc129d3404cc2fd239298af7f180668e5721c4af85
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/measurement.txt
    sha256: fd0dc09d434b3807b93f3010fcdceb6196c98d39ba8907390f11d03b4d951ba6
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/native.txt
    sha256: b6cd381f8bfdda0a0b845f6a6e6ac80782a67d36e91af663247f5bf6d97fd1c2
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/large.json
    sha256: 6c3dc1e3010eebcb56471dd1b8c76941121418c260a7f23cdecd22650b3b96da
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/results.md
    sha256: da79d40fedcf75286af2869344c1f7c71e915189ed03d3f2a07f32714014d562
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/small.json
    sha256: b4461a331a767a8f0e8265470acd3416f9c7f15d898594a5458d89766f9695fa
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/repair/verification.json
    sha256: 10a0e1542250e1d90690cf0df0ab882cd897d56637f60597145f27a8477b9ece
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-4/verification.json
    sha256: ddcb365802bfc66cf35d07e777722d09af782d896a34c3ddc86565c4b4333a8d
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/BRIEF.md
    sha256: 61d6f875ac963544f3f37d1b2261156638f068865ddafd30f9b51e7a8adb0170
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/FINDINGS.md
    sha256: be706d89ea34a5155f9704daea257f45f5c106466e1860483f3e9301d9cee1f6
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/brief.json
    sha256: c485cbc87380cd550afbb9e1b352df3894aaeb6e640335e72bf097803e8455a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/diff.patch.gz
    sha256: 924ce7a7577491fd444c7cfd64be4df5e3d92296230cfc0112b1a332bd81f2bb
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/review.md
    sha256: 38fff8e0e2eab08bb2f83fc3d5092fe637210be6b9b560537380160f61809f80
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-4-r1/run.json
    sha256: 847937472ba6f409cd30bc2ec4b5c0c5cee1984476a95e391c9f0e2deee52c86
---

# Phase 4 · Repair review and verification

The [approved plan](001-plan-gate.md), [additional requirements](notes/phase-4-spec.md) and [owner delegation](notes/phase-4-gate.md) apply. The owner subsequently approved the independent review and a separate close panel. This phase binds application revision ebe457f91b888dff46723c6e97527afc862e9969 with [controlled measurements and regression history](evidence/phase-4/repair/results.md), [source hashes](evidence/phase-4/repair/verification.json) and the [small](evidence/phase-4/repair/small.json) and [large](evidence/phase-4/repair/large.json) runs.

## What the measurements cover

DuckDB 1.5.5 uses a private prepared snapshot, one thread, a 256 MB engine limit and no spill. The request has five seconds and a separate second for cleanup. Candidate work before deduplication and returned cells are each capped at 100,000. A session can hold a larger asserted relation. Look for a selective filter in the large input control. A clean reset leaves base tables available after ordinary refusals. The worker can read one extra row to expose overflow to the public caller. The encoded transfer cap is 8 MiB.

The covered exact terms must stay within 38 decimal digits on both numerator and denominator, including nested intermediate results before cancellation. Integer storage uses signed 64 bits. Count, sum, min, max and average use distinct contributions and guarded native arithmetic. A specified count domain includes zero contributors. Extended numeric and explicit domain limits apply at 10,000 bindings. Neither general floating division nor arbitrary recursive SQL is claimed.

Recursion covers one binary linear closure over asserted String pairs. Cases include diamonds, cycles, an empty input, later negation and refusal before returning an incomplete closure. A private registry exercises the public API. Other engines, admission to the default registry and the existing constraint path are outside this independent decision. Earlier reports each lost 19 String joins. Only current, complete reports justify the workload comparison. Cumulative live RSS is sampled and cannot show a process tree peak.

## Review and implementation

GLM-5.4 returned the [phase diff review](notes/reviews/phase-4-r1/review.md). See the [dispositions](notes/reviews/phase-4-r1/FINDINGS.md). The packet included source and test changes, results and checks. The full raw measurement documents were excluded from the diff and retained separately. One reviewer is one reviewer. The phase opinion contributes no vote to the four required at close.

The scoped controller qualified and completed three measured work turns with 34, 28, 30 observations respectively and zero reported trace gaps. The supervisor updated generated inventories, checked the component catalog, preserved the approved byte-identical Ruff baseline and used manual staged checks. The repair uses existing private backend boundaries. No production registration, cross-engine refactoring, release or certification is included.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `a94caee670f46af973353b169dba19a56a0c05da` and the evidence revision with the same tested source was `dc5f008d5e2c9408e0177c2f6b946205ea3a231d`. The original and applicable spec digest was `8660dd9bdc17e7bd8d188e4771e66596939b38fdf326b372645d893f10ca6322`. The ruling digest was `b29337deaa792bb187a288fc0643ab8b8f0944797587015e4168ef50aaec05e0`. [Paths and counts](evidence/phase-4/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 218 | 0.22 |
| tests | 80–900 | 581 | 0.65 |
| fixtures | 0–180 | 60 | 0.33 |
| generated | 0–180 | 13 | 0.07 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    53 passed, 8 deselected in 10.92s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.29s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    158 passed, 53 deselected in 30.73s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 11.27s
    exit 0

    $ uv run python scripts/test_affected.py
    455 passed, 54 deselected in 105.67s (0:01:45)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 299.42s (0:04:59)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 136 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base a94caee670f46af973353b169dba19a56a0c05da --strict
    changed against a94caee670f46af973353b169dba19a56a0c05da (a94caee): 13 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 115.29s (0:01:55)
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 5.41s
    exit 0

## Open questions


Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.
