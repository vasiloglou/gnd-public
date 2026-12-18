---
milestone: rule-backends
station: phase-2
scope: phase-2
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py::test_pyrel_selected_application_profile[uniqueness-True] --tb=short (initial red)"
    exit: 1
    output: "AssertionError: unsupported-backend"
  - command: "uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py --tb=short"
    exit: 0
    output: "15 passed, 26 deselected in 19.40s"
  - command: "uv run pytest -q tests/test_rule_backends.py tests/test_derivation_backend_api.py tests/test_prepared_derivations.py tests/test_pyrel_rules.py tests/test_pyrel_rules_families.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_application_acceptance.py tests/test_pyrel_application_derivations.py --tb=short"
    exit: 0
    output: "241 passed, 189 deselected in 26.60s"
  - command: "uv run pytest -q -m pyrel_oracle tests/test_pyrel_application_native.py::test_guarded_native_branch_table --tb=short"
    exit: 0
    output: "1 passed in 4.96s"
  - command: "uv run python scripts/test_affected.py --base HEAD"
    exit: 0
    output: "328 passed, 18 deselected in 34.90s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_rf1_layering.py --tb=short"
    exit: 0
    output: "971 passed, 2 deselected in 162.40s (0:02:42)"
  - command: "uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short"
    exit: 0
    output: "1 passed in 11.79s"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f."
  - command: "components_index.py changed --base f085a6c72bb95e60917ffd5ed0cda31215342ad9 --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "components_index.py changed --base origin/main --strict"
    exit: 0
    output: "0 to fix, 0 warning(s), 0 to reread"
  - command: "components_index.py --check --strict"
    exit: 0
    output: "(no output)"
  - command: "commit-checks check.py --staged"
    exit: 0
    output: "component index exited 0; project rules and phase checker not configured"
  - command: "review_tool.py run notes/reviews/phase-2-r1 --reviewer glm --wait"
    exit: 0
    output: "VERDICT: APPROVE"
