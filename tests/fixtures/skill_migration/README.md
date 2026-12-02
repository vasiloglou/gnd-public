# Legacy skill compatibility fixtures

The two revisions in package.json are v0.6.5 and the pre-migration development baseline. Both exposed the same 22 skill names, 80 package paths and two plugin discovery roots. The helpers table gives sample invocations or schema consumers. File paths are relative to the installed skills directory.

Give evaluators prompts.json and the installed catalog. Keep answers.json separate until scoring. Each case identifies the legacy entry, intended destination and mode, expected effect, and an effect that the operation must avoid. Some cases describe the corrected route the migration must deliver. The corpus records expectations and does not claim an agent has already selected those routes.

Each bookmarks file maps a rendered HTML path to content anchors inside its article, including pages with no anchors. Navigation controls and self-linked code-line counters are omitted. An index.html entry also serves its directory URL. Keeping separate snapshots preserves the changes between releases.

To reproduce either snapshot, check out its revision in a clean scratch directory, install its locked docs dependencies and run the Zensical build there. Both historical revisions render 107 pages. Strict mode reports three existing source-tree link warnings on the CLI reference page. Use the regular clean build to obtain the historical HTML. From the migration checkout, run the following with the scratch directory and full commit as arguments.

```sh
PYTHONPATH=. uv run python tests/test_skill_migration.py /path/to/release FULL_COMMIT
```

The replay compares the exact package inventory, plugin roots, pages and IDs. During migration, use the subset comparison for backward compatibility so the candidate can add skills and page targets.

The reference-links fixture pairs public links into packaged Markdown with their released source headings. The GR1 boundary is v0.6.5 and v0.6.7. Before GR4 candidate verification, reconcile subsequent releases including the v0.6.8 publication choices and documentation anchors.
