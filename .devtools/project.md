# Project rules for dvt-milestone

Read `.claude/skills/process-phase/references/project.md` for this repository’s gates, planning conventions and review requirements. Use the released `dvt-milestone:` skills for workflow invocation. The receipt-managed files support repository scripts and contributor checks.

## Install the milestone workflow

Claude Code reads the pinned project marketplace and enabled plugin from `.claude/settings.json`. For Codex, add the release marketplace with `codex plugin marketplace add vasiloglou/dev-tools --ref plugins-v0.1.22`, install `codex plugin add dvt-milestone@dvt`, then open a trusted session in this repository. Run `/dvt-milestone:process-milestone` for a milestone and `/dvt-milestone:process-phase` for a phase.
