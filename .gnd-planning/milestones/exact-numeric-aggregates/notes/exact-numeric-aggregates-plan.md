# Exact numeric aggregates

Draft r1, 2026-11-27 · awaiting plan review and owner decisions · auto=false. The owner requested planning. No panel was selected or run. Completion requires the phase results below and a separate milestone-close ruling.

## 0. Binding design rules

Bound cardinality and numeric bit growth separately. Never parse exact decimals through binary64 or turn uncovered input into a zero. Use existing loaders, ModelIndex for model queries and the defining component for policy. State validation order at each public boundary and test both sides of every refusal.

## 1. Scope, sources and authority

Issue requirements come from [#336](https://github.com/vasiloglou/gnd-public/issues/336), including their proposed changes and reproduction examples. Implementation baseline 83cd4170. The [predecessor close](../../aggregate-count-certificates/006-milestone-close.md) records the inherited capability and the limits of its evidence. These are framework features; a domain experiment census cannot establish API or evaluator behavior.

## 2. Proposed behavior

Evaluate count over a declared finite catalog of groups including members with zero contributions.

Introduce opt-in decimal and rational encodings with lossless parsing, equality, canonical grouping and output. Pin legacy Number identity independently.

Implement non-integer sums and specified conversions to binary64. Compare exact results across validation, checking and serialization and enforce operand/result work and size bounds.

## 3. Dependencies and artifact homes

NA1 can ship with integer counts. NA2 fixes identity before NA3 arithmetic. Coordinate changes to value parsing with MA4 without making new codegen a prerequisite. Start with [src/gnd/extensions.py](../../../../src/gnd/extensions.py). The component index identifies `checker.evaluate`, `model.validation`. Its November 27 review flagged 105 descriptions older than their source; resolve contract details against code and tests.

## 4. Obligations and completion criteria

| Phase | Issue and deliverable | Observable exit criterion |
|---|---|---|
| NA1 | [#336](https://github.com/vasiloglou/gnd-public/issues/336) Explicit count domains | Evaluate count over a declared finite catalog of groups including members with zero contributions. |
| NA2 | [#336](https://github.com/vasiloglou/gnd-public/issues/336) Exact scalar identity | Introduce opt-in decimal and rational encodings with lossless parsing, equality, canonical grouping and output. Pin legacy Number identity independently. |
| NA3 | [#336](https://github.com/vasiloglou/gnd-public/issues/336) Non-integer aggregates | Implement non-integer sums and specified conversions to binary64. Compare exact results across validation, checking and serialization and enforce operand/result work and size bounds. |

The [first draft spec](phase-NA1-spec.md) expands NA1. Later specs follow the preceding decisions. Carry the predecessor’s documented limits into each new public claim.

## 5. Documentation and compatibility

NA1 owns group-domain grammar. NA2 owns wire identity and conversions. NA3 owns result semantics, examples and legacy parity checks. Start from [docs/reference/formats.md](../../../../docs/reference/formats.md). Run existing examples and compare the observable result for a caller using the previous interface.

## 6. Risks and controls

Bound cardinality and numeric bit growth separately. Never parse exact decimals through binary64 or turn uncovered input into a zero. Vary identifiers, declaration order and input cardinality in the acceptance fixtures. Record work counters and the first refusal where limits apply.

## 7. Outside this milestone

Changing legacy Number arithmetic or existing certificate scope. Release scheduling belongs to the owner.

## 8. Execution and review

Each phase needs its own spec and owner ruling, implementation, focused tests, independent diff review, refactoring review and numbered record. Plan and close require the project’s four-reviewer bar, recorded against the reviewed bytes. The owner selects the panel. Merge and release have separate authority.

## 9. Verification and baseline

Observed at intake: An explicit zero count fails on a catalog member with no readings. Float sum is refused, and two distinct decimal tokens in the issue fixture collapse under Number identity.

Run the first spec’s focused selection and retain its verbatim pytest summary. For each later phase, use the issue reproduction and the criterion in §4 as an acceptance pair, pin the old behavior on unextended inputs and record the public entry point and result. Milestone closure requires a replay across phases, a disposition for each issue and an inventory of unverified claims. Native backend claims require native execution.

NA2: load 9007199254740992.01 and 9007199254740992.02 as distinct exact values and round-trip them through the public writer. Pin decimal/rational equality and coercion with mixed legacy values before arithmetic. NA3: exercise 0.1 + 0.2, a rational third, native Float sum under its documented precision, bit-limit exhaustion and explicit conversion to binary64. Keep legacy Number fixtures and existing aggregate certificate checks as regressions.

## 10. Open decisions

Approve domain syntax and treatment of contributing keys absent from the catalog (proposed exclusion). Before NA2 choose exact wire encodings and conversion/rounding rules. These are proposals for the owner. Resolve the first-phase decision before implementation; later choices may remain open through earlier phases.

## Revision 2 · Delegated decisions after six independent reviews

The group domain is an explicit filter for COUNT only. A positive catalog atom binds exactly the group variables of the head, excluding the result variable. Require at least one group variable, and the same compatible role types as the corresponding positive body variables. Enumerate distinct catalog keys, including compound keys. Count only distinct contributing identities for those keys. A repeated key does not multiply matches. A covered-empty catalog has no keys. Missing required coverage or opaque inputs needed to establish exact membership or counts make the result unavailable. Preserve legacy grouping when domain is omitted. The bounded domain path permits up to 10,000 catalog rows and 10,000 candidate contributions, inclusive. Existing joins and population intake retain their published limits. Restrict catalog sources to asserted facts so completeness is meaningful. A domain on a sum fails model validation.

Use declared Decimal and Rational primitives with quoted wire strings. Canonical decimal is fixed-point with trailing fractional zeros removed, zero normalized to "0". Rational is reduced signed numerator and positive denominator, including "/1" for whole numbers. Decimal and Rational each retain their own identity domain; mixed exact/binary arithmetic requires explicit conversion. Parse only bounded ASCII numerals, with 1,024 wire characters maximum, a fixed-point decimal point (no exponent), and 4,096-bit maximum numerator and denominator. Normalize equivalent spellings, preserve opaque markers. Compare the two adjacent large exact amounts, equal and unequal fractions, signed zero, repeated groups, malformed encodings and bounds against the old Number behavior.

For non-integer sums accumulate the exact rational values in stable canonical order. Return the declared exact kind for Decimal/Rational. For binary Float or Number sum, evaluate the actual represented input, round once to nearest even, and refuse non-finite results. Keep legacy div and integer aggregate/avg behavior. Support a named conversion to binary64 for exact input. Test half-way rounding in both directions, negative and subnormal results, overflow and cancellation. Bound exact intermediate numerator and denominator at 4,096 bits on new arithmetic, after each addition, with separately bounded contributor count. Empty groups are an explicit COUNT feature. Compare published rows, checker verdicts and serialization with independent Fraction and Decimal calculations. Explicit decimal/rational literals support the one-tenth plus two-tenths comparison without a binary conversion.

Intake 83cd4170 and the immediate branch predecessor 6eee0b51 distinguish historic issue behavior from current verification. The COUNT certificate predecessor verifies a bounded roster for its separately declared covered relation. This milestone extends native checking only. No certificate, external backend or release scope is granted by this plan.
