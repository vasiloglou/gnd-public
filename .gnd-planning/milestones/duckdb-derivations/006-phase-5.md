---
milestone: duckdb-derivations
station: phase-5
scope: phase-5
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "69 passed, 8 deselected in 30.49s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 0.18s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "158 passed, 69 deselected in 24.06s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 7.71s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "455 passed, 70 deselected in 55.86s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 169.00s (0:02:49)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 172 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base beacd3f191e36d20569a90b36e055a5adddb6ac4 --strict"
    exit: 0
    output: "changed against beacd3f191e36d20569a90b36e055a5adddb6ac4 (beacd3f): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 53.59s"
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
    output: "78 passed in 3.25s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 82498c1477d3da39629d29b212df0dfb2d0f54d65135dfdfce1f5c0035faa094
  - path: dev/components/modules/_root.md
    sha256: 6664d69c5d3b157da3b75a70d65e45dd7cb66cffe4dd6b1b4c59af921e111115
  - path: docs/reference/duckdb-derivations.md
    sha256: cd0383bc7d86cc091d74f03a5e1d31e217c9efeff91a898184f7be2e9bc97086
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: 734d7cf96e467983362aae9946b13e20bd2b10c64e233becc8c21ee756c85255
  - path: src/gnd/derivation_backend_duckdb_numeric.py
    sha256: ab3285bf2f976705eebbb2f49a8abee3eea0e738a64081e39342b9f64dcee5e1
  - path: tests/fixtures/derivation_backends/duckdb/phase-5/dynamic-query-successor.json
    sha256: 712a2c5b50d2f03f5804672aa1d6a079d5606fcf59f46af9cd8e4ec59914af09
  - path: tests/support/pyrel_application_successors.py
    sha256: bbd73918f9249be3283af5744f242955627d415d3471fc2463be1f1c86cc6e36
  - path: tests/test_duckdb_derivations.py
    sha256: 8b7534c614423aa00d3d6a370a78ec4d46eea3137ac7b4dfe3514f432c2705ac
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-5-gate.md
    sha256: a3b63a9a78e806659d39317dd4e92e30f50eb0f707084ddcb149c2d61633a0fb
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-5-spec.md
    sha256: 33fec4346b74b86205c8a9ba9b77905ee325bec7752fefbd0c4e16a8405c0fd3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/additional.txt
    sha256: 2dbe42cdfe131c2006a49e5df5f7682962f72b59f7db68f625442c1a34965e30
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/affected.txt
    sha256: 5a23d0cb0e2faf69ce7906503df9ff9f3e2c9da71b53fd1794ca1ae4697daa9b
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/base.txt
    sha256: 2ea4e3518d37853efe6b9a078df227fc755731ef93eb4fd9a325ffce12a68bd7
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/catalog.txt
    sha256: c20aa0dcef3995882efc5a1130918c2e24db5d826d8a670f9303e602a644c6ef
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/consumers.txt
    sha256: 7aa211d8a5662c30296871c4eff4e448db7b6986fc78f5968a5e2d5f1292930c
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/corpus.txt
    sha256: 9414b6ffdbe1d3762192afaa360880e729993f579702ab2d089d1b3d2c497440
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/cost.json
    sha256: cae74c394f8136563fec5b36a81aeff7012d85e854d7167e479f671535603db7
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/direct.txt
    sha256: 5fa0a2f21e978f167d8ac90c571e207208f3679e4852094a903dc98988ca2385
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/guards.txt
    sha256: 7177ada8f29200798d0ff6997df73be644696270526433d03e48280a94f7f0ae
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/measurement.txt
    sha256: 93dac10b4ef8da8957d53831becd991afc1abc6a191dee8f52a2a7161a51d656
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/native.txt
    sha256: 6a506ffd6749b1adcc376ea2db1444053a72b55df594318dbc7271ccf430431d
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/large.json
    sha256: 02bf848d72ef76369f70654ed98b7beec026d63f8a5fb18faabdcbb1e3300636
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/results.md
    sha256: 3dbbf196da5c8fdb6ed1f6e738b3320f84ad1a541d1a937fc0f06befd9264c89
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/small.json
    sha256: 1cb2964c56ee5fe87e409b45ddb77d347e766c359f45c3b0f770cf0cc36a83e3
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/repair/verification.json
    sha256: 3a8d078b82b530324cd9ae1b88ec9f8a76a3b535a731f387c0ae0579a1ff1965
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-5/verification.json
    sha256: 96423739032c530051e35ce362ce8dd1b3d6e70f43016ebab45461a60c034e83
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/BRIEF.md
    sha256: 7b2fb4dded6dab61e03593ceb7017a9bf312a856178a0851e765a73538f983c3
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/FINDINGS.md
    sha256: ca859df536e654e459de5415101f7e5766fdf322de68697097f05bc91b8a68dd
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/brief.json
    sha256: a32eebdf70051d1fa4b8b0969f48daf911b128438325ff2b954ed8e1de24aab1
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/diff.patch.gz
    sha256: 3253710e1a1d6c884fc7cddacfb1ba0a208194cc5ee5e221a90206a29681f922
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/review.md
    sha256: 610c4ce13026c11b4a73ecd927e57891a046ae24ba1d34b9ac7d81fd633080ba
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-5-r1/run.json
    sha256: 4d53b97ec43c5ef9a103a0bcc2c2974377827122a53877d4a924467769ebbe0e
