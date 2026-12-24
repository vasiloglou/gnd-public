---
milestone: trace-repair-feedback
station: phase-1
scope: phase-1
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
date: 2026-12-23
gates:
  - command: "uv run pytest -q --tb=short tests/test_repair_hints.py"
    exit: 0
    output: "139 passed in 50.26s"
  - command: "uv run pytest -q --tb=short tests/test_incomplete_attempt.py tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py"
    exit: 0
    output: "54 passed in 58.25s"
  - command: "uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py"
    exit: 0
    output: "276 passed in 64.81s (0:01:04)"
  - command: "uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py"
    exit: 0
    output: "61 passed in 102.15s (0:01:42)"
  - command: "uv run pytest -q --tb=short tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py"
    exit: 0
    output: "260 passed, 1 deselected in 98.34s (0:01:38)"
  - command: "uv run pytest -q --tb=short tests/test_development_scaffold.py"
    exit: 0
    output: "159 passed, 1 deselected in 133.43s (0:02:13)"
  - command: "uv run pytest -q --tb=short tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py"
    exit: 0
    output: "190 passed in 109.95s (0:01:49)"
  - command: "uv run pytest -q --tb=short tests/test_documentation_tutorials.py"
    exit: 0
    output: "111 passed in 244.97s (0:04:04)"
  - command: "uv run pytest -q --tb=short tests/test_release_docs.py"
    exit: 0
    output: "3 passed in 0.41s"
  - command: "uv run python scripts/test_affected.py --base 8086eb1d"
    exit: 0
    output: "623 passed, 2 deselected in 216.56s (0:03:36)"
  - command: "python3.13 scripts/components_index.py changed --base 8086eb1d --strict"
    exit: 0
    output: "changed against 8086eb1d (8086eb1): 29 file(s) differ; 0 to fix, 0 warning(s), 0 to reread"
  - command: "uv run ruff check"
    exit: 1
    output: "Found 116 errors. Main has the same count; none is in a file of this phase."
  - command: "review_tool.py run notes/reviews/phase-1-r1"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (6 findings)"
  - command: "review_tool.py run notes/reviews/phase-1-r2"
    exit: 0
    output: "VERDICT: CHANGES_REQUESTED (5 findings)"
  - command: "usage_capture.py check --milestone trace-repair-feedback --phase phase-1 --harness claude --session <private>"
    exit: 0
    output: "one run identifier, not printed here"
  - command: "ontology_admission.py start --kind milestone --target trace-repair-feedback"
    exit: 2
    output: "ambiguous_scope. Not passed; the owner allowed all eight milestones to continue"
slow_cadence:
  command: "uv run pytest"
  trigger: "Integrated main CI or separately requested suite diagnosis"
  reason: "Focused and affected checks during development"
evidence:
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/trace-repair-feedback-plan.md
    sha256: 67e3e7028bf1a8c39b1676bb20888edc7e92b5849db69ad5df31f0b72bf84386
  - path: .gnd-planning/milestones/trace-repair-feedback/001-plan-gate.md
    sha256: 6dd7d831a5ff81a6b5c19d08f9f27c1f47e4eac662d9a761f6563f878a01ed98
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-1-spec.md
    sha256: b348decd73a091dbc42fa9e0352f1e3e58ac0eece3532753b5b8dd208a12502c
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-1-gate.md
    sha256: 405cdcb517c6b750d905f73a794ca2d061038ea6f9d091c897f103ff7923e4d7
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-spec.md
    sha256: b40693dfbb8c874e8f51149e2382cff894637fc8de195aaebf7f9100c57c8ec7
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/phase-2-gate.md
    sha256: ef9f0dfc59f623b6dcc3896eb2a16eaefffc1a4a87fd7217227a85a8eb8c0a10
  - path: .gnd-planning/milestones/trace-repair-feedback/evidence/phase-1/dynamic-query-successor.json
    sha256: e6e258065dcbb8a7e3997b95e524738a04e02fc072a060fbd96185a2349170c1
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/BRIEF.md
    sha256: f6aa2ff49e280764ff6ef042bb54dedbf01a6fadb4a49ed64806f2b954cb0006
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/review.md
    sha256: 238a2b9e2801e442487ca6b1d9ff0a69323fccacdc813b0a354696c86bdb075b
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r1/FINDINGS.md
    sha256: 300f2090cd36d5b42aa4718917bee43bbf35456565603dc8afa7fe50d2fd340f
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r2/BRIEF.md
    sha256: e410a32bca7d1e50cb7224d8ef1e074e2dab8dd0101b1fbc5d6890fcc8de5d9d
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r2/review.md
    sha256: 69825efb50ae337692d0240b20698c870ef38c92bf45c62eaff0a87ad66fbaf6
  - path: .gnd-planning/milestones/trace-repair-feedback/notes/reviews/phase-1-r2/FINDINGS.md
    sha256: edc7d33340dc4de4de2dc0fc9b78edc162ce2d679661e5d9d4f437cfcb5c42a5
  - path: src/gnd/exp/repair_hints.py
    sha256: 2373f4dd8be1ad4afea1eb6aa6bab627dc8e84f36ba3574791125115d9afe1e6
  - path: src/gnd/exp/incomplete_attempt.py
    sha256: 40b634734f03e818eff5a19e6d6bbdaff32fb143387e2bb6ffec373e8af826df
  - path: tests/test_repair_hints.py
    sha256: 59715fb6717729872422f5905dd81bf6917a21d799941a9afb0dce2d1bd18f59
  - path: tests/test_incomplete_attempt.py
    sha256: 0b6c09aee6095e34b8c69001b6e98997ab8abf8ab20680e85edee8e3ade1d91e
  - path: docs/reference/python-api.md
    sha256: 87079a69fd4ffd2766194d8aad041e62113a5e424a39e7376712103bed814a68
