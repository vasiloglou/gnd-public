---
milestone: duckdb-derivations
station: phase-7
scope: phase-7
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "105 passed, 9 deselected in 77.92s (0:01:17)"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 0.17s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "159 passed, 105 deselected in 22.91s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 7.12s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "456 passed, 106 deselected in 59.80s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 187.48s (0:03:07)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 278 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base b42fb5cc917f1205854240b3d856713e67b839ec --strict"
    exit: 0
    output: "changed against b42fb5cc917f1205854240b3d856713e67b839ec (b42fb5c): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 73.55s (0:01:13)"
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
    output: "78 passed in 3.19s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 8d73170a08b79d4c9101369178d972f4744e6543eae721e44e4bedc1e945e671
  - path: dev/components/modules/_root.md
    sha256: 6ca18cdc80f070c468bdb9056984367f6c68aa63b24d0b50b2b17d32852c2170
  - path: docs/reference/duckdb-derivations.md
    sha256: 0d1fe240ef97f947b29a6d24a298955a97b0c5aeff259ff9ea08b8f7513d7dca
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: 503983fccd1b65b30b4f7915825b96c6e8a3d85149b49422c523560537e3c61b
  - path: src/gnd/derivation_backends.py
    sha256: c2e5721d910b02d30c4d5199c404b0ee0815c53f9e3552cb42b059d017867398
  - path: src/gnd/prepared_derivations.py
    sha256: bed516fbdabfa1316b77c1e3b927930a84eb284c494dcb6a4f76154feacd8db9
  - path: tests/fixtures/derivation_backends/duckdb/phase-7/dynamic-query-successor.json
    sha256: 15546832c95d255efb1f09eff6c4f2db4833224d18e5b3327b630e9e96b5711f
  - path: tests/support/pyrel_application_successors.py
    sha256: 9a7a3cf7b6cd75c217216032922dfaebebb22a7cb899e1c83b7c53165daf30a6
  - path: tests/test_duckdb_derivations.py
    sha256: fa6ef4ad353cb0b7599f5fe9803e01379b18541cef16fe7901283f975eefb1f4
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-7-gate.md
    sha256: ba87f9c45f21513072b8e0838bfc4e9bc46c83cdd0c0b6ee5083956afffc1c55
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-7-spec.md
    sha256: 2bc69cb49e7c43ff1343fe6bc37e65749d381628060f6d3de87ee989246ed70e
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/additional.txt
    sha256: 1466c83c1237fd87056429300859ff1fae78ec05a236df6bd1ebdb1bda30deb9
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/affected.txt
    sha256: 649a4c8b75a1a1db392483328306ee69c3ef8cdc4ffcce654ba063012a68bc23
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/base.txt
    sha256: e7ab8b265fb76104cec40bde1aa0f0398a57fbf0ddb64b002a275d7d3537bcff
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/catalog.txt
    sha256: 19d38af513a21c87fddd83f91d0054b352b6566bdeaef4c154cd74b2430e6414
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/consumers.txt
    sha256: 22c5385eacc24ee5b731af745cf669b4197695929f75c243ab3f3cbadd62b2d3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/corpus.txt
    sha256: b02ab6a52635d4e4185bf049c4303270de0fe7265cd1e921a0c3c618ed54bd62
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/cost.json
    sha256: 089ca27ac47008fa896aa5257bfbce7a8527e8a87881acd85db1b4436638c412
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/direct.txt
    sha256: c7aa525206875b97fb7d6842641052819fdc9174fdbf3a49e6af11b8e87205ea
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/guards.txt
    sha256: 993f2b300041c093ab2e5ee7ab858f6aee85b26204ace3f81e99fea62b7ef74f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/measurement.txt
    sha256: 2145d65f3f0b74305c486219f03643dd6483f63c21ae153825d5b8e5d321e5ba
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.csv.gz
    sha256: fe95853077ceb1ba37993a88d053ea5a90c1a8d104f42ffd076f5e5cd3a64244
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-large.json
    sha256: 65921afda936af6852c8635db36f5bcb0b2b61211c6f91fd44dbc63d29a960e9
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.csv.gz
    sha256: 797c228f0defecc957ad5f7f430551a8c9e716ae08af90567ade9988f7a75d48
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/peak-small.json
    sha256: 890df3f6e9c496fb37073d27dc09b0d0762bc793d64a3d86a12497e05fd26b16
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-large.json
    sha256: 606c31f82c1e506dd42a20a28b174fac6206fcf3e617deebf0e5aa6150a9a5ea
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/memory/stats-small.json
    sha256: 67881a7ea4c550f0fa51d950e48bcf64efc1cf53bb2e4dbb6e59f6e142a85107
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/native.txt
    sha256: 12edf28a9b2b6a4d96cc09e154a9e9a7eb5aacaa12ee24321fb5d21ae0fb7763
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/large.json
    sha256: ad5acddd6f00b6b52b8208a3964477efc968c38056850e4adf6fb10bca8af508
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/probes.txt
    sha256: 32a380dc05ade2ed586c7f93d0a0bcc6dbdb64fdf0da04ed750d28a1f1c64e5e
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/results.md
    sha256: 9e7319cc1068c85aaa705b0898e563070b844d7441c47a165b3e30185b759b50
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/small.json
    sha256: 21cecb1e491476d1784eee9946f70cde1e8c5bf679fc2119add1a977a2bd5a1f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/repair/verification.json
    sha256: b510819d15b645e1d4ac331a381cf110d809686f69f7bb40e0a204070b0bd8dc
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-7/verification.json
    sha256: 3e589f5be7e7ebe7688b9121abbdea81938b45469f876db4edc7e53fc4e5ff36
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/BRIEF.md
    sha256: 4cd140c87613d0c70a7003157bc9805ba1bb911febe0485262aac77f10ef70fc
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/FINDINGS.md
    sha256: e4e2f8c11d6e7cb2451906fadd30ac7b091bb15d7af857474f51d035acfa5a74
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/brief.json
    sha256: e9c39cde67aeb1bcdd950932d0549e26fe0885b974a4810dedd08484b6fe9809
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/comparison-probes.txt
    sha256: 3783dee3ed87819a4907a6ea58d6ce934684dbcc5aeb34c18d56a5c4d795e772
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/diff.patch.gz
    sha256: 3c235a875b4aaaeda39a5117859104eae9f058184bf1679ad8905214befdb67b
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/review.md
    sha256: 67bb3aeee06b55023f393eb6c364c1a23182f16fab3337673f3b373a0d5534c3
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-7-r1/run.json
    sha256: eede90760dcdc57529ee9a37c2e0f6955e4a285d47a3b7a249f38dea66d1caae
