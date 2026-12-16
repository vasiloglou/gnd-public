---
milestone: prepared-derivations
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short"
    exit: 0
    output: "173 passed in 6.57s"
  - command: "uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "184 passed in 87.46s (0:01:27)"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "853 passed in 169.82s (0:02:49)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 236.20s (0:03:56)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6e27ec): 64 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base d868fa94 --strict"
    exit: 0
    output: "changed against d868fa94 (d868fa9): 24 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_v61_phase2_api.py tests/test_exact_numeric_aggregates_phase1.py tests/test_incremental_extensions_review.py tests/test_derivation_covers.py --tb=short"
    exit: 0
    output: "57 passed in 13.78s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 8a3b28c20999d2c09f29de87dec0899ac2164bfdb50aa90d8d532d3753defe3c
  - path: dev/components/graph.md
    sha256: 785956784c7841d9480f7a0476e903d5024a883afcceecad0773cc2700268f13
  - path: dev/components/modules/_root.md
    sha256: e411b6a4469114e266e969291ca759659ae8d76cedbad933724b1ed65c6810d1
  - path: docs/reference/disclosure.md
    sha256: d4abf33537df01d8301a55fcfd8f952ccadf64d71492aa8e71b8f596bcf48b85
  - path: docs/reference/python-api.md
    sha256: 2a1d905e8fd29276444fed54b38ac82e7900503fbe90321f0b0df6771a1afaa6
  - path: src/gnd/api.py
    sha256: cbb7a22853f0882cd2190d3af4418d3d62a4a46aa249bf84bfe2fe3a26fa6b84
  - path: src/gnd/disclosure.py
    sha256: 48a26e0f53a488245ccbd1ed0e0212d51c011b501b69541d6cd099922125873a
  - path: src/gnd/extensions.py
    sha256: 2901d01c581cc9a920f7319b99b57431cc88533f89ada7ce53c93e8cedd13509
  - path: src/gnd/prepared_derivations.py
    sha256: dd0fd3d0d3625f3b056d187444e251d38b1f20ea0d4f4747db91b658cb9a8029
  - path: tests/fixtures/prepared_derivations/phase-2/dynamic-query-successor.json
    sha256: 66ca2bed7810cf7f736e8e4240cdfe7b96b5ea36ebc7197d92b81aa49e186692
  - path: tests/support/pyrel_application_successors.py
    sha256: 364af53fda02cf508b2f7911aacf7b28f00c53d469338aee770ed990656fba41
  - path: tests/test_prepared_derivations.py
    sha256: 1dfbd9c37efb5af162932451b38dfc71808f1fefdf82f2ec57ebbf2a13138731
  - path: tests/test_public_api.py
    sha256: 849ae232a94480bd9bd103562baa98bf6d83417414ba42c584a4ed1b925ed6ea
  - path: tests/test_v61_phase2_api.py
    sha256: 5e2002d1b69c61431bf388f6efc6d46e2b3163db6de1e548baf4f36f05b0a890
  - path: tools/gnd_layers.json
    sha256: a306f2afea84b15132f5050fee913174dcb52f406eccaf6d92eb49131ed07ece
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-2-gate.md
    sha256: ced0266b269ed27021f74fd0b2d20a209bf661ae4747898640c8b07e2d95dc5f
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-2-spec.md
    sha256: 36bd1fe3515240225cee58c25a1f0e59c40f954b33d701b4cf33f85ce13c728b
  - path: .gnd-planning/milestones/prepared-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/additional.txt
    sha256: 377628449e460eb75cb232289f700e96addbbbc31ccaeebf3ac59cce54c8d17e
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/affected.txt
    sha256: 26d21247c366a58e33b66f08427937d2d5a42d1db97cffd20dd351cc34b9e62f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/base.txt
    sha256: 1f9013bd7c806ad6096bc3c60a5a2431dc956da97f601979ad9502cc25bdbf75
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/baseline.txt
    sha256: 7fc755fadc1b31a6696b8ed57c69d2bfc37f5457735c8fcfae31fcbd7bba97d5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/catalog.txt
    sha256: af9d51eef04964b88b07dccb356e9a4c07fcc0377ae6b678095e23ab79160db5
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/consumers.txt
    sha256: 496d2fce8dbae87cf8a76e3769acdf23ca48d76d5a85068c7f18f2e1aeb05800
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/cost.json
    sha256: be79651ec33e32b03f3453e08aba9c51e126d6673d6a6aa483485ec3d585d361
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/direct.txt
    sha256: d8c860271248a16807aa9aa9764c4729ee05ad6a28082a7a923c5081d0c8aa30
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/guards.txt
    sha256: 240167b7608db8db6130a15de1cc2927c4deb8b511f54eca2e7954f529bd4f80
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-2/verification.json
    sha256: 87dbc5ad72308ea238e0c24861de7fca6f317f3e9d0954d9f99f1a8ece7bbc87
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-2-refactoring.md
    sha256: 691f6f7594246bac44a1b04cc1f0b531792038ad10ef2b7399407675b593375f
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/BRIEF.md
    sha256: 91b5a2cc3285fd2cbff0dd3ddafe7b1680f4db946fb7c911cc6b21da2ac647e1
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: 4587283bea6cc29dd0fd838d6cc1e05c3cc8ad76f8ef51653777434f1feb9cbb
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/brief.json
    sha256: 95796fd055d1e9f5ac62c88aef0fb3291f591268520c2b4cf80c7fdb9f9e8f06
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: e3ff3913955efd9a4ce3bb8894b2d0a838fef5ae11f3a0e4f9844bc872674829
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/review.md
    sha256: 2dcec1df7b86b145b22d79fec1ea6d0246c0e2ca1015a1b92ea8fa509b2b49e0
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-2-r1/run.json
    sha256: be92a27c350038b083fca9866acbab08a556a9458e3ebb7a3684372676897fbe
