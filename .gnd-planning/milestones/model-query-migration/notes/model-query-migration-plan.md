# Model query migration

Draft for owner review, 2026-11-28. The plan review has not run because no panel was selected for these new milestones.

Route eligible remaining domain, raw and intermediate-representation reads through their query owners. Account for every live exemption and retain a behavioral pin for each migrated caller.

## 0. Binding design rules

Preserve resolver variants, strict and optional lookup, ordering, duplicates and snapshot ownership. Maintain exact multiplicities and zero layer allowances. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md) to each phase.

## 1. Scope, sources and authority

[#305](https://github.com/vasiloglou/gnd-public/issues/305) carry forward the [refactoring close](../../refactoring-followups/012-milestone-close.md) and [plan amendments](../../refactoring-followups/notes/refactoring-followups-plan.md#delegated-close-amendment--r4-2026-11-25). [F3](../../refactoring-followups/005-phase-F3.md) migrated 13 occurrences. Its historical 285 rows and 349 occurrences have since changed. The effective policy at 28ff001d contains 287 rows and 351 occurrences. The owner requested planning on November 28. Plan and phase decisions below are proposed.

## 2. Proposed contract

Use ModelIndex for detached snapshot operations and model_queries for compatible pure selectors. A raw declaration or IR field accessor needs evidence that it preserves its caller’s original semantics.

## 3. Dependencies and homes

MQ1 freezes the effective inventory and pins consumers. MQ2 migrates only qualified groups using those pins. The evidence milestone has scheduling priority and supplies no required API.

## 4. Phase obligations and exit criteria

| Phase | Obligation and source | Deliverable and gate |
|---|---|---|
| MQ1 | #305, F3 and the effective RF6 query policy | Match every row and occurrence to the live scan. Group by representation and characterize the raw verbalization group, including strict and optional lookup. Confirm the existing two-parent and committed-annotation regression. |
| MQ2 | F3 residual, RF6 exact exceptions | Work through the inventory by consumer. Add a before/after pin at each lookup before changing it. Remove exactly the migrated occurrences and their reasons. Document each irreducible row, its semantic difference and owner decision. |

First draft spec: [MQ1](phase-MQ1-spec.md).

## 5. Documentation and compatibility

MQ2 updates the effective query policy and component descriptions with the migrations. Keep predecessor inventories and public imports intact.

## 6. Risks and controls

Two expressions can have identical text and different resolver, object-identity or error semantics. Use caller-level parity and the exact scanner, including dynamic lookup coverage.

## 7. Outside scope

Broad access waivers, changes to public model semantics and retirement of compatibility aliases.

## 8. Execution and review

After instrument selection, record the project plan review and owner gate against the reviewed revision. Each phase needs a spec gate, focused tests, independent diff review, refactoring review and phase record. Use the project guard selection and whole-repository Ruff for code changes. At close, reconcile each issue with the phase evidence and record review and owner disposition separately. A remaining criterion keeps its issue open.

## 9. Verification and closure

MQ1 records the effective policy versus AST scan and the raw-rendering controls. MQ2 records original and final row and occurrence counts, consumer equivalence, cold imports for moved lookups, layer checks and the damage controls. Close only when every original and intervening row has a disposition.

## 10. Decisions for the owner

Approve the inventory and representative pins for MQ1. Approve any retained direct access individually with its reason and follow-up trigger. Never infer equivalence from a lower count.
