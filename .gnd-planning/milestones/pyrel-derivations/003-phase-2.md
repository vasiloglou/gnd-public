---
milestone: pyrel-derivations
station: phase-2
scope: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-16
gates:
  - command: "uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short"
    exit: 0
    output: "11 passed, 57 deselected in 28.51s"
  - command: "uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short"
    exit: 0
    output: "156 passed, 65 deselected in 6.03s"
  - command: "uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short"
    exit: 0
    output: "78 passed in 10.81s"
  - command: "uv run python scripts/test_affected.py"
    exit: 0
    output: "575 passed, 12 deselected in 152.52s (0:02:32)"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
    output: "940 passed, 2 deselected in 254.77s (0:04:14)"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors.\n[*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option)."
  - command: "python3 scripts/components_index.py changed --base main --strict"
    exit: 0
    output: "changed against origin/main (b6a9f88): 63 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py changed --base 4298fe42a75c4098d680fccf07dced2671665224 --strict"
    exit: 0
    output: "changed against 4298fe42a75c4098d680fccf07dced2671665224 (4298fe4): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "python3 scripts/components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short"
    exit: 0
    output: "204 passed, 1 deselected in 81.17s (0:01:21)"
slow_cadence:
  command: uv run pytest -q -m "evidence or census"
  trigger: Explicit owner request or separately scoped CI selection
  reason: The selected controls exercise the current changes.