---

# Phase 7 · Request budgets and operand preflight

The [plan](notes/duckdb-derivations-plan.md), [spec with the owner's C3 scope](notes/phase-7-spec.md) and [ruling](notes/phase-7-gate.md) govern a2e6b02bd17452fd6df1882e495b4800654a32dd. The database remains private and unregistered. [Results](evidence/phase-7/repair/results.md) include timings, limits and the response to round nine. [Verification](evidence/phase-7/repair/verification.json) retains intermediate failures.

## Decision and refactoring

Accept this scoped repair under delegation. Preserve ordered delivery and cumulative caller limits while charging all proof work. The common plan carries an optional request roster, with legacy behavior retained. DuckDB validates operand and role types before execution. No extra engine or layer allowance. The shared query inventory was regenerated. The component suggestion concerning plan applications serves an existing example and cannot perform adapter admission. The optional rules inventory is absent. Source ownership is advisory.

Focused checks ran on beast-3. The first two measured turns had 23 and 25 observations. The 0.2.91 controller qualified and completed the bounded recovery with 7 observations and no trace issues. Earlier refused attempts remain charged to their own ledgers. The supervisor regenerated inventories, applied manual staged checks and accepted only the byte-identical 116 historical Ruff findings.

## Independent review

The owner authorized one GLM-5.4 [review](notes/reviews/phase-7-r1/review.md) from b42fb5cc917f1205854240b3d856713e67b839ec through ffb2f29b286fd7b3f6634cf7218af9763a0331e1. The [ledger](notes/reviews/phase-7-r1/FINDINGS.md) records its scope and dispositions. The patch archive expands to the exact reviewed bytes. The review applies to the private candidate. Close requires four valid reviews on updated evidence.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `b42fb5cc917f1205854240b3d856713e67b839ec` and the measured application revision was `a2e6b02bd17452fd6df1882e495b4800654a32dd`. The original and applicable spec digest was `2bc69cb49e7c43ff1343fe6bc37e65749d381628060f6d3de87ee989246ed70e`. The ruling digest was `ba87f9c45f21513072b8e0838bfc4e9bc46c83cdd0c0b6ee5083956afffc1c55`. [Paths and counts](evidence/phase-7/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 190 | 0.19 |
| tests | 80–900 | 390 | 0.43 |
| fixtures | 0–180 | 66 | 0.37 |
| generated | 0–180 | 15 | 0.08 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    105 passed, 9 deselected in 77.92s (0:01:17)
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.17s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    159 passed, 105 deselected in 22.91s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.12s
    exit 0

    $ uv run python scripts/test_affected.py
    456 passed, 106 deselected in 59.80s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 187.48s (0:03:07)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 278 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base b42fb5cc917f1205854240b3d856713e67b839ec --strict
    changed against b42fb5cc917f1205854240b3d856713e67b839ec (b42fb5c): 11 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 73.55s (0:01:13)
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 3.19s
    exit 0

## Open questions


The integration maintainer owns public registration, shared dispatch and parity under #443. Preserve the distinction between DuckDB's 256MB setting and process-tree measurements.
