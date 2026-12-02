The GR4 change needs fixes: the new upgrade-check tool gives wrong results in three cases, and the redirected maintainer skill currently links to a page that doesn't exist. All five files matched the brief's SHA-256 digests, and the commit `aded50cd` is the same change as `diff.patch`.

## Findings

**F1 — `tools/check_skill_upgrade.py:54`: the symlink trial always fails on macOS.**
- The line compares a resolved path with an unresolved one. On macOS the temp directory is under `/var/folders/…`, and `/var` is a symlink to `/private/var`, so the two can never be equal.
- The new version itself behaved correctly: it left the user's retargeted link alone.
- **Reproduce:** `python3 tools/check_skill_upgrade.py --legacy ~/.local/bin/gnd --candidate .venv/bin/gnd`. The legacy binary is the installed 0.6.8; the candidate is this tree. Copy mode passes, then symlink mode stops with an `AssertionError` at line 54. With `TMPDIR=/private/tmp` both modes pass.
- **Fix:** compare `os.readlink(legacy_skill)` with `str(local)`, or compare against `local.resolve()`.

**F2 — lines 290 and 321: the skill counts 22 and 33 are hard-coded, which shuts out older releases.**
- The `== 22` check runs straight after the legacy install, before any upgrade is tried.
- The tag history shows how many skills each release shipped:

  | Releases | Skills |
  |---|---|
  | v0.2.0–v0.5.2 | 18 |
  | v0.6.0–v0.6.1 | 20 |
  | v0.6.2–v0.6.8 | 22 |

- So an upgrade from any release before 0.6.2 can't be tested at all. The 33 is a copy of today's expected skill list, so the tool also breaks as soon as a skill is added.
- **Evidence:** I read this from the tag trees; I did not install 0.6.1.
- **Fix:** take the legacy skill list from what the first install actually placed, take the candidate's list from its packaged data, and check that the candidate keeps every legacy skill.

**F3 — every check in the tool is an `assert`, and `python -O` removes them all.**
- **Reproduce:** `TMPDIR=/private/tmp python3 -O tools/check_skill_upgrade.py --legacy ~/.local/bin/gnd --candidate /usr/bin/false`. It prints success for both modes and exits 0, although the candidate never ran.
- **Fix:** raise a real error instead of using `assert`.

**F4 — lines 292–324: the tool doesn't cover the file-preservation cases the GR4 spec lists.** I found these by reading the code, not by running it.
- The edited file is put back before doctor and uninstall, so "uninstall keeps a user's edit" is never tested. The final check that no `SKILL.md` remains would itself reject a kept edit.
- The only unrelated content is a loose file. No user-owned skill folder (`my-skill/SKILL.md`) is placed, so a regression that deletes such folders would pass.
- Only `.claude/skills` gets an edited or unrelated file; `.codex/skills` gets neither.
- The spec asks to compare receipt ownership and record refusals, recovery and the final state. The tool never reads the `.gnd-install.json` receipt and prints only a success line, so no upgrade matrix can come out of it.

**F5 — `src/gnd/skills/gnd-update-review-panel/SKILL.md:8–42`: all nine links go to `blob/main`.**
- `origin/main` has no `tools/review-panel-maintenance.md` yet, so every link returns 404 until this merges.
- After the merge, a user's installed copy of the skill would send them to main's procedure while running the script from their own installed version. The procedure and script can then disagree, for example on `--installer-sha256` or the model table.
- The skill already says to work from a GND checkout. Pointing at `tools/review-panel-maintenance.md` in that checkout, or at a URL pinned to the release tag, keeps the two in step.
- The section anchors themselves are all correct.

**F6 (style only) — `tools/review-panel-maintenance.md:561`.** The link text shows `../gnd-orm-core/...` but the target is `../src/gnd/skills/gnd-orm-core/...`. The link works.

## What I checked and found true
- **Nothing lost in the move:** the maintenance doc is the old skill text word for word, apart from two relative links that I confirmed resolve.
- **Legacy entry kept:** the skill keeps its name, the `update_harnesses.py --check` command, its script and agent files, the review-contract link, and the "never touches git" line.
- **Manifests are consistent:**
  - The Codex manifest's description and default prompt now use the new skill names, and `gnd-model` exists.
  - The Claude plugin and marketplace files have no outdated wording.
  - All versions say 0.6.7.
- **Focused tests:** 152 passed, 1 failed. The failure is `test_console_script_reports_the_single_sourced_version`, and it is about this machine, not the diff: the `gnd` on PATH is the installed 0.6.8, not this tree.
- **Real upgrade from 0.6.8, run with `TMPDIR=/private/tmp`:**
  - Copy and symlink modes both pass, and the edited file and retargeted link are kept.
  - Repeating the install writes nothing, and the tool's snapshot does include the receipt file.
  - `gnd doctor` exits 0.
  - Uninstall keeps the unrelated file.
  - Both hosts end with the same 33 skills.
- **Receipt format:** every release tag writes receipt schema 2, so symlink installs from any past release can be upgraded.
- **Exit code:** `install` exits 0 when it skips a user-edited file, so the tool expecting exit 0 there is right.
- **Matchers tried:**
  - `== 22` with a 20-skill v0.6.1 inventory fails (F2).
  - `resolve() == local` with the macOS `/var` temp path fails (F1).
  - `rglob("*")` with the hidden `.gnd-install.json` includes it, which is correct.

## What I couldn't check
- Upgrades from real 0.6.1-or-older binaries; I didn't download them, so F2 rests on the tag trees.
- Global-scope installs (the tool only covers project scope) and Linux temp paths.
- The wheel build and manifest comparison the spec asks for. Nothing in this diff does it.
- A live `update_harnesses.py --check`. It makes network calls, which is outside a read-only review.

The same review is saved in `~/.claude/plans/read-users-nikolaosvasiloglou-graceful-chipmunk-of-0ccb0add-3caa-42d8-adf0-b4441f16ea6d.md`. The upgrade runs wrote only to temporary directories, which the tool deletes itself; nothing in the repository was changed.

VERDICT: CHANGES_REQUESTED