evidence:
  - path: dev/components/COMPONENTS.md
    sha256: 818e1a1ff0da7e7ce9fb53a8b5e5d645e4a7bbde89ceaaa72b0309d3f206329e
  - path: dev/components/modules/_root.md
    sha256: bfc8b3bc292101cd607e021916d7fef3a113e8d4e83cdb03109cc6f639ff3b28
  - path: dev/components/modules/tools.md
    sha256: a6247a159d30141b219189976d460a58b4fac88b0be1d2c48ab41362c1ecc212
  - path: docs/reference/pyrel-derivations.md
    sha256: e9f9cf852ab48ee0b32bc29a7cd66c6802db08a9acfedf7271d806479225d9ab
  - path: src/gnd/derivation_backend_process.py
    sha256: 3985353059ad601e8077478993e7608edb48166d632a4e542f6af21cc842327b
  - path: src/gnd/derivation_backend_pyrel.py
    sha256: 72eefa4aeb57c2d1cb6ba41420eabfb6830ed6f11115ab6d5cb409b16ad2a401
  - path: src/gnd/derivation_backend_pyrel_worker.py
    sha256: 6b4b9e2b5b7e12403f3ceb45b4fe4f25e4e0c5728d468f24809fb47f17478548
  - path: tests/fixtures/derivation_backends/pyrel/phase-2/dynamic-query-successor.json
    sha256: f1ae6887e9ff1ec62b35e53917213f6b95d07c7d32ae825bcd0e6b016238799b
  - path: tests/support/pyrel_application_successors.py
    sha256: 8701a783df798741af849602a8eeafe2cbf4e149034f33cb77404e172df77781
  - path: tests/test_pyrel_derivations.py
    sha256: bd115822e85405aaa34c57846a169f12734d0ea18de426bcf9a370dcd201dd6d
  - path: tools/measure_pyrel_derivations.py
    sha256: 91ebfb627ae0e60aa0a4ef51e115f4701d37e8d30de26b0d70cba55ef9e69b6e
  - path: .gnd-planning/milestones/pyrel-derivations/notes/pyrel-derivations-plan.md
    sha256: 7267d70f6edcfeaea4423874c90ec89edb61bfe5f85d2136dd92ff17f51d8a91
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-2-gate.md
    sha256: 6135a84300e7979913dd11b8c3eb9645e63be4de3465099f1b9290aedecb6081
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-2-spec.md
    sha256: 5cce851d5178cc1a8d12c90857fdd094d23bf4f0c042a83e9b0b3ce2d1167273
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/ruff-baseline.txt
    sha256: a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/additional.txt
    sha256: e3df21c0c874794294313b4c747a509f9adacb187ac5b9994982b637534c3b56
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/affected.txt
    sha256: c2cf9ba809c573e440ea56d52b522163bcda0c89094ac3dbab9c7fe6fbcb4c43
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/base.txt
    sha256: 8e3a3e83e1d5d0cf7374fbc45fbfd50e72c4f70525423e4f2100565db951acb3
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/catalog.txt
    sha256: 61ad462f172e4ede19046a452f67f3d7647a13887bf1739e35c70eeb73150620
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/concurrent-smoke.txt
    sha256: 88448ddf98f4ab78e02fbfbf02ab1c55aa5c676a92b492bbc902804e05534d25
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/consumers.txt
    sha256: b6a7e125a14e0b82f778a9111d1a7fcb071b3ad7f0f01925dd791cae677d98b3
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/cost.json
    sha256: cb7fb5fc31eab78dee765ad05de753ba57b1eaefbb1280e5e67a8a633e5f753c
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/direct.txt
    sha256: 208e0497bef5707022b174f7b16ac8598e32faa81e5b78874adf57376813cccb
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/full-index.txt
    sha256: e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/guards.txt
    sha256: 32e7d73b18666cac722127a000299b8899bf6fe0e8e42659d8cd9e1888434e63
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/large.json
    sha256: 7be8fc8037d24fa72e093776c16bc1a79f9413c3944e18563c175da6f343a73e
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/measurement.json
    sha256: 0e874d10dacac66cc9cf3be66544611fbd1ddf81b83f80ed6609f9234bb83617
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/measurement.txt
    sha256: 1da7e21d602596ca6e0df10dc2e61bbbb0d91507b4598ee9982aa5349e893a6a
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/native.txt
    sha256: c6280b992715f83ab7e98fc5fc8380d6a06f2652adbe5eac45a3559bf6db1bc2
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/small.json
    sha256: a470af6e01c117345239e0c7f7c66d5c5ada2fe651ef245d6909d29aba0bc94b
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/sources.sha256
    sha256: d68efcf21cffa7936f9be745b493f6e059163975e7a557c42d78d3bc19394895
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/verification.json
    sha256: fe2fadde4851feb95dc475b60b837e8f5e41bee8740a0d8453a81b9d6309e059
  - path: .gnd-planning/milestones/pyrel-derivations/evidence/phase-2/workload.json
    sha256: 38e8ca51759214759f6bb291cfb26240176c80d028695df645c8262064590c41
  - path: .gnd-planning/milestones/pyrel-derivations/notes/phase-2-refactoring.md
    sha256: c98916dec0f819e489a2905d89c86f87af45b3a25c015239757cf9f4737d3790
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/BRIEF.md
    sha256: 44f4c5844574f0ccd06eeb8882d1451235f1a2f295bc91a43df4672ec0b8ccae
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: dd73d49d1ab343f528f0c42333c77dfb2c0c57f982c5b2e0c0db68107c86c032
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/brief.json
    sha256: 66cb79a52f9f73f0e56114e02ed8b0717e964327a60c55fc0d6b19ca5c72f89d
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: 8ada3caade64968144c2c40e8153a771a4ad27e2ea237f236c243de6b54922d0
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/review.md
    sha256: 331b9c47c3c0283733cc7cfc68e164d16a1f9d8e3a2d3ac0b11ec0fb8e7e4f08
  - path: .gnd-planning/milestones/pyrel-derivations/notes/reviews/phase-2-r1/run.json
    sha256: 20b6a3c31bbce68faa03cc117a112f077d4d29dac9a5e278a3d332f86ebe5314
---

# Phase 2 · PyRel recursion and measurements

Adopt C2 under auto=true for the local relationalai 1.30.1 and DuckDB 1.5.5 pair. [Plan](001-plan-gate.md), [spec](notes/phase-2-spec.md), [decision](notes/phase-2-gate.md) and [refactoring](notes/phase-2-refactoring.md) bind the work. Keep the name reserved pending integrated qualification and #443 open.

## Observations

Each full run on beast-3 returned 168 matched questions, 30 unsupported features and two resource refusals. Zero missed worker deadlines in these runs. Of 20 fixed timing questions, 15 qualified. Paired answer digests match on every repeat. Times below are median fresh batch seconds including preparation, evaluation and cleanup. The five-second evaluation deadline applies after preparation.

