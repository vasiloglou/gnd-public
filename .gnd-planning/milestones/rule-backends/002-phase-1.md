---
milestone: rule-backends
station: phase-1
scope: phase-1
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "uv run pytest -q tests/test_rule_backends.py::test_public_duckdb_constraint_result_matches_reference --tb=short (initial red)"
    exit: 1
    output: "AttributeError: PreparedDerivations has no check_constraints_result"
  - command: "uv run pytest -q tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_derivation_backend_api.py tests/test_public_api.py --tb=short"
    exit: 0
    output: "175 passed, 3 deselected in 14.53s"
  - command: "uv run python scripts/test_affected.py --base HEAD"
    exit: 0
    output: "314 passed, 3 deselected in 26.21s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_rf1_layering.py --tb=short"
    exit: 0
    output: "971 passed, 2 deselected in 163.52s (0:02:43)"
  - command: "uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short"
    exit: 0
    output: "1 passed in 9.84s"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f."
  - command: "components_index.py changed --base 75333b890a500cf99c9a0d529b2855b3b5c0f489 --strict"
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
  - command: "review_tool.py run notes/reviews/phase-1-r1 --reviewer glm --wait"
    exit: 0
    output: "VERDICT: APPROVE"
evidence:
  - path: .gnd-planning/milestones/rule-backends/notes/rule-backends-plan.md
    sha256: 790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f
  - path: .gnd-planning/milestones/rule-backends/notes/phase-1-spec.md
    sha256: 3cc5b582ad89c966345256e413bf1dddec86f043c707db045cbff60b03ceaf5a
  - path: .gnd-planning/milestones/rule-backends/notes/phase-1-gate.md
    sha256: e062fe1a8d21a89121285d388e918d9d45a2ecb4ec89a7af9ec920cc7ec6edd4
  - path: src/gnd/rule_backends.py
    sha256: e85d4295b70de7f44468780383b23669bad4344c7be0101efeed0df0012bff2b
  - path: src/gnd/duckdb_check.py
    sha256: c80d75557a8e239c37a9ee08753fc518a1d1bbb8b9b0ceedb22c9e23fb3f8365
  - path: src/gnd/prepared_derivations.py
    sha256: 90f4876ce8956e767c4ab6273ba03b89a46a6f4ecc8a39aa4304f2da404b086e
  - path: tests/test_rule_backends.py
    sha256: 47c4916968c4eb0a8f72d78927d2f9560cb13b1aa3320c7622031da42952c0e1
  - path: tests/fixtures/rule_backends/capabilities.json
    sha256: b1eb5e29e12a84d197bd377887815081a263c44e6f89ec866d329598bf608c0d
  - path: tests/fixtures/rule_backends/phase-1/dynamic-query-successor.json
    sha256: 548ddc5ee3d24fbfab4bc6d5b1030406d39b1f40e51173b1184520639b6c9e4b
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/affected.txt
    sha256: 9eaaaffc22c423c7c177e090a0eae0fd5e8942a4cc36dca2d87d08f89170b672
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/consumers.txt
    sha256: ee398c4a6925d52b687308469936e8e92e358eaeeaeea37942ca4290d0751946
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/cost.json
    sha256: fc9153c15b49a9c293b0e99a9224075ee4a1ba1a0e3ecfc0f24ca8d0e116a339
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/fixture-correction.json
    sha256: e402cc07494bec4be16e5b916967898f46f10b313f97f44d4e08b363f20c5a49
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/guards.txt
    sha256: 95607049c9934c263082b5b72e3fb81b04134d530d66d812b904806861df06ca
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/red.txt
    sha256: d3bf5faf710407bbf82ef7ef8e15a90b60fc2fd5cd5aa5e0e12fc5e616fad170
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/reference.txt
    sha256: 2e6b345d3b0c9170a1e9e2a4456d4cce3fd5711210335c165b6e3b3d483b0b06
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-1/verification.json
    sha256: 98b100ff02c78a812be3491d036557f2a2e83ff6368bdd67e129fa12162fd098
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/BRIEF.md
    sha256: fd925be256ff1df6525bccad8df00c37bd429eb6f239e7b5202669911b0bbabd
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 8bfba7ab521e26c6f30a6e1f3ef8cb4a6a720fa91136daf2f038d10b078c5a74
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/brief.json
    sha256: 3edd70f41875a09f6219f7aff9e49604e98872b5a83a1161f3d5c6a2bda25317
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/diff.patch.gz
    sha256: c55aa66a792f6cd3f7ec459a62e0e691339bca04ef7bed105edb172a7bcd0375
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/review.md
    sha256: 4b1ecd5044df26609913e2b39a456ab72df02f5c05a40ce00d836d4f79615405
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-1-r1/run.json
    sha256: 9ceb031bf3b70a51d02f7bba95e014f953be8f3662b159cac7300b25245f7953
