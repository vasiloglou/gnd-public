---
milestone: derivation-backends
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short"
    exit: 0
    output: "74 passed in 28.95s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 28.95s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "485 passed in 112.18s (0:01:52)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "937 passed, 2 deselected in 171.55s (0:02:51)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (a7d148c): 70 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 725519cf --strict"
    exit: 0
    output: "changed against 725519cf (725519c): 24 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_derivation_backend_api.py tests/test_v61_phase2_api.py tests/test_disclosure_docs.py tests/test_disclosure_mode.py tests/test_package_description.py --tb=short"
    exit: 0
    output: "127 passed in 31.14s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 4011ee993ba4a67ca594e2751bd53cc768921ebee0501de59d55e46f3704b099
  - path: dev/components/graph.md
    sha256: a1712ca7b303e18f5e0d503fc7a5e5590182c123428b0de64b684ab34997b7f7
  - path: dev/components/modules/_root.md
    sha256: 4645504eb5ab61eb44ed4088f4d42c0f536fa761d71d312f67bac6270012636a
  - path: docs/reference/disclosure.md
    sha256: 3c0a8d5af021bb4af1f3552832828f941979d147f2d28379d2f9de338034d46d
  - path: docs/reference/python-api.md
    sha256: a69a41c8b038f4491e30a47bb7a0eb4a09f5f09c2113fac7f1f395e7fc9be5eb
  - path: src/gnd/api.py
    sha256: ce54365b5895a78e39fc5dc833aee2d86e215e0bfce19c36ed33629a0f5c7c5b
  - path: src/gnd/derivation_backend_process.py
    sha256: 39a958f264d1e02b26ab96fa0845db9fd7d3db45b8b64d0e957e5d8b7faa31ff
  - path: src/gnd/derivation_backends.py
    sha256: f1df2112d105a268156e8d891a19e5200f5675356bc4be40b9538ae70fa96ce2
  - path: src/gnd/prepared_derivations.py
    sha256: 8488ac4f85c502c4efdb336b2550116e997ad2644d83e9ec163e133b8baa95de
  - path: tests/fixtures/derivation_backends/phase-2/dynamic-query-successor.json
    sha256: abb9460644384a31716f5f507391980be77966d2d917cb889bdd4bd4a04d0b19
  - path: tests/support/derivation_backend_spy.py
    sha256: 65e945d67272be86909978dca5e3baa675a735916a3dffef5e38df032efac6c4
  - path: tests/support/pyrel_application_successors.py
    sha256: 204dd518b4000e0779e3cb0d7eb6368c48f43f1e5501566272a9f19f96ce12d6
  - path: tests/test_derivation_backend_api.py
    sha256: 79e7df72095d4104d72f9acc3c4b8fafdf1d660dc79f10e15a4b33886b4943cd
  - path: tests/test_public_api.py
    sha256: a44977a2faca41512dc7199acb86a2f56515504d3b585c9efb5686e201ab4d3c
  - path: tools/gnd_layers.json
    sha256: 34c25be8d5fa31024f2e46576b204a58e62f2f770f1623c81c12aa9a6a0dedea
  - path: .gnd-planning/milestones/derivation-backends/notes/derivation-backends-plan.md
    sha256: 5bde412938a1ea07d19abbc6ab457585dfbe49315983cf551982e50a15354d98
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-2-gate.md
    sha256: 49c8661baf401b563e74c83d8dc794a6ee602270fc8e687a25d4d7cd06a248ba
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-2-spec.md
    sha256: c82d8c2045861c353d5b7aea38c0aed64f060c4e4079cb95bee42655a195993f
  - path: .gnd-planning/milestones/derivation-backends/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/additional.txt
    sha256: 8488bbccc46cc73360f74c24216c6d6fa615cb2fea05e456819b9c7aa335db95
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/affected.txt
    sha256: f878c280cc9fe7d4d8af2ab18b47979f76fb3c64d699017182dbfd34a94b417f
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/base.txt
    sha256: 5d8ebb207c676bb90b99266fb2f5c4a060813e20cfba65340f415a8eeffc6212
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/catalog.txt
    sha256: 294420bc152012346c40ec498df02c76ad288549f631a79f7cea37f440c19bc2
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/consumers.txt
    sha256: 399da12a0b9e3fff8edbe54b24127b17ddd40e3b51a291c664e065641bd2b017
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/cost.json
    sha256: b943861ae6d62255ebb29ea43c8b588bc11e0dd86ffc152e29ff4d70509f57dc
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/direct.txt
    sha256: e9769194484d36d9e0f00bc0c00cbb5a385a18efe8e8f308ccbe8cbb3fdd6325
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/guards.txt
    sha256: d03b8503bf7ce67518eece9fa3112b069f426b601bfb27eb53e41bf2a5cdb79c
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/verification.json
    sha256: 8e65fb8638ef404ac93d75eec3a511bc543cd8532b425335e0b78da4976382e4
  - path: .gnd-planning/milestones/derivation-backends/evidence/phase-2/wheel.txt
    sha256: 83176f04f5aad154d426bab8c5ef8037fa077fe104bcd7b19da8f182b5eecb62
  - path: .gnd-planning/milestones/derivation-backends/notes/phase-2-refactoring.md
    sha256: 2b17d41e5a43ed4c8ebee7bd5c1e2b0fcf9f289bc1444429643079292e68a080
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/BRIEF.md
    sha256: b4a5a813a0b86873baa8eccad1ffaee4fada255bdc526705910576724c688272
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: a1df53908b68814a139b2d2a24364abdb5905169196b1d5a516e7a3dde1095f1
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/brief.json
    sha256: a86bd167354176a093b2726ff996c2c1fdaa4fd811987ff4fabb2e843986bf49
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: 6cb922c68c6a064975357b2548f669335c0f7a04ba63776b35afb07287339268
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/review.md
    sha256: 8f1f8418649059fe1cbc0a280351594c290737abdf94b9774ce6ae2455374967
  - path: .gnd-planning/milestones/derivation-backends/notes/reviews/phase-2-r1/run.json
    sha256: 6807845d0c82dd3e37cfff468c6b503e98a1db36998980f49f174bbd543dacbe
