---
milestone: prepared-derivations
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-15
gates:
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short"
    exit: 0
    output: "161 passed in 5.81s"
  - command: "uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "184 passed in 79.36s (0:01:19)"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "266 passed in 5.31s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 266.35s (0:04:26)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6e27ec): 32 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 0aa86b90 --strict"
    exit: 0
    output: "changed against 0aa86b90 (0aa86b9): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short"
    exit: 0
    output: "1 passed in 0.24s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 4af5c5a17b58de47e105f9be51c84d46ab280d1610ee7bc2309fc7da2b12198d
  - path: dev/components/modules/_root.md
    sha256: 9da7897c6658e82ae89a5fa495a9fcaab60189583d99ce9abf64653f244aab20
  - path: docs/reference/python-api.md
    sha256: e11b053faec610eba39e9ae2a81ee1c0db2f549f31f71979294f700e99846e30
  - path: src/gnd/population.py
    sha256: d38f16fc7299985a7d56a1a2de2adedcbfdd50f2df84957be01539d1dbd154d8
  - path: tests/fixtures/population_bounds/README.md
    sha256: 03bd2c7c498ef747abce8897d9dfd251e17bc157b6012a10e2cf41e4889bd367
  - path: tests/test_prepared_derivations.py
    sha256: faa2f0f99cde6908693b8b9ee6ba4faa6333c7df1e04f5a36fe7b0ea6ec64e10
  - path: .gnd-planning/milestones/prepared-derivations/notes/prepared-derivations-plan.md
    sha256: 1a7cf4722bd82469faed6ad213c7d7d4133b9a61c661fa03f3f3a3ba179d468e
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-1-gate.md
    sha256: 17796b7dd2e32d27d553c552cd15cf48944f2725261a3a7778fd8d2b7e417b48
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-1-spec.md
    sha256: c74b42d6d9626eb519e182fb2ca08d832145ba61512d84ff0245006e98101e8f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/affected.txt
    sha256: c13adede6569812b1346f17748a4f137becff174561d9ae5500dde4eab55bef6
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/base.txt
    sha256: d45ffa51d1ff1fccbd7bf83988e8e8ce429581ab3e0fd823dc55b2064255d9ac
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/baseline.txt
    sha256: 391b4968c644cb65e38478574b756f62fd26db405a000399105cce72841e2ba8
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/catalog.txt
    sha256: 1d5b1b07db83b6ae86c0dfa69a7d31871be6ba9c9a29a6d8253ea5901394a436
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/consumers.txt
    sha256: 4cb9aec6426173d3ae196196d1218dc7a2f1cbece10f9c77579514b1fb627c02
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/core.txt
    sha256: d907fec0e0445cfe67a7272e864304e81194b234052d6bdfcb6ec87c0b123e62
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/cost.json
    sha256: b7e73d5027db71902cdefc55963747eb442ff21d524ff98138edb0d344acbc21
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/direct.txt
    sha256: a41e12e337237d2124936d2c599f3924d798af90da88816f8c05e9a736ef3f41
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/guards.txt
    sha256: b91002598a5fa4b93b12ff868580ee3b2d95591a14b14d4cc6a5f515d46865cf
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/range.txt
    sha256: bca3e1a919a43cea11937e16b6d0e47b3097548fd2ff08e8e0d1b3540292c859
  - path: .gnd-planning/milestones/prepared-derivations/evidence/phase-1/verification.json
    sha256: 9a26787d2d8c73b73bc6834fac4f540209b8cbd0fa4cf60769646e2d788406f8
  - path: .gnd-planning/milestones/prepared-derivations/notes/auto-intake.md
    sha256: 5b0a3d62a20f5b2f3fd0682963447b796b8e72c1cdeb638c5c1dacf7d72f68ce
  - path: .gnd-planning/milestones/prepared-derivations/notes/phase-1-refactoring.md
    sha256: 7dea89926aa741e37f46facfe8650bade20e1c1bb128f26b2ff236c4f61d8f53
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/BRIEF.md
    sha256: 80b16c96ed7702a1386a42b820f22f191e6f68d7fd5d529c06279ae3fc25511d
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 8223d688231e18df4ea2be70bd1a2292549c622cb52749a9d76415ca54da09c0
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/brief.json
    sha256: 6fd67bd29034f57bfce381ac0bb1dc8f121790748fff4cb83c81d34fc6dc5b9e
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: 7267c409c9148dbcbde93453731eef3986a3012c0130dfa54a3496347de52ffe
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/review.md
    sha256: 06d025e1ec8cd2c2f9c84164e881dc52860d7d4ac5f849da968eb361ae3cea26
  - path: .gnd-planning/milestones/prepared-derivations/notes/reviews/phase-1-r1/run.json
    sha256: 801ffd6d93866e20ff9004891a745c3e84c1b57dfc91132b629484ce474ffba6