| Rows | Repeats | Python | PyRel | Public adapter calls | Completed native batches |
|---|---:|---:|---:|---:|---:|
| 6,200 | 5 | 0.439 | 3.643 | 206 | 174 |
| 620,000 | 3 | 4.004 | 7.856 | 204 | 172 |

PyRel evaluation and cleanup medians were 3.228 and 3.844 seconds. There is no acceleration claim. The [small](evidence/phase-2/small.json) and [large](evidence/phase-2/large.json) reports retain the samples and refusal inventory. See [workload](evidence/phase-2/workload.json) for dependencies. The interpreter path is repository-relative. Memory is cumulative high-water data. Per-batch process and transfer counts are structural estimates.

A diagnostic cold start on beast-3 and the local standalone smoke under concurrent load timed out. The isolated rerun passed with launches of 2.559 and 1.198 seconds. Keep the five-second deadline. A direct script run originally exceeded the API cap of 64 requested identifiers. The repaired reference groups requests and accounts for all 200 in order. Compare typed joins, union, negation, count and bounded transitive closure against the independent controls. Do not generalize these results to mutual or nonlinear recursion.

[GLM-5.4](notes/reviews/phase-2-r1/review.md) reviewed the earlier candidate only. The [ledger](notes/reviews/phase-2-r1/FINDINGS.md) records verification and repairs. The original patch is gzip compressed. Ruff sorted imports.

## Controller reconciliation

The measured implementation and repair returned 81 and 22 observations without trace issues. The pre-existing 116-finding Ruff output is byte-identical. The phase uses the approved manual staged checks.


## Added lines

The source and test rows share a combined 1,800 line estimate for phase 1. Individual ratios use this shared denominator. Inventory and fixtures are listed separately. The base was `9b22e91e4d92f79836f43e9f4d9154d4da892fda` and the tested candidate was `f77c169ffde1d353ccb5506106d7b26db2cc63d7`. The original and applicable spec digest was `5cce851d5178cc1a8d12c90857fdd094d23bf4f0c042a83e9b0b3ce2d1167273`. The ruling digest was `6135a84300e7979913dd11b8c3eb9645e63be4de3465099f1b9290aedecb6081`. [Paths and counts](evidence/phase-2/cost.json) use Git numstat with rename detection. The planning link was unavailable to the status reader. Count generated component pages separately and include hand-written catalog edits with source. The ratio uses the top of the approved range.

| Category | Original and applicable | Added | Ratio |
|---|---|---|---|
| source | 200–1000 | 611 | 0.61 |
| tests | 180–800 | 474 | 0.59 |
| fixtures | separate | 174 | n/a |
| generated | 0–180 | 19 | 0.11 |

## Verification


    $ uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
    11 passed, 57 deselected in 28.51s
    exit 0

    $ uv run pytest -q tests/test_pyrel_derivations.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_derivation_contract.py tests/test_public_pyrel_derivation_isolation.py tests/test_pyrel_export_boundaries.py --tb=short
    156 passed, 65 deselected in 6.03s
    exit 0

    $ uv run pytest -q tests/test_prepared_derivations.py tests/test_public_api.py tests/test_rf7_review_regressions.py --tb=short
    78 passed in 10.81s
    exit 0

    $ uv run python scripts/test_affected.py
    575 passed, 12 deselected in 152.52s (0:02:32)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    940 passed, 2 deselected in 254.77s (0:04:14)
    exit 0

    $ uv run ruff check
    Found 116 errors.
    [*] 9 fixable with the `--fix` option (83 hidden fixes can be enabled with the `--unsafe-fixes` option).
    exit 1

    $ python3 scripts/components_index.py changed --base main --strict
    changed against origin/main (b6a9f88): 63 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py changed --base 4298fe42a75c4098d680fccf07dced2671665224 --strict
    changed against 4298fe42a75c4098d680fccf07dced2671665224 (4298fe4): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ python3 scripts/components_index.py --check --strict
    (no output)
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_development_scaffold.py --tb=short
    204 passed, 1 deselected in 81.17s (0:01:21)
    exit 0

## Open questions


Cold-start sensitivity remains a deployment limitation. Keep one isolated worker per batch and require four valid reviewers for closure.
