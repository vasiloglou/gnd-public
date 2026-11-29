# AF1 · AMIE functional variables

Approved under the November 28 scoped delegated ruling.

## Provenance

The [plan](amie-functional-variables-plan.md) and #351 describe the behavior at 28ff001d. This draft has received no review.

## Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Issue #351 | Admit AMIE 4.0.0's head-variable encodings at public import, retain the reported spelling and preserve all-or-nothing rejection of malformed rows. Explain support and initial-support thresholds for small populations. | Public command cases below |
| Plan §§0,5,6,9 | Preserve caller and resource contracts | Comparison and failure controls |
| Plan §10 | Decide the exact boundary before edits | Record D1 against the approved bytes |

## Standing rules

Exercise the public reader over normal and malformed input. Bound work before iteration or parsing. Pin first refusal with two competing conditions. Keep one walk and one normative contract in the named source. Use the public fixtures to decide representation and resource questions.

## Goal

Admit AMIE 4.0.0's head-variable encodings at public import, retain the reported spelling and preserve all-or-nothing rejection of malformed rows. Explain support and initial-support thresholds for small populations.

## Design and reuse

Use `parse_rules(text: str) -> list[dict[str, Any]]` in `src/gnd/export/ilp_amie.py`. Check the AMIE source or tagged writer to establish the grammar of the final field before changing `_FUNCTIONAL`. Keep rule structure, numeric metrics and variable names under their existing readers. Exercise the real import with a multirow run receipt and typed support counts. Update `docs/how-to/compare-ilp-learners.md` and the ILP bridge reference. Component searches for “AMIE” and “mined rules” identify export.mined_rules. Reuse its typed parse, mapping and count path.

## Decisions

D1 (open). Confirm whether numeric encodings denote positions or variable IDs at the pinned release. Admit the documented class verbatim, preserving existing accepted names. Bound supported tool versions and label the how-to command’s thresholds as an example.

## Tests

Run `uv run pytest -q tests/test_ilp_amie.py tests/test_ilp_amie_constants.py --tb=short` plus the public mined-import consumer. Check both reported encodings and named variables, a genuine invalid token, zero/mixed rules, a valid second rule and invalid second row with no partial proposal. Check preservation of figures, support, and exit 3 for malformed input. Verify the small-population command against AMIE's documented flags.

## Outside this phase

Changing rule truth, lowering admission standards, or making a native miner invocation mandatory for Python import tests.

## Size

Estimate 2–15 reader lines and 20–65 test lines plus two documentation edits.

## Approval instrument

Gate this prose against the fixture outcomes and record the decision and digest before implementation.

## Effective acceptance controls

D1 is resolved by the official AMIE 4.0.0 writer. The legacy forms are exactly -1 and a question mark plus one lowercase ASCII letter; their historic acceptance is unconditional with respect to head membership. The second rule in public fixture il4/rules.json import case a2 has head ?b ... ?c and figure -1. A named figure outside the head also remains accepted. Only the new numeric spellings -2 through -26 require the corresponding variable to occupy the head subject or object. No body-only ID, absent ID, padded number or other syntactically invalid figure qualifies under that extension. The tested miner release is 4.0.0. The existing receipt version policy and rule term subset stay in force.

Use tests/test_ilp_amie.py and tests/test_ilp_amie_constants.py at gnd import mined-rules, with tests/test_ih1_counting.py and tests/test_il6_walk.py as public counting and tutorial consumers. The run record binds exact input bytes. Population recount independently determines admissibility; a mismatched reported support still refuses the whole import. Verify raw figures, typed counts, restored clean input, an invalid second row producing exit 3 and no new proposal, and collision protection for existing output. Cover both swapped head positions, endpoint letters, a non-head ID, and zero rules. The upstream help and four public staffing runs record separate support and initial-support flags. Both thresholds default to 100 in the help; either alone suffices on this public fixture. Three is an illustrative choice, not a general threshold.
