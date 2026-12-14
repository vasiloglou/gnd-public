# Phase 1 · Explain npm build identity and select installs

Delegated approval (auto=true), 2026-12-13 · Phase entry requires a fresh measured Codex prompt.

## 2. Provenance

This spec covers [plan r2](review-panel-npm-build-identity-plan.md) §§0–10,
SHA-256 `2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7`, on the
`c8223fcb` product baseline. The [SV1 close](../../review-panel-updater-semver/003-milestone-close.md)
reports the npm limitation behind [#430](https://github.com/vasiloglou/gnd-public/issues/430).
[PR #431](https://github.com/vasiloglou/gnd-public/pull/431) at `b5d35ff5`
proposes a fix. The [plan gate](../001-plan-gate.md) records both reviews
and the delegated decisions. No separate panel reviewed this spec.
The changes marked (r1) and (r2) implement the plan review dispositions.
The previous draft at `d503f307` and original N01–N14 remain in history.
No prior phase, approval or test result counts toward this phase.

**Feasibility check, 2026-12-13.** A temporary offline probe exercised both
modes for the 14 rows below with stubbed subprocesses and route selection.
On `c8223fcb`, all 14 apply calls included unwanted packages. The script
at `b5d35ff5` matched the proposed status, npm calls and exit for all
28 invocations. This establishes that the proposed behavior is feasible.
The phase still needs committed regressions on its approved revision.

## 3. Obligations

| Source | Obligation | Discharge |
|---|---|---|
| Plan §§0–2, §4 C1 and issue inspection request | Preserve all three observations and identify missing evidence | §§4, 6 and 8 DIRECT |
| Plan §4 C2 and issue apply request | Select packages individually, check again and retain the result | §§6–8 DIRECT |
| Plan §4 C3, §6 risks 1–2 and SV1 D1 | Exact builds, different releases and local disagreement | §8 DIRECT, N01–N09 and N11–N14 |
| Plan §§3–5 C4 and §6 risk 3 | Protect routing, preflight, docs and packaged paths | §§6 and 8 DIRECT, COMPAT, GUARDS, INDEX |
| Plan §§6–9 C5 and project gate rules | Record actual gates, review and measurement | §§8 and 11 AFFECTED, GUARDS, LINT, TOUCHED, INDEX |
| Plan §10 D1–D3 and gate 001 | Decisions on status, mutation, exit and evidence | §§7 and 11 |
| Plan §§2, 4 and gate 001 dispositions 2–3 | Missing local evidence and interrupted updates | §§6 and 8 DIRECT, N15–N17 |

> An advertised version without build metadata cannot establish
> artifact identity. Repeating an install cannot guarantee that evidence.

The plan's §9 verification obligation is as follows.

> Prove the observed versions, npm calls and exits offline, then
> verify the packaged entry point, affected consumers, structure guards, index
> and lint.

## 4. Standing rules

1. **Totality.** Use `_normalized_version` for banners. A missing token
   yields a mismatch (N13). Keep existing JSON readers and error paths.
2. **Algorithm cost.** Bound the extra comparison by the lengths of the
   observed strings. Test a 64 KiB legal build suffix with a five-second
   timeout on an isolated, stubbed snapshot, including a last-byte change.
3. **Validation order.** Resolve source and check support before updating.
   Keep native digest verification ahead of every mutation. Preserve the
   zero-call refusal tests.
4. **One policy walk.** Classify versions once per supported entry in
   `_snapshot`. Reuse that result for the report and the npm list. N05
   prevents a Kimi-only fix. N10 separates route health from version identity.
5. **One prose home.** Update §1 of the maintenance guide. Keep the legacy
   skill's existing link and avoid duplicate instructions.
6. **Measurement.** Compare exact observed JSON values, command order and
   exits with the offline cases. A simulated install success alone proves
   nothing about the next snapshot (N12).

## 5. Goal

For all 17 cases, inspection exits 0 without mutation. Apply uses
the exact npm argument lists and exits 0 or 1 as specified in the answer
key. Existing unsupported-source and installer refusals stay effective.
Each of the seven selected checks must exit 0. LINT measures an exact
baseline match while preserving Ruff's own exit 1.

## 6. Design

| Capability | Component searches | Decision |
|---|---|---|
| Read and compare versions | `npm version`, `latest version` | Reuse `skills.harness_update` readers and adapt its snapshot. |
| Select a batch of upgrades | `update harnesses`, `apply mode` | Adapt the same component's `_apply`. |
| Report inspection and verification | `check mode`, `post update verification` | Reuse `_report` and adapt `main`. |

The index identifies a standalone script. The tests load it by path.
Use the existing [updater](../../../../src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py)
(about 45–85 changed lines). Preserve these signatures.

```python
_snapshot(npm: str, npm_root: Path, inventory: dict[str, str]) -> dict[str, dict[str, Any]]
_apply(npm: str, before: dict[str, dict[str, Any]], *, expected_installer_sha256: str | None = None) -> None
_report(mode: str, before: dict[str, Any], after: dict[str, Any]) -> dict[str, Any]
main(argv: Sequence[str] | None = None) -> int
```

**Observation.** Keep the inventory string, raw banner and advertised value
intact. Compare the normalized banner and the other two strings exactly.
Apply the [plan §2 table](review-panel-npm-build-identity-plan.md#2-proposed-behavior)
in order. Only npm can be `build-unverified`. Require a nonempty build and
the complete release including any pre-release before the build separator.
Explicit metadata on both sides always participates in exact comparison.
Native entries remain `current` or `mismatch`. For Qwen also require an
active route for the boolean `current`. Keep `version_status` independent.

(r1, r2) If only inventory reports a build and the banner omits the suffix
or has no token, explain why the executable cannot confirm that local build.
Keep the package eligible for one repair per invocation. Unchanged inputs
will trigger a repeat on each apply. In the guide, advise stopping automated
retries and comparing the resolved executable's banner with inventory.
No persistent skip list.

Proposed npm entry fragment for N01, omitting unchanged command and path fields.

```json
{
  "source": "npm",
  "installed": "1.2.3-rc.1+build.5",
  "command_version": "kimi 1.2.3-rc.1+build.5",
  "latest": "1.2.3-rc.1",
  "version_status": "build-unverified",
  "current": false,
  "reason": "npm advertises this release without build metadata, so the exact installed build cannot be verified"
}
```

**Action.** Check reports the same snapshot twice and performs no update.
Apply omits only npm entries classified `current` or `build-unverified`
from its npm transaction. Keep the existing roster order and one
`npm install -g` call if any packages remain. Preserve the pinned native
installer and Qwen selection even if there is no npm call. Re-read inventory,
commands, advertisements and route state, then recheck supported sources.

**Result.** Retain schema version 1, mode, before, after and all_current.
The latter is the conjunction of final per-entry current flags. Include
`reason` for unverified builds. When a complete supported apply snapshot
still fails verification, keep both snapshots and add a top-level `error`
naming each unresolved reviewer and the cause. Avoid claiming a package is
older when identity alone is unknown. Preserve the existing exit 1 error
envelope for a failed preflight or command without a complete result.

(r2) A successful inspection of `build-unverified` exits 0 with `current`
false. Apply exits 1 if any final flag is false, including that status.
If a mutation was attempted but a command or final read fails, preserve the
underlying cause and warn of possible partial changes. Recommend a new
`--check`. Keep only `schema_version` and `error` in that error envelope.
Stop at the first failed operation and leave later mutations unattempted.
Do not attach this warning to preflight refusals. Exercise failure at the
npm, native and route steps and at final observation. A complete but
noncurrent result still includes both snapshots.

**Other paths.** Extend [the existing tests](../../../../tests/test_update_review_harnesses.py)
by about 160–260 lines using the updater fixture, isolated paths and
subprocess spies. Update [the guide](../../../../tools/review-panel-maintenance.md)
by about 12–22 lines and [the catalog](../../../../dev/components/COMPONENTS.md)
by about 2–5 lines in the same change. Regenerate the [symbol inventory](../../../../dev/components/modules/skills.md)
with `uv run python scripts/components_index.py write` and inspect the diff.
Check the packaged script path in
`tests/fixtures/skill_migration/package.json`, `tests/test_packaged_skills.py`
and `tests/test_rf7_structure.py`. No inventory or installer digest change
is expected.

## 7. Decisions

Delegated approval of D1–D3 on 2026-12-13 under the [owner intake](auto-intake.md)
and gate 001. This ruling applies only to phase 1.

| ID | Approved decision | Cost of the alternative |
|---|---|---|
| D1 | Expose `version_status` and explain missing build evidence. Keep `current` false. | Treating release equality as exact can mark the wrong build current. A generic mismatch gives no diagnosis. |
| D2 | Check exits 0 on a successful read. Skip exact and unverified npm entries. A final unverified entry gives apply exit 1. Only a fully current result gives apply exit 0. | Retrying every package can reinstall identical bytes. Returning 0 despite an unresolved build hides failure from automation. Stopping early leaves peers stale. |
| D3 | Approve the separate inputs and answer key first. Reuse #431 where it satisfies them after the gate. | Approving only the existing draft diff leaves empty batches, route-only changes and changing advertisements untested by its five added cases. |

## 8. Tests and verification

Use [the fixture instructions](phase-1-cases/README.md) and
[answer key](phase-1-cases/expected.json). Implement these cases in
`tests/test_update_review_harnesses.py` without a runtime dependency on the
planning folder. Invoke `main` independently for both modes. Parse stdout as
one JSON object. For completed inspections and verifications assert the
complete observed strings and both snapshots. Assert one inventory read on
check and two on apply unless a command aborts before reinspection.
For each answer row,
`check` and `current` describe the target at inspection, `npm` lists each
apply call's arguments after `npm install -g`, and `after`, `all_current`
and `exit` describe the final target status, aggregate and apply exit.
N16 and N17 omit both final fields. The key's `reason`, `error_stage`
and `warning` values describe semantic assertions on the text.
They introduce no additional machine codes or new CLI fields.
Check the explanatory text and the error's reviewer and cause where applicable.

| Cases | Distinguishing observation | Check exit | Apply exit |
|---|---|---|---|
| N01, N02 | Only the registry build disappears vs. three exact strings. No npm call in either case. | 0 | 1, 0 |
| N03, N04, N06 | Different explicit build, newer patch, case-only build difference. Each installs the target once. | 0 | 0 |
| N05 | Gemini has an unconfirmed build. Only Codex updates and becomes current. | 0 | 1 |
| N07, N08, N13, N14 | Conflicting banner, banner-only build, missing token or registry-only build. Each triggers installation. | 0 | 0 |
| N09 | Pre-release to final with another eligible package. Both in one call. | 0 | 0 |
| N10 | Qwen needs only a route change. Assert no npm call and a current final route. | 0 | 0 |
| N11, N12 | Registry starts confirming a skipped build vs. an ineffective successful install. | 0 | 0, 1 |
| N15 | Only inventory has a build. One attempted repair changes nothing. Report the missing local confirmation. | 0 | 1 |
| N16 | The first of two packages changes before npm fails. Warn and make no further mutation or final read. | 0 | 1 |
| N17 | Pinned native Kimi fails after Codex updates. Preserve the warning, skip route selection and omit the final read. | 0 | 1 |

For DIRECT, also inject a route failure and a failed inventory refresh after
successful npm execution. Each exits 1 with the same warning and no invented
snapshot. Assert no warning on the preflight refusal control. An unsuccessful
inspection exits 1 without any attempted update.

Retain the native and npm snapshot matrix, unsupported-source refusal, pinned
installer and Qwen tests. Add native Kimi with matching local build and
suffix-free endpoint as a mismatch control. Keep the cost test in §4.
Each pytest case should pass. Before adopting any candidate, demonstrate
the failing behaviors against unchanged product code with the new tests.

Run DIRECT, COMPAT, AFFECTED, GUARDS, INDEX, LINT and TOUCHED in this order. Keep the
default pytest exclusions. Record commands, exits, verbatim summaries,
deselections, evidence paths and SHA-256s. Resolve strict index findings on
the changed component. (r1, r2) The [owner's exact exception](auto-intake.md)
supersedes the old demand that repository Ruff itself exit 0. Also capture
`uv run ruff check --output-format concise` on the same tested commit to
`evidence/phase-1/ruff-concise.txt` and repeat at close under
`evidence/close/`. Record the real Ruff exits, hash each retained file,
run `cmp` on each against the pinned input and record that exit separately.
An exact match and a clean TOUCHED run are mandatory.

```sh
uv run pytest -q tests/test_update_review_harnesses.py --tb=short
uv run pytest -q tests/test_skill_migration.py::test_packaged_legacy_names_paths_and_plugin_roots --tb=short
uv run python scripts/test_affected.py
uv run pytest -q tests/test_rf5_commands.py tests/test_rf5_review_regressions.py tests/test_rf6_query_policy.py tests/test_rf7_structure.py tests/test_rf8_structure.py tests/test_rf9_repairs.py tests/test_rof4_accept_identities.py tests/test_disclosure_mode.py tests/test_disclosure_docs.py tests/test_packaged_skills.py tests/test_conformance_payload.py tests/test_development_scaffold.py tests/test_install.py tests/test_doctor_uninstall.py tests/test_verification_fixes.py tests/test_inventory_pin_home.py --tb=short
uv run python scripts/components_index.py changed --base main --strict
bash -c 'base=.gnd-planning/milestones/review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt; echo "9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987  $base" | shasum -a 256 -c - || exit 1; uv run ruff check; rc=$?; echo "Repository Ruff exit $rc"; test "$rc" = 1 || exit 1; uv run ruff check --output-format concise | cmp - "$base"; test "${PIPESTATUS[*]}" = "1 0"'
uv run ruff check src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py tests/test_update_review_harnesses.py
```

```text
dvt-verification {"driver":"codex","slow":{"command":"uv run pytest -q -m \"evidence or census\"","trigger":"Only when separately selected by the owner","reason":"Offline updater checks cover this change. Historical replay and exhaustive inventory are separate."}}
```

## 9. Out of scope

No live npm operations, investigation of vendor publishing practices, banner
grammar overhaul, version ordering, native installer changes, panel upgrades
or release work.

## 10. Size

After the two plan rounds, estimate 45–85 source lines, 160–260 test lines
and 14–27 guide and catalog lines relative to main, including reused changes.
Measure the final diff at record time.

## 11. Approval instrument

The approved instrument is the [input corpus](phase-1-cases/inputs.json)
and separate answer key. Record failing regressions against the unchanged
updater before applying the product fix. Carry over compatible #431 changes
once. Preserve the earlier commit IDs with the red and green evidence.

(r2) Keep the [actual readiness result](../evidence/phase-1/readiness.json)
and the phase-only exception. From the project root with DVT_ROOT set to
the installed DVTM 0.2.14 plugin, the inspection and manual replacement are
the following commands. Retain their exits and run the latter on every
staged change before commit.

```sh
"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/install.py" --phase-readiness --root . --target main
"$DVT_ROOT/bin/dvt-python" "$DVT_ROOT/skills/commit-checks/scripts/check.py" --staged
```

Arm private usage capture and verify a fresh driver turn before editing
implementation files. Require the matching successful completed-turn check
before recording the phase. Retain a Claude Code diff review including a
legal input beyond these examples and a separate refactoring assessment.
The owner allows two rounds at most, 600 seconds per reviewer. No separate
spec review, extra helper or live upgrade is selected.
