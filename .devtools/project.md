# Project rules for dvtm

Read `.claude/skills/process-phase/references/project.md` for this repository’s gates, planning conventions and review requirements. Use the released `dvtm:` skills for workflow invocation. The receipt-managed files support repository scripts and contributor checks.

## Install the milestone workflow

Claude Code reads the pinned project marketplace and enabled plugin from `.claude/settings.json`. For a fresh Codex installation, pin the 0.3.27 marketplace with `codex plugin marketplace add vasiloglou/dev-tools --ref 6771cc1f6f98ed72e0567afa0805c3ffd75a5de5`, install `codex plugin add dvtm@dvt`, then open a trusted session in this repository. Run `/dvtm:process-milestone` for a milestone and `/dvtm:process-phase` for a phase. Keep a newer approved dvt installation. Do not downgrade the shared marketplace to match an older worktree.

To update an older Codex installation, set `ref` under `[marketplaces.dvt]` in `~/.codex/config.toml` to the revision above and run `codex plugin marketplace upgrade dvt`. Check `codex plugin list` and open a new session.

## Python for workflow tools

Dev-tools 0.3.27 requires Python 3.11 or newer for phase reviews, hand-offs, and takeover. If your default `python3` is older, set `DVT_PYTHON` before launching Claude Code or Codex:

```sh
export DVT_PYTHON="$PWD/.venv/bin/python"
```

Use an absolute path to another Python 3.11+ interpreter if the project venv has not been created. For a direct invocation of a synced script, use `.devtools/bin/dvt-python` with the script path. For a takeover that reads ignored files over SSH, the old host's non-interactive shell also needs Python 3.11+ as `python3` or a remote `DVT_PYTHON` pointing to it. Verify the interpreter on that host before starting the transfer.
