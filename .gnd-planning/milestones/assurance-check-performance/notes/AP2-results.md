# Repeated Python checks on the approvals model

Both ordinary APIs beat the §11.2 threshold with unavailable evidence.
The candidate's slowest direct batch averaged 9.850 ms against the fastest
baseline at 30.514 ms. For a session those numbers were 24.645 and 35.435 ms.
The authenticated fixture was slower in the paired run. No speedup is
claimed for that installation. Neither default median reached the issue's
5–6 ms estimate, which was a reference point rather than the acceptance gate.

## Protocol

Both runs used the same arm64 Mac, macOS 26.6.2, Python 3.14.7, GND 0.7.2
loaded from src/gnd and the same project environment. The [historical wheel
probe](AP0-baseline.md) establishes 0.7.1 Python 3.13 workload parity on
the original state. No latency comparison to that wheel is implied.

| Input | Revision or digest |
|---|---|
| [Baseline](../evidence/AP0/reverified-baseline.jsonl) at 81bb99a6 | src/gnd Git tree 018db34cde07e91feb1355168cbf2500d2aa5e3e, identical to 69abaffb |
| [Candidate](../evidence/AP2/candidate.jsonl) at 7a7b48a7 | src/gnd Git tree fa6cf45eb5105df368db6e5015f551e2b5d11d1a, identical to AP1 1898ea85 |
| tools/measure_assurance_check.py | SHA-256 2f901809939cdf30a623bc4dcd4ce647a1f84b660c38059906a5859bd2a82cd8 |
| evidence/AP0/replay.py | SHA-256 3c4671866c68eef56bb445558796231162747a2f69310dbf722f33490f69870f |
| uv.lock | SHA-256 769eebd6a3150ebe9640a8b3cfdaec5ef6ad3cb0fefd6bfd663ff326ba1410b5 |

Use clean checkouts of the two measured revisions, the same lock and
tests/support/public_release_fixture.py. From the repository root use
new output paths. The replay records HEAD and cannot detect dirty sources
itself. Check tracked inputs and untracked runtime files separately. The
recorded runs used committed runtime inputs. The program, runner, fixture
and lock matched across revisions. Retained import roots are relative.

```sh
p=.gnd-planning/milestones/assurance-check-performance
git diff --exit-code HEAD -- src/gnd tools uv.lock tests/support/public_release_fixture.py "$p/evidence/AP0/replay.py"
git ls-files --others --exclude-standard -- src/gnd tools
# At 81bb99a6
uv run python "$p/evidence/AP0/replay.py" baseline-new.jsonl
# At 7a7b48a7
uv run python "$p/evidence/AP0/replay.py" candidate-new.jsonl --candidate --reverse
```

Each 22-job run used one fresh process per job. Each process loaded
model.orm.yaml and state.pop.yaml once. Session construction was outside
the timer. Direct ran first within baseline pairs and session first on the
candidate. Each timing job measured one first check, excluded one warm-up,
then timed all calls together. Five batches of 200 per default route give
1,000 warm checks each. Three batches of three give nine each with the
authenticated synthetic release. The six profiles per revision are separate
and exclude their own first checks and warm-ups. No batch was dropped.
Other host activity varied. Separate runs on a shared machine cannot
establish that dispatch order caused the observed differences.

## Milliseconds per check

| Mode | API | Runtime | First call per batch | Cold median [range] | Warm batch means | Warm median [range] |
|---|---|---|---|---|---|---|
| Absent | direct | Baseline | 155.199, 78.689, 49.234, 30.936, 32.467 | 49.234 [30.936–155.199] | 148.621, 64.247, 37.045, 30.514, 33.074 | 37.045 [30.514–148.621] |
| Absent | direct | Candidate | 12.771, 13.815, 18.887, 13.020, 9.398 | 13.020 [9.398–18.887] | 9.816, 9.102, 9.537, 9.510, 9.850 | 9.537 [9.102–9.850] |
| Absent | session | Baseline | 251.153, 84.256, 43.169, 42.694, 56.801 | 56.801 [42.694–251.153] | 139.618, 61.521, 42.828, 35.435, 53.827 | 53.827 [35.435–139.618] |
| Absent | session | Candidate | 42.769, 51.072, 49.340, 41.401, 60.617 | 49.340 [41.401–60.617] | 24.645, 23.449, 24.250, 24.600, 23.484 | 24.250 [23.449–24.645] |
| Available | direct | Baseline | 917.697, 827.305, 704.921 | 827.305 [704.921–917.697] | 173.937, 216.774, 215.823 | 215.823 [173.937–216.774] |
| Available | direct | Candidate | 1077.466, 897.577, 841.474 | 897.577 [841.474–1077.466] | 377.127, 284.725, 286.993 | 286.993 [284.725–377.127] |
| Available | session | Baseline | 849.080, 762.173, 672.172 | 762.173 [672.172–849.080] | 442.577, 204.992, 210.618 | 210.618 [204.992–442.577] |
| Available | session | Candidate | 877.155, 922.892, 804.312 | 877.155 [804.312–922.892] | 277.815, 260.840, 212.293 | 260.840 [212.293–277.815] |

