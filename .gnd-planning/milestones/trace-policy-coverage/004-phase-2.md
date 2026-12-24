---
milestone: trace-policy-coverage
station: phase-2
skill: "n/a -- repository development, not a gnd-solve station over a domain model"
scope: phase-2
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
  - command: "ontology_admission.py start --kind phase --target trace-policy-coverage/phase-02 (dvtm 0.3.0)"
    exit: 2
  - command: "usage_capture.py check --milestone trace-policy-coverage --phase phase-2 --harness claude --completed RUN_ID (three runs)"
    exit: 0
slow_cadence:
  command: "uv run pytest -q -m \"evidence or census\""
  trigger: "separately requested"
  reason: "no product code changed"
evidence:
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/phase-2-spec.md
    sha256: 7ebcc89f754a8d85e19695a4efbb2bb16fd5a6c69f595d5cb2343e029cb401ad
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/phase-2-gate.md
    sha256: fb423454384195df0df227d06a0ceb73797c96e8591779dc33461deffecd58b8
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/formula-rules.tsv
    sha256: 4028bf45d36fdd1b99879a2dc616fda9c0a64e4e65eca034fbc55c94590a064a
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/case-ledger.csv
    sha256: ff97dc6d4ce8c9279ed2be94cd1700655ddf9c8619083f19d0dd001833a604d9
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/gates.txt
    sha256: 28cd7fbd7bfcc7d75e33dd1a38078cbc0a4432c861e023cc031bbd8e2e1ce036
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observed.json
    sha256: 560788ef56623d790c59efae65c611c3033eef617c5d027497f9fb2644a668a7
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/observe.py
    sha256: 52dca637c6dd032d67ae5f7aac4e8efe51f2df196d8787d178c7a4f5d846c356
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/build_model.py
    sha256: a97b44c7e272412ce87ad126eec80a82e7f960ee6d57df42bb88528fd53b3099
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/first-run.txt
    sha256: 43758eed197eede8ae1838526e6ac38a5a2b90171caa3a134067949383507639
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/old_behaviour.txt
    sha256: 1a231b188882aee7447ec4ccfc9d9c9392b57cd76ede80eea157c971efa46ada
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/observed.txt
    sha256: 124df4c001ff5eeaf48e06df1c05580ffe0bf707b34cb63befde276f6e96ab06
  - path: .gnd-planning/milestones/trace-policy-coverage/evidence/phase-2/premises/helper_forms.txt
    sha256: 2ab727acdd63e2183e44547402febba6dc40422a0d0e84bb0543f14bee735984
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/review.md
    sha256: ff580f8db1231ec95683b251c4b3cbf9796627d1402ed46fc83af9aa0cf37971
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r1/FINDINGS.md
    sha256: c0638310c74cc6a267b24113ee230f0edc2b2f7f1b2bb9132f76265cbfeaf9fc
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r2/review.md
    sha256: 082e9b84e49afbf8236abc446cd4415a7a3db3761d7b74e4a8c435c91b608237
  - path: .gnd-planning/milestones/trace-policy-coverage/notes/reviews/phase-2-r2/FINDINGS.md
    sha256: 63a1c93e09a940cab45837c720e6ffdb74a56616174fc593eb56270784891418
  - path: tests/fixtures/trace_policy/model.orm.json
    sha256: d2b7f6f9f21c1c4f8d6ef09d7e404b7bebf73a9b5ee121a527af33c33eb2cbfd
  - path: tests/fixtures/trace_policy/cases.json
    sha256: cd10140c873b492ff429961b2c9a84f9f4db8d0e543df7f855e7df74f16f1ead
  - path: tests/test_trace_policy_baseline.py
    sha256: f6972e99cbe159131fd43e209cdeb2e3475f5c0c2aceee10e1b086409b6b0c5c
  - path: docs/how-to/check-tool-call-policies.md
    sha256: e1588efe804dc8e6a3aa8b04ae7d380e2d85f2717e190c4f1e34bf9fd75f0320
  - path: src/gnd/examples/tool_policy/model.orm.yaml
    sha256: a2cd5db3adda379204fcb136e9d87e90f2c36e9296f855d9ecdd7303b5ae459c
  - path: docs/reference/capabilities.md
    sha256: 27baf9f854606678deb1ec7e5e453a56d896891a7bead7b4c17857196906b6d6
  - path: src/gnd/skills/gnd-orm-core/references/representation-format.md
    sha256: 2e51c5f25f8499de7cd21808450bfbcac1bbdc79eea1d5f1c7143cdcf4f2e8b9
---

# Claim

`tests/test_trace_policy_baseline.py` exited 0. Each of the 24 printed Airline formulas gives its expected verdict in GND 0.7.8 on passing and failing histories, in one `gnd check`. The ten frozen histories give the readers' labels, with a named gap wherever a printed formula differs. All 71 expected sets match [observed.json](evidence/phase-2/observed.json).

## What was measured

