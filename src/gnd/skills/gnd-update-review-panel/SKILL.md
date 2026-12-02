---
name: gnd-update-review-panel
description: "Repository tooling for maintainers. An inspection request checks versions without applying upgrades. Updates the five terminal-agent harnesses used by GND's active review panel (Claude Code, Codex CLI, Qwen Code, Gemini CLI, and Kimi Code), enforces Qwen's OpenRouter route, then refreshes and validates the fixed reviewer model and prompt-transport policy from current official provider documentation. Use when asked to update, upgrade, refresh, or audit the review-panel CLIs, models, provider routing, effort settings, or Kimi non-interactive invocation. This maintainer workflow may update installed packages, select an existing Qwen OpenRouter route, or edit the panel adapters, contract, and tests; it never runs a panel, edits a reviewed artifact, changes credentials, or silently downgrades a model."
---

# Update the GND Review Panel

Use the [repository maintenance procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md) from a GND checkout. For a version inspection, run `python3 src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py --check` there. An explicitly requested upgrade follows the procedure’s separate apply step. This legacy skill and its script remain available.

The [review contract](../gnd-review-panel/references/review-contract.md#3-the-six-active-reviewer-policies) defines reviewer invocations. Follow the [milestone record format](../gnd-orm-core/references/milestone-record-format.md) for authorized maintainer commits. The runtime never touches git.

## Preconditions

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#preconditions).

## 1. Check and update the harness set

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#1-check-and-update-the-harness-set).

### The native-Kimi installer must be pinned before it will run

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#the-native-kimi-installer-must-be-pinned-before-it-will-run).

## 2. Resolve the current quality-first model profile

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#2-resolve-the-current-quality-first-model-profile).

## 3. Update the fixed panel policy

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#3-update-the-fixed-panel-policy).

## 4. Validate

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#4-validate).

## Report

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#report).

## Record and commit

See the [repository procedure](https://github.com/vasiloglou/gnd-public/blob/main/tools/review-panel-maintenance.md#record-and-commit).
