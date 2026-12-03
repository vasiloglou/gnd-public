# Review brief: the milestone close

You are an independent reviewer, working in a different tool from the one that produced
this work. Nothing here asks you to agree with it. Answer from the files themselves, not
from any summary of them, including this brief's.

## The question

Does the NJ1 phase implementation meet the r5 exit criteria on these exact bytes? Review the newly added comparator, calibration, monitor, fixtures and scorer as phase code. The only modified pre-existing implementation file is tools/gnd_layers.json with the two numeric module registrations. Look for code fitted to examples, use a legal development or synthetic counterexample and give an executable reproduction for each blocking issue. Do not run either policy on held-out inputs. Check the owner signoff, independent certificates, raw A/A and shipping gates. Distinguish present defects from NJ2 or NJ3 responsibilities. Include limits, checks and verdict.

## Claims to test

The author claims what follows. For each, try to show where it is false: a claim is
met only if you looked for the case that breaks it and did not find one.

- C1. The frozen comparator agrees with independent exact enumeration and checker replay.
- C2. The retained A/A evidence meets r5 on every required replica.
- C3. An invalid experiment or wrong candidate cannot ship under the signed manifest.

## The change under review

The files below, as they stand at `6560f4400d0b` with uncommitted changes.

## What to read

Paths are relative to the repository root, the directory you start in. Before you rely
on a file, check its SHA-256 (`shasum -a 256 <path>`); if one differs, say so first in
your answer: you are not reading the bytes this brief names.

| File | SHA-256 |
|---|---|
| `.gnd-planning/milestones/numeric-join-discovery/notes/phase-NJ1-spec.md` | `c370b991047ca84bebdc757d3cf116e7a5d1c7a99dbd1d5777cfc1e3bedd9ec0` |
| `.gnd-planning/milestones/numeric-join-discovery/notes/numeric-join-discovery-plan.md` | `ac2dca7ebdd9579d4d66e0da6d9d9d4ae4d1c1aef1b67cafe3c722a028b99552` |
| `src/gnd/discover/numeric_join.py` | `32accbadfbb5589f4cdd6c701829c7138b7cf4b2d296d8ab27189295964f081b` |
| `src/gnd/discover/numeric_search.py` | `c3d1631c83b1b55cca7eb6df37d6a79343d5cbf3ee474e8e510a48ea929eedc9` |
| `tests/test_numeric_join_baseline.py` | `7ee25c83129c19a90b6e7c7a4b444bac1262e3882ab826d21db90a746fcf8b19` |
| `tools/gnd_layers.json` | `c46e66b193cbda1a3b3fc7456366dea53fcfc080eefa0caf9db99d8d20db2ee9` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibrate.py` | `98758c377dcc101cf22cf2baf01da8842bf21df4121a04661ade771686fa1813` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/evaluation_manifest.py` | `fe59fafee4baec8613f9db8490e487ef0bd2aeff3c131c605667bf3ce2d20db7` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/fixtures.py` | `66e095dab73e2cb8d1a3f3a0b86cd9ec32e33af74d3c1df23839ba8acdcd78ca` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/profile_paths.py` | `27b6d2afdb0454890cc80262c8211c623c222ddc4a77653fd202c8172a423ee3` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/report.py` | `e6f9e6a9cc114310968a3b4ef028d27e1be4a938f6a8bd8e29020c2f92f65ba9` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/shipping_scorer.py` | `d1c1aa6a0375e2e00f90ec3cb5d0472a24b53d09220b1b87ff9d01a69bd37383` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/test_calibration.py` | `0eb00cf19ca9e384f4b8e0ad031c1ebaf224b663e50792ee0550cd28715e97f1` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/test_shipping_scorer.py` | `18a5c5567565dfc8eb951b2d0accb1e7513df5e3a5d94944584d2485afe64322` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/worker.py` | `0abb7a472ae126fe0b1c7deac4f4392aa0c6633106ec20ce26d187cc47e4ce66` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/README.md` | `dd7771f2d7b23faaf36147eecab843a83c9b7a9307a1004a3bc3867225dfd45c` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/SIGNOFF.md` | `e7165bd2c4f3a75d6fb3c05536e84d08b8f73d869796e750edf307bdb4e243c5` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/owner-signoff-r5.json` | `047d1320a1f2d0d7d48ba80c58eebe492c0a604c11a9a9284a40f2cf65fd4aab` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/dynamic-query-successor.json` | `617588f945c7c91be38863fcb08bf286e51162c7fbd94c197239794b18007e11` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/held-out-r5/certificates.json` | `9cb10028722a21ca521cb921a6b45c0bfb3c284fc23f92f705b88991d1b62773` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/held-out-r5/manifest.json` | `701e85688b5bf0f16458d446373f0669f4254f18e95c7894efa1cc55b50e84f2` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibration-03/REPORT.md` | `df584af323bc71f67c43169764179145145c797e9c226711fce0664dfe4c1602` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibration-03/manifest.json` | `91819b066dfb944eedfc3b0d15c6680a5a67c1fb51946ec3fc35350734010e37` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibration-03/scores.json` | `570ff5bb7702a2f0ae08fbc5125619a6a120fc7ff89d9fc5f86a5028b90d0929` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibration-03/certificates.json` | `350f45c9dae68ae8632b9da578e937677ae3acb7647fb1cfbcdda9aef8acfe94` |
| `.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/calibration-03/attempts.jsonl` | `6bb59529b8fac7feecb0a88949e6e954fc0824c8a36f40f45236b3f9e1d0e23f` |

You may read anything else in the repository that helps you answer.

## Rules

- Read only. Do not edit, create, stage, commit, push or post anything.
- Do not open `.env` files, keys, tokens, `auth.json` or any other credential file, and do
  not print environment variables. If you need one, name it and go on without it.
- A finding names its file and line and the consequence someone would observe. Run what
  you can to show it; where you only read, say so.

## What to return

1. Findings, each with an id (F1, F2, ...), file and line, what is wrong, the observable
   consequence, and how to reproduce it. A finding with no observable consequence is
   style: label it so.
2. What you checked and found true.
3. What you could not check, and why.
4. A last line: `VERDICT: APPROVE` or `VERDICT: CHANGES_REQUESTED`.
