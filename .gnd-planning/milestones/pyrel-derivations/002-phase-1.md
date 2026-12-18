---
milestone: pyrel-derivations
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "3 passed, 44 deselected in 21.38s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "143 passed, 57 deselected in 5.00s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 9.84s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "482 passed, 4 deselected in 129.66s (0:02:09)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 248.41s (0:04:08)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 37 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 314f949759e7e71d048242f5a4a84c7356b8769f --strict"
    exit: 0
    output: "changed against 314f949759e7e71d048242f5a4a84c7356b8769f (314f949): 23 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 87.91s (0:01:27)"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py::test_first_query --tb=short"
    exit: 0
    output: "1 passed in 0.13s"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 94aaba2863dccb52082cee0351a1c5d7016d899bc8d5241bdb0da12f338e49fb
  - path: dev/components/graph.md
    sha256: c8a3dd70a17126abcf9aad30a17c6bf14a0b8c49215e87e096f0d1c20ca13851
  - path: dev/components/modules/_root.md
    sha256: 4fe6cb700d8172e4a0c4b34777703cdd8b8d037a0f1532ccf8821319520e4aee
  - path: docs/reference/pyrel-derivations.md
    sha256: ac8d5ea657ea0b3cc439d989c535c676d55c93b309405f6e31aa2d64198788cb
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: 426a7a96f7d22c27420e0a840fad940d47a44eee4ca0050650e8916cef02fa8e
  - path: src/gnd/derivation_backend_pyrel_worker.py
    sha256: 38e8faa848c50cbd0d3600e8aadc5a782113dfb19a85f59d43b9d1743af188b9
  - path: tests/fixtures/derivation_backends/pyrel/phase-1/dynamic-query-successor.json
    sha256: f7e30f25ee6366fd1179a24ec8f49eac7ac24f4315a20a8aa90a0f50cdfc1975
  - path: tests/fixtures/derivation_backends/pyrel/phase-1/query-successor.json
    sha256: 2b91d133317dbbe18f883e7fb0c54b0e8def36de18fef9deab81b757fd8045f7
  - path: tests/support/pyrel_application_successors.py
    sha256: bed048d8258c0fa4d4bcdc36f231fe88dca43937eb20e146e7d77d1acf1e69e0
  - path: tests/test_development_scaffold.py
    sha256: cff15e6cb064d62bcc54ee78f50b9a5c59f21ddbf8fbe54a2d649b8955ff68ae
  - path: tests/test_disclosure_mode.py
    sha256: 2e4e7a9836d4ab1cc3954ca9409dc17daaf2564447c66c37014cee4c594041af
  - path: tests/test_pyrel_derivations.py
    sha256: 8e8f49f6958b92be6086aa1559246b07a5334624d9b4a8eec2784f22f564afd3
  - path: tests/test_rf7_structure.py
    sha256: 7da03665a76b136938470329fcf055c7979a369486e1fe64f91cb117b42c991c
  - path: tools/gnd_layers.json
    sha256: 80e68fe662394a7c69d7c0d083afbdf06d7cda387957df1fcd41dd0bcb6cefa0
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-1-gate.md
    sha256: 003f094ff8e74666261504a8b8d4d77362eca49d5a109cb2bcdb22dfc694f033
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-1-spec.md
    sha256: 0377bec2c24bf34b2e3c6b87373cdc8bda038ff7b50e0f433295ac063713e3d4
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/additional.txt
    sha256: 54bf75318ee0ad0a074f66bb31692473fa1a1b0f898e391ec324779c7d0373d7
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/affected.txt
    sha256: 5f524793aaaf57c75f66b754c481eb4e7485e72a0a9a94751ed3e0ec22795659
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/base.txt
    sha256: 280662582268a7ca23e7080ad1a994dfcc04515394c276d72b7c0d7803400ed5
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/catalog.txt
    sha256: aba9b7a0bcdbf968fafedb1c691f61d05c8a70bc081ebe902f87b9ec868eedc2
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/consumers.txt
    sha256: 0fffeb879fe4f93727e90bc1c191deb531bc3223ba721dba0643a2a0137bcdfc
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/core.txt
    sha256: e596cce97643441f2f2c7ef01ee068b6705ce1e028a07a32ba3bd3b3d35d7353
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/cost.json
    sha256: dd12e505fea1407f625952081d1ddd43c2ef361bdc74581a94ac25f07207df9a
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/direct.txt
    sha256: a214d85b7dd53faf835aceaad0dbac1b3913febefaa9de85e1ee70eb5ee10416
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/guards.txt
    sha256: a08ff9344e356525f710e83534d5204df1dc4c7429a42252fe660d86e9476ff6
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/native.txt
    sha256: 9511df641bc86fb254c0e5cb4fb1bca74f07fa1504e2da01a4342a6d824bf128
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-1/verification.json
    sha256: 3d12db77b3c10343799c62f8e28014805fbcc54375d81160a6cef755a7677f33
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-1-refactoring.md
    sha256: 46d069df10a2385dbc0f9d61174574203b88109b965e37442a1deef15d1fbd15
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/BRIEF.md
    sha256: 58356a045920a20e13f26a857fb0ca5041743b376732ff9a862e5fd56bd488a5
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 6f17899b4e79cd35a7e30f56fac65685492cf1cf90c619c3d2a5369cac75a619
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/brief.json
    sha256: 133da9e640d737b412a99519c5f79152576f72a6d20cae6df3c057e338d14dbf
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: ec9aab4eb06a4f03b60748217042fc2de9972c1f6d5d4efebdd80e84e08ac516
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/review.md
    sha256: 483a6e20ea529bddba868813b4f5c867d5297efc05584080e7c74cb13ca1d490
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-1-r1/run.json
    sha256: 9e4d36a3a45029d06089734490cdefe25011f0a5cfafe2a18ce674e3b8cd8ea7