| Question | Answer |
|---|---|
| Printed formulas with no GND encoding | none |
| Formulas needing only recorded facts and one rule | 21 of 24 |
| Formulas that also need a computed helper relation | A09, A10, A11 |
| Successful check on the wrong reservation | printed A01 passes, the reservation-keyed rule fails |
| Cabin after an upgrade | current cabin allows, original cabin denies; both kept, no score |

Facts the adapter must supply that are not in a raw call: whether a payment id contains "certificate" (A07), the kind of each payment (A10–A14), and one text key for the ordered flights.

### Gaps by kind, counted in cases

| Kind | Cases | For |
|---|---:|---|
| `per-call-unknown`: one call's result cannot be marked unknown | 4 | milestone 21 |
| `helper-exit-code`: with a computed helper a compliant history exits 4, and a helper treats what it reads as complete unless the rule also names it | 7 | milestone 21 |
| `formula-weaker`: the printed formula accepts what the policy refuses | 8 | not a GND gap |
| `formula-stricter`: the printed formula refuses what the policy allows | 2 | not a GND gap |
| `open-question`: the cabin question | 2 | owner |

No accuracy figure is given. H02 and H10 stay outside any denominator.

## Documentation

- [Check an agent's tool calls against a policy](../../../docs/how-to/check-tool-call-policies.md): eight command blocks, run by the tutorial runner. It lists the clauses GND cannot check from tool calls.
- Packaged example `gnd/examples/tool_policy` with seven sessions.
- A row in [capabilities](../../../docs/reference/capabilities.md), and one sentence in the format reference on helper relations inside `exists`.

## Gate output (verbatim)

    Gate output at commit b7b48241

    $ uv run pytest -q tests/test_trace_policy_baseline.py tests/test_trace_policy_inventory.py --tb=short
    83 passed in 45.57s
    exit 0

    $ uv run pytest -q tests/test_public_transition_walks.py tests/test_coverage_payload.py --tb=short
    155 passed in 45.60s
    exit 0

    $ uv run pytest -q tests/test_documentation_tutorials.py tests/test_release_docs.py --tb=short
    113 passed in 203.29s (0:03:23)
    exit 0

    $ uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py --tb=short
    286 passed in 95.06s (0:01:35)
    exit 0

    $ uv run pytest -q tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py --tb=short
    205 passed, 1 deselected in 124.06s (0:02:04)
    exit 0

    $ uv run pytest -q tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py --tb=short
    262 passed, 1 deselected in 111.46s (0:01:51)
    exit 0

    $ uv run pytest -q tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
    187 passed in 90.54s (0:01:30)
    exit 0

    $ uv run python scripts/test_affected.py --base c9d6507e
    294 passed in 45.74s
    exit 0

    $ python3.13 scripts/components_index.py changed --base c9d6507e --strict
    changed against c9d6507e (c9d6507): 59 file(s) differ; 0 to fix, 0 warning(s), 0 to reread
    exit 0

    $ uv run ruff check
    Found 116 errors.
    exit 1


- `ruff check` exited 1 with the 116 findings already on `origin/main`.
- The component-index admission check exited 2 with `ambiguous_scope` and was not passed. The owner allowed the milestone to proceed past it.
- `zensical build --strict` and `tools/check_docs.py site` exit 1 with the same messages as `origin/main`, none about the new page.
- `tests/test_guarded_corpus.py::test_connected_three_atom_join_meets_the_declared_bound`, a timing test outside these gates, failed here and on a clean copy of `origin/main` under the same load.
- Token capture: three completed runs, all observed. Output counters are unknown.

## Review

Codex read the phase twice, read-only, which is the owner's limit. Round 1 found eight problems and round 2 five more; all were accepted and repaired, each with a case. The first 62 verdicts were right, but the encodings behind them were wrong on histories nobody had written. The round 2 repairs (`51f66564`) have had no independent reader yet.

## Boundary -- what this result did NOT establish

- Agreement on 71 histories is not a proof that the rules equal the formulas.
- No live agent, no blocking of a call, and no Retail or Toolathlon replay.
- The histories are synthetic. The archived Airline runs were not rerun; their 29-rule results count for a formula only through [formula-rules.tsv](notes/formula-rules.tsv).
- Expected verdicts were committed before each run. Git cannot show that no unrecorded run came first.
- Thirty-six policy clauses with no printed formula were not tried.
- The estimate was low: 90–180 test lines became about 300, and the generated model file is longer than the fixture estimate.

## Open questions

- Should cancellation eligibility use original or current cabin after an upgrade? Owner's decision; carried to the close record.

## Refuted premises

- "A09–A11 need a second pass." They do not: a semiderived helper inside `any_of` works in one check. [helper_forms.txt](evidence/phase-2/premises/helper_forms.txt)
- "A printed formula is the most the policy asks." It can be stricter too, as in H05.

## Refactoring review

None needed. The phase added data, one test file, an example and documentation. No product code changed.