evidence:
  - path: .gnd-planning/milestones/rule-backends/002-phase-1.md
    sha256: 110b93191ad66f71db5663adcfcb69e72b7fadbc39a0dcf323ccb2d7c98ed5ab
  - path: .gnd-planning/milestones/rule-backends/notes/rule-backends-plan.md
    sha256: 790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f
  - path: .gnd-planning/milestones/rule-backends/notes/phase-2-spec.md
    sha256: 498a5bb6b7fb0a765d5e0e1af931e694562b83fbfa24cfdf1d9c01bbfc28d9dc
  - path: .gnd-planning/milestones/rule-backends/notes/phase-2-gate.md
    sha256: a6909a662125a34abed56717fb10d2c426d1ff0e93eefffae8f41fb45954d20f
  - path: src/gnd/rule_backend_pyrel.py
    sha256: e005e03354897aff3955d444d6a46d5319a2e5ea08bcb6dc1e949d9eddc71049
  - path: src/gnd/rule_backend_pyrel_worker.py
    sha256: 7d2b3296b6ff32d2c0e6d132b31ffb153443109d11ce65ba8ad05b342bca1082
  - path: src/gnd/rule_backends.py
    sha256: 4d3145c3e04bef7737b8fb697d173db4dca0a59fa0e757765a2cee8cda57a057
  - path: tests/test_rule_backends.py
    sha256: f37a47cdb9b672108f8c7ec40b298448c223dd4e76b368d07119898ab6886573
  - path: tests/fixtures/rule_backends/capabilities.json
    sha256: 43ccc9182cc193273384b7e06489eb967619b3c60bf953028b9e89bfc19a1a85
  - path: tests/fixtures/rule_backends/phase-2/dynamic-query-successor.json
    sha256: 6d05f1467f9090f90e8f7292194aa93aa9e8b10fa5feb69de079871edc06308a
  - path: tests/fixtures/rule_backends/phase-2/query-successor.json
    sha256: e14518ed5a9520e9a37c7efceb7e9d16dabe63d8f01fbc95aa7421cc479bdfc1
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/affected.txt
    sha256: 10b42da27ba23d79f0a2d7757a79c11e54a2a5c62a5a24a25b3e8c6ac049c48d
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/consumers.txt
    sha256: 498fd2664b00d71fd4fac631b7c906088280c07d54fdbec30531071be67bee43
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/cost.json
    sha256: 925ccaceb71d162d9feff0baa4c2dab0226d508e463b53e29a1e58d21d0d449a
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/guards.txt
    sha256: 75e17521cd13f0cbb922ccca422fbcaf9efafa592f15a2cee264d1408dcee669
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/legacy-native.txt
    sha256: 937c27c94da10c3de820b808e59f44a35e7cbe8d37b4cacc359af64e29ae6d67
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/native.txt
    sha256: 76be0416c435beb012d4888f3fdbafe77eccd2cb9dabac8bed7e31a87d36cdf7
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/red.txt.gz
    sha256: a95e2a2aeda51550e09ca8e5ee3e5e70de9b9f615096f8648d57638684f308d8
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/reference.txt
    sha256: c073d7b95c609c711fe1f51661cab46c29a7590eae9f313a4edd9297ea6195fd
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-2/verification.json
    sha256: 07abbfb8bd723d2b25e140fd2951a0a576a0bba6d6e0ae9d0c7691bc1e4f43c1
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/BRIEF.md
    sha256: b23e14b6951c26115547b25cf4bacf0b509df0f12c63663383ab684c8e47797b
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: e68f3276c13e0359a7e5848a5532d42453aafd8ce3dde53e4a793dd9f4eedb3e
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/brief.json
    sha256: a621797d2c61609ec7c4c99d84bac701be5664c06922441a8221f98e4643e173
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/diff.patch.gz
    sha256: 3dea07dcefb53318c78a390425659a098094188189bbf188d94371aa6586602f
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/review.md
    sha256: c84f5e0282f8e6b00b501d5ca1745be8e752378828c979334362cab27fc99b1b
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-2-r1/run.json
    sha256: df8908389a7cdd1c9893426556f4e9b37df3032639dc61f83693235c03430534
---

# C2 · Selected PyRel constraint evaluation

The prepared constraint API reuses the existing bounded PyrelOracle/ApplicationOracle and actual independently executed native outcomes. The selected isolated native gate exited 0 (15 cases), the default consumer and affected selections exited 0, and independent GLM-5.4 diff review of the exact candidate exited 0 with APPROVE. The native profile qualifies internal uniqueness and mandatory, top-level unary subset, bounded object enum value and guarded shapes including covered derived inputs. All other PyRel family cells carry explicit refusal, existing implementation information and owners in the complete 64-cell inventory. Customer mode withholds evidence and refuses raw opt-in. No native verdict substitution or use of printed reports.

Tested base `f085a6c72bb95e60917ffd5ed0cda31215342ad9` and candidate tree `7004463c345338029d92550c8947a363de03d839`. Runtime relationalai 2.5.0 / DuckDB 1.5.6 / ruamel-yaml 0.19.1 on beast-3, isolated local environment. Legacy native 1.30.1 / DuckDB 1.5.5 guarded branch test unchanged. [Verification](evidence/phase-2/verification.json) binds actual gates and private log digests. All three measured work turns completed (67, 17, 14 observed events) after one qualification without drift. No direct implementation edits outside capture. Six of nine approved execution turns and two of three original qualifications used; prior C1 drift recovery used two additional starts. Raw journals and traces remain private.

C1 documentation carryovers are fixed and reviewed: exact positional references and the shared reference/native deadline behavior. The C2 review approved with no blocking findings. Its [findings ledger](notes/reviews/phase-2-r1/FINDINGS.md) carries two transport/helper hardening leads to C3 and records the rejected hypothetical issues.

## Added lines

