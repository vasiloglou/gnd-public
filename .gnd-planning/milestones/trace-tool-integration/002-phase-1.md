---
milestone: trace-tool-integration
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short"
    exit: 0
    output: "298 passed in 85.61s"
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py --tb=short"
    exit: 0
    output: "416 passed, 1 deselected in 160.25s"
  - command: "uv run pytest -q tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py --tb=short"
    exit: 0
    output: "527 passed, 1 deselected in 247.83s"
  - command: "uv run python scripts/test_affected.py --base 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4"
    exit: 0
    output: "317 passed in 36.43s"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. None names a file of this phase; the coordinating session reports the same count on main."
  - command: "uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py"
    exit: 0
    output: "96 samples match the table"
  - command: "uv run python scripts/components_index.py changed --base 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4 --strict"
    exit: 0
    output: "changed against 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4 (76333ac): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "review_tool.py run notes/reviews/phase-1-r1 --reviewer codex --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (10 findings)"
  - command: "review_tool.py run notes/reviews/phase-1-r2 --reviewer codex --no-reuse-session --wait"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (9 findings)"
  - command: "usage_capture.py check --completed <private> (each finished turn)"
    exit: 0
    output: "6 finished turns, each exit 0"
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "Separate owner selection"
  reason: "This phase changes no source"
evidence:
  - path: .gnd-planning/milestones/trace-tool-integration/notes/trace-tool-integration-plan.md
    sha256: cf598444909ec491f94ff4748024e4cd072e78965bbe925849c7e8b3d3c37a50
  - path: .gnd-planning/milestones/trace-tool-integration/001-plan-gate.md
    sha256: 4ccd562ff7e736765d2eb598efbaccd5e9c74c87824222d373d7dc198abfed76
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-1-spec.md
    sha256: 17b218ede2ac2c14e98fcf3bdc109556745d8a6884a60849701d5f833ca3f45c
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-1-gate.md
    sha256: d3db554e32be09529ca8c8642dcee5366cffc56e95a3edf0f2e2ea45a73e4206
  - path: .gnd-planning/milestones/trace-tool-integration/notes/tool-compatibility.md
    sha256: 385dcfe08783355e281878694e2d53cefef683748f501b128f506ba87db6dec5
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    sha256: 03c2d99e604ce7e017f8be130e5067a0d7c0b5bf048addc258a888e0692b0923
  - path: .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/samples.json
    sha256: 954433b3fd15c8331f2e198ffc293981d579ad438b59054437ed8590c705d12d
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/BRIEF.md
    sha256: b5c2c8c065e7c5f2af113dcef51672822f46fefb64e03bf8e22965b526697763
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/review.md
    sha256: 3427c05fd6154b2b5e15617d8d7015885e478b790630976acb561ab9155d4c30
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: a906d227fc05234521f0deea309fa2ca56da4b03985e7e015825bb35a30e9744
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/BRIEF.md
    sha256: cb40f022b6c182fb7c81d14c4a3a4f948761f422300b0bb24eca185027807498
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/review.md
    sha256: 86ae19f1eda8ad53216efd735eca0e59380b056b21bafd9f37c194b31f4bef28
  - path: .gnd-planning/milestones/trace-tool-integration/notes/reviews/phase-1-r2/FINDINGS.md
    sha256: e7b8417d547ec31aa92c5aa019b97a9b3369926257b59e276f636953fd245d87
  - path: .gnd-planning/milestones/trace-tool-integration/notes/phase-2-spec.md
    sha256: da606d92d73ace255cdbdd018693c7cf241e13c4db5896e3e3d8e2fd5eaf211d
  - path: tests/fixtures/trace-compatibility/consumers.json
    sha256: f8fd57101aae44ca0f7c27e07b430f56d0815db17de6176408b77a155e8db931
  - path: tests/test_trace_tool_compatibility.py
    sha256: ade11be754f6547b122591f071fd432d4626e2776f47a4c806352bf7c22aa521
---

# Claim

C1: every B1 to B10 consumer has a row in the [contract](notes/tool-compatibility.md), and the focused gate that repeats its observations exited 0 at f97bb72c. No file under `src/gnd` changed in this phase.

## Gate output (verbatim)

    $ uv run pytest -q tests/test_trace_tool_compatibility.py tests/test_public_transition_trace.py tests/test_public_transition_walks.py tests/test_exp_session_e2e.py --tb=short
    298 passed in 85.61s
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py --tb=short
    416 passed, 1 deselected in 160.25s
    exit 0

    $ uv run pytest -q tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py --tb=short
    527 passed, 1 deselected in 247.83s
    exit 0

    $ uv run python scripts/test_affected.py --base 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4
    317 passed in 36.43s
    exit 0

    $ uv run ruff check
    Found 116 errors. None names a file of this phase; the coordinating session reports the same count on main.
    exit 1

    $ uv run python .gnd-planning/milestones/trace-tool-integration/evidence/phase-1/make_samples.py
    96 samples match the table
    exit 0

    $ uv run python scripts/components_index.py changed --base 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4 --strict
    changed against 76333aca1668fd0866dfd89ab4e122a1d8dfc4b4 (76333ac): 19 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ review_tool.py run notes/reviews/phase-1-r1 --reviewer codex --wait
    VERDICT: CHANGES_REQUESTED (10 findings)
    exit 0

    $ review_tool.py run notes/reviews/phase-1-r2 --reviewer codex --no-reuse-session --wait
    VERDICT: CHANGES_REQUESTED (9 findings)
    exit 0

    $ usage_capture.py check --completed <private> (each finished turn)
    6 finished turns, each exit 0
    exit 0

The guard list ran as two commands at the same time; together they hold every file of the project list plus `tests/test_gate_guard_list.py`. Each group deselects one test under the default lane filter.

Thirteen deliberate behaviour changes each made at least one test fail. They were run from a scratch plugin that is not kept.

## Boundary -- what this result did NOT establish

- One reviewer is one reviewer. Codex asked for changes twice. The repairs of round 2 (6b6e946b) have no reviewer's opinion, because no third round was authorized.
- Lean, Soufflé and PyRel were not run. For the exported rules programs only the argument handling was run.
- The census names loaders. Excluded modules were not run and carry no claim.
- Skills have no support decision. Nothing here measured what a model does with their text.
- The samples and the contract are checked against the table by `make_samples.py`, not by a default test. This differs from spec T9: a default test would tie later milestones to this phase's evidence.
- The newer component admission check was not passed: it exits 2 with `missing_reader`. The owner allowed all eight milestones to proceed with the older checker that the commit hook runs.
- Token capture counts input and cache tokens. Output and reasoning tokens are unknown on every row.

## Open questions

- G1: `gnd export pyrel` accepts a model that `gnd validate` rejects. Owner decision: open an issue, before milestone 21 extends the schema.
- G4: `gnd diff` does not report a changed operation. Owner decision: open an issue.
- G2 and G6 go to milestone 21, G3 to milestone 22 and G5 to milestone 24. Do those plans accept them?
- Size: tests came to 619 added lines against an estimate of 200 to 380, and the fixture to 753 against 150 to 450. Phase 2 should split its vectors into small files and reuse this table.
- Which consumers must support the first release? The delegated answer in plan section 10 awaits the owner.

## Refuted premises

- [phase-1-premises.md](notes/phase-1-premises.md): `gnd export souffle` does not refuse the expense model. The probe used `--out` without `--raw`.
- Same file: `gnd codegen` does write a list of operations. It drops their rules.

## Refactoring review

None needed: the phase adds one test module, one fixture and planning evidence, and touches no existing module. The test reuses `support.cli_runner` and existing fixtures.
