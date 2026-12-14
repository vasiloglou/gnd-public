**AP2 review, round 1 (efbc5027 → 9be470e1).** All 11 files match the SHA-256 values in the brief. `git diff efbc5027 9be470e1` also hashes to the `diff.patch` value (`e6d4eb9f…`).

The AP2 example works, and the raw data supports the plan §11 default-mode gate. I found no blocking or substantive defect: every number I recomputed from the raw rows matches the results note.

## 1. Findings

Both findings are style only, with no observable consequence.

- **F1 (style)**, `docs/release-notes.md:9`. The new heading is `## Unreleased`. The page's own prose (line 7) and `tools/release_text.py:167` describe the section as `Unreleased:`, and the tests' mutation examples use `## Unreleased: something`. The release tests pass with the new heading (89 passed across `test_release_version.py`, `test_release_text.py` and `test_release_docs.py`), so nothing breaks. The wording just doesn't match the page's own convention.
- **F2 (style)**, `notes/AP2-results.md:216-221`. In the order diagnostic, report-only service was slower in only 2 of 12 pairs: pair 2 (+59.99 ms) and pair 6 (+107.01 ms). In both, report-only ran second. With n=12, a position effect can't be separated from the code path. The note already says the diagnostic cannot rule out a regression or explain the paired timings. Nothing it claims is wrong; the position pattern is simply unstated.

## 2. What I checked and found true

**Input binding**
- `src/gnd` at the baseline run (81bb99a6) is tree `018db34c…`, the same as base 69abaffb.
- The candidate run (7a7b48a7) and the head commit both use tree `fa6cf45e…`, the same as AP1 commit 1898ea85. AP1's follow-up commit efbc5027 does not change `src/gnd`.
- These are identical at 81bb99a6, 1898ea85, 7a7b48a7 and 9be470e1:
  - `tools/measure_assurance_check.py`: `2f901809…`
  - `replay.py`: `3c467186…`
  - `uv.lock`: `769eebd6…`
  - `tests/support/public_release_fixture.py`: `00eafe89…`
- Every row in both files records:
  - the runtime and benchmark revisions it claims
  - Python 3.14.7, macOS-26.6.2-arm64, package version 0.7.2
  - `import_root: src/gnd` and `session_setup: outside timed calls`

**Denominators**
- Each run has 22 rows:
  - 5 timed batches of 200 checks per default route
  - 3 timed batches of 3 checks per authenticated route
  - 6 profile rows (absent at 30 and 200 calls per route, available at 3 per route)
- No batch is missing.
- Row order confirms direct-first in the baseline and session-first in the candidate (`--reverse`).

**§11.2 gate, recomputed at full precision**
| Route (evidence absent) | Slowest candidate batch | Fastest baseline batch | Median saving | Ratio |
|---|---:|---:|---:|---:|
| direct | 9.850493 ms | 30.514083 ms | 27.508 ms | 3.884× |
| session | 24.645190 ms | 35.435049 ms | 29.577 ms | 2.220× |

- Both routes pass.
- The baseline batches trend downward (148.6 → 30.5 ms), which suggests the host was busy early in that run. The gate compares against the fastest baseline batch, so that noise does not favour the candidate.
- Every cold median, warm median and range in the results table matches the raw data.
- With authenticated evidence the candidate is slower: direct −71.170 ms (0.752×), session −50.221 ms (0.807×). Neither authenticated route passes the max-below-min test, and the note claims no speedup there.

**Walk counts**
- The profile rows match the walk table exactly:
  - absent: 30/0/0 and 200/0/0 producer/fingerprint/full-load walks before, all 0 after
  - synthetic available: `production_identity` 3 + `_fingerprint` 3 + 0 full loads, both before and after
- So C1's claim that synthetic evidence still costs both walks holds.
- Execution identities are still minted on every call (200/200).

**Scope changes and report parity**
- Every absent-evidence row in both runs has `report_sha256 a5b97335…` and lists 61 uncovered scope IDs.
- Across all authenticated rows, the assurance blocks differ only in `production_roster_digest` (`9319670e…` → `df7d79a4…`). The candidate value equals `_wire.production_identity()` on the current tree.
- I re-ran the absent-state parity probe in-process. `api.check`, a reused `EvaluationSession` and `checking_service.run_check(...).payload` agree on both populations:
  - `state.pop.yaml`: `a5b97335…`
  - `claimed-post.pop.yaml`: `849f5fd7…`

**Order diagnostic**
- All 24 rows carry digest `12a89b8b…`, and the pairs alternate correctly.
- Recomputed values match the note:
  - report-only median 287.060 ms against 320.446 ms for the full path
  - median paired difference −42.030 ms, range −183.641 to +107.006 ms
  - report-only slower in 2 of 12 pairs
- The diagnostic compares the reordered `_certify_assurance` path, where the evidence reader runs before minting. The AP1 source diff adds no work on the authenticated path, so the paired slowdown is consistent with separate runs on a shared host. The note does not assert a cause.

**Example and its test**
- `test_generator_example` passes.
- The page's own runner passes: `test_documented_learning_path[api]` runs every `gnd-run` block, including the new one.
- The test reads the page through the existing `section_blocks` helper and runs the real block. It checks that:
  - the two populations give different reports
  - `candidates()` is a generator
  - each API returns the full fresh-service payload for each population
  - the output lines match the expected exit codes
  - the session closes once, and closes again when `check` raises
- The approvals model has no includes, so loading through `as_file` is sound.

**Docs:** the API reference and release note match the AP1 behaviour. They make no promise of a latency figure or a release date.

**Standing check (code fitted to its examples):** the change adds no regex, split or slice. The only matchers are the existing heading lookup in `section_blocks` and the test's `b.info == "python"`. I tried three inputs the fixtures lack:
- a fence written as `` ```python `` followed by a trailing space
- a `~~~~python` fence
- a heading followed by two trailing spaces

All three were read correctly. A fence with other info, such as `python3`, would make the test's single-block unpack fail loudly, so it cannot pass silently.

## 3. What I could not check
- I did not rebuild the authenticated synthetic fixture, because the brief forbids writes. So two claims rest on the diff alone:
  - The deep-copy replacement reproducing the old digest `cfedb4df…`. The raw rows hold only the assurance block, not the full report. I confirmed that only the roster field differs.
  - The available-state parity digests `12a89b8b…` and `d811b4df…`.
- I made no new timing runs, so I can't say whether the authenticated slowdown repeats.
- I did not run the spec's broader affected and structural test sets, or Ruff.
- Timer behaviour inside `replay.py` was read only, not re-run.

VERDICT: APPROVE
