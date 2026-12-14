# SF1 · Bounded Integer filters

## 1. Status

Delegated approval (auto=true), 2026-12-11. See the SF1 decisions below.

## 2. Provenance

Initial draft against main 69abaffb, from [plan sections 0–10](souffle-integer-filters-plan.md) and [issue 417](https://github.com/vasiloglou/gnd-public/issues/417). No review opinion or prior phase approval.

## 3. Obligations

| Source | Discharge |
|---|---|
| Plan §§1–4, issue examples and six comparisons | Sections 5–8 cover independent lowerings and both fixtures. |
| Plan §§0, 5–6, bundle and resource guarantees | Sections 4, 6 and 8 preserve old bytes and bound work. |
| Plan §§7–10, residuals and approval | Sections 7–9 and 11 keep related refusals and native acceptance visible. |

## 4. Standing rules

1. **Totality.** Reuse parsed, validated model inputs. Malformed operand shapes at the public byte boundary return a structured failure.
2. **Bound the algorithm.** Charge term visits and helper rows before emission. Include a timed case of many repeated comparisons and a work-limit case.
3. **Validation order.** Keep existing intake, model-wide guarded refusals, scalar encoding and membership checks in order. Test overlapping refusals.
4. **One policy walk.** Normalize each operand tree once into a typed internal form used for both interval checks and emission. Do not independently recognize expressions with string operations.
5. **One normative home.** Amend the standalone Soufflé section of src/gnd/skills/gnd-export/references/export-contract.md.
6. **Measure contested representations.** Compare emitted files and byte counts for legacy and filtered bundles. Verify exact re-emission. Record native row parity in SF2.

## 5. Goal

Both issue cases export and verify with exit 0. Out-of-domain inputs retain exit 2 and exhausted work budgets retain exit 4. No filtered predicate may be elided.

## 6. Design

| Search / inspected home | Decision |
|---|---|
| Component searches for souffle and arithmetic, plus src/gnd/export/souffle.py | Adapt existing admission and rendering. Reuse export.souffle_bundle verification. |
| Arithmetic search and src/gnd/terms.py | Reuse model.scalar_terms term grammar and typing. Compare with semantics.extensions in parity tests. |

Keep the signatures of admit, render_souffle and token unchanged. Proposed private compiler surface is `compile_integer_filter(comparison, *, bindings, bounds, budget)`, returning a typed comparison plus ordered helper requirements or raising the existing refusal. Use positive body roles and the exporter's primitive resolution to type bound variables. Reject Number, Boolean and temporal roles even if their serialized values look integral. Match only validated exact functions and comparison operators.

Proposed representation keeps public columns and raw output in souffle-token-v1. Generate an internal symbol-to-number lookup for needed integer tokens from the closed base, references and model literals. Include count-derived values if their reachable range is proved within budget, otherwise refuse affected filters. Every eligible variable must have a complete representable domain, including constants introduced by other rule heads. Never silently lose rows through an incomplete lookup. Use a conservative sound enclosure across recursive and derived inputs, including intermediate subexpressions. Check the full expression before emitting arithmetic. A conversion using a raw user string or display token as source code is forbidden. Existing ordinal names remain authoritative. Only introduce helpers for filtered clauses and preserve existing rule maps and outputs.

## 7. Decisions

| Decision | Proposed ruling and cost | State |
|---|---|---|
| D1 · Range | Refuse with fragment-unsupported when the interval cannot prove all intermediates safe, even if some individual bindings would work. Unchecked machine overflow can change rows. | Open |
| D2 · Fragment | Support six comparisons and add/sub/neg/abs over Integer. Preserve count, membership and guarded-constraint behavior. Broader support requires separate semantics and tests. | Open |

## 8. Tests

Use tests/test_public_souffle_successors.py and tests/test_public_souffle_input_contract.py, adding a focused Integer-filter test module for the matrix. Estimated pytest exit is 0 after implementation. Capture the issue regression failing first.

| Case | Required public result |
|---|---|
| Original and plain-variable issue fixtures | Export and verify exit 0 with each predicate represented. SF2 runs the bundles. |
| Six comparison operators, equal boundaries, negative literals, nested terms, swapped operands, repeated bindings and conjunctive filters | Each admits at exit 0 and emits numeric comparisons with correct grouping. Include a differently named multiclause model. |
| Derived and reference-bound operands, empty input, signed boundaries, lexically reversed numeric order | Complete lookup and deterministic bytes, or the specified range refusal when proof fails. No missing bindings. |
| Overflowing intermediate with safe final result, abs/neg of signed minimum, unsupported functions and types | Exit 2 for valid out-of-fragment models. Malformed model gives input failure with no bundle. |
| Legacy positive rules, negation and count-result filters | Byte-identical pre-change bundle fixtures and verify exit 0. |
| Membership and any_of, including both together | Exit 2 with membership-unsupported or guarded-disjunction-unsupported according to existing precedence. |
| Repeated large terms and tight ceilings | Timed bounded work and exit 4 on work exhaustion, no partial bundle. |
| Filtered witness target | No new proof acceptance. Verify via public witness interface in SF2. |

Run affected tests, direct public suites, the guard list in the project's test rules, repository Ruff and strict component-index check. Record actual commands and timing. SF1 offline tests alone do not establish native execution.

## 9. Outside SF1

Native end-to-end evidence and the runnable documentation example belong to SF2. No change to constraint evaluation, replay kernel or supported runtime version.

## 10. Size estimate

Approximately 160–250 source lines in export/souffle.py or a focused internal module, 180–260 test lines, and 15–30 contract and index lines. Revisit the estimate if derived-domain analysis needs a new dependency.

## 11. Approval instrument

Owner gates on this prose, especially D1 and D2, after plan review. No implementation has started.

## Delegated SF1 decisions, 2026-12-11 (r1)

D1 and D2 are accepted under auto=true. Signed 64-bit endpoints are inclusive. Use Soufflé's inverse conversion on exporter-generated Integer tokens. A native two-endpoint trial returned -9223372036854775808 and 9223372036854775807 exactly. This supersedes the proposed lookup and eliminates helper rows and any extra output relations. For values from counts include the complete nonnegative signed range or a sound tighter bound. Refuse an unprovable intermediate. Keep named term intermediates so the size of emitted absolute values stays linear. Use the existing emission budget. Filtered bundles get a distinct support profile with the existing manifest and token encoding. Earlier versions refuse to verify them. The original profile retains its bytes.

Both reported roles are Integer milliseconds. The first regression uses sub(end,start) >= 3000, the second uses end >= start. Pin these fixtures in tests. Check the witness target's dependency closure before executable lookup, including plain comparisons. Affected targets must give exit 2, fragment-unsupported. Preserve unrelated targets. SF1 exercises the native parser. SF2 compares exact_extension_envelope results across rule composition, including count propagation, negation and recursion. The runtime already verifies the word size and exact version. Valid mul, mod, temporal and approximate expressions remain outside the filter grammar.