---

# Claim

C2: a failed check becomes hints that cite the model's own rule, quote, source and status. A rule that keeps failing is found although the candidate changes. A finished or stopped session is described without calling a rejected one accepted. Ranking, verdicts, report bytes and closed feedback are unchanged. **Nothing here shows that hints help an agent.**

## Gate output (verbatim)

    $ uv run pytest -q --tb=short tests/test_repair_hints.py
    139 passed in 50.26s
    exit 0

    $ uv run pytest -q --tb=short tests/test_incomplete_attempt.py tests/test_exp_session_rank.py tests/test_exp_session_recurrence.py tests/test_exp_session_evidence_compat.py
    54 passed in 58.25s
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf7_structure.py tests/test_rf8_structure.py
    276 passed in 64.81s (0:01:04)
    exit 0

    $ uv run pytest -q --tb=short tests/test_rf6_query_policy.py tests/test_rf9_repairs.py
    61 passed in 102.15s (0:01:42)
    exit 0

    $ uv run pytest -q --tb=short tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py
    260 passed, 1 deselected in 98.34s (0:01:38)
    exit 0

    $ uv run pytest -q --tb=short tests/test_development_scaffold.py
    159 passed, 1 deselected in 133.43s (0:02:13)
    exit 0

    $ uv run pytest -q --tb=short tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py tests/test_gate_guard_list.py
    190 passed in 109.95s (0:01:49)
    exit 0

    $ uv run pytest -q --tb=short tests/test_documentation_tutorials.py
    111 passed in 244.97s (0:04:04)
    exit 0

    $ uv run pytest -q --tb=short tests/test_release_docs.py
    3 passed in 0.41s
    exit 0

    $ uv run python scripts/test_affected.py --base 8086eb1d
    623 passed, 2 deselected in 216.56s (0:03:36)
    exit 0

    $ python3.13 scripts/components_index.py changed --base 8086eb1d --strict
    changed against 8086eb1d (8086eb1): 29 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors. Main has the same count; none is in a file of this phase.
    exit 1

    $ review_tool.py run notes/reviews/phase-1-r1
    VERDICT: CHANGES_REQUESTED (6 findings)
    exit 0

    $ review_tool.py run notes/reviews/phase-1-r2
    VERDICT: CHANGES_REQUESTED (5 findings)
    exit 0

    $ usage_capture.py check --milestone trace-repair-feedback --phase phase-1 --harness claude --session <private>
    one run identifier, not printed here
    exit 0

    $ ontology_admission.py start --kind milestone --target trace-repair-feedback
    ambiguous_scope. Not passed; the owner allowed all eight milestones to continue
    exit 2

Extra probes, run once from a scratch folder and not kept as tests:

- 23 deliberate changes to the two modules each made a test fail.
- 169 model and population pairs of this repository and 84 walks were checked for real, and every report was read without a refusal. Another 39 populations had no model that loads them.
- 48,058 randomly damaged reports gave hints or `HintError`, and no other exception. In a second run of about 25,000, no report that had findings came back with "nothing to repair".

## Boundary -- what this result did NOT establish

- **No benefit is measured.** No model was called and no trial was run.
- One reviewer is one reviewer. Codex asked for changes twice, with 6 and 5 findings. All 11 were reproduced and fixed. No reviewer has read the repairs of round 2, because the approved limit is two rounds.
- A report that was edited but still agrees with its own totals is not detected. Hints read a report; they do not authenticate it.
- `describe_run` covers session contracts 7 and 8 only. It checks the final disposition against the last attempt. The free-text terminal reason cannot be replayed, so it is not returned.
- The component admission check was **not passed**: it exits 2 with `ambiguous_scope`.
- Token capture: the entry check exited 0. The completed-run check needs this turn to end, so it is made at the start of phase 2.

## Open questions

- Should reports themselves carry source, status and quote? Conservative answer used: no, a separate document.
- May a candidate see hints for an operation walk? Conservative answer used: no.
- Should the model declare that one rule comes before another? Conservative answer used: not now, the caller declares it.
- For milestone 21: `src/gnd/report.schema.json` rejects a real `api.transition` report whose `computed_post` holds redacted values. Reproduced with `tests/fixtures/v62-phase2`. Not changed here.

## Refuted premises

- "A snapshot report has no transition block." Newer snapshot reports carry an empty one, so the first version lost their findings (round 2, F1).
- "The best attempt of an accepted session is the accepted one." A declared ranking may prefer an earlier, rejected attempt (round 1, F1).
- "The published report schema can validate every report." See the item for milestone 21.
- Size: product code came to 627 lines against an estimate of 350, and tests to 688 against 400. Most of the growth is the refusals the reviews asked for.

## Refactoring review

One simplification was made: the filter that removed another owner's rule from a declared order was redundant, because such a rule is never among the violated ones shown. The totals check reuses the session runner's `_wire_band`, and session reading reuses `reconstruct` and `case_decision`. No existing module changed; `tools/gnd_layers.json` gained two rows. Three shared test files did: the query inventory chain, the identity-site list and the retained-review list.
