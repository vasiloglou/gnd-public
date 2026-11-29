# AF1 · AMIE functional variables

Awaiting owner review.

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
