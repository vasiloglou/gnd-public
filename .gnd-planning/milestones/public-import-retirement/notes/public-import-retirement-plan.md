# Public import retirement

The light panel examined the November 28 proposal. The delegated amendment below governs execution.

Decide which historical imports may be retired in a named release and migrate their actual patch sites. Closure requires explicit release-owner dispositions and evidence for every selected change.

## 0. Binding design rules

RF-D5 and the published migration guidance govern timing. Keep distinct validation wrappers and defining homes identifiable. Measure static and dynamic consumption separately. Apply the [project rules](../../../../.codex/skills/process-phase/references/project.md) to each phase.

## 1. Scope, sources and authority

[#297](https://github.com/vasiloglou/gnd-public/issues/297) carry forward the [refactoring close](../../refactoring-followups/012-milestone-close.md) and [plan amendments](../../refactoring-followups/notes/refactoring-followups-plan.md#delegated-close-amendment--r4-2026-11-25). [F7](../../refactoring-followups/009-phase-F7.md) recorded 1,373 historical rows representing 1,252 spellings. The [migration notice](../../../../docs/refactoring-import-migration.md) promises retention through the first public release carrying it. The owner requested planning on November 28. Plan and phase decisions below are proposed.

## 2. Proposed contract

RI1 produces a release decision packet. RI2 applies only an explicitly selected set at the separate retirement gate and verifies retained and removed imports through public lookup paths.

## 3. Dependencies and homes

Refresh RI1 after the query migrations settle. RI2 needs the exact release that carried the notice, a subsequent public API release review, and a named removal set and target release from the release owner. At 28ff001d the notice appears under Unreleased.

## 4. Phase obligations and exit criteria

| Phase | Obligation and source | Deliverable and gate |
|---|---|---|
| RI1 | RF-D5, F7 migration guide and TSV | Reconcile historical rows to distinct live names, consumers, defining homes, wrappers, prior retirements and real patch targets. Record traceable evidence of release timing or mark the trigger pending. |
| RI2 | #297 and F7’s later release-owner gate | Move affected imports and tests, retire only the approved names, and list each replacement and release. Exercise old/new imports, retained wrappers and actual patch lookups. With no approved retirement disposition, keep the issue open. |

First draft spec: [RI1](phase-RI1-spec.md).

## 5. Documentation and compatibility

RI2 owns the consumer migration table, guide and release notes. Keep the original F7 audit and its historical evidence reproducible.

## 6. Risks and controls

Static absence cannot prove absence of external callers. Distinguish unknown third-party use, actual runtime lookup, and a defining home that happens to appear in the historical inventory.

## 7. Outside scope

Creating or publishing a release, choosing a removal date in planning, and bulk deletion based on age.

## 8. Execution and review

After instrument selection, record the project plan review and owner gate against the reviewed revision. Each phase needs a spec gate, focused tests, independent diff review, refactoring review and phase record. Use the project guard selection and whole-repository Ruff for code changes. At close, reconcile each issue with the phase evidence and record review and owner disposition separately. A remaining criterion keeps its issue open.

## 9. Verification and closure

RI1 records counts, current targets, first-party uses, patch observations and public notice provenance. RI2 records per-name import results, compatibility tests and strict site build with the rendered TSV checked against source. Close with the selected release and owner decision.

## 10. Decisions for the owner

RI1 proposes a complete audit with no presumption of eligibility. The release owner selects a later release and removals or records a retention decision. A pending release event blocks removals.

## November 28 delegated amendment

RI1 starts from MQ2 close commit 1600d522. Its evidence must identify each historical move, canonical target, retained alias, current defining home, rule-specific wrapper, prior retirement, first-party import and patch observation. External uses remain unknown. Compare the live audit to F7 and verify both an effective patch and a patch of the wrong namespace. The older package-source and metadata checks already have 16 failing nodes in the MQ predecessor comparison. Run the complete specified suite and compare failures against those exact inherited nodes. Any new failure, lost live binding, changed wrapper rule or unexpected canonical target blocks the audit. Preserve the old source expectations.

An Unreleased notice, a tag alone or a later version number leaves RI2 pending. Require a public notice-bearing release with tagged guide contents and check that it retained the aliases. Then require a strictly later public API release selected by the release owner with per-name decisions. Refresh RI1 on that revision. Record both release identifiers, revisions and evidence. RI2 owns edits to the notice, migration guide, TSV and release notes. Retained aliases, defining homes, wrappers, prior retirements and any approved removals must have their own verified outcomes, including consumer and patch effects.