---

# C1 · Prepared Python and DuckDB constraint requests

The existing checker and direct DuckDB SQL evaluate selected prepared constraints with stable reference, modality and bounded physical evidence. The final affected gate exited 0 on 314 tests, including all 14 selected-constraint controls. The independent GLM-5.4 review of the exact tested candidate exited 0 with APPROVE. No blocking findings. The [findings ledger](notes/reviews/phase-1-r1/FINDINGS.md) carries two documentation hardening items into C2.

Tested base `75333b890a500cf99c9a0d529b2855b3b5c0f489` and candidate tree `207dde1cb084a195539b1898b203368b4613240f`. [Verification](evidence/phase-1/verification.json) retains gate details, observation counts and exact Ruff baseline hashes. Runtime DuckDB 1.5.5 on beast-3. No project tests on the Mac.

Three measured work turns (19, 14, 26 observed events) completed following one qualification and one approved predispatch-drift recovery. Private journals and raw traces remain outside Git; two of three approved extra starts used. After the phase cap, the owner expressly authorized correcting three fixture arguments (two positional identifiers and a nested scalar) and rerunning checks. [Correction](evidence/phase-1/fixture-correction.json) records the before/after digests. No production edit outside measured turns. Manual staged checks are approved. The identical baseline Ruff output is the only nonzero final check accepted; the initial red test was a deliberate control.

## Added lines

Git numstat against the phase base records 1796 additions, 24 removals before review/evidence records; [path counts](evidence/phase-1/cost.json) identify source, tests, matrix and generated catalog. The spec had no numeric estimate.

## Gate output (verbatim)

    $ uv run pytest -q tests/test_rule_backends.py::test_public_duckdb_constraint_result_matches_reference --tb=short (initial red)
    AttributeError: PreparedDerivations has no check_constraints_result
    exit 1

    $ uv run pytest -q tests/test_checker_families.py tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_derivation_backend_api.py tests/test_public_api.py --tb=short
    175 passed, 3 deselected in 14.53s
    exit 0

    $ uv run python scripts/test_affected.py --base HEAD
    314 passed, 3 deselected in 26.21s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_rf1_layering.py --tb=short
    971 passed, 2 deselected in 163.52s (0:02:43)
    exit 0

    $ uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short
    1 passed in 9.84s
    exit 0

    $ uv run ruff check
    Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.
    exit 1

    $ components_index.py changed --base 75333b890a500cf99c9a0d529b2855b3b5c0f489 --strict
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

    $ review_tool.py run notes/reviews/phase-1-r1 --reviewer glm --wait
    VERDICT: APPROVE
    exit 0

The uncommitted private red and intermediate failed-check logs are retained outside history and bound by digests in verification.json. They are checkable by the holder of those logs. The final public compound subset probe reused the existing direct fixture and returned fail with one native example then pass with zero; covered empty mandatory with explicit populated roster returned vacuous on both routes. These are focused observations, not a universal proof.

## Boundary

Only the direct DuckDB value-only String/Boolean/signed Integer, internal uniqueness/mandatory and joint top-level subset shape over equivalent explicitly covered physical scope is qualified. Python uses the existing checker for its selected verdicts within the bounded request. Refuse unsupported/unproven shapes and preserve native/legacy divergence as refusal. PyRel and operation-rule integration remain C2 and C3. Soufflé currently has no qualified verdict path. No historical/census, release or publication claim.

## Open questions

- C2: clarify the documented positional reference spelling and shared deadline for synchronous reference evaluation (review findings 1 and 3).
- C2: qualify actual native PyRel 2.5.0/1.5.6 rule and derived/guarded shape evidence; defer unproved cells with owners.
- C3: selected operation and standing compiled obligations over ordered GND states.

## Refuted premises

- Initial public method was absent; first native adapter incorrectly read an optional legacy field. The measured repair reached the MVP. Initial expanded test failures were three malformed fixture arguments, which the owner authorized correcting; final affected gate exited 0.

## Refactoring review

Executed behavior-preserving extraction of the common rule-request adaptation into the entry-layer `gnd.rule_backends`. Reused `gnd.checker.check`, the existing direct `_evaluate`/`_queries`, existing type admission and disclosure policy. Direct API callers retain their existing query and report contract. Component capability leads for phase1-refusal, compile-operation and check-duckdb were considered: phase1 refusal helper and operation compiler own different semantics (reject duplicate use; operation integration is C3), check-duckdb SQL evaluation is adapted in place. No new layer allowances.
