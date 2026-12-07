# Project rules for dvtm

Read `.claude/skills/process-phase/references/project.md` for this repository’s gates, planning conventions and review requirements. Use the released `dvtm:` skills for workflow invocation. The receipt-managed files support repository scripts and contributor checks.

## Install the milestone workflow

Claude Code reads the pinned project marketplace and enabled plugin from `.claude/settings.json`. For Codex, add the release marketplace with `codex plugin marketplace add vasiloglou/dev-tools --ref plugins-v0.1.67`, install `codex plugin add dvtm@dvt`, then open a trusted session in this repository. Run `/dvtm:process-milestone` for a milestone and `/dvtm:process-phase` for a phase.