---

# Phase 5 · Repair review and verification

The [approved plan](001-plan-gate.md), [additional requirements](notes/phase-5-spec.md) and [owner delegation](notes/phase-5-gate.md) apply. The owner subsequently approved the independent review and a separate close panel. This phase binds application revision a19dfdb0ff85a3b13e35d7e38dae5ed14a566fff with [controlled measurements and regression history](evidence/phase-5/repair/results.md), [source hashes](evidence/phase-5/repair/verification.json) and the [small](evidence/phase-5/repair/small.json) and [large](evidence/phase-5/repair/large.json) runs.

## Scope and decision

The private DuckDB 1.5.5 session uses one thread and a 256 MB engine limit without spill. The five-second request limit and separate second for cleanup remain. The exact term path checks Boolean and numeric conditions in order, counts surviving bindings before deduplication, and refuses unproved intermediate widths. A larger base table alone does not exhaust the 100,000-binding budget. Canonical short-column equality and inequality comparisons can prune known failures. Longer operands use the checked streaming path. The original Decimal counterexample now returns the same single row as Python. The negative Rational and Decimal controls add a different row count and reverse the equality comparison.

The prepared timing comparison uses 20 common heads and separates warm evaluation from fresh total time. No default registry change is requested. Other backends and integrated parity remain separate work under #443.

The additional public test with 100,000 distinct proofs of the same Decimal pair timed out in all three attempts. At 100,001 the native path refused excess work before deduplication. The Python reference returned a single row at both sizes. See the independent review dispositions for timings and the private control. No general latency claim follows from the benchmark. The owner and the close panel should assess this limitation before admission.

## Review and implementation

GLM-5.4 returned the [phase diff review](notes/reviews/phase-5-r1/review.md). See the [dispositions](notes/reviews/phase-5-r1/FINDINGS.md). The packet included source and test changes, results and checks. The full raw measurement documents were excluded from the diff and retained separately. One reviewer is one reviewer. The phase opinion contributes no vote to the four required at close.

The scoped controller qualified and completed 2 measured work turns with 20, 9 observations respectively and zero reported trace gaps. The second turn strengthened tests. The supervisor updated generated inventories, checked the component catalog, preserved the approved byte-identical Ruff baseline and used manual staged checks. The repair uses existing private backend boundaries. No production registration, cross-engine refactoring, release or certification is included.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `beacd3f191e36d20569a90b36e055a5adddb6ac4` and the evidence revision with the same tested source was `ae0dbfce995c0fe7a9d5a4e22245c1943003ef50`. The original and applicable spec digest was `33fec4346b74b86205c8a9ba9b77905ee325bec7752fefbd0c4e16a8405c0fd3`. The ruling digest was `a3b63a9a78e806659d39317dd4e92e30f50eb0f707084ddcb149c2d61633a0fb`. [Paths and counts](evidence/phase-5/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 85 | 0.09 |
| tests | 80–900 | 323 | 0.36 |
| fixtures | 0–180 | 60 | 0.33 |
| generated | 0–180 | 9 | 0.05 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    69 passed, 8 deselected in 30.49s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.18s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    158 passed, 69 deselected in 24.06s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 7.71s
    exit 0

    $ uv run python scripts/test_affected.py
    455 passed, 70 deselected in 55.86s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 169.00s (0:02:49)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 172 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base beacd3f191e36d20569a90b36e055a5adddb6ac4 --strict
    changed against beacd3f191e36d20569a90b36e055a5adddb6ac4 (beacd3f): 10 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 53.59s
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 3.25s
    exit 0

## Open questions


Integrated parity and registration remain with the owner under #443. Review the independent close findings before admitting this private implementation.