---

# C2 · A privately loaded snapshot

The direct C2 selection exited 0. Full repository Ruff exited 1 with the identical baseline approved in [intake](notes/auto-intake.md).

## What shipped

The public prepare_derivations factory takes two paths. A context-managed snapshot returns bounded computed relations from its privately validated base. It applies disclosure on every request, rejects busy and closed use and discards failed request state. The extensions module shares opaque-source propagation, filters opaque asserted rows once and isolates calculation from existing session caches. The API and disclosure references, layer map, inventories and component index describe the new call.

The test-first run returned `12 failed, 65 passed in 2.77s` before the API edits. Initial direct and impact runs failed at an opaque value in a version 1 population. Version 2 is required. Both dynamic query controls initially rejected new annotations and dictionary lookups. The authenticated delta records only the new counted expressions, with no allowance for direct model queries. The guard selection includes both negative and positive controls.

## Review and measured criteria

The [Kimi opinion](notes/reviews/phase-2-r1/review.md) requested changes. See [reproductions](notes/reviews/phase-2-r1/FINDINGS.md). Three repair tests failed before the runtime fixes. A covered opaque ticket plus modulo by zero returned term:mod-zero while full evaluation withheld the affected output. Both now yield opaque-value. A looping population symlink previously caused one model read and now causes zero. A JSON alias of YAML data now gives the same refusal as the population reader. Decompress diff.patch.gz in the review directory to verify the original packet. The later repairs, index and generated evidence were checked locally without another external review.

Across 100 requests the observed model and population reads, loads, structural validation, marker verification and typed base construction were each one. The ordinary calculator ran 100 times. Mutation of output rows did not affect later queries. A second snapshot loaded the replacement. Both measured turns completed with 41 and 30 observations respectively and no reported trace issues. The owner authorized the phase-2 missing-hook exception after readiness exit 1. Manual staged checks applied with reachability disabled. A clean detached checkout at d868fa94 reproduced the identical repository lint output.

## Gate output (verbatim)

[Verification](evidence/phase-2/verification.json) records the commands and summaries. The individual logs are beside it except [Ruff](evidence/ruff-baseline.txt).

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short
    173 passed in 6.57s
    exit 0

    $ uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short
    184 passed in 87.46s (0:01:27)
    exit 0

    $ uv run python scripts/test_affected.py
    853 passed in 169.82s (0:02:49)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 236.20s (0:03:56)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6e27ec): 64 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base d868fa94 --strict
    changed against d868fa94 (d868fa9): 24 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_v61_phase2_api.py tests/test_exact_numeric_aggregates_phase1.py tests/test_incremental_extensions_review.py tests/test_derivation_covers.py --tb=short
    57 passed in 13.78s
    exit 0

## Refactoring review

[Review](notes/phase-2-refactoring.md). Factored opaque propagation into shared functions and kept the checker observer separate from the snapshot projection.

## Added lines

The base was `70b4cb1ed3c8843c990e01a241a121a96cea8ad9` and the tested candidate was `78d0125cccdd1728e6ec547192591ec6ceec6cdf`. The original and applicable spec digest was `36bd1fe3515240225cee58c25a1f0e59c40f954b33d701b4cf33f85ce13c728b`. The ruling digest was `ced0266b269ed27021f74fd0b2d20a209bf661ae4747898640c8b07e2d95dc5f`. [Paths and counts](evidence/phase-2/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 190–350 | 301 | 0.86 |
| tests | 240–420 | 392 | 0.93 |
| fixtures | 0–20 | 65 | 3.25 |
| generated | 10–180 | 82 | 0.46 |

## Boundary

This phase establishes reuse, lifetime and bounded output. It still runs all structured rules on every query. No selective execution, timing, reference-context support, downstream performance or independent conformance claim follows. Opaque claimed rows are excluded from the typed base. Resolve the resulting discrepancy in C3 before claiming parity.

## Open questions

- C3-opaque · The version 2 active claim with an opaque id returned a complete relation while full dispatch withheld it. The phase 3 driver owns capture of original opaque sources and the full parity control.
- cost-fixtures · phase-2 added 65 lines against 20. At close, identify what could be reused to reduce the next change. Owner is the milestone maintainer.
