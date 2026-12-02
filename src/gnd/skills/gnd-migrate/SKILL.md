---
name: gnd-migrate
description: Upgrade a repository that already uses GND 0.6.x to 0.7.0. Audit dependency and plugin pins, migrate skill invocations in prompts and automation, preserve local edits, and verify the upgraded repository. For adoption of a GSD project use gnd-model.
---

# Migrate a GND repository to 0.7.0

Start in the consuming repository. Report the current runtime, installation method, host scopes, and the files and invocations that need attention. An audit or preview ends with this report. A migration request authorizes the repository changes and verification below.

1. Read the project’s dependency manifest and lockfile, tool configuration, plugin pins, agent instructions, scripts and CI workflows. Run the project’s own GND executable with `--version`. Identify which hosts use marketplace discovery and which use receipt-managed copies or development symlinks. For project installations record `gnd doctor --project`, including edits and collisions. Save the original pins and existing changes for rollback.
2. For each old invocation in maintained prompts, commands that dispatch skills, and agent configuration, map the **operation** using the table below. Preserve host namespaces and arguments. For a split route whose meaning the surrounding text leaves ambiguous, report the file, invocation and alternatives and leave it working under its existing name. Preserve CLI subcommands, helper paths, historical evidence, receipts, user-authored skills and model/population files. These are separate from skill invocations.
3. Update the dependency or tool pin using the repository’s existing package manager and refresh its lockfile. Use the approved 0.7.0 wheel or source revision while the release is in preparation. After publication, the distribution pin is `get-nick-done==0.7.0`. For marketplace installs update the GND plugin through the same marketplace, selecting the matching revision. Confirm the resolved runtime reports 0.7.0 before refreshing skills.
4. For a receipt-managed project, run `gnd install --project` from its root, adding the original host flag for a single-host install and `--symlink` for an existing development symlink installation. Use the project’s runtime throughout. Run `gnd doctor --project` with the same host selection. Report any owner-edited entry for reconciliation. If doctor reports a higher-precedence global or marketplace copy, identify which skill the host actually resolves. Report a shadowing installation as an outstanding migration item until its owner updates it. Keep other repositories and global installs outside a project-only migration.
5. Check that both the new destination and each retained legacy entry used by the project resolve in the selected host. Exercise one representative migrated prompt, run the project’s model validation and affected tests, and compare results with the pre-upgrade state. Direct legacy invocations should warn once and continue. Report changed files, exact versions, remaining ambiguous references and verification outcomes. A repeat migration should leave already migrated files untouched. If verification fails, restore only this migration’s edits and original package/plugin pins, reinstall the previous runtime and refresh its managed skills; preserve pre-existing local edits and check for residual new entries against the original inventory.

## Map existing invocations

| Previous name | Entry point for a new prompt |
|---|---|
| `gnd-authoring` | `gnd-formalize` for a standalone document, `gnd-ontology` for a growing shared vocabulary |
| `gnd-model-from-text` | `gnd-model` for stakeholder dialogue, MVP-fast or one-shot design, `gnd-ontology` for unattended corpus growth |
| `gnd-model-from-code`, `gnd-adopt` | `gnd-model` for code recovery or for the additional GSD requirement mapping and validation |
| `gnd-consolidate` | `gnd-ontology` for redundant declarations within one model, `gnd-merge` for independently authored roots |
| `gnd-merge-sanity` | `gnd-merge` to trace the premises of a published merge |
| `gnd-extract`, `gnd-render-doc` | `gnd-populate` for document-to-population or population-to-document |
| `gnd-model-evolve` | `gnd-change` for a targeted edit |
| `gnd-induce`, `gnd-judge-fact-types`, `gnd-model-multivalued` | `gnd-learn` for rule proposals, duplicate judgements or multi-valued shapes |
| `gnd-new-project`, `gnd-codegen`, `gnd-conformance` | `gnd-build` at the requested station |
| `gnd-solve` | `gnd-build` for the software walk, `gnd` for route advice |
| `gnd-dev-session` | `gnd-experiment` |
| `gnd-review-panel`, `gnd-review-panel-light` | `gnd-review` with the selected profile |
| `gnd-export` | `gnd-export` |
| `gnd-orm-core` | `gnd-orm-core` |
| `gnd-update-review-panel` | Use the [repository maintenance procedure](https://github.com/vasiloglou/gnd-public/blob/aded50cd0c289e54f6424b419c8e92f99367e569/tools/review-panel-maintenance.md) from a GND checkout. The old inspection helper remains callable. |
