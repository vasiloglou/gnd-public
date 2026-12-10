I checked the hashes first: all four files match the brief, so this review covers the bytes it names. The code meets the approved exact-string contract. One part of claim C1 holds only for a hand-built registry, not for a package published with npm 11.12.1.

## 1. Findings

**F1 — Claim C1 holds only for a hand-built registry document; npm's own publish removes the build suffix (not a code defect, but it affects the contract).**
- The code `_snapshot` compares `installed == latest` exactly (`update_harnesses.py:370`). That is what decision D1 approved, so this is not a defect against the contract.
- The `npm ls -g` half of C1 is supported. npm 11.12.1 reads installed manifests without its version-cleaning step, so the installed `package.json` version comes through verbatim (`@npmcli/arborist/lib/arborist/load-actual.js:269`).
- The `npm view version --json` half holds only when the registry serves a hand-written package document (packument). npm 11.12.1's own publish code rewrites the version first (`libnpmpublish/lib/publish.js:77-84`). Running npm's bundled semver: `semver.clean('1.2.3-rc.1+build.5')` returns `"1.2.3-rc.1"`.
- So for a package published with npm 11.12.1, I expect `npm view` to report `1.2.3-rc.1`. By my reading, the packed tarball keeps the original `package.json`, so after install `npm ls -g` would report `1.2.3-rc.1+build.5`.
- **Consequence:** an npm-installed Kimi release published with build metadata would show `current: false` forever. `--apply` would reinstall it and then fail its "all current" check (`update_harnesses.py:561`).
- **Coverage gap:** no test covers this direction (build suffix in the inventory, none in `latest`). `test_npm_unadvertised_build_is_not_confirmed_current` tests the opposite case: suffix in the banner only.
- **How to reproduce:** publish a fixture with version `1.2.3-rc.1+build.5` to a loopback registry using `npm publish`, not a hand-written packument. Then run `npm view <pkg> version --json`. I only read the npm source and ran `semver.clean`; read-only mode stopped me from creating the fixture.
- **Decision needed:** this is for the owner, not the code. Either accept the behavior under D1, or record that npm-published builds cannot be confirmed current.

**F2 — A banner ending in a full stop is read with the full stop (existing behaviour, now also for combined versions; hardening).**
- `_VERSION_TOKEN.search("kimi 1.2.3-rc.1+build.5.")` returns `'1.2.3-rc.1+build.5.'`. It should return `'1.2.3-rc.1+build.5'`.
- That fails the `_normalized_version(command_version) == latest` check, so the harness shows `current: false`.
- The old regex already did this for single-suffix versions such as `1.2.3-rc.1.`. The approved grammar keeps those permissive character classes on purpose.
- I found no vendor banner that actually ends this way.

## 2. What I checked and found true
- Hashes match. The diff from `24bcf34a` changes only the updater script and its tests, and the working tree matches `ec266c0a` for both.
- The token grammar is defined once and used by both readers. The endpoint reader decodes and strips before a whole-value match; the banner reader searches. The function signatures are unchanged, and npm's reader and `_snapshot`'s ownership and routing checks are untouched.
- Results: `uv run pytest -q tests/test_update_review_harnesses.py` gave 35 passed; `ruff check` on both files reported no problems.
- The tests assert `installed`, `command_version`, `latest` and `current` separately, on both the native and npm paths. They cover the identical case and cases that differ only in build, only in pre-release, or only in case. Cases from the plan gate are present: a dangling `+` is rejected, and so is trailing text.
- Matchers I tried and what they returned:
  - **`_normalized_version` (banner search):**

    | Banner input | Returned | Correct? |
    |---|---|---|
    | tab before, newline after, mixed case `RC`/`Build` | the exact string | yes |
    | `v` prefix | version without the `v` | yes |
    | trailing `, built 2026` | version only | yes |
    | non-breaking space then `(native)` | version only | yes |
    | `1.2.3-rc.1++build` | `1.2.3-rc.1` | acceptable |
    | `1.2.3-+x` | `1.2.3` | acceptable |
    | `-linux` after the build | included in the version | permissive, existing behaviour |
    | `1.2.3+build.5-rc.1` | whole string, as build only | permissive, existing behaviour |
    | `01.2.3` | accepted | permissive, existing behaviour |
    | `1.2.3-réc+b` | `1.2.3-r` | non-ASCII; cannot match `latest` anyway |
    | Arabic-Indic digits | accepted, because `\d` covers Unicode digits | style; unrealistic |

  - **`_VERSION_TOKEN.fullmatch` (endpoint):** rejects `1.2.3-rc.1+`, `1.2.3+b+c` and `1.2.3-`. It accepts `1.2.3-.`, `1.2.3+..` and `1.2.3-rc..1+b`; that looseness is the existing behaviour, and full SemVer validation was ruled out of scope.
- **Style:** `test_npm_unadvertised_build_is_not_confirmed_current` writes out the literal `"@moonshot-ai/kimi-code"` instead of taking it from `HARNESSES`. It matches today (`update_harnesses.py:71`).

## 3. What I could not check
- I did not run an end-to-end `npm publish` → `npm view` / `npm ls -g` fixture, because the read-only rules forbid creating files. F1 rests on reading npm 11.12.1's installed source plus running `semver.clean`.
- I did not query the live npm registry or the Kimi endpoint (no live contact).
- I did not run `scripts/test_affected.py` or the structure and inventory guards. They were not needed for this question.

VERDICT: APPROVE