---

# C1 · One population byte allowance

The focused loader and consumer commands exited 0 on the candidate. The repository Ruff command exited 1 with exactly the previously reproduced 116 findings.

## What shipped

The three Python population entry points accept max_input_bytes. The default remains 10 MiB and the highest explicit limit is 256 MiB. An invalid option raises ValueError before file access. Size refusals use PopulationLoadError before JSON numeric handling. The descriptor size and the returned bytes both count. [Python reference](../../../docs/reference/python-api.md) describes the call contract. The CLI default and Ossie policy remain separate.

The first reviewed test set produced 16 failures and 14 passes before runtime changes. After implementation the direct selection returned 1 with `1 failed, 157 passed in 5.69s`. The impact run returned 1 with `1 failed, 262 passed in 5.21s`. Both reached the same schema read. The 10 MiB + 1 example exited 0 with `1 passed in 0.27s` before repair. The final selection includes that default refusal, exact-bound acceptance and default refusal again.

## Review and measurements

The owner chose one independent Kimi k3.1-pro review for this diff. The [opinion](notes/reviews/phase-1-r1/review.md) requested changes. The reviewer read the supplied packet without executing it. See [dispositions](notes/reviews/phase-1-r1/FINDINGS.md). The reviewed diff is stored as diff.patch.gz. Decompress it in the review directory to verify the original packet digest. The review covered implementation and initial tests. Catalog regeneration and the test repairs received local checks only. No rerun was authorized. The controller observed 36 usage events for implementation and 15 for repair. Both completed-run checks exited 0 with no reported trace issues. No private traces are published.

Three local fault injections made the corresponding tests exit 1. Removing the forwarded decoder limit broke the raised-size example. Removing the returned-byte check or replacing the bounded read with read() broke the file-growth control. A fourth probe used a combining mark, a non-BMP character, quotes and a backslash in a JSON header and a multi-dot Unicode path. Simultaneous path and bytes calls refused a byte short and accepted at exact length. Fresh-process tests enforce 30 seconds for each of 1 and 12 MiB. These are functional ceilings.

The hook readiness probe returned 1 with no installed hook. The owner approved a phase-specific exception with manual staged checks. Reachability was disabled. A clean detached checkout at 0aa86b90 reproduced the same Ruff output as the base and final candidate. [Owner selection](notes/auto-intake.md) permits only the identical baseline. The [lint output](evidence/ruff-baseline.txt) remains red.

## Gate output (verbatim)

See [verification](evidence/phase-1/verification.json) and the named logs in the same directory. The main comparison used origin/main because local main was behind.

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py --tb=short
    161 passed in 5.81s
    exit 0

    $ uv run pytest -q tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short
    184 passed in 79.36s (0:01:19)
    exit 0

    $ uv run python scripts/test_affected.py
    266 passed in 5.31s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 266.35s (0:04:26)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6e27ec): 32 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 0aa86b90 --strict
    changed against 0aa86b90 (0aa86b9): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py::test_raised_json_limit --tb=short
    1 passed in 0.24s
    exit 0

## Refactoring review

[Review](notes/phase-1-refactoring.md). Shared bound resolution and bounded reading leave one schema and model-validation path. No further refactor is pending.


## Added lines

The base was `fd1d6a3fb92f9d26878524710409713cd9989b84` and the tested candidate was `96dcd22a6e2718fe201b9628e1464f53bb2d7d54`. The original and applicable spec digest was `c74b42d6d9626eb519e182fb2ca08d832145ba61512d84ff0245006e98101e8f`. The ruling digest was `17796b7dd2e32d27d553c552cd15cf48944f2725261a3a7778fd8d2b7e417b48`. [Paths and counts](evidence/phase-1/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 45–75 | 104 | 1.39 |
| tests | 150–220 | 371 | 1.69 |
| fixtures | 10–25 | 2 | 0.08 |
| generated | 0–100 | 3 | 0.03 |

## Refuted premises

The corpus recipe incorrectly assumed free text in population.label. Schema validation refused it because the field is an enum. Put the UTF-8 test string in the opaque model header. The oracle is unchanged. Lowering the global decoder cap below 3249 bytes also blocked the bundled schema. The revised test separates the two sizes.

## Boundary

This result covers ordinary Python population loading. It establishes no raised model, session, reference or CLI limit, no proof of 256 MiB memory capacity and no backend speed or conformance claim. It excludes the full historical and certification suites.

## Open questions

- C2 must confirm the per-call bound and model-specific stamp through preparation.
