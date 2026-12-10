# Soufflé export of Integer derivation filters

Draft for owner review, 2026-12-10. No plan review has run because no review instrument was selected. No implementation approval or delegation. [Issue 417](https://github.com/vasiloglou/gnd-public/issues/417) belongs to [milestone 16](https://github.com/vasiloglou/gnd-public/milestone/16).

**Done when** the reported duration and variable comparisons export, verify and produce exactly the GND-derived tuples on the supported native runtime, the documented limits refuse unsafe expressions, and the owner accepts the phase and milestone records.

## 0. Binding rules

Keep the typed GND term semantics, bounded work, deterministic re-emission, ordinal identifiers, public disclosure defaults and existing witness replay boundary. Preserve unrelated bundles byte for byte. Apply all six project standing design rules in the [first phase spec](phase-SF1-spec.md).

## 1. Scope, sources and obligations

Baseline is main at `69abaffbe7aaf2166075d3619ca212974a84a484` (source version 0.7.2). The reporter used 0.6.8. Running the issue's YAML and JSON from scratch against current source gave the following results.

| Source and obligation | Evidence | Owner and gate |
|---|---|---|
| #417, minimal reproduction | `gnd validate model.orm.yaml` succeeded. `gnd export souffle model.orm.yaml base.pop.json --raw --out bundle --json` returned exit 2, unsupported, fragment-unsupported. Substitution of the plain variable comparison gave the same result. | SF1 exports both, SF2 checks exact native rows. |
| #417, expected operators | Six comparisons and four named Integer functions. These are proposed coverage, beyond the two reproduced forms. | SF1 operator and refusal matrix, SF2 execution parity. |
| src/gnd/export/souffle.py, admit and render_souffle | Nonaggregate scalar filters are refused. Removing that guard alone would silently drop them in emission. Integer columns carry tagged symbols. | SF1 safe lowering and compatibility tests. |
| src/gnd/skills/gnd-export/references/export-contract.md, standalone program | Verification re-emits exact bytes. Constraints are excluded and positive witness support is narrower than execution. | SF1 byte compatibility, SF2 verification, replay boundary and docs. |
| #417, two related refusals | Separate membership and guarded-disjunction checks exist in admit. The report suggests alternatives, with no settled policy. | SF1 preserves both defaults. Owner decides separately whether to expand scope. |
| .devtools/project.md and project-specific test and review rules | Planning alone grants no execution or panel authority. | Both phases run applicable guards and independent diff review. Close requires the project panel and owner gate. |

## 2. Proposed public behavior

Admit range-restricted nonaggregate derivation comparisons over Integer roles and integer literals with nested add, sub, neg and abs. Preserve GND operand order, comparison conjunction and mathematical integer ordering. Refuse expressions unless all intermediate values are provably representable in the pinned runtime. Keep count filters on their existing path. Preserve existing refusal reasons outside this change.

## 3. Dependencies and artifact homes

SF1 changes the exporter and tests. SF2 consumes SF1 through the public export, verify, run and witness interfaces. See dev/components for export.souffle_bundle, model.scalar_terms and semantics.extensions. Index review flagged 96 descriptions older than code, including the last two. Source inspection takes precedence. A separate index review is available. A model coverage census would measure a domain model, while this change concerns runtime export.

## 4. Phases and gates

1. **SF1 — Admit and render bounded Integer filters.** Ship test-first regression, term typing, bounds, emission and offline bundle verification. See [spec](phase-SF1-spec.md).
2. **SF2 — Demonstrate native parity and document limits.** On POSIX Soufflé 2.5, 64-bit, compare actual raw extensions to GND's independent derived extensions for the regression and SF1 matrix. Exercise downstream joins, reference inputs, empty outputs, redaction, tampered bundles and filtered witness refusal. Update the guide, contract and component descriptions. Record executable identity and results. A missing executable leaves native parity open.

## 5. Documentation and compatibility

SF1 owns grammar and refusal changes in the normative export contract. SF2 adds a runnable duration example to docs/runtimes/souffle.md and links the contract from the guide. Keep existing CLI syntax, manifest semantics, aggregate encodings and proof boundaries.

## 6. Risks and controls

Numeric order differs from token order. Test 2 versus 10 and negative numbers. Mathematical integers exceed machine integers. Bound every intermediate, including abs and neg at the signed minimum. Never rely on silent overflow or an executing native filter to detect it. New helper relations must remain deterministic and accounted for in output and work ceilings.

## 7. Outside the proposed milestone

No date or geospatial functions, general numeric coercions, aggregate redesign, new proof axioms, implicit constraint omission, release, or certification. Membership and a derivations-only mode remain separate decisions.

## 8. Execution and approval

Default auto=false. Select the maintained panel for plan review, then obtain owner approval of the plan and concrete phase spec before implementation. Each phase has focused checks, independent diff and refactoring reviews and a record. Close separately against reviewed bytes with the required panel and owner decision. Submit changes by topic PR. Merge and publication retain separate authority.

## 9. Verification story

SF1 uses default-lane public export and verification tests, affected consumers, the project structure guard list, affected-test selection and whole-repository Ruff. SF2 repeats the public compatibility tests and separately records the explicit native execution requested for the milestone gate. For the issue fixture, subtraction returns only item a, while end >= start returns a and b. Native skips cannot satisfy that gate. Closure records all discrepancies, artifact identities and outstanding related requests.

## 10. Decisions awaiting owner review

Approve or amend the bounded Integer scope and conservative refusal policy in SF1 D1–D2. Proposed ruling on the two related requests is to retain the existing behavior and document it. No release date, paid review or phase execution has been authorized.
