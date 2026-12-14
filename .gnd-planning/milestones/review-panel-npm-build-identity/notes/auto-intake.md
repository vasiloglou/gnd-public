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