| Mode | API | Warm savings (ms) | Ratio |
|---|---|---:|---:|
| Absent | direct | 27.508 | 3.884× |
| Absent | session | 29.577 | 2.220× |
| Available | direct | -71.170 | 0.752× |
| Available | session | -50.221 | 0.807× |

Values are rounded for display only. The acceptance comparison used the full
precision in the JSONL. Savings are baseline median minus candidate median,
and ratios divide baseline by candidate. A negative saving means slower.

## Roster work and public equivalence

| Installation | Calls per API per revision | Baseline producer / fingerprint / full load | Candidate producer / fingerprint / full load | Total walks before → after |
|---|---:|---:|---:|---:|
| Absent | 30 | 30 / 0 / 0 | 0 / 0 / 0 | 30 → 0 |
| Absent | 200 | 200 / 0 / 0 | 0 / 0 / 0 | 200 → 0 |
| Synthetic available | 3 | 3 / 3 / 0 | 3 / 3 / 0 | 6 → 6 |

Both APIs minted per-call identities for every measured call. On unavailable
evidence the service drops the private execution after deriving the report.
The fresh evidence check remains. On positive evidence the producer and
fingerprint are independent and include package reads. The authenticated
fixture covers zero proved rows. It is a control for authentication and the
presence of digests, and confers no certification. Explicit execution paths
retain producer work, as verified in [AP1](../003-phase-AP1.md).

An additional parity probe loaded state.pop.yaml and claimed-post.pop.yaml
under the same model. The direct API, one reused session and
checking_service.run_check(...).payload matched on every field of both
inputs in both states, with all 61 uncovered IDs. The digest below is the
measurement tool's SHA-256 over sorted compact JSON.

| State | Original | Claimed post |
|---|---|---|
| Absent | a5b97335cde99d66b91999d1f5a88973731ee13976ad3b574e8b62a7b74757f6 | 849f5fd74a2b149dbf8067c0e14119e2ef6b6761275bd0940585488ba010f3fa |
| Available | 12a89b8b0d2140caa0caad513a238accb90a7c150dbce62ee005fce789b4938a | d811b4dffb81b037685df9663cbc17b59625b954f7c6f083bcf2ac976dd039cb |

Every absent-state original report matched the baseline hash. On the
authenticated fixture, only the production roster field changed with the
source revision. The candidate value equaled _wire.production_identity().
Replacing just that field in a deep copy of the original-state report with
the value from the available baseline row reproduced the entire old report
digest cfedb4dfbf0de5ab90a3cb372aa7647c0ff1c0d6fbf4ddc9d21b8c6b373aa3af.
The public mutation tests compare dirty and recovered reports against
independent fresh loading. New installations can be seen on the next call.

## Supplemental order check

The [predeclared diagnostic](phase-AP2-spec.md)
and [24 raw observations](../evidence/AP2/order.jsonl) compare the same
authenticated installation with service dispatch alternating within each
of 12 pairs. Payloads matched in all 24 calls. Report-only service was
slower in 2 of 12 pairs. Its median was 287.060 ms versus 320.446 ms for
execution service. The median paired difference was −42.030 ms and ranged
from −183.641 to +107.006 ms. This does not reproduce a consistent penalty
from changing order. It cannot rule out a regression or explain the paired
public timings. Keep the observed slowdown and the same two-walk cost visible.
