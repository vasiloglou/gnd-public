# AMIE functional variables

The November 28 light plan panel covered the proposal at the digest recorded in the delegated gate.

Admit AMIE 4.0.0's head-variable encodings at public import, retain the reported spelling and preserve all-or-nothing rejection of malformed rows. Explain support and initial-support thresholds for small populations.

## 0. Binding design rules

Parse structured reports with their readers, enforce resource budgets before additional work, and preserve visible refusal order. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md).

## 1. Scope, sources and authority

[Issue #351](https://github.com/vasiloglou/gnd-public/issues/351) and the [ILP bridge](../../../../docs/reference/ilp-bridge.md) establish the predecessor contract. At 28ff001d the packaged staffing rule parses with `-1`. Changing only its last TSV field to `-2` raises IlpError. The wire schema allows a string. The reporter observed both positions in a real AMIE 4.0.0 run.

## 2. Admission contract

Keep -1 and ?a through ?z as accepted legacy metadata. For -2 through -26, require the encoded letter in a head variable position. The numeric value represents the variable identity. Reject all other figures. Report admitted figures verbatim while counting actual support separately.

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

The 4.0.0 writer confirmed variable IDs. Apply the admission contract in section 2 and the delegated controls below.

## Evidence for the selected light plan review

The Java probe uses the upstream v4.0.0 release asset. Its SHA-256 matches the published digest in evidence/AF1/upstream-release.json. KB.map maps the supported single lowercase letters to -1 through -26. Rule.getOutputColumn(FunctionalVariable) returns the selected head term ID. On the reversed head `?b s ?a`, subject and object return -2 and -1. The head `?z s ?c` yields -26 and -3. The source and the six observations are in evidence/AF1. A real public staffing export with the proposed small-population command mined two rules with standard confidence 1.

At 3c3d7f0b a two-row receipt with the second head `?b f_team_site ?c` and functional ID -2 fails on line two with exit 3 and no proposal. The historical staffing fixture also contains an accepted -1 on a head with no ?a. Keep -1 and the prior named forms compatible. Extend the reader to other canonical numeric IDs for either variable in the parsed head. For the extension, an ID naming only a body variable or an absent variable must be refused. Padded integers and out-of-alphabet IDs are always invalid. Keep the final figure exactly as read and independently count each rule over the population. Document the verified 4.0.0 behavior and existing one-letter input subset.

Pin the real public import for two different rules and receipt-bound support, a malformed second line, empty input and wrong support. Test variable permutations, both ends of the admitted range and at least one named-format compatibility case. The how-to should name -mins and -minis as distinct counts and show the command with illustrative thresholds. The default for each is 100 in this release.

## Delegated decisions after plan review

D1 is resolved by the official AMIE 4.0.0 writer. The legacy forms are exactly -1 and a question mark plus one lowercase ASCII letter; their historic acceptance is unconditional with respect to head membership. The second rule in public fixture il4/rules.json import case a2 has head ?b ... ?c and figure -1. A named figure outside the head also remains accepted. Only the new numeric spellings -2 through -26 require the corresponding variable to occupy the head subject or object. No body-only ID, absent ID, padded number or other syntactically invalid figure qualifies under that extension. The tested miner release is 4.0.0. The existing receipt version policy and rule term subset stay in force.

Use tests/test_ilp_amie.py and tests/test_ilp_amie_constants.py at gnd import mined-rules, with tests/test_ih1_counting.py and tests/test_il6_walk.py as public counting and tutorial consumers. The run record binds exact input bytes. Population recount independently determines admissibility; a mismatched reported support still refuses the whole import. Verify raw figures, typed counts, restored clean input, an invalid second row producing exit 3 and no new proposal, and collision protection for existing output. Cover both swapped head positions, endpoint letters, a non-head ID, and zero rules. The upstream help and four public staffing runs record separate support and initial-support flags. Both thresholds default to 100 in the help; either alone suffices on this public fixture. Three is an illustrative choice, not a general threshold.
