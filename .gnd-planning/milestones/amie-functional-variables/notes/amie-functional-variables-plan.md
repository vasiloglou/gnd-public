# AMIE functional variables

Draft, November 28. Plan review awaits this milestone's turn in the sequence. The owner selected execution after the three refactoring milestones.

Admit AMIE 4.0.0's head-variable encodings at public import, retain the reported spelling and preserve all-or-nothing rejection of malformed rows. Explain support and initial-support thresholds for small populations.

## 0. Binding design rules

Parse structured reports with their readers, enforce resource budgets before additional work, and preserve visible refusal order. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md).

## 1. Scope, sources and authority

[Issue #351](https://github.com/vasiloglou/gnd-public/issues/351) and the [ILP bridge](../../../../docs/reference/ilp-bridge.md) establish the predecessor contract. At 28ff001d the packaged staffing rule parses with `-1`. Changing only its last TSV field to `-2` raises IlpError. The wire schema allows a string. The reporter observed both positions in a real AMIE 4.0.0 run.

## 2. Proposed contract

Admit AMIE 4.0.0's head-variable encodings at public import, retain the reported spelling and preserve all-or-nothing rejection of malformed rows. Explain support and initial-support thresholds for small populations.

## 3. Dependencies and homes

Use `parse_rules(text: str) -> list[dict[str, Any]]` in `src/gnd/export/ilp_amie.py`. Check the AMIE source or tagged writer to establish the grammar of the final field before changing `_FUNCTIONAL`. Keep rule structure, numeric metrics and variable names under their existing readers. Exercise the real import with a multirow run receipt and typed support counts. Update `docs/how-to/compare-ilp-learners.md` and the ILP bridge reference.

## 4. Phase and gates

| Phase | Source | Deliverable and acceptance |
|---|---|---|
| [AF1](phase-AF1-spec.md) | #351 and predecessor contract | Deliver the proposed public behavior and satisfy §9. |

## 5. Documentation and compatibility

Update the bridge reference and worked example. Preserve raw functional-variable spelling and existing import proposal shape.

## 6. Risks and controls

One accepted first row masks a rejected second row. Use two different rules, then damage only the second row and verify the output directory.

## 7. Outside scope

Changing rule truth, lowering admission standards, or making a native miner invocation mandatory for Python import tests.

## 8. Execution and review

Use the chosen light GND plan and close panel and one independent Claude Code phase review. Record the delegated gates, affected public checks, refactoring review and close evidence. Merge and releases have separate owner gates.

## 9. Verification and close

Run `uv run pytest -q tests/test_ilp_amie.py tests/test_ilp_amie_constants.py --tb=short` plus the public mined-import consumer. Check both reported encodings and named variables, a genuine invalid token, zero/mixed rules, a valid second rule and invalid second row with no partial proposal. Check preservation of figures, support, and exit 3 for malformed input. Verify the small-population command against AMIE's documented flags. Run the ordinary project guards and Ruff on changed code. At close bind the public example, test results and owner disposition.

## 10. Decisions

Confirm whether numeric encodings denote positions or variable IDs at the pinned release. Admit the documented class verbatim, preserving existing accepted names. Bound supported tool versions and label the how-to command’s thresholds as an example.