---

# Phase 1 · Isolated PyRel projection

Apply [plan decision](001-plan-gate.md), [spec](notes/phase-1-spec.md), [phase decision](notes/phase-1-gate.md) and [refactoring review](notes/phase-1-refactoring.md). C1 is a private implementation. Keep #443 open.

The isolated interpreter uses relationalai 1.30.1 and DuckDB 1.5.5. The native controls compare two heads including an incorrect supplied claim, empty batches and the frozen semiderived answer. Distinguish typed complete results from missing coverage. Three native controls passed. No recursion or complete fragment claim.

The first public query exceeded five seconds under concurrent tests. The isolated smoke, native, direct and affected runs subsequently passed without increasing the deadline. The test process wall time includes other setup and teardown. Keep dependency-free compiler tests separate from native execution and retain the timeout as a qualification risk. The worker repair covers child cleanup, strict message bounds including the digest and conflicting generated names. The name allocator already handled String and m but left payload unchanged. The original JSON routing and disclosure checks failed. The standalone worker reader now has one counted bounded call and a second-reader negative control. The child launcher has an explicit disclosure inventory entry.

One reviewer is one reviewer. [GLM-5.4 review](notes/reviews/phase-1-r1/review.md) covers the pre-repair patch. See the [ledger](notes/reviews/phase-1-r1/FINDINGS.md) for separate reproduction and decisions. Retain the exact patch compressed with gzip. Later edits carry no review opinion. The shared #27 scaffold repair binds the unchanged close packet to the original records' common directory.

## Controller reconciliation

The interrupted first implementation retains a charged gap. Audited files, worktree, branch and reservations before the owner-authorized recovery. The installed controller checked live entries and completed usage without trace issues. Observation counts were 40 for recovery and 26 for repair. A refused preflight used a reservation without a model turn. The approved configuration matched on the actual recovery. Manual staged checks apply under the phase exception. Only the exact approved 116-finding Ruff output is accepted.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `c8693500f3229b6fbd9551e77a55203c15d5841f` and the tested candidate was `46d37e4e156af27cad2e4f6a97394bcb49f6eec7`. The original and applicable spec digest was `0377bec2c24bf34b2e3c6b87373cdc8bda038ff7b50e0f433295ac063713e3d4`. The ruling digest was `003f094ff8e74666261504a8b8d4d77362eca49d5a109cb2bcdb22dfc694f033`. [Paths and counts](evidence/phase-1/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 0–1800 | 590 | 0.33 |
| tests | 0–1800 | 633 | 0.35 |
| fixtures | separate | 185 | n/a |
| generated | 0–0 | 56 | undefined |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    3 passed, 44 deselected in 21.38s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    143 passed, 57 deselected in 5.00s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 9.84s
    exit 0

    $ uv run python scripts/test_affected.py
    482 passed, 4 deselected in 129.66s (0:02:09)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 248.41s (0:04:08)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 37 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 314f949759e7e71d048242f5a4a84c7356b8769f --strict
    changed against 314f949759e7e71d048242f5a4a84c7356b8769f (314f949): 23 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 87.91s (0:01:27)
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py::test_first_query --tb=short
    1 passed in 0.13s
    exit 0

## Open questions


C2 owns the full capability matrix and benchmark. Four valid reviews remain mandatory at close.
