# Preserve complete versions in the review-panel updater

Draft, 2026-12-10. Plan review has not run because the owner has not selected a panel. The plan and [phase SV1](phase-SV1-spec.md) await owner approval. No implementation is authorized.

The goal of [milestone 17](https://github.com/vasiloglou/gnd-public/milestone/17) is to make the updater recognize the same release identifier across its supported inputs. Completion requires SV1's offline regression evidence, its reviewed phase record, and a separate milestone close review and record.

## 0. Binding rules

Use one token grammar for native endpoint validation and command output extraction. Preserve source-specific input handling and exact installed-version equality. Apply the six project design rules as mapped in SV1.

## 1. Scope, evidence and authority

The owner requested planning for [issue 427](https://github.com/vasiloglou/gnd-public/issues/427). Baseline inspection at main commit 69abaffb confirms that the two matchers allow a single suffix and npm preserves the full string. The issue reports the defect at v0.7.2 as well. There is no assigned upstream phase or release date.

## 2. Proposed behavior

A pre-release and build identifier may occur together. Preserve the complete token, including case and separators. A check for the exact installed build continues to distinguish different metadata even though metadata does not change SemVer precedence.

## 3. Dependencies and artifact homes

The source is src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py. Tests belong in tests/test_update_review_harnesses.py. Existing test fixtures can substitute command, npm and HTTPS responses. No new service, dependency or installer is required.

## 4. Obligations and phase ownership

| Source and section | SV1 criterion |
|---|---|
| Issue 427, Kimi endpoint and command parsing | C1. Both readers preserve all four legal suffix combinations. |
| Updater, _npm_latest and _snapshot | C2. Native and npm snapshots report identical builds current and different builds noncurrent. |
| Updater, existing rejection and command tests | C3. Bad endpoint responses still fail and supported vendor banners still parse. |
| CONTRIBUTING.md, numbered work and affected checks | C4. Record focused and affected results, lint, structure guards, independent diff and refactoring review. |

SV1 is the only implementation phase. No inherited residual is required for its inputs.

## 5. Documentation and compatibility

SV1 owns any correction to existing updater guidance if its description of version matching becomes inaccurate. Preserve command options, status fields, ownership checks and installer protections.

## 6. Risks and controls

Endpoint values must match in full. Banners may surround the token with text. Exercise both boundaries separately and assert complete reported strings so a truncated prefix cannot satisfy the test.

## 7. Out of scope

Version sorting, a general SemVer validation overhaul, reviewer upgrades, live registry checks, certification and release publication are outside this fix.

## 8. Approval and reviews

Default auto=false. Select the maintained panel for plan review under the repository's plan-review bar, record its reviewed bytes and obtain the owner's plan and spec rulings before implementation. Phase review, refactoring review and milestone close follow the project protocol. Merge remains a separate owner decision.

## 9. Verification and closure

SV1 owns C1–C4. Run the [spec's tests](phase-SV1-spec.md#8-tests), record actual command results and review dispositions, then reconcile every criterion against the phase record at close. No runtime tests were run for this planning change.

## 10. Owner decision

D1 is proposed. Retain exact installed-build comparison and limit changes to preserving the complete version. Choosing SemVer precedence for current status would change existing semantics and requires separate scope.
