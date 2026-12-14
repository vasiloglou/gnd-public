# Report unverified npm builds in the review-panel updater

Draft r1, 2026-12-13 · Plan review has not run because the owner has not selected a panel. The plan and [phase 1 spec](phase-1-spec.md) await separate rulings.

[Milestone 18](https://github.com/vasiloglou/gnd-public/milestone/18) tracks
[issue #430](https://github.com/vasiloglou/gnd-public/issues/430). A maintainer
should be able to see why the installed build cannot be confirmed, avoid a
pointless reinstall, and still update other packages. Completion requires
one recorded implementation phase satisfying C1–C5 and a separate reviewed
close with an owner ruling.

## 0. Binding rules

Compare the complete version, including case, pre-release and build identifiers.
Use the existing readers and one classification for inspection and installation.
Preserve executable ownership checks, native installer verification before
mutation and independent Qwen route selection. The [six project rules](../../../../.claude/skills/process-phase/references/project.md)
apply as detailed in the spec.

## 1. Scope, evidence and authority

- **Observed on main at `c8223fcb`.** The [updater](../../../../src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py)
  checks exact equality in `_snapshot`. The npm list in `_apply` includes every
  supported npm package. After an unsuccessful verification, `main` discards
  both snapshots and describes the harness as below the latest release.
- **Inherited from [#427](https://github.com/vasiloglou/gnd-public/issues/427) and [#429](https://github.com/vasiloglou/gnd-public/pull/429).**
  [SV1's decision](../../review-panel-updater-semver/001-plan-and-SV1-gate.md)
  and [phase record](../../review-panel-updater-semver/002-phase-SV1.md) preserve
  the complete token. The [close record, item 1](../../review-panel-updater-semver/003-milestone-close.md)
  identifies the remaining gap. In the [npm 11.12.1 loopback run](../../review-panel-updater-semver/notes/close-checks/npm-output.txt),
  npm advertised `1.2.3-rc.1` and installed `1.2.3-rc.1+build.5`. The
  experiment did not measure the executable banner or prove why a particular
  vendor's registry omitted a suffix.
- **Proposed in [draft PR #431](https://github.com/vasiloglou/gnd-public/pull/431) at `b5d35ff5`.**
  Its three changed files and five cases are candidates for reuse after approval.
  Check the then-current diff once against this phase. Do not launch a competing
  fix or count the PR's reported test runs as phase evidence.
- [Project history](../../../PROJECT.md) and the [open-question register](../../../open-questions.md)
  assign no other dependency. A model experiment census cannot establish CLI
  output, process exits or npm invocation counts.

## 2. Proposed behavior

| Observation on a supported npm installation | Version status | Include this package in the install? |
|---|---|---|
| Inventory, normalized banner and registry agree exactly | `current` | No |
| Inventory and normalized banner agree on a build, and the registry reports exactly that release without its build suffix | `build-unverified` | No |
| Any other disagreement, including two explicit builds or a different release | `mismatch` | Yes |

A successful `--check` exits 0 and displays the three observations. For the
middle row it explains what the registry omitted and leaves `current` false.
`--apply` batches the remaining packages once, then checks every harness again.
A supported but unresolved result retains both snapshots, identifies the
affected harness and exits 1. A fully current result exits 0. The fresh
observation decides the exit, even when no npm installation was necessary.

## 3. Dependencies and artifact homes

Phase 1 has no predecessor. Adapt the standalone
[`skills.harness_update` component](../../../../dev/components/COMPONENTS.md#skillsharness_update)
and its [offline tests](../../../../tests/test_update_review_harnesses.py).
The catalog and source agree on the script and its role. The repository's
advisory policy admits planning without a verified ownership snapshot.
No new dependency, registry, credential or installed reviewer is needed for
the product tests. See [the draft cases](phase-1-cases/README.md).

## 4. Phase 1 obligations

| Criterion | Source and boundary | Required evidence |
|---|---|---|
| C1 | #430, inspection and SV1 close item 1 | Check JSON retains inventory, raw banner, registry, status and reason. No mutating call. |
| C2 | #430, apply decision and exit | Exact ordered package arguments and call count, including zero. A mixed run updates its eligible peer. Recheck, report and exit agree. |
| C3 | #430, four offline classes and SV1 D1 | Distinguish omission, equal builds, different explicit builds and newer releases. Include disagreeing local evidence and a case-only difference. |
| C4 | Maintenance guide §1 and the legacy skill entry point | Preserve native preflight and routing. Update the guide and component description. Check packaged paths. |
| C5 | CONTRIBUTING, affected checks and project review rules | Retain baseline and final results, independent review, refactoring decision and the phase record. |

**Residual.** An advertised version without build metadata cannot establish
artifact identity. Repeating an install cannot guarantee that evidence.

## 5. Documentation and compatibility

Phase 1 owns [the maintenance guide, §1](../../../../tools/review-panel-maintenance.md#1-check-and-update-the-harness-set)
as the single operator reference. The legacy skill already points there.
Keep the script path, flags, existing JSON fields and source protections.
No packaging, graphics or discovery changes are planned.

## 6. Risks and controls

1. A shared prefix can hide a different pre-release or explicit build. Check
   the whole token and compare each observation independently.
2. A global skip can suppress a real update. Assert package arguments and the
   second inventory read in mixed and empty transactions.
3. A matching Qwen version can have an inactive route. Exercise route selection
   with no npm installation. Keep native Kimi outside the npm exception.
4. The prior milestone's lint waiver does not transfer. The baseline still
   reports 116 Ruff diagnostics. Resolve a nonzero gate before claiming success.

## 7. Out of scope

No SemVer sorting or general grammar redesign, tarball downloads, live upgrades,
reviewer model changes, certification, release or alteration of #431 during planning.

## 8. Execution and approvals

Use `auto=false`. The maintained Full panel needs explicit selection for plan
and close, with at least four valid reviewers each, a current panel result and
a separate owner ruling. Use the project convergence rules and a proposed
maximum of two rounds per artifact. Bind each ruling to the reviewed path and
digest. A separate spec review is the owner's choice.

Before implementation, resolve the missing commit hook by installation or
an explicit phase exception and obtain the spec ruling. Require phase admission,
private driver capture and the live entry check. Verify the completed run before
recording the phase. Retain independent diff review in another tool and a
refactoring disposition. Preserve private logs outside Git. No phase, panel,
merge or publication is authorized by this plan.

## 9. Verification and close

**Phase 1.** Prove the observed versions, npm calls and exits offline, then
verify the packaged entry point, affected consumers, structure guards, index
and lint.

The [verification ledger](phase-1-spec.md#8-tests-and-verification) names the
commands. At close rerun the selection on the recorded result, retain actual
outputs and digests, reconcile C1–C5 and answer each question below with
evidence or an explicitly owned disposition. Use a separate close review and
numbered close record. Excluded lanes supply no evidence.

```text
dvt-close {"phases":["phase-1"],"questions":["How does inspection identify an unverified npm build?","Which packages are installed and how does verification determine the exit?","What evidence covers the behavior proposed in PR #431?"],"requirements":{"DIRECT":"uv run pytest -q tests/test_update_review_harnesses.py --tb=short","COMPAT":"uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short","AFFECTED":"uv run python scripts/test_affected.py","GUARDS":"uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short","INDEX":"uv run python scripts/components_index.py changed --base main --strict","LINT":"uv run ruff check"},"slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only when separately selected by the owner","reason":"Offline updater checks cover this change. Historical replay and exhaustive inventory are separate."}}
```

## 10. Open owner decisions

| ID | Question | Proposal |
|---|---|---|
| D1 | How does inspection identify an unverified npm build? | Use the three-way status in §2 and keep exact equality for confirmation. |
| D2 | Which packages are installed and how does verification determine the exit? | Skip exact and unverified npm versions, continue eligible work and fail unresolved verification with the full report. |
| D3 | What evidence covers the behavior proposed in PR #431? | Use the phase 1 case corpus as the approval instrument and verify the candidate against the approved cases on the implementation branch. |
