---
name: gnd-update-review-panel
description: "Repository tooling for maintainers. An inspection request checks versions without applying upgrades. Updates the five terminal-agent harnesses used by GND's active review panel (Claude Code, Codex CLI, Qwen Code, Gemini CLI, and Kimi Code), enforces Qwen's OpenRouter route, then refreshes and validates the fixed reviewer model and prompt-transport policy from current official provider documentation. Use when asked to update, upgrade, refresh, or audit the review-panel CLIs, models, provider routing, effort settings, or Kimi non-interactive invocation. This maintainer workflow may update installed packages, select an existing Qwen OpenRouter route, or edit the panel adapters, contract, and tests; it never runs a panel, edits a reviewed artifact, changes credentials, or silently downgrades a model."
---

# Update the GND Review Panel

When invoked directly by its legacy name, tell the user once before proceeding: “Deprecated in GND 0.7.0: gnd-update-review-panel. Use the GND checkout’s tools/review-panel-maintenance.md procedure for new requests.” Continue the requested operation with its existing checks. When another skill references this procedure internally, omit the notice.

From the matching GND checkout, open `tools/review-panel-maintenance.md` and follow its repository maintenance procedure. For a version inspection, run `python3 src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py --check` there. An explicitly requested upgrade follows the procedure’s separate apply step. This legacy skill and its script remain available.

The [review contract](../gnd-review-panel/references/review-contract.md#3-the-six-active-reviewer-policies) defines reviewer invocations. Follow the [milestone record format](../gnd-orm-core/references/milestone-record-format.md) for authorized maintainer commits. The runtime never touches git.

## Preconditions

Read “Preconditions” in the checkout’s `tools/review-panel-maintenance.md`.

## 1. Check and update the harness set

Read “1. Check and update the harness set” in the checkout’s `tools/review-panel-maintenance.md`.

### The native-Kimi installer must be pinned before it will run

Read “The native-Kimi installer must be pinned before it will run” in the checkout’s `tools/review-panel-maintenance.md`.

## 2. Resolve the current quality-first model profile

Read “2. Resolve the current quality-first model profile” in the checkout’s `tools/review-panel-maintenance.md`.

## 3. Update the fixed panel policy

Read “3. Update the fixed panel policy” in the checkout’s `tools/review-panel-maintenance.md`.

## 4. Validate

Read “4. Validate” in the checkout’s `tools/review-panel-maintenance.md`.

## Report

Read “Report” in the checkout’s `tools/review-panel-maintenance.md`.

## Record and commit

Read “Record and commit” in the checkout’s `tools/review-panel-maintenance.md`.
