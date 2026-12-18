---
milestone: rule-backends
station: phase-3
scope: phase-3
skill: "n/a -- repository development"
date: 2026-12-18
gates:
  - command: "uv run pytest -q tests/test_rule_backends.py::test_prepared_operations_python_and_refusal --tb=short (initial red)"
    exit: 1
    output: "AttributeError: PreparedDerivations has no check_operations_result"
  - command: "uv run pytest -q tests/test_rule_backends.py -k 'operation or compiled_work_limit or prepared_pyrel_compiled' --tb=short"
    exit: 0
    output: "12 passed, 44 deselected in 0.71s"
  - command: "uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py -k 'prepared_pyrel_operations_native or prepared_pyrel_dynamic_intermediate or prepared_pyrel_compiled_vacuous_and_uncovered or (pyrel_selected_application_profile and uniqueness)' --tb=short"
    exit: 0
    output: "5 passed, 51 deselected in 9.03s"
  - command: "uv run pytest -q tests/test_rule_backends.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py tests/test_public_transition_contract.py tests/test_transition_report.py tests/test_pyrel_rules_plans.py tests/test_prepared_derivations.py tests/test_derivation_backend_api.py --tb=short"
    exit: 0
    output: "341 passed, 66 deselected in 41.54s"
  - command: "uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short"
    exit: 0
    output: "125 passed in 48.06s"
  - command: "uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short"
    exit: 0
    output: "1 passed in 12.04s"
  - command: "uv run pytest -q tests/test_rule_backends.py::test_operation_capability_inventory --tb=short"
    exit: 0
    output: "1 passed in 0.09s"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f."
  - command: "components_index.py changed --base 274e6f1bf4768bd6f6c863f914e98216eb2bf119 --strict"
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
  - command: "review_tool.py run notes/reviews/phase-3-r1 --reviewer glm --wait"
    exit: 0
    output: "VERDICT: APPROVE"
