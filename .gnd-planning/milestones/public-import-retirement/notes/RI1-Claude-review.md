All eight files match the SHA-256 values in the brief. C1 holds for the contract rows, the canonical targets and the release gate. The 31 rows whose observed-use columns changed since the F7 table are not reconciled and not reported; that is F1.

## 1. Findings

**F1 (low): the observed-use columns changed in 31 rows, and nothing reports it.**
- **Where:** `evidence/RI1/reconcile.py:27-40` and `notes/RI1-release-packet.md:3`.
- **What's wrong:** `contracts()` compares only six columns: historical, historical_move_target, phase, identity, disposition and release. In 31 rows, `old_import_or_use`, `patch_old` or `patch_target` differ between `docs/assets/refactoring-import-migration.tsv` and `live-imports.tsv`. `observations.json` and the packet show only the live totals (460/20/60), never this drift.
- **What someone would see:** the release notes send readers to the guide for "replacements and patch sites" (`docs/release-notes.md:12`). In those 31 rows the published sites are out of date, and the packet says nothing. The changed canonical target for `gnd.model._load_meta_schema` is still stale in the published table too. That one is reported, and its update is deferred to RI2.
- **To reproduce:** one probe compared the two TSVs row by row (equal length, 1,373 rows each). 31 rows differ in the observed columns. The only `migration_target` difference is `gnd.model._load_meta_schema`: `_validation._load_meta_schema` → `_authoring.load_meta_schema`.

**F2 (style): the packet doesn't separate source use from test use.**
- "The static walk found uses on 460 rows" counts both. Only 219 of those rows have a use under `src/gnd/`. The packet does say that external use is unknown. It doesn't let a reader tell which retained names first-party source relies on and which only tests rely on.

## 2. What I checked and found true

**Release chronology** (checked with local git):
- The notice commit 33bc0b66 is dated 17:49 −05:00, which is 22:49 UTC on November 25.
- v0.5.0 was released on GitHub at 17:57 UTC and uploaded to PyPI at 17:53 UTC. The tag commit is from 16:31 UTC. All of that is before the notice.
- The v0.5.1 and v0.5.2 tag commits (19:08 and 22:31 UTC) are also before the notice. No release is recorded for either.
- `git tag --contains 33bc0b66` returns nothing.
- None of the eight tag trees contains `docs/refactoring-import-migration.md`.
- Five GitHub releases are recorded, and PyPI's last version is 0.5.0, as the packet says.
- `docs/release-notes.md` keeps the notice under Unreleased.

**Canonical targets:**
- `canonical()` rejects an empty target and a conflicting one (both tests).
- The only changed target is `_authoring.load_meta_schema`. Commit 2188ed66 adds `def load_meta_schema` there and re-imports it as `_load_meta_schema`. 2188ed66 is an ancestor of 1600d522.

**Counts in the packet**, all confirmed against the live table:
- 1,368 "same object" rows (1,342 retain plus 26 keep current import).
- 26 defining-home rows, exactly the rows where `historical == migration_target`, all marked "keep current import".
- Three absent helpers, all "retired (FU5, #114)".
- One bound SPEC_RULE_ID row and one bound CONCLUSIONS_RULE_ID row.

**Live patch controls:**
- `gnd.checker.check` is `_core.check` (`__init__.py:211`). That function calls `_check_dispatch` through `_core`'s own globals (`_core.py:2003`).
- Patching the facade name `checker._check_dispatch` therefore has no effect, while patching `_core._check_dispatch` takes effect. The test in `test_packet.py:39-51` asserts exactly this.

**Source vs external use:**
- Every path in the three observed columns starts with `src/gnd/` or `tests/`. That matches the stated scope, and the packet calls external use unknown.
- There are no blank or ASCII "-" cells that would inflate the `!= "—"` counts.

**Standing check: code fitted to its examples.** No matcher gave a wrong result on a legal input:
- `!= "—"`: tested on blank and ASCII "-" cells; none occur.
- `canonical()` with `setdefault`: tested with an empty target and a conflicting target; both are rejected.
- `lookup()` with `rpartition` in the test: it would fail on a nested name such as `module.Class.attr`. That failure would be an import error, not a silent pass, and no such target exists. Style only.
- The `HISTORICAL` path is relative to the working directory, so the script only runs from the repository root. That causes a crash elsewhere, not a wrong answer. Style only.

## 3. What I could not check

- **The live GitHub and PyPI state:** I had no network access, so I took the ledger's API data as given.
- **The test results:** I did not re-run the full RI1 selection (245 passed, 16 failed), the 18 focused checks, or `test_packet.py`. The brief rules out the full suite, and I spent my two probes elsewhere.
- **The F7 regeneration:** I did not regenerate the F7 table in an archive of 1600d522.

VERDICT: APPROVE
