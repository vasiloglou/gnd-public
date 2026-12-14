<!-- Edited by review_tool.py sanitize: 1 absolute path(s) replaced with <repo> or <home>. The reviewer's words are otherwise unchanged; run.json holds the SHA-256 of the original. -->
I've finished the round-2 review. **Verdict: approve.** Neither claim, C1 or C2, has a blocker for the committed AP0 evidence. Four findings follow; fix F1–F3 before AP1 or AP2 relies on the benchmark. I edited nothing: the review is saved only in the plan file named at the end.

All 21 SHA-256 values in the brief matched. `src/gnd` is byte-identical at 69abaffb, 06653874 and HEAD.

## Findings

- **F1. The replay can record the wrong revision** (`evidence/AP0/replay.py:28,56-58`, found by reading only). Both `benchmark_revision` and `runtime_revision` come from `git rev-parse HEAD`, and nothing checks for uncommitted changes. With an uncommitted edit to `src/gnd/api.py`, all 22 rows would be labelled with HEAD even though they measured different code. Plan §9 and AP2's paired comparison depend on this label. Fix: refuse to run, or record the tree as dirty, when `src/gnd` or `tools` has changes.

- **F2. With `--candidate`, the available mode still demands today's walk counts** (`tools/measure_assurance_check.py:105-111`, reproduced). It requires exactly one producer walk and one fingerprint walk per check. Plan §2 invites sharing one verified digest within an operation, and §11.3 says an available result only *may* keep a producer walk. On the committed available profile row:
  - one fingerprint walk per check alone → rejected;
  - one producer walk per check alone → rejected;
  - both, as today → accepted.

  A permitted AP1 design would make the benchmark fail. Since §11.2 requires the same benchmark file on both revisions, changing the check later means rerunning the baseline. Decide this now.

- **F3. The committed baselines predate the 9b91c222 repair** (reproduced).
  - All 44 rows in `isolated-baseline.jsonl` and `baseline.jsonl` fail today's `validate_row`, because they lack `candidate` and `package_version`. With those two labels filled in, all 44 pass, so the measurements stand.
  - They also have no `batch` field, yet `AP0-baseline.md` says AP2 "compares its corresponding batches", so batches can only be matched by row order.
  - `runtime_revision` holds the benchmark commit 06653874, not 69abaffb.

- **F4 (low). A standalone run from a parent directory publishes part of the path** (`measure_assurance_check.py:91-92`, reproduced). Run from `/`, a package at `/Users/alice/pylibs/gnd` is recorded as `Users/alice/pylibs/gnd`, which includes the username. The replay always runs from the repo root, so its output is unaffected.

**Optional extensions, no defect shown:**
- The route label isn't checked against anything observed: a direct row relabelled as session is accepted.
- Within a row, the uncovered scope IDs only need to be a non-empty list; consistency is checked only across rows.
- The mutation test covers only same-size edits; added, removed or symlinked members and root changes are left to AP1.
- The replay creates its output file before running any job, so a failed run leaves an empty file that blocks a retry at the same path.

## What I checked and found true

- **C1 holds.**
  - The test catches a frozen reader. I traced four other kinds of stale reader through the code: one frozen higher up in the checking service, one frozen only on "unavailable", one that lags by a call, and one cached only inside the session. The test catches each, either through its expected-availability label, which doesn't depend on the reader, or through the session = direct = fresh comparison.
  - The validators reject:
    - missing, boolean or NaN counters;
    - unknown callers;
    - partial mint counts;
    - uppercase hashes;
    - contradictory availability or candidate labels.
- **C2 holds within the replay.**
  - The 22 jobs match the approved roster. Each child must print exactly one line.
  - The installation details must agree across rows, and direct and session must give the same report in each mode.
  - The F5 repair keeps distinct callers separate, and their counts must add up to the total.
- **Wheel layout:** I ran the available mode on the cached 0.7.1 wheel, which was never recorded before. It found evidence and made one producer walk and one fingerprint walk per check. `wheel-check.jsonl` passes the current validator.
- The medians and ranges in `AP0-baseline.md` match the isolated baseline exactly.
- `tests/test_assurance_check_measurement.py`: 30 passed in 67.92s.
- **Standing check:**
  - Import-root path handling: tried an egg install, running from `/`, running from the home directory, and another checkout. Only F4 resulted.
  - Replay's "is it under `src`" test: tried a dirty tree, by reading only. That is F1.
  - Caller keys: tried same-name functions in different files. Correct.
  - No regular expression or parsing of rendered text was added.

## Not checked

- I ran no full timed 22-job replay; the tests forbid it and timing was out of scope.
- F1 is from reading only, since I couldn't modify the tree.
- I didn't verify where the cached 0.7.1 distribution came from.
- Overlapping calls and changes mid-read are deferred to AP1.

VERDICT: APPROVE

The full review is in `<home>/.claude/plans/read-users-nikolaosvasiloglou-ethereal-cerf-of-f7df1f23-afba-41c7-809e-91725e6601db.md`.
