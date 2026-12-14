I reviewed the diff from `1160a894` to `8084ced6`. I found one real correctness problem (F1): a banner like `Claude Code 1.2.3.4` is accepted as confirming version `1.2.3`, so the package is marked current and skipped. That breaks C1, so the verdict is changes requested.

All nine files match the SHA-256 values in the brief, and HEAD is `8084ced60475`. Nothing outside my scratch probes was changed.

**How I probed.** I loaded the updater with `python3 -IB` and replaced the subprocess, PATH lookup, npm, curl and Qwen settings calls with in-memory stubs. Nothing contacted a registry, ran an installer or touched real settings, and nothing was written to disk. I also ran `uv run pytest -q tests/test_update_review_harnesses.py`: 91 passed.

## 1. Findings

**F1 — The banner reader accepts a version that is only a prefix of what the banner says, so a package can wrongly show as current (breaks C1).**
- **Where:** `update_harnesses.py:316-322`. The reader rejects a match only when it is followed by `-`, `+`, `..` or `.+`. That list is the continuations seen in the fixtures, not a rule for where a version ends. Any letter, digit, `_` or `.<digit>` right after the version is silently cut off.
- **What the reader returned on its own:**

  | Banner | Returned | Should return |
  |---|---|---|
  | `kimi 1.2.3.4` | `1.2.3` | nothing |
  | `kimi 1.2.3rc1` | `1.2.3` | nothing |
  | `kimi 1.2.3_beta` | `1.2.3` | nothing |
  | `kimi 1.2.3+b5_dirty` | `1.2.3+b5` | nothing |
  | `kimi 1.2.3+b5/linux` | `1.2.3+b5` | arguably `1.2.3+b5`, since `/` is a separator |

- **What the user would see, run end to end:**
  - Claude with inventory `1.2.3`, banner `Claude Code 1.2.3.4` and registry `1.2.3`: `--apply` reports `version_status: current`, makes no npm call and exits 0. The executable never reported `1.2.3`.
  - Gemini with inventory `2.0.0+b5`, banner `gemini 2.0.0+b5_dirty` and registry `2.0.0`: it is reported `build-unverified` and skipped. It should be a `mismatch` and get repaired.
- **Fix:** replace the list of bad continuations with one boundary rule. Reject the match if the next character is `[0-9A-Za-z_]`, or a `.` followed by `[0-9A-Za-z-]`. Then add these banners to the tests. Separately, `\d` with no `re.ASCII` flag also matches full-width digits (`kimi １.2.3` gives `１.2.3`). That only ever produces a false mismatch, so it is a style point.

**F2 — Minor: a banner that shows a different build from the inventory gets no explanation (weakens C2's "actionable").**
- **Where:** `update_harnesses.py:381-390`. An explanation is added only when the banner has no build suffix or no version at all.
- **Input:** inventory `1.2.3+B`, banner `claude 1.2.3+b`, registry `1.2.3`, and the install changes nothing.
- **Outcome:** before the apply, the entry has no reason. After it, apply exits 1 with only `claude: version mismatch`, and every later apply repeats the repair without saying why. The advice in the maintenance guide to compare the executable's banner with the inventory would apply here, but nothing points to it. The spec only requires the explanation for a missing suffix, so this is not a spec violation.

**F3 — Minor, and the same before this change: Ctrl-C during an update produces no JSON and no warning.**
- **Where:** `main` catches only `UpdateError` and `OSError`, and `_run` converts only `OSError` and timeouts.
- **Input:** a `KeyboardInterrupt` raised while `npm install -g @anthropic-ai/claude-code@latest` is running.
- **Outcome:** a traceback and empty stdout. The "Packages or settings may have changed. Run --check again." warning is lost, even though a change was being attempted. A timeout does get the warning. SIGTERM can't be handled at all without a signal handler.

**F4 — Style:** when an error message already ends in a period, the warning produces `..`. For example: `exited 1: npm ERR! failed.. Packages or settings may have changed.` (`main`, line 615).

## 2. What I checked and found true

- **C1, apart from F1:**
  - Comparisons are exact and case-sensitive.
  - `build-unverified` requires that inventory and banner agree exactly, that there is a non-empty build, and that the full release, including any pre-release, equals the registry version.
  - It only ever applies to npm entries; native Kimi with a build in the banner and no build at the endpoint is a mismatch.
  - When only the inventory shows a build (banner without the suffix, or with no version), the entry gets an explanation and stays eligible for repair.
- **C2:**
  - **Mixed sources.** I ran native Kimi with npm packages, an inactive Qwen route, Codex `build-unverified` and Claude out of date. Apply made exactly one npm call (Claude only), then ran the installer, selected the route and read the inventory again. Kimi stayed native and was current afterwards.
  - **Changing registry.** I moved Codex's registry version to `1.6.0` partway through the run. The final snapshot controls the result: it exits 1 with `codex: version mismatch`.
  - **Independence.** The native installer digest is checked before any change, and a refused digest carries no warning. The Qwen route is separate from `version_status`.
  - **Interrupted updates.** An npm failure stops the run before the installer, route selection and final read, warns, and keeps the underlying cause. When there was nothing to do, the warning flag is cleared, so a failed final read gives no false warning.
- **C3:**
  - The tests and the updater contain no reference to `.gnd-planning`, `inputs.json` or `expected.json`; the cases are copied in-line as `_INPUTS`.
  - Section 1 of the guide matches what the code does.
  - The component catalog entry is updated.

**Readers I tried and the inputs I used:**
- `_normalized_version`: the 13 banners above, including `1.2.3...`, `1.2.3-`, `1.2.3, core 1.2.3+b5`, `1.2.3.`, `1.2.3-rc.1.x`, `1.2.3²` and a full-width dot. Only the false confirmations in F1 are wrong; the others either give the right answer or err towards a mismatch.
- `installed.partition("+")`: npm versions have at most one `+`, and a second `+` in the banner makes the reader return nothing.
- `_npm_latest`'s character check is unchanged from before. The inventory reader now uses the JSON parser and checks that `dependencies` is an object, which is correct.

## 3. What I could not check

- I didn't run the real npm, curl or bash, or any real vendor `--version` output, because the brief forbids it. Real banner formats are therefore inferred.
- I didn't run SIGTERM or an OS-level kill of `npm install -g`.
- I didn't re-run the spec's COMPAT, GUARDS, INDEX, LINT or TOUCHED checks.

VERDICT: CHANGES_REQUESTED
