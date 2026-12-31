# Project rules for dvtm

Read `.claude/skills/process-phase/references/project.md` for this repository’s gates, planning conventions and review requirements. Use the released `dvtm:` skills for workflow invocation. The receipt-managed files support repository scripts and contributor checks.

## Install the milestone workflow

Claude Code reads the pinned project marketplace and enabled plugin from `.claude/settings.json`. For a fresh Codex installation, pin the 0.3.27 marketplace with `codex plugin marketplace add vasiloglou/dev-tools --ref 6771cc1f6f98ed72e0567afa0805c3ffd75a5de5`, install `codex plugin add dvtm@dvt`, then open a trusted session in this repository. Run `/dvtm:process-milestone` for a milestone and `/dvtm:process-phase` for a phase. Keep a newer approved dvt installation. Do not downgrade the shared marketplace to match an older worktree.

To update an older Codex installation, set `ref` under `[marketplaces.dvt]` in `~/.codex/config.toml` to the revision above and run `codex plugin marketplace upgrade dvt`. Check `codex plugin list` and open a new session.

## Component scope

The installed phase checker reads `.gnd-planning` and the [catalog](../dev/components/COMPONENTS.md) through [phase_tool.settings.json](phase_tool.settings.json). Keep the tracked `.planning` link. The component reader counts the Python package, tools, examples, contributor scripts and maintenance scripts. The [scope](../dev/components/scope.json) binds the separate milestone archives, site JavaScript and typed row declarations to their reviewed contents.

### Set up a new clone

The approval lives outside the checkout. Worktrees share the clone’s Git configuration. From a trusted checkout of `vasiloglou/gnd-public`, an authorized maintainer can import the owner’s repository variable once per clone. If the variable is unavailable, obtain the approved JSON from the owner. Never derive approval from a proposed scope in a branch.

```sh
approval=$(gh variable get DEVTOOLS_COMPONENT_SCOPE_APPROVAL --repo vasiloglou/gnd-public) &&
  git config --local --replace-all devtools.componentScopeApproval "$approval"
```

### Check a change

Set `DVT` to the installed `dvtm` directory. For example, Codex uses `$HOME/.codex/plugins/cache/dvt/dvtm/0.3.27` for this release. Use the active version if newer. The installed reader supplies workflow routing. The repository copy supports the affected-test selector and standalone catalog generation.

```sh
reader="$DVT/skills/components/scripts/components_index.py"
"$DVT/bin/dvt-python" "$reader" --no-cache --check --strict
"$DVT/bin/dvt-python" "$reader" changed --base main --strict
```

For `ambiguous_scope`, inspect the reported path and verify that the clone has the correct approval. Reconcile changed managed scripts through the project sync. Assign new executable sources to components. For a changed archive, follow “Scope exclusions and their approval” in the installed `dvtm:components` build guide. Use `scope-refresh` for stale content pins and obtain owner approval for the new digest. Keep both approved digests during a transition. For new or updated scope files, stage the rulings and scope, verify the search probes with `workflow-check --scope-from-index` and commit the resulting `verification.json` with the change.

## Python for workflow tools

Dev-tools 0.3.27 requires Python 3.11 or newer for phase reviews, hand-offs, and takeover. If your default `python3` is older, set `DVT_PYTHON` before launching Claude Code or Codex:

```sh
export DVT_PYTHON="$PWD/.venv/bin/python"
```

Use an absolute path to another Python 3.11+ interpreter if the project venv has not been created. For a direct invocation of a synced script, use `.devtools/bin/dvt-python` with the script path. For a takeover that reads ignored files over SSH, the old host's non-interactive shell also needs Python 3.11+ as `python3` or a remote `DVT_PYTHON` pointing to it. Verify the interpreter on that host before starting the transfer.
