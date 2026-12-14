# Milestone 18 authorization and readiness

## 2026-12-13 · Owner intake

In the milestone #18 conversation the owner selected “Authorize that scope”
for the named auto delegation and external reviews, “Allow both for milestone
#18 only” for the two exceptions below and “Reuse existing hooks if available”
for recording. This instruction supersedes the default manual mode in plan §8.
The scope is `review-panel-npm-build-identity` only.

- Delegate plan, spec and close rulings and in-scope amendments with
  `auto=true`. Keep the actual artifact digests and review dispositions.
- Use the full GND panel for the plan and close, with the plan or the
  close materials respectively. Require at least four valid reviewers.
  Use Claude Code for an independent review of the phase diff. At most
  two rounds per artifact, 600 seconds per reviewer and 900 per panel.
  Follow the DVTM convergence rules before any second round.
- Permit manual checks in place of the missing Git commit hook for phase 1.
  Keep the actual preflight exit and run staged checks. No hook installation.
- Only the 116 unchanged Ruff diagnostics are accepted as inherited.
  Require an exact comparison against the [recorded baseline](../../review-panel-updater-semver/notes/close-checks/gnd427-base-lint.txt),
  SHA-256 `9bad70a79c9695db0850686952e0186d7c9a7b77db4d67fc9279f046dacf2987`.
  Preserve the actual nonzero lint exit. Any change needs resolution.
- Reuse existing Codex usage hooks if available for this worktree. Keep
  transcripts, session identifiers, counters and the journal private. Require
  a fresh driver entry and a completed check with observed usage. No new
  handlers, controller or client settings were authorized.
- Push milestone updates to [draft PR #434](https://github.com/vasiloglou/gnd-public/pull/434).
  Leave #431 unchanged. No merge, release, certification, live reviewer
  upgrades, extra reviewers or historical test lanes.

## Initial readiness

At `d503f307`, admission was advisory without verified source scope. The
plan, spec, inputs and answer key match their original committed bytes.

| Phase | Dependencies | Plan and spec | Criteria | Review and record | Next action |
|---|---|---|---|---|---|
| 1 | None | Both pending | C1–C5 pending | No opinion or phase record yet | Review the plan, rule on it and check phase entry. |

The plan review concerns the committed plan. Its default authority and lint
conditions are subject to the current owner instructions above. They do not
grant approval to the product or certify any test result.

## Plan delegation · 2026-12-13

The authorization above covers the revised plan for milestone 18. It does
not convey the owner's personal approval of the reviewed bytes.

dvt-decision {"project":"eacc2ec7dc450a89b20766ab6e5d092a408a6afc","planning_dir":".gnd-planning","milestone":"review-panel-npm-build-identity","scope":"plan","plan_sha256":"2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7","decision":"owner delegated (auto=true)"}

## Phase 1 delegation and entry · 2026-12-13

The [plan ruling](../001-plan-gate.md) covers r2. The original owner
authorization delegates the corresponding phase 1 spec and case decisions.
The [readiness check](../evidence/phase-1/readiness.json) exited 1 for the
missing hook. Apply the owner's phase-only exception and run the staged
checker manually. The phase was admitted in advisory mode without a
verified ownership snapshot.

| Phase | Dependencies | Plan and spec | Criteria | Review and record | Next action |
|---|---|---|---|---|---|
| 1 | None | Approved under delegation | C1–C5 pending | Plan review complete. Phase diff and record pending. | Verify a fresh measured prompt in the issue 430 worktree. |

**Entry pending.** Arming phase 1 for this worktree exited 0. The current
turn began before arming. Its entry check exited 1 asking for a fresh
driver prompt and the scoped run list was empty. No implementation edits
were made. Reuse the existing submit and stop handlers without changing
settings. Verify the live check on a new Codex prompt in this worktree
before editing. Require the matching completed check with observed usage
before recording the phase. No stream controller was authorized.

dvt-decision {"project":"eacc2ec7dc450a89b20766ab6e5d092a408a6afc","planning_dir":".gnd-planning","milestone":"review-panel-npm-build-identity","phase":"phase-1","scope":"spec","plan_sha256":"2b2d578a47e6caafb415ee8d82caf8b7c3d505ecfe4a25650a99a665031a3af7","spec_sha256":"9eb049ceac5e821bb134f6aec7b6a68a1779764691b5fa0b0c836aab1357af76","decision":"owner delegated (auto=true)"}

## Phase 1 entry retry · 2026-12-13

Phase 1 remains blocked at the live usage check. After the owner sent a
fresh prompt, the Codex driver had an open run in the main checkout.
The linked issue 430 worktree was correctly armed. In that worktree,
`usage_capture.py check --repo . --milestone review-panel-npm-build-identity --phase phase-1 --harness codex --session <redacted> --runs`
exited 0 with an empty list. The same command without `--runs` exited 1.
The existing hooks associate the prompt with the chat's checkout.
Changing the shell directory leaves that association unchanged.

Resume with the driver rooted in the issue 430 worktree. Verify the live
check exits 0 there before implementation and the matching completed
check exits 0 with observed usage before recording completion. No hook
changes or additional delegation were made. The intake at `cfdf7dfb`
remains the basis of the spec ruling. The owner requested upstream
tracking of unattended execution in [dev-tools #145](https://github.com/vasiloglou/dev-tools/issues/145).

## Phase 1 driver and live entry · 2026-12-13

The owner selected “Authorize the Codex driver for #18” in the same chat
after the main checkout again recorded the prompt. The authorization
covers one saved Codex CLI driver rooted in the issue 430 worktree,
including any needed repair turns. Reuse the existing native hooks and
the same private journal. Keep settings unchanged, verify each entry
and completion, and archive the helper after its work and verification.
All other scope limits remain in force.

Arming the linked checkout for implementation exited 0. In the new
driver's own turn the live check above exited 0 before edits. The
coordinator independently checked the same driver and obtained the
same run identifier. The completion check remains pending until that
turn ends. No main-checkout observations count toward phase 1.

## Revised review limit · 2026-12-13

The owner selected “Authorize one additional phase review” in this
milestone's chat after Claude Code reproduced the prefix problem in
round 2. This authorizes a single third review of the repaired phase
diff by Claude Code, with a 600-second limit. The original two-round
limits on the plan and close, panel deadline, other exceptions and
prohibition on merge remain unchanged. This instruction supersedes
only the phase review count in plan §8, spec §11 and the phase ruling.

The first two rounds found three and four concerns. One concern in
round 2 targeted the first repair. It also demonstrated a false
confirmation. Neither the majority threshold nor the declining-severity
condition was reached. Stop after the authorized additional review.

## Phase 1 completion · 2026-12-13

Six turns on the same driver passed the live and completed checks with
observed usage. No gap recovery was required. Claude Code reviewed
`bd38793b` in round 3. The subsequent partition refactor and component
reread in `bac7493b` fall outside that review. The status command now
exits 1 for those two files. The phase record reports this limitation
and the behavior checks. The authorization covers no further diff review.
