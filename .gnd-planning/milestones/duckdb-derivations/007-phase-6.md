---
milestone: duckdb-derivations
station: phase-6
scope: phase-6
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-17
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short"
    exit: 0
    output: "87 passed, 8 deselected in 51.79s"
  - command: "uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short"
    exit: 0
    output: "1 passed in 0.16s"
  - command: "uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "158 passed, 87 deselected in 22.13s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 6.58s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "455 passed, 88 deselected in 55.52s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 152.83s (0:02:32)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against main (b6a9f88): 213 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 --strict"
    exit: 0
    output: "changed against 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 (8bce65d): 9 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 48.99s"
  - command: "uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short"
    exit: 0
    output: "78 passed in 2.71s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 84b64540e7e7d1103251eb7f04e9ec2c803231c97afd5d835f1a451360286b48
  - path: dev/components/modules/_root.md
    sha256: aaf6abeb5bbb3a921876d13e9cc8100c782c84887168ec8d4d9b16a452e8fabe
  - path: docs/reference/duckdb-derivations.md
    sha256: 8f21bd19a826d155da12bc57be20ea9b465964218c0c80c5dbd4e6c6e1c969ab
  - path: src/gnd/derivation_backend_duckdb.py
    sha256: 2e1d2ae3746986b67a239748f6a0f4e7eda26cc4efcd760ca847b7f1d2353c9a
  - path: tests/fixtures/derivation_backends/duckdb/phase-6/dynamic-query-successor.json
    sha256: 527a8fd574269a9225fddb859b4247dc31fae884615b8ff99e48e0b549318ebd
  - path: tests/support/pyrel_application_successors.py
    sha256: ca07666e9ee914332328b2cc6d2dc3128ca93c3bac2823967d64ce2caaefbf0d
  - path: tests/test_duckdb_derivations.py
    sha256: fb393f0aeec3c8026a8242ae1d6876ffe22cbf12b02441e7a870e6997a1e56e8
  - path: .gnd-planning/milestones/duckdb-derivations/notes/duckdb-derivations-plan.md
    sha256: 0d5cac3021e9359223bfc64249dedc228f816bc0ab91fe87e1287763332526a2
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-6-gate.md
    sha256: 6f9392cf61f66ea1476c501657d800909f67a0fc835c8d341679b93d579c62ff
  - path: .gnd-planning/milestones/duckdb-derivations/notes/phase-6-spec.md
    sha256: bd4750a8b33582ed61fd9d941f3fede8785fe1ffa41c8cea606ba7a6cde24336
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/additional.txt
    sha256: 29058b642b360eb1606e38c2d8b6cfeb08050afe71db0de2b6c00e4f25c80cf1
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/affected.txt
    sha256: 0a6baa4db85bd0c02cddaa30336741e61eb228e0e14d3264d8b46497b1749c66
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/base.txt
    sha256: e122ee33210ff4def5cf59211f8c1326c1f026a4110c58f67025f3d115300b9e
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/catalog.txt
    sha256: 941fce9e6187bd33fbb4363e3556c5117f164cfec02da6319202dd9c39836a36
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/consumers.txt
    sha256: fff2c3aa21e155b4c1b21c1a2677ee4752866d894fa814f4275d027c63a056e8
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/corpus.txt
    sha256: 2494131bb9824e0d42064c7f5d05c468d412122a84827ae7ab2621cd700c1fe0
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/cost.json
    sha256: 64f3fd82bbe44a47756eefde062ec72e8b7913019254c0d6f13c4ef183012288
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/direct.txt
    sha256: be78be321756d81777e46f3328af2e4db3b57d1d2d5dfb7822d6c46c93f62b59
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/guards.txt
    sha256: 8ea452854a8186f98a64e25e817ae9efe86370e609d2af8fe297db47ab42ce20
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/measurement.txt
    sha256: 3d236a3abe2dffe5701d2125fd31012892f81350ccbc88e6bf1fde750edaf1ec
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/native.txt
    sha256: 3ea0f69b3ef72e3287913ff102d5dd3650f9824dcd0276d44a26a701ac1bf677
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/large.json
    sha256: 56b10a9b4c426c4b50f1de1e2aa83b890e69c277a937adb76496f242a945c27f
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/results.md
    sha256: 881a9e9ebadf704039f80c48321a0a676055a5d3fac72022d9a8cd8803a10f9a
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/small.json
    sha256: 314f11c4586087095933f41d910e3bba288eaef56ce3432d7469f47c7d1677da
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/repair/verification.json
    sha256: b3761f6eb169e47d8ad5dce903d299445c3ea01ab406f67e69f37bde9ded761a
  - path: .gnd-planning/milestones/duckdb-derivations/evidence/phase-6/verification.json
    sha256: 431b0810a7b48a0dd31e131a20154858551b1702c5a1631cc5ff6ae6e2617aa4
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/BRIEF.md
    sha256: f4438df6937f8a5360b38cf1bad2980d7e0f55b98f59208f31461ad6f4ebeb60
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/FINDINGS.md
    sha256: 4db4fec982745215d451d9144f805930ea84f4ca447fc6c7e9d8649c1ea7c193
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/brief.json
    sha256: bec6d5963d4fe912930f87631a2ee25d67f9d4ad3e34991dd88f14eeaa6675ec
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/diff.patch.gz
    sha256: c01a49313055ddd1a5c6e9bc624f24e71afed29af54fd7d6cae198620276cdf5
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/review.md
    sha256: 3bd9c03eef34e188219bd53580135b741d1167a4dd3a696fe26fad03180f55e7
  - path: .gnd-planning/milestones/duckdb-derivations/notes/reviews/phase-6-r1/run.json
    sha256: 750cde4ba8078d2589c92a39580d91a53920bbee212eff23e22a3fd2a2e8c54e