Git numstat against the phase base: 1169 additions and 82 removals before review/evidence; [cost](evidence/phase-2/cost.json) separates source, tests, fixtures and generated catalog paths.

## Gate output (verbatim)

    $ uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py::test_pyrel_selected_application_profile[uniqueness-True] --tb=short (initial red)
    AssertionError: unsupported-backend
    exit 1

    $ uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py --tb=short
    15 passed, 26 deselected in 19.40s
    exit 0

    $ uv run pytest -q tests/test_rule_backends.py tests/test_derivation_backend_api.py tests/test_prepared_derivations.py tests/test_pyrel_rules.py tests/test_pyrel_rules_families.py tests/test_pyrel_rules_derivations.py tests/test_pyrel_application_acceptance.py tests/test_pyrel_application_derivations.py --tb=short
    241 passed, 189 deselected in 26.60s
    exit 0

    $ uv run pytest -q -m pyrel_oracle tests/test_pyrel_application_native.py::test_guarded_native_branch_table --tb=short
    1 passed in 4.96s
    exit 0

    $ uv run python scripts/test_affected.py --base HEAD
    328 passed, 18 deselected in 34.90s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_rf1_layering.py --tb=short
    971 passed, 2 deselected in 162.40s (0:02:42)
    exit 0

    $ uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short
    1 passed in 11.79s
    exit 0

    $ uv run ruff check
    Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.
    exit 1

    $ components_index.py changed --base f085a6c72bb95e60917ffd5ed0cda31215342ad9 --strict
    0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ components_index.py changed --base origin/main --strict
    0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ components_index.py --check --strict
    (no output)
    exit 0

    $ commit-checks check.py --staged
    component index exited 0; project rules and phase checker not configured
    exit 0

    $ review_tool.py run notes/reviews/phase-2-r1 --reviewer glm --wait
    VERDICT: APPROVE
    exit 0

The initial red and intermediate red measurements are retained with private log digests. The first native run exercised eleven successful cases and two syntactically invalid guarded fixture atoms. Measured repair corrected the missing role and parser/protocol bounds; fourteen native cases passed. Final repair addressed warning metadata admission and the remaining lint finding; all fifteen selected native cases passed on the exact source. A separate focused guarded-absence probe returned pass and fail in both existing native and reference evaluators. The source reviewer could trace the implementation but could not itself run native code; the recorded live gate separately establishes the native outcomes.

## Boundary

The existing bounded application profile is qualified only on exact supported model shapes and equivalent covered typed input. Unsupported, vacuous, reference-unchecked and native refusals keep distinct outcomes. PyRel evidence fields are deliberately omitted pending equivalent witness projection; operation rules are C3. No wider standalone family, arbitrary derived program, publication or certification claim.

## Open questions

- C3: use existing `is_sha256_hex` and normalize expected transport exceptions at a shared native request seam where applicable (C2 review findings 1–2).
- C3: qualified operation and standing compiled results over GND-authored ordered states; complete portable capability inventory and runnable mixed example.
- Close: name qualified families/operation kinds and ownership of unsupported shapes; require four valid reviews in one full close panel.

## Refuted premises

A correct guarded antecedent binds every declared role; the first native red cases omitted label. GND model warnings are diagnostic metadata, not a qualifying constraint declaration; measured repair allowed a supported rule selected from a model with an unrelated textual rule without admitting the textual rule itself. Final affected/native checks exited 0.

## Refactoring review

Executed a bounded isolated bridge and standalone worker using the existing `ApplicationOracle`, `_profile_admit`, `profile_evaluate`, `_run_worker` and established JSON/type/identity helpers, preserving original API and compiler implementations. No second rule compiler, no new layer allowances. Component `exp.session_store` identity lead is unrelated to stable constraint selection and rejected; direct `check_duckdb` and existing oracle paths are adapted/reused. Dynamic/direct query successor inventories reflect exactly observed new source reads. Shared native boundary hardening is carried into C3 with a named target.