evidence:
  - path: .gnd-planning/milestones/rule-backends/002-phase-1.md
    sha256: 110b93191ad66f71db5663adcfcb69e72b7fadbc39a0dcf323ccb2d7c98ed5ab
  - path: .gnd-planning/milestones/rule-backends/003-phase-2.md
    sha256: 0fed0079e247f569a7162233e3ab3734897e156bd44629d2393c8d0976962f6c
  - path: .gnd-planning/milestones/rule-backends/notes/rule-backends-plan.md
    sha256: 790a9952ecf7e97699f727eb47bc150a061a0a957c1e1183fc4aed968ffa237f
  - path: .gnd-planning/milestones/rule-backends/notes/phase-3-spec.md
    sha256: 11f9849dd0270d2d9c0b9c50480ed9bcdbc690cdc90ff76c64ae96621386cde6
  - path: .gnd-planning/milestones/rule-backends/notes/phase-3-gate.md
    sha256: 8be6c58fd47fe11ffb21193dcfc03e6cf2547c56a061b99cec74e72ee93def63
  - path: src/gnd/operation_backends.py
    sha256: 3a7dcd2e4ea255d290fed60b15244744cd91bc9504a9b19787fb4676e146c3e9
  - path: src/gnd/rule_backend_pyrel_operations.py
    sha256: 1e97e48ed9d2ca1b6c7d4551a756204f3fef10d579e2d198e5c11ac3ba384fbe
  - path: src/gnd/rule_backend_pyrel_operations_worker.py
    sha256: d3dd7c542956c940e049acca02c7d4da7bbdb3fb6f5bbe1d807faf6c38eef1a1
  - path: src/gnd/prepared_derivations.py
    sha256: c94891671f40081a71c3d592b963ef68b3b765d4d5080de020f495d321a43644
  - path: src/gnd/transition.py
    sha256: cf8e656cf3d177685bdd8d53c6997eb7282109b8bfc1825134f08415ef473762
  - path: src/gnd/export/pyrel_rules.py
    sha256: ae7d23e3665c94957d09805981889c8750b26135a90847db6511364d77be666c
  - path: src/gnd/rule_backend_pyrel.py
    sha256: e65750f90682a1364355c92c254246a6698b921aa2dcdd6f8e5cd69bdd18acb8
  - path: tests/test_rule_backends.py
    sha256: 6cef2eeddd950d8507f33ec39ccc6553f1a3e2c9af0a0d76a0f95c4573ad33fe
  - path: tests/fixtures/rule_backends/operation-capabilities.json
    sha256: e486d6e4e689c6b83b456fa937c0a38f4209f54edcdb7ed50c494066699474f5
  - path: tests/fixtures/rule_backends/phase-3/dynamic-query-successor.json
    sha256: 749124d7773992a62ee3c63646f2d87b22472af95c8bd1ccbb7381d298d46878
  - path: tests/fixtures/rule_backends/phase-3/query-successor.json
    sha256: 62411d6f018a7df379c66c2d74d293c1c2fadeaeb0f11c07e9b5a7af89526c4c
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/consumers.txt
    sha256: 2aa452ecfdb612a09234b7a253e2486ecff2a91027c166f16a5929210e4886c9
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/core.txt
    sha256: 490ea59692b197552b6bfc1221f73bf990b5450bb4fa4a16b30435c463aa8a63
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/cost.json
    sha256: 2a2ee2f8364550d1e2798eee88f0ab5fa72ab8d64501fe7ed1a63a064346c1ec
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/inventory-correction.json
    sha256: b6ee726f5aad36bb63239b2f3c3c52fe4853c53274370efe6f3dbd6fbcebf9d6
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/inventory.txt
    sha256: 59907462a8d5fd93406cdf4c7d1eb2f7b7a96664ae85c4ec202693d419cd019e
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/native.txt
    sha256: 2387735eb8b74e040ec68a89dcf5abaceb2c20f9ed87027070f962dd764ea1d9
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/red.txt.gz
    sha256: 9df5935834a64a3749a598053f979363f941657020efdf04615c6d2e33dcb647
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/reference.txt
    sha256: ce45e618b4cdefca3f62ff5140da93cf39a45281565c03bcfd17c5f017769358
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/structures.txt
    sha256: bbd69d27764a6614e631e11f2614c6e2bc9e5ad547890c3c289ec997fd964435
  - path: .gnd-planning/milestones/rule-backends/evidence/phase-3/verification.json
    sha256: 1031c5e9a9bb196df0f87dcade6796ff9dfbdeefda9ec66419634c9f2c243886
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/BRIEF.md
    sha256: 57e057479ac89c356fb226545e8983864925fa3a9df8fa96a02602c0af7b6758
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/FINDINGS.md
    sha256: 5d07325dfde0a40b6c5ae6aecf28b8b64a95947e4fe1a78b2beede67ee0a14bc
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/brief.json
    sha256: 6a9110649ef9d5903f78fbc33d60f6d86bc6aa4e94594e43db855c74caac5f17
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/diff.patch.gz
    sha256: 64fcb88f0f66e285d3aa4bb2214332c3bd1b93567aa769eb7baf36ac1ead28ea
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/review.md
    sha256: 701e1857d7ffc7757937c0debaf7ba6bdffdd4e26f068965cc146490e5ac3e30
  - path: .gnd-planning/milestones/rule-backends/notes/reviews/phase-3-r1/run.json
    sha256: ad58ca7dd270ee2ff7441c1b445e0deb0f28a6b15e3387f40e276359bbd589ac
---

# C3 · Selected operation checks using GND and native PyRel

The prepared API now selects exact step and standing operation locators, uses the existing validated GND transition walk and compiled snapshot checker, and matches actual native precondition, functional old/new and compiled subset query results using GND-authored ordered states. The final focused consumer gate exited 0 (341 tests), targeted structural gate exited 0 (125), selected operation/native gate exited 0 (12 default and 5 native including two C2 uniqueness controls), and independent GLM-5.4 diff review of the implementation exited 0 with APPROVE, no blockers.

Tested base `274e6f1bf4768bd6f6c863f914e98216eb2bf119` and corrected evidence-only candidate tree `10d56428bc45ad24affb8d4d09b97f99bc4c56e3`. Runtime relationalai 2.5.0 / DuckDB 1.5.6 / ruamel-yaml 0.19.1 on beast-3. [Verification](evidence/phase-3/verification.json) binds gate observations and private log digests. Two measured work turns completed (55 and 12 observed events) after one qualification without drift. Eight of nine approved work turns, three original qualifications and two additional recovery starts used in the milestone. No production edit outside measured turns.

The owner explicitly directed focused final verification and no broad PyRel question/CI lane. Run selected operation and related transition/compiled/prepared consumers, and changed structural layer/query/reader/disclosure checks rather than repeating the full issue-171 suite from C1/C2. No full CI, historical benchmark or 137/200-case native corpus. C3 reviewer approved the code and noted one inaccurate inventory description; the parent verified the actual existing derived dynamic fixture refuses the selected occurrence, corrected the evidence row only, and reran the inventory test. The code bytes and semantic tests are unchanged. The final full closure panel reviews the corrected inventory. [Correction](evidence/phase-3/inventory-correction.json).

## Added lines