---

# Phase 6 · Repair evidence and review

The [approved plan](001-plan-gate.md), [spec](notes/phase-6-spec.md) and [delegation](notes/phase-6-gate.md) apply to application revision 57214a601362d01da72adda7603615327ef83030. See the [measurements](evidence/phase-6/repair/results.md), [source and verification hashes](evidence/phase-6/repair/verification.json), [small ledger](evidence/phase-6/repair/small.json) and [large ledger](evidence/phase-6/repair/large.json).

## Scope and decision

This repair covers the two blocking [round-seven cases](notes/reviews/close-r7/FINDINGS.md). Each stratum charges every proof before storing distinct head tuples, including aggregate outputs. The public 100,000-proof call returned one row in 1.696 seconds. The next proof exhausted the work budget. The self-join and grouped sum now agree with Python at 316 and 10,001 proofs. Both orders of the mixed filter returned the expected negative pair. Rounded Float heads are final only. The SQL optimization stops at eight comparisons and retains ordered validation of the entire predicate list.

The private worker reuses its typed loader. The example application compiler does not implement native relation materialization. Reuse the existing counted inventory, with no direct query additions. The optional rules inventory is absent. The two-scale result supports a large warm-batch comparison only. It does not establish integrated registration or speed across workloads.

## Review and implementation

The owner authorized an independent GLM-5.4 [review](notes/reviews/phase-6-r1/review.md) and a separate close panel. The reviewer received the cumulative implementation diff from 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 to 70212aa4b4c322a159c553f62b14f70c56cda134, source, tests, specs and results summaries. The [findings ledger](notes/reviews/phase-6-r1/FINDINGS.md) records the disposition. The single opinion contributes no vote to the close panel. The archived diff decompresses to the exact reviewed patch.

The completed implementation turns in this phase's final ledger recorded 21, 23, 8 observations, with zero reported trace issues for those turns. The supervisor regenerated inventories and ran staged checks manually. Tests ran on beast-3. The owner allowed only the byte-identical 116-finding Ruff baseline. The focused selections overlap. No publication or registration decision follows.


## Added lines

Each row uses the approved supplemental estimate. Inventory and fixtures are listed separately. The base was `8bce65d623e4c7f61afb55c9bb438b89e943e0b9` and the measured application revision was `57214a601362d01da72adda7603615327ef83030`. The original and applicable spec digest was `bd4750a8b33582ed61fd9d941f3fede8785fe1ffa41c8cea606ba7a6cde24336`. The ruling digest was `6f9392cf61f66ea1476c501657d800909f67a0fc835c8d341679b93d579c62ff`. [Paths and counts](evidence/phase-6/cost.json) use Git numstat with rename detection. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 60–1000 | 159 | 0.16 |
| tests | 80–900 | 535 | 0.59 |
| fixtures | 0–180 | 90 | 0.50 |
| generated | 0–180 | 5 | 0.03 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_duckdb_derivations.py --tb=short
    87 passed, 8 deselected in 51.79s
    exit 0

    $ uv run pytest -q -s -m derivation_oracle tests/test_duckdb_derivations.py::test_benchmark --tb=short
    1 passed in 0.16s
    exit 0

    $ uv run pytest -q tests/test_duckdb_derivations.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_public_derivation_parity_local.py tests/test_exact_numeric_aggregates_phase2.py tests/test_prepared_derivations.py tests/test_derivation_backend.py tests/test_derivation_backend_api.py --tb=short
    158 passed, 87 deselected in 22.13s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 6.58s
    exit 0

    $ uv run python scripts/test_affected.py
    455 passed, 88 deselected in 55.52s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 152.83s (0:02:32)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against main (b6a9f88): 213 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 --strict
    changed against 8bce65d623e4c7f61afb55c9bb438b89e943e0b9 (8bce65d): 9 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 48.99s
    exit 0

    $ uv run pytest -q tests/test_public_derivation_parity_corpus.py --tb=short
    78 passed in 2.71s
    exit 0

## Open questions


The milestone maintainer retains integrated parity and private registration under #443. Reconcile the phase evidence and reviewer dispositions before the separate close decision.
