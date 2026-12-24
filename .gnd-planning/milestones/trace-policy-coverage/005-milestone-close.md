---
milestone: trace-policy-coverage
station: milestone-close
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: milestone-close
date: 2026-12-23
gates:
  - command: "uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short"
    exit: 0
  - command: "uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short"
    exit: 0
  - command: "uv run python scripts/test_affected.py --base c9d6507e"
    exit: 0
  - command: "python3.13 scripts/components_index.py changed --base c9d6507e --strict"
    exit: 0
  - command: "uv run ruff check"
    exit: 1
  - command: "tools/run_gnd_review_panel.py --light close-r1/request.json --effort high --reviewer-timeout 600 --overall-timeout 900"
    exit: 0
  - command: "gnd review finalize close-r1-run close-r1/synthesis.json --out PANEL-REVIEW.md"
    exit: 0
  - command: "ontology_admission.py start --kind milestone --target trace-policy-coverage (dvtm 0.3.0)"
    exit: 2
  - command: "ruling: delegated (auto=true) approved .gnd-planning/milestones/trace-policy-coverage/notes/close-ruling.md sha256 ba4417c6ba21a9241d6b0bbeef5be40d7e211a121b7e5b21e6251b8434d109e9"
    exit: n/a -- ruling
slow_cadence:
  command: "uv run pytest"
  trigger: "Integrated main CI or separately requested suite diagnosis"
  reason: "No product code changed; affected and guard tests ran"
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/trace-policy-coverage-plan.md
    sha256: 1800ba206acefaf619b9125a2599451ca83a86f54c4dd5cea9ef8fb574094f28
  - path: .gnd-planning/milestones/trace-policy-coverage/001-plan.md
    sha256: fa9f295a0c13ae82cd5fe0f700c58245bcb8dcd52f54555076c92f483d2fa545
  - path: .gnd-planning/milestones/trace-policy-coverage/002-plan-gate.md
    sha256: 95ad3dad7606a387930a4828854acfbfeff1c03d879b378c94d7852ae53fad49
  - path: .gnd-planning/milestones/trace-policy-coverage/003-phase-1.md
    sha256: 03b4cbf84af76ad08cab82dca904f0b4ddbfa843c3526eef94f85264088fd927
  - path: .gnd-planning/milestones/trace-policy-coverage/004-phase-2.md
    sha256: a6c7019f82838f008803de6524850d6c494c9d9596c16db0dfbd25684d88a7e8
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/auto-intake.md
    sha256: 9d1d2eb46d82e4478c0017d7767e9c574866bc625ba4a0e49080473507e616e8
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/close-ruling.md
    sha256: ba4417c6ba21a9241d6b0bbeef5be40d7e211a121b7e5b21e6251b8434d109e9
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/close-delta-r1.md
    sha256: d1b43c7103910f3c3f143030f1d95d3913521bea438e2f5ad9a3e4e6e624e72b
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/close/results-r1.md
    sha256: 2ce616428be8b5ba1d0c4dbf66a0a3e4b4e1c1ac62e5478893316cceb522fb05
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/close/gates.txt
    sha256: 4736e83ec918ff2b6584714f8d26e9e3e50fef7b9d21f5548e22f1e26d0cebe7
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json
    sha256: 63838bb28caf1fd59f1c5ad0f11d79adc71c8ac062849e33b7f1d292255eb30a
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/old_behaviour.txt
    sha256: 1a231b188882aee7447ec4ccfc9d9c9392b57cd76ede80eea157c971efa46ada
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/close-r1/request.json
    sha256: 775107ddd03cdc23c5ac83b43cc29c0582dfd8200746f3d0738446a89c8a62ed
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/close-r1/run-manifest.json
    sha256: 0f81e3365661905be483665c48cabe052b2b17287876eadeb8b6b81d975dba1d
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/close-r1/synthesis.json
    sha256: 9b769666bfecc2373e4c3c83361fa0400a4a91b2dbdcc56af0bb1b0d672b123a
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/close-r1/PANEL-REVIEW.md
    sha256: a84930be67d5d72117d91fc275b6449ca96c14fc07caf3de28a05afa20ae11bb
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/close-r1/FINDINGS.md
    sha256: 621378e71bb6f3ce9976f82b59a80ca64c492e1318994e46590d37a935ac7c0d
  - path: tests/fixtures/trace_policy/model.orm.json
    sha256: 9ce054bc3fa5d82bfe2406697ae2a8174fd42095dcf8557342250108c6837f12
  - path: tests/fixtures/trace_policy/cases.json
    sha256: afac653c4a6410026450dcf2a79510958c619f1bce630b4a522d8d577a637a3b
  - path: tests/test_trace_policy_baseline.py
    sha256: 0d9489bf534e0321dcb231a99d2cd678bcfdd7afa5b466a3a8f0464298e6e4d4
  - path: tests/test_trace_policy_inventory.py
    sha256: f4e45c0fc163f54495dfde8b67f3056ce24b58068c6b0cbffa18cb91b14f7ec8
  - path: docs/how-to/check-tool-call-policies.md
    sha256: 1d2794d5f39668b8bd58509f5469b66603eaf7cd912a66326db0fc89c722aaff
  - path: src/gnd/examples/tool_policy/model.orm.yaml
    sha256: a2cd5db3adda379204fcb136e9d87e90f2c36e9296f855d9ecdd7303b5ae459c
