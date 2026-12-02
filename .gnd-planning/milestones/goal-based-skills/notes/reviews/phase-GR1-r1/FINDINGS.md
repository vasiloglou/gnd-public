# GR1 independent review findings

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Theme IDs dominated public bookmarks | yes | blocking | fixed | 8ef13863 | Inspected both builds and the actual code-line markup. The reader collects article content and excludes self-linked lines within code. The regression keeps a legitimate heading beginning with underscores. |
| F2 | Default tests accepted empty documentation snapshots | yes | blocking | fixed | 8ef13863 | The focused suite reads both snapshots, checks their historical digests and tests a known public target. The full historical replay compares every page and fragment independently. |
| F3 | Optimized Python accepted a missing release tree | yes | blocking | fixed | 8ef13863 | Reproduced exit 0 against a nonexistent directory. Replaced replay assertions with explicit errors. The optimized-process regression requires a diagnostic naming the missing skill. |
| F4 | Set-difference controls bypassed real readers | yes | hardening | fixed | 8ef13863 | Delete an entry or helper from a real temporary package, remove the union answer from the actual corpus and exercise the same comparators used in verification. |
| F5 | Bookmarked GitHub references lacked coverage | yes | blocking | fixed | 8ef13863 | Parsed the links in historical HTML, identified all twelve targets and recorded the corresponding Markdown headings. Historical replay checks the link inventory. |
| F6 | v0.6.8 postdates the two approved revision pins | yes | completeness | deferred | GR4 | The GR1 spec names both revisions explicitly. Reconcile d85962d5 and subsequent releases at candidate integration, including version 3 publication choices and the release-note bookmark. |
| F7 | Cases omitted their source revisions | yes | completeness | fixed | 8ef13863 | Both pinned revisions are recorded on each answer. The scenario test checks them. |

One Claude Opus reviewer requested changes to the initial bytes. Both repaired historical replays ran with optimized Python and succeeded. The repaired code has executable regression evidence. The original opinion covers the initial diff only.
