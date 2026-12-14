# PR 434 · Phase 1 repair scope

## Decision on 2026-12-13

The owner asked to fix the outstanding review findings on #434 using
DVTM, including the colored build suffix, and to leave the PR unmerged.
This is a repair of the existing phase at `ccbbc2d4f68703bc4c259042653f31869b13fb38`.
Under the [milestone 18 delegation](auto-intake.md) I approve the following
additional examples for the [phase spec](phase-1-spec.md) and its
[original ruling](phase-1-ruling.md). The prior 17 answers remain binding.
The earlier records describe their original revisions.

The [posted review and dispositions](https://github.com/vasiloglou/gnd-public/pull/434#issuecomment-7687285618)
are the repair inputs. The reviewer text has SHA-256
`e1c8ec1579a76c690f3b4e263f8deb6603bf29796480111f351aae9b59ed9857`.
Its ledger has SHA-256
`691dcdff0cb58d7de1df779be9616c36bf22457a1d493e8ea14fd311676ac340`.
The spec digest remains
`9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76`.

## Additional offline cases

The notation `ESC` represents the escape character. Each comparison
retains the exact original executable banner. Assume the remaining
packages and route are current unless stated otherwise.

| Case | Input | Required observation |
|---|---|---|
| R1, blocking | Inventory and registry `1.2.3`, banner `kimi 1.2.3ESC[36m+build.5ESC[0m` | Mismatch, one Kimi repair, exit 1 if unchanged. |
| R1, explicit | All report `1.2.3+build.5` except that the banner has a colored additional `.7` | Same mismatch and action as above. |
| R1, omitted | Matching local build with styling inside the version and a registry omitting only the build | Build unverified, no install, exit 1 if still unresolved. |
| R1, exact | Entire version or parts of an identical token styled with SGR | Current, no install, exit 0. Ambiguous control sequences cannot confirm a prefix. |
| F1, hardening | `gemini-1.0.0`, `kimi_1.2.3` and other delimited tool names | Agree with the exact inventory and registry, no install, exit 0. Keep malformed tokens and unsupported joins from confirming a version. Explain an unreadable banner. |
| F3, completeness | Inventory `1.0.0+b1`, banner `codex 1.1.0`, registry `1.1.0` | Report the different release and the missing local build confirmation. Keep normal repair eligibility. |
| R2, hardening | Inactive Qwen route after npm, unrelated settings string containing an escaped unpaired surrogate | Preserve values safely on successful rewrite. On a serialization failure, keep the original file, remove temporary files, return structured error and exit 1 with the partial-change warning. |

F2 remains rejected. An attempted route change can warn conservatively.
No change to signal handling, release ordering, native pinning or source
ownership is requested. The existing version reader and Qwen settings
writer in `skills.harness_update` own these decisions. No new dependency
or installer is needed.

## Controls

Demonstrate the regressions against the original updater, then rerun
the [seven approved commands](review-panel-npm-build-identity-plan.md#9-verification-and-close)
and the release plugin's component check against the reviewed head.
Use the previously approved manual staged checks and exact Ruff baseline.
Keep the original reviews and identify the repaired revision separately.
Two of the three independent PR observations concerned completeness.
Apply the DVTM convergence rule and proceed with executable checks. No
additional paid review or posting is authorized by this repair.