---

# Claim

Milestone 19 is closed locally. The baseline test exited 0 with 77 of 77 expected verdict sets matching. All 24 printed Airline formulas run in one `gnd check` on GND 0.7.8. The guide's commands ran.

| Criterion | Evidence |
|---|---|
| C1 inventory and labels | [003](003-phase-1.md). 98 formulas and 128 clauses reconciled. `test_inventory_and_duplicate_substitutions` puts a duplicate in place of another row in each table, with equal totals, and requires a failure |
| C2 baseline | [004](004-phase-2.md) and [observed.json](evidence/phase-2/observed.json), extended by the close repairs below |
| Documentation | [Guide](../../../docs/how-to/check-tool-call-policies.md), packaged example with seven sessions, capabilities row, one sentence in the format reference |

## Gate output (verbatim)

    Gate output at commit 206f2b74

    $ uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
    89 passed in 27.33s
    exit 0

    $ uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short
    155 passed in 21.52s
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
    113 passed in 249.62s (0:04:09)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py --tb=short
    286 passed in 78.82s (0:01:18)
    exit 0

    $ uv run pytest -q tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short
    205 passed, 1 deselected in 107.29s (0:01:47)
    exit 0

    $ uv run pytest -q tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short
    262 passed, 1 deselected in 121.94s (0:02:01)
    exit 0

    $ uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    187 passed in 73.73s (0:01:13)
    exit 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    300 passed in 39.56s
    exit 0

    $ python3.13 scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 70 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors.
    exit 1


- `ruff check` exited 1 with the 116 findings already on `origin/main`.
- The component-index admission check exited 2 with `ambiguous_scope` and was not passed. The owner allowed the milestone to proceed past it.
- `zensical build --strict` and `tools/check_docs.py site` exit 1 with the messages `origin/main` gives, none about the new page.
- Token capture: the runs of the earlier turns are completed and observed. The turn that wrote this record can only be checked after it ends. Output counters are unknown throughout.

## Close review

Light panel, round 1, over the packet prepared after `fd5387a9`. Three valid reviews, which is the owner's bar: Codex approves, Claude and Qwen ask for changes. Gemini and Kimi exited nonzero and GLM timed out. [Dispositions](notes/reviews/close-r1/FINDINGS.md).

Claude read the five repairs left over from the Codex rounds and confirmed that each does what it states. It also found two wrong passes: eligibility accepted grounds from replaced flights, and the guide's advice on incomplete facts missed a false pass. Both are repaired in `102ca91b`.

**No reviewer has read the repairs in `102ca91b`.** Their cases were committed before they ran.

## Gaps found

| Kind | Cases | Goes to |
|---|---:|---|
| `per-call-unknown` | 4 | milestone 21 |
| `helper-exit-code` | 7 | milestone 21 |
| `helper-false-pass` | 1 | milestone 21 |
| `formula-weaker` | 11 | not a GND gap |
| `formula-stricter` | 2 | not a GND gap |
| `open-question` | 3 | owner |

**Milestone 21 needs:** one call's result cannot be marked unknown without making every call of that kind undecided; a compliant history exits 4 when a rule uses a computed helper; a helper treats what it reads as complete, which can turn missing facts into a wrong failure (guarded by naming the facts) or a wrong pass (guarded only by a separate rule).

**Milestone 24 can use:** `tests/fixtures/trace_policy/cases.json`, where each failing case lists the exact rules to repair, and the remedies in the packaged example. A payment method nobody listed fails both the membership and the balance rule, so feedback should name the missing method first.

**Milestone 20 uses:** the frozen labels in `notes/` (`histories.json`, `reader-a.json`, `reader-b.json`, `case-ledger.csv`).

## Open-questions sweep

| Question | Raised in | Disposition |
|---|---|---|
| Original or current cabin after an upgrade? | plan, 001–004 | carried to the owner. Both readings are separate cases, outside every score |
| Does a "no" about flights that were later replaced still block? | close panel | carried to the owner. The rules use the cautious reading: it blocks |

## Entries for the coordinating session

- `zensical.toml`, How-to guides: `{ "Check an agent's tool calls against a policy" = "how-to/check-tool-call-policies.md" }`
- `.gnd-planning/PROJECT.md`, row 19: closed locally, this record.
- `docs/release-notes.md`, unreleased changes: a how-to guide and the packaged example `tool_policy`.

## Boundary -- what this result did NOT establish

- Agreement on 77 synthetic histories is not a proof that a rule equals its formula. Reviewers found wrong encodings three times after all earlier cases had passed, so more may remain.
- No live agent, no blocking of a call, no Retail or Toolathlon replay, no accuracy figure.
- Eligibility uses the cabin of the latest lookup. A cabin change nobody looked up afterwards is not seen.
- Thirty-six policy clauses with no printed formula were not tried.
- Nothing is pushed, merged, released or certified.

## Open questions

- None beyond the two carried in the sweep.

## Refuted premises

- [004](004-phase-2.md) said the test file grew to about 300 lines. It had 227 at that point.
- The guide's first advice, that naming a helper's facts always gives `unchecked`, was wrong when missing facts make the rule pass.

## Refactoring review

None needed. The milestone added data, tests, an example and documentation, and no product code. No refactor was deferred.
