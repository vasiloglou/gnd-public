# Review: phase-1-r1 (`1160a894` → `85f9ab53`)

All nine files match the SHA-256 values in the brief. `git diff 1160a894 85f9ab53` also hashes to the `diff.patch` digest (`83101329…`), so I reviewed the bytes the brief names.

I ran stubs in memory with `.venv/bin/python -I -B`. They replace `_text`, `_run`, `_npm_latest`, `_command_version`, `_https_bytes`, the ownership checks and the Qwen status/select functions. They wrote nothing, made no network calls, ran no installer and didn't read any real settings. The updater tests pass: `pytest -q tests/test_update_review_harnesses.py` gave 83 passed.

## 1. Findings

**F1 (low; the regex is old, but this change now depends on it for build comparisons).** `update_harnesses.py:296` (`_VERSION_TOKEN`), used at `:369` and `:372–383`.
- **What is wrong:** The pre-release and build part uses `[0-9A-Za-z.-]+`, which allows an empty identifier at the end. So a version at the end of a sentence keeps the full stop as part of the token.
- **Input:**
  - inventory `2.1.0+abc.1`
  - banner `Claude Code version 2.1.0+abc.1.`
  - registry `2.1.0`
  - the install changes nothing
- **What happens:** `_normalized_version` returns `2.1.0+abc.1.`. Check reports `mismatch` with no `reason`. Each apply runs `npm install -g @anthropic-ai/claude-code@latest` and exits 1 with `claude: version mismatch`.
- **What should happen:** The status should be `build-unverified`, with no install. The same input without the trailing full stop gives that result: no npm call, exit 1, and the build-metadata reason.
- **Consequence:** This is the endless reinstall the phase is meant to stop, and the error gives no reason. The same input also escapes the inventory-only-build diagnosis, because `"+" in reported` is true.
- **Same flaw elsewhere:** `v2.1.0-rc.1.` gives `2.1.0-rc.1.` and `2.1.0+abc..1` is accepted as is. Semantic versioning doesn't allow empty identifiers.
- **Suggested fix:** Make each identifier non-empty: `[0-9A-Za-z-]+(?:\.[0-9A-Za-z-]+)*`.

**F2 (low; the spec doesn't require this).** `update_harnesses.py:605`.
- **What is wrong:** Only `UpdateError` and `OSError` are caught.
- **Input:** a stubbed `npm install -g @openai/codex@latest` that raises `KeyboardInterrupt`, as Ctrl-C or SIGINT would during the install.
- **What happens:** A Python traceback, empty stdout, no JSON and no "may have changed … Run --check again" warning.
- **For comparison:** a timeout at the same step gives exit 1 and the warning.
- **Consequence:** An operator or automation that interrupts an update gets no partial-change warning. The spec defines interruption as a failed command, so this is advisory.

**F3 (style).** `update_harnesses.py:382–383`.
- **Input:** inventory `1.2.3+b5`, banner `kimi 1.2.3`, registry `1.2.4`.
- **What happens:** The reason is "the executable does not confirm the build in the npm inventory", even though the package is also a release behind.
- **Consequence:** If the install has no effect, the final error steers the operator to the guide's advice to stop retries and compare banners, rather than to the outdated release. This matches the spec's wording, so I'm labelling it style.

## 2. What I checked and found true

**C1**
- Only an exact, case-sensitive match of all three strings is `current`. Both tests and probes cover `Build.5` against `build.5`, a different build, and a different pre-release.
- `build-unverified` happens only for npm, and only when inventory and banner agree and npm omits nothing but the build.
- Each package is skipped on its own.
- Mixed probe:
  - native Kimi current, Codex outdated, Gemini `3.0.0+Linux.7` against `3.0.0`, Qwen `0.9.0-rc.2+b1` against `0.9.0-rc.2` with its route inactive.
  - Check exited 0 with no calls.
  - Apply made exactly one call, `install -g @openai/codex@latest`, then bash with the pinned installer, then route selection.
  - After apply, Codex was current and Gemini and Qwen were still `build-unverified`. Qwen's "route inactive" text was gone.
  - Exit 1, and the error names both qwen and gemini with the reason.
- When only inventory shows a build, the package is diagnosed and still repaired once per apply (N15).

**C2**
- After the action, the fresh snapshot decides the exit.
- When the registry moves after a skipped package was read (Gemini advertises `3.0.1` before the second read), the result is exit 1 with `gemini: version mismatch` and both snapshots.
- Native Kimi with a local build against a release without one gives `mismatch`, never `build-unverified`.
- Qwen's route is only part of `current`; `version_status` stays separate.
- Warning behaviour:
  - A timeout after the npm step gives the warning.
  - Changing only the route and then failing the refresh gives the warning.
  - A refresh failure when nothing was done gives no warning.
  - A digest refusal comes before any change and gives no warning.
- The `ContextVar` is reset in `finally`, so state doesn't leak between `main()` calls.

**C3**
- The tests build their own inputs; nothing reads `.gnd-planning` while the tests run.
- The rows N01–N17 match the spec table, including the npm arguments and exits.
- The DIRECT failure injections (route, refresh, malformed inventory, missing source, pin) are present, as is the 64 KiB cost test.
- The guide's §1 text matches the code.
- The symbol line numbers in `skills.md` (64, 79, 554) match the file.

**Code fitted to its examples**
- `installed.partition("+")` matches the version format, which starts build metadata at the first `+`. I tried `1.2.3-rc.1+b+x`; it is classified correctly.
- `"+" not in reported` is fine for any well-formed token.
- `_VERSION_TOKEN` breaks on a trailing full stop (F1). I also tried `codex-cli 0.5.0+b.1 (node 22.1.0)` (correct), `2.1.0+ABC.1` (correct) and a trailing newline (correct).
- `Codex (rust 1.80.0) 0.5.0+b.1` returns `1.80.0` because the first match wins. That logic is old and unchanged, and no such banner is known, so it's style only.
- I found no branch written for one literal name and no duplicate matcher.

## 3. What I couldn't check

- Real npm, registry, banner or installer behaviour: the brief ruled these out.
- The real `subprocess` and file-system paths: my probes replaced the ownership and Qwen file functions. The committed tests cover these with temporary paths.
- Signals other than SIGINT.
- Whether real vendor banners ever end with a full stop, which decides how likely F1 is in practice.
- An older issue that is out of scope as "version ordering": if installed `1.2.0` is newer than latest `1.1.9`, apply runs `@latest`, which downgrades the package, and exits 0.

VERDICT: APPROVE
