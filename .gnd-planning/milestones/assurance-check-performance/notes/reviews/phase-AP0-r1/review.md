<!-- Edited by review_tool.py sanitize: 1 absolute path(s) replaced with <repo> or <home>. The reviewer's words are otherwise unchanged; run.json holds the SHA-256 of the original. -->
The review is done: **VERDICT: CHANGES_REQUESTED.** The timings in the write-up match the raw rows, but the evidence-freshness control and the broken-counter, missing-sample and false-label controls don't do their job, and AP0 doesn't give AP1 a timing target it can plan against.

All 11 named files matched their SHA-256. I edited nothing. Plan mode blocked file writes, so I didn't run pytest, the replay or the synthetic-release fixture. Instead I ran in-memory experiments against the harness and the real source.

## Findings

**F1 — C2 refuted: the mutation/recovery test can't tell whether the evidence reader is fresh** (`tests/test_assurance_check_measurement.py:52-59`)
- Evidence only counts as available when its roster digest matches a fresh producer walk (`src/gnd/assurance/core.py:563-568`). Editing `core.py` changes that walk's result, so the test passes on the producer check alone.
- An evidence cache that never invalidates still passes. So does a memoized producer while the evidence reader stays fresh. The test only fails if both are broken.
- It never changes a file that exists only in the evidence bundle, which is where a stale evidence cache would change the public report.
- It never makes a same-size edit with the timestamp restored, which plan §6 asks for. Appending `\n` changes the size.
- Its "fresh" comparison (line 59) runs `api.check` in the same process, which shares `_assurance_cache`.
- Consequence: an AP1 that dropped the fingerprint roster walk (`evidence.py:331`) for file-stat checks would still pass. I didn't run this repro because it writes temp files: make `evidence._cached_load` return its first result forever, then run the test. I expect it to pass.

**F2 — C2 refuted: the broken-counter, missing-sample and false-label controls don't exist** (`tools/measure_assurance_check.py:98-106`)
- `main()` never checks its counters. I replaced `_wire.production_identity` with a constant and ran `--mode installed --count 3 --profile`: it exited 0 with `roster_total 0` and the same report hash.
- No test covers these cases.
- In installed mode, only `replay.py:29` notices if evidence is unexpectedly available; the tool itself doesn't.
- The replay's `checks == count` check is circular, because `count` also drives the loop. Nothing checks that the JSONL holds all 22 planned rows.

**F3 — C3: AP0 doesn't give AP1 a timing target it can plan against** (`measure_assurance_check.py:27-41`)
- The profile keeps call counts but throws away the time columns, so AP0 never says how many milliseconds the producer walk costs.
- The §11.2 gate needs the candidate's slowest batch below 40.80 ms (direct) and 45.37 ms (session). The baseline batches spread by about 10 ms, so nobody can yet say whether removing the walk could clear that bar.

**F4 — C3 / §11.1: the "installed" runs aren't the installation the plan names**
- Every row has `import_root: src/gnd` on Python 3.14.3 at current main, i.e. the repository's source tree. The plan's stand-in is the PyPI 0.7.1 wheel on Python 3.13.
- The claim that the wheel has no evidence directory isn't backed by any recorded run.
- The spec asks how current main differs from 0.7.1 and which results carry over; `AP0-baseline.md` doesn't say.
- `replay.py:33` can't record a wheel run at all: making `/opt/py313/lib/python3.13/site-packages/gnd` relative to the repo root raises `ValueError`. This also counts under the standing check, since it only fits the source-tree layout.

**F5 — Standing check: callers are counted by bare function name** (`measure_assurance_check.py:35`)
- I tried two functions named `production_identity` in different files making 3 walks. The tool reported `{'production_identity': 2}` instead of 3 under two separate entries.
- Nothing in the current code has a clashing name, so today's numbers are unaffected. It would undercount any same-named caller AP1 adds.

**F6 — Low: not all walks are counted**
- Walks during the first call and the warm-up aren't counted, though plan §11.3 asks for total walks.
- The CLI path walks the roster again in `transport.producer_identity()` (`src/gnd/assurance/transport.py:45`), and the consumer list doesn't mention it.

## Checked and found true
- `src/gnd` is byte-identical between 69abaffb and both 06653874 and 56aea0f4. The tool and test didn't change after the measuring commit.
- The baseline table matches the isolated raw rows exactly, and the stated call counts match the profiles.
- Inputs load outside the timer, and timing and profiling run in separate processes.
- In each mode the timed and profiled runs give the same report hash. All 61 uncovered scope IDs are kept when evidence is unavailable.
- The two populations give different reports (`coverage` differs), so that control does catch a session that returns the wrong population's report.
- The synthetic positive fixture really authenticates.
- Standing-check matchers: the profile lookup by function correctly follows a patched copy; the caller-name key breaks (F5); the replay path handling breaks (F4). The change adds no regular expressions.

## Not checked
- I didn't run pytest, the replay or the fixture, because they write files and plan mode forbids writes. F1's repro is predicted, not run.
- I didn't install the 0.7.1 wheel on Python 3.13, and I didn't re-time anything on this machine.

The full report is in `<home>/.claude/plans/read-users-nikolaosvasiloglou-greedy-yeti-of-71214b0b-7d0a-47bf-b709-ce6a5e75ab19.md`.

VERDICT: CHANGES_REQUESTED
