# Project rules for dvtm

Read `.claude/skills/process-phase/references/project.md` for this repository’s gates, planning conventions and review requirements. Use the released `dvtm:` skills for workflow invocation. The receipt-managed files support repository scripts and contributor checks.

## Install the milestone workflow

Claude Code reads the pinned project marketplace and enabled plugin from `.claude/settings.json`. For a fresh Codex installation, add the release marketplace with `codex plugin marketplace add vasiloglou/dev-tools --ref 6771cc1f6f98ed72e0567afa0805c3ffd75a5de5`, install `codex plugin add dvtm@dvt`, then open a trusted session in this repository. Run `/dvtm:process-milestone` for a milestone and `/dvtm:process-phase` for a phase. Keep a newer approved dvt installation. Do not downgrade the shared marketplace to match an older worktree.

## Planning with the existing component catalog

The installed phase checker reads the real `.gnd-planning` directory and `dev/components/COMPONENTS.md` from [its project settings](phase_tool.settings.json). Keep the tracked `.planning` link for clients using that spelling.

If DVT reports `ambiguous_scope` for a committed workflow script, inspect the named file first. GND has an advisory ownership policy and historical sources outside the package. Until it has an approved source inventory, follow “Planning from an older catalog” in the installed `dvtm:components` build guide for an owner-selected revision.

Use a clean, single-worktree clone at that exact commit. Set `devtools.componentPlanningBase` locally to its full Git ID and leave the index unchanged. Run the normal component checks, verify all search probes and retry admission for each milestone. Keep the generated proof local and unset the key when planning ends. This selection never carries over to another commit, source change or staged check.

## Python for workflow tools

Dev-tools 0.3.27 requires Python 3.11 or newer for phase reviews, hand-offs, and takeover. If your default `python3` is older, set `DVT_PYTHON` before launching Claude Code or Codex:

```sh
export DVT_PYTHON="$PWD/.venv/bin/python"
```

Use an absolute path to another Python 3.11+ interpreter if the project venv has not been created. For a direct invocation of a synced script, use `.devtools/bin/dvt-python` with the script path. For a takeover that reads ignored files over SSH, the old host's non-interactive shell also needs Python 3.11+ as `python3` or a remote `DVT_PYTHON` pointing to it. Verify the interpreter on that host before starting the transfer.
