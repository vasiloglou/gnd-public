## Review of SV1-r2: the shared version token (`24bcf34a` → working tree at `edfc85be`)

All four named files match the SHA-256 values in the brief. HEAD is `edfc85bedc8c`.

### 1. Findings

**F1: npm installs that print a build suffix are now always reported as outdated** (`update_harnesses.py:308` together with `:370`; behaviour changed by this diff)
- **What's wrong:** On the npm path, `installed` and `latest` come from npm. npm strips build metadata whenever it reads a package's `package.json`. In the local npm 11.12.1, `@npmcli/package-json/lib/normalize.js:185` runs `data.version = clean(data.version)`, and I confirmed `semver.clean('1.2.3-rc.1+build.5') == '1.2.3-rc.1'`. Both `npm ls` and `npm view` return these cleaned values. Meanwhile `current` also needs `_normalized_version(command_version) == latest`, and the new token now keeps `+build.5` from the binary's `--version` output. Those two strings can never be equal.
- **Observable consequence:** Take an npm-installed kimi whose `--version` prints `kimi 1.2.3-rc.1+build.5`, with npm reporting `1.2.3-rc.1`. `--check` now reports `current: false` permanently, so the updater keeps offering a reinstall that cannot change the result. The old regex reported `current: true` for the same input.
- **Reproduce:** I ran `uv run python -I /private/tmp/sv1_probe.py src/gnd/skills/gnd-update-review-panel/scripts/update_harnesses.py`. This is a scratch file outside the repo. It mocks the npm inventory and `npm view` as `1.2.3-rc.1`, and the banner as `kimi 1.2.3-rc.1+build.5`.
  - New code: `('1.2.3-rc.1', '1.2.3-rc.1', False)`
  - Old regex: `('1.2.3-rc.1', '1.2.3-rc.1', True)`
- **Also note:** the spec's decision D1 ("compare complete strings") is still marked open. It never considers that one side of the npm comparison cannot carry build metadata. Possible fixes: compare without build metadata on the npm path only, or check the banner against the version npm installed under SemVer equality.

**F2: The npm case in the new test uses data npm cannot produce, so it does not support claim C1** (`tests/test_update_review_harnesses.py:86`, and `:85` for `_text`)
- **What's wrong:** The test sets the npm inventory to `1.2.3-rc.1+build.5` and has `npm view` return `1.2.3-rc.1+build.6` and similar. As F1 shows, real npm never returns these values.
- **Consequence:**
  - The npm rows that pass are passing on input that cannot occur. The one npm combination that can occur (npm reports no build, the banner does) has no test, and it fails as described in F1.
  - On the npm path, `installed` is copied straight from the inventory and never goes through the changed reader. Asserting `installed` there only proves the mock returns what was put into it.
  - Npm itself can't tell `+build.5` from `+build.6`, so the claim that the tests "distinguish the exact installed build" on the npm source can't hold.
  - On both sources the test never lets the installed version and the banner differ (the native path takes both from the same mocked `_command_version`). So a build mismatch between what's installed and what the command reports is never tested.
- **Reproduce:** read lines 63–89 of the test file, and see F1.

**F3: Style only, no observable consequence in this diff — the token is looser than SemVer**
- **Banners:** `_VERSION_TOKEN.search` swallows punctuation and platform tags that follow the version:
  - `kimi 1.2.3-rc.1+build.5.` → `'1.2.3-rc.1+build.5.'`
  - `kimi/1.2.3-rc.1+build.5-darwin-arm64` → `'1.2.3-rc.1+build.5-darwin-arm64'`

  The old regex behaved the same way for a single suffix, so this is not a regression.
- **Native endpoint:** `fullmatch` accepts strings that are not valid SemVer: `1.2.3-.`, `1.2.3+.`, `1.2.3-rc..1`, `01.02.03-rc.1+b` (empty identifiers and leading zeros).

  The old regex also accepted the single-suffix forms. The build-only `1.2.3+.` is newly accepted only in combination with a pre-release.

### 2. What I checked and found true
- **Tests and grammar:**
  - The focused suite passes: `uv run pytest -q tests/test_update_review_harnesses.py` gives 33 passed.
  - The new token accepts everything the old one did and returns the same value on every old input. It only gets longer for `-pre+build` inputs, and it starts matching at the same position.
- **Native path:**
  - Combined versions such as `1.2.3-rc.1+build.5` and `10.20.30-beta-2.7+linux-x86.001` now pass whole-value validation. Before, combined values raised `UpdateError`.
  - Banner extraction keeps the full string.
  - On the native path, a different build, a different pre-release, or a different case all give `current=False`.
  - The test really exercises the native branch: `Path.home` is patched and the inventory is empty.
- **Matchers tried on new inputs:**
  - `_VERSION_TOKEN.search` with: trailing `.`, a trailing `, native` suffix, a `-darwin-arm64` tail, a double `+`, a bare `1.2.3-`, `-rc..1+b`, and `v1.2.3+abc (native)`.
  - `_VERSION_TOKEN.fullmatch` with: `1.2.3-rc..1`, `1.2.3-.`, `1.2.3+.`, and leading zeros.
  - The npm `_npm_latest` regex `[0-9A-Za-z.+-]+` is unchanged and accepts any combination.
- **Other:** The spec required the version token to be defined once, and it is: both readers use `_VERSION_TOKEN`. The function signatures are unchanged.

### 3. What I could not check
- **Live outputs:** I didn't run `kimi --version` or query the live native endpoint, because the brief rules out live endpoints. Whether kimi's banner actually includes build metadata is unconfirmed. F1 only applies if it does, and the new test assumes it does.
- **npm behaviour:** I confirmed npm's stripping by reading the local npm source and running `semver`. I did not publish anything or query the registry.
- **Other gates:** I didn't run `scripts/test_affected.py`, `ruff`, or the project structure guards.
- **Side effects of my checks:** `uv run` built the local environment as part of running the tests. I also wrote one scratch probe outside the repository, at `/private/tmp/sv1_probe.py`. I made no edits to the repository.

VERDICT: CHANGES_REQUESTED