Git numstat before review/evidence against phase base: 1520 additions, 42 removals; [cost](evidence/phase-3/cost.json). Separate operation bridge and worker, bounded observer, generated compiled metadata, focused tests and two capability inventories; no new native compiler.

## Gate output (verbatim)

    $ uv run pytest -q tests/test_rule_backends.py::test_prepared_operations_python_and_refusal --tb=short (initial red)
    AttributeError: PreparedDerivations has no check_operations_result
    exit 1

    $ uv run pytest -q tests/test_rule_backends.py -k 'operation or compiled_work_limit or prepared_pyrel_compiled' --tb=short
    12 passed, 44 deselected in 0.71s
    exit 0

    $ uv run pytest -q -m pyrel_oracle tests/test_rule_backends.py -k 'prepared_pyrel_operations_native or prepared_pyrel_dynamic_intermediate or prepared_pyrel_compiled_vacuous_and_uncovered or (pyrel_selected_application_profile and uniqueness)' --tb=short
    5 passed, 51 deselected in 9.03s
    exit 0

    $ uv run pytest -q tests/test_rule_backends.py tests/test_compiled_snapshot_obligations.py tests/test_public_transition_walks.py tests/test_public_transition_contract.py tests/test_transition_report.py tests/test_pyrel_rules_plans.py tests/test_prepared_derivations.py tests/test_derivation_backend_api.py --tb=short
    341 passed, 66 deselected in 41.54s
    exit 0

    $ uv run pytest -q tests/test_rf1_layering.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short
    125 passed in 48.06s
    exit 0

    $ uv run pytest -q -m '' tests/test_development_scaffold.py::test_reference_closure_and_declared_bootstrap --tb=short
    1 passed in 12.04s
    exit 0

    $ uv run pytest -q tests/test_rule_backends.py::test_operation_capability_inventory --tb=short
    1 passed in 0.09s
    exit 0

    $ uv run ruff check
    Found 116 errors. Byte-identical pre-existing baseline a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f.
    exit 1

    $ components_index.py changed --base 274e6f1bf4768bd6f6c863f914e98216eb2bf119 --strict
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

    $ review_tool.py run notes/reviews/phase-3-r1 --reviewer glm --wait
    VERDICT: APPROVE
    exit 0

The initial red established missing operation API. First measured implementation executed all eight new default operation tests and three selected real native cases successfully. The second repaired two import-order findings and hardened state/row bounds. The final native selection includes actual precondition and compiled positive/negative, functional old/new failure and later correction, and covered vacuity/uncovered refusal. The evidence-only matrix correction does not change runtime code. Reviewer traced code and could not execute it; actual gate logs independently supply the execution evidence.

## Boundary

Only selected precondition, functional old/new and standing compiled-subset shapes with actual equivalent compatible scope qualify for native PyRel; Python delegates existing valid transition/compiled occurrences. Compiled selection needs explicit opt-in. Unproven native derived, uncovered, opaque, duplicate, unknown, nonfunctional, effect-check and unrelated operation shapes refuse; dynamic-derived selected occurrences are explicitly refused in the current Python common API, while the existing public transition walk retains its derived behavior. DuckDB and Soufflé operation requests refuse. Optional examples omitted pending equivalent witness projection. No full-case universe, performance or certification claim.

## Open questions

- Future operation backend scope owns unqualified operations and engines; future selected operation scope owns derived-subject dynamic locator admission.
- Future native transport maintenance owns malformed-result reason harmonization and extra model suffix qualification; future reference execution supervision owns hard wall deadline, distinct from bounded native supervision.
- Close: answer which existing kinds have equivalent outcomes and list all explicit gaps/owners; require four valid reviewers in one full close panel.

## Refuted premises

The initial requested API did not exist. The operation adapter supplied the first successful actual GND/PyRel operation outcomes without changing the old transition walk semantics. Reviewer-confirmed dynamic-derived Python selected locator boundary corrected in capability evidence.

## Refactoring review

Executed the narrow `transition._evaluate_to_state` optional observer for authoritative pre and intermediate validated populations, existing generated `_compiled_checks` op identity metadata, and the isolated selected native bridge. Existing `checker.check(compiled_operations=True)`, transition validation, `_plan_checks`, `_compiled_checks`, `_run_worker`, and SHA-256 helper reused. No alternate operation-state engine or constraint compiler. C2 runtime exception hardening normalized the common expected process errors and reused the digest helper. Existing `EvolutionService.preview` and session identity lead are different surfaces (reject reuse); existing operation compiler and checker adapted through their canonical functions. No new layer allowances. The component graph shows only the first three example edges per pair, and strict catalog confirms the dependency.
