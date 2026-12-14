# Phase 1 spec ruling · 2026-12-13

Delegated approval (auto=true) for milestone 18, phase 1 only. The owner
selected auto delegation, full plan and close panels and one independent
Claude Code phase reviewer. The scope is recorded in the intake. The
delegate approves D1–D3 as resolved in gate 001 and the corpus-first
instrument below. No independent opinion is claimed for this spec.

| Binding at the ruling | SHA-256 |
|---|---|
| [001-plan-gate.md](../001-plan-gate.md) | `3818ecfd289ee1d61b330ad4a3ba8c244afbf4d7ac032624755c3fe3a09166d8` |
| [review-panel-npm-build-identity-plan.md](review-panel-npm-build-identity-plan.md) | `2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7` |
| [auto-intake.md](auto-intake.md) | `acb78402d6273ffe17c45a7bf330e999304fa610c587678f37a5299393ab9782` |
| [phase-1-spec.md](phase-1-spec.md) | `9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76` |
| [README.md](phase-1-cases/README.md) | `a9b679c8df0074f80c4b23cf4ce5cd0799dd939d69cce5a377d0ec483bbd8d2e` |
| [inputs.json](phase-1-cases/inputs.json) | `d80097410337a050abb81592d185a961bcc1711059755ddeddc5b4c2e633529e` |
| [expected.json](phase-1-cases/expected.json) | `8d701cf3eab1351e441d66371f9ac6988a512bafa8515259a1ec2d482c359d41` |
| [readiness.json](../evidence/phase-1/readiness.json) | `5942840cd76f851e903d39a57714cfa15e2b9f578dd711c928d7e72738560bd4` |

## Implementability

The first 14 inputs and expected results are unchanged as JSON from
`d503f307`. The remaining cases have separate controls. N15 exercises a
persisting inventory-only build, N16 fails the npm transaction after a
simulated change and N17 fails the verified native step after npm succeeds.
Local probes of the unmodified candidate confirmed all three paths are
reachable. The warnings and missing-local-evidence reason require new
regressions. A successful check of an unverified build exits 0. An apply
with any final current flag false exits 1. The old script and candidate
remain distinct from the phase deliverable.

The seven commands match plan §9. Record the repository lint failure
verbatim and require the pinned comparison and targeted lint to exit 0.
The manual staged check replaces the missing hook for this phase only.
The readiness inspector found no configured reachability gate on main.

## Execution boundary

Use branch `codex/issue-430-milestone` and retain the changes in draft
PR #434. The approved paths are the updater, its direct tests, the guide,
the component catalog and its generated inventory, plus milestone records
and evidence. Keep PR #431 as a source candidate only. Do not overwrite
its branch. No implementation before a live phase entry check. Require
the matching completed observation, independent diff review, refactoring
assessment and measured gates before phase completion. The two-round
limit and 600-second reviewer timeout apply. No merge or release.

dvt-decision {"project":"eacc2ec7dc450a89b20766ab6e5d092a408a6afc","planning_dir":".gnd-planning","milestone":"review-panel-npm-build-identity","phase":"phase-1","scope":"spec","plan_sha256":"2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7","spec_sha256":"9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76","decision":"delegated (auto=true) approved","delegation_sha256":"acb78402d6273ffe17c45a7bf330e999304fa610c587678f37a5299393ab9782","hook_exception":"owner approved"}