---

# Prepared backend selection

C2 implemented under [the decision](notes/phase-2-gate.md). Python is the sole admitted implementation. Unknown names and three reserved names refuse before I/O. The existing list method and structured method share evaluation. The private injected test adapter demonstrates bounded process execution and failure behavior. It cannot qualify a native engine. Optional intermediate counts are adapter-reported and checked before publication. Real engines must enforce their own internal bounds during execution. No Python execution limit was added.

The first pre-change selection returned 15 failures and four passes. The initial candidate failed the generated disclosure table, two RF6 guard tests and the strict catalog. The [independent GLM review](notes/reviews/phase-2-r1/review.md) approved with six observations by inspection. The staged patch included every new file per F8. Unchanged catalog text was omitted from the review packet. The [ledger](notes/reviews/phase-2-r1/FINDINGS.md) records the shared head, scalar admission, error and cleanup repairs. The first repair created a runtime import cycle. The [refactoring review](notes/phase-2-refactoring.md) records its correction. The targeted graph and API rerun passed 22 tests. New bytes carry no further independent opinion.

The [wheel check](evidence/phase-2/wheel.txt) built locally with uv build --wheel, exported locked non-development requirements, installed them and the wheel in a fresh venv and ran isolated Python outside the checkout. Both selections produced the same three reachability rows. No optional engine was imported. Original bytes, runtime absence and timeout tests used private spies only.

Three measured turns had verified live entries and observed completions. The walk held the earlier repair proof after the last correction. The host rechecked all three work hashes and the last proof against the private ledger before reconciling the record. No further turn remains. The phase 2 readiness exception applies with manual staged checks. Ruff matches the untouched 725519cf base and the intake digest byte for byte. No historical lane.


## Added lines

The base was `16091d76edb9dd699bb7a8cb998edfcfbe00abaf` and the tested candidate was `385d77ac87d3827aa32c6b7357b7c4bd73d736b6`. The original and applicable spec digest was `c82d8c2045861c353d5b7aea38c0aed64f060c4e4079cb95bee42655a195993f`. The ruling digest was `49c8661baf401b563e74c83d8dc794a6ee602270fc8e687a25d4d7cd06a248ba`. [Paths and counts](evidence/phase-2/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 300–850 | 489 | 0.58 |
| tests | 250–850 | 384 | 0.45 |
| fixtures | 0–0 | 180 | undefined |
| generated | 0–150 | 45 | 0.30 |

The unforecast fixture is the counted AST successor. Keep the prior evidence immutable and reuse the delta computation for future changes.

## Verification


    $ uv run pytest -q tests/test_derivation_backend.py tests/test_public_derivation_parity_local.py tests/test_public_v62_aggregate_local.py tests/test_exact_numeric_aggregates_phase1.py tests/test_checked_extensions.py tests/test_public_pyrel_derivation_isolation.py --tb=short
    74 passed in 28.95s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 28.95s
    exit 0

    $ uv run python scripts/test_affected.py
    485 passed in 112.18s (0:01:52)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    937 passed, 2 deselected in 171.55s (0:02:51)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (a7d148c): 70 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 725519cf --strict
    changed against 725519cf (725519c): 24 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_derivation_backend_api.py tests/test_v61_phase2_api.py tests/test_disclosure_docs.py tests/test_disclosure_mode.py tests/test_package_description.py --tb=short
    127 passed in 31.14s
    exit 0

## Open questions

The close sweep owns version and case qualification. Keep #443 and the canonical JSON question open.
