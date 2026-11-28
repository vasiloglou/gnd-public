# Native numeric replay results

From repository root run `.venv/bin/python .gnd-planning/milestones/exact-numeric-aggregates/evidence/integrated/replay.py`. Python 3.14.3 and GND 0.5.2. The checked-in tests/fixtures/exact-numeric/integrated.orm.yaml model has SHA-256 aea15147f3b862728d88a40dc10946e0d2a35e419939dba291417856ef8ffa62. The matching integrated.json population has SHA-256 f48bbf44c977c2d0d6fecfa6ed9cd71d06614d43f516c74c40e3c854d149b414. The script checks complete extension rows against separate Python Fraction keys, Decimal values and set-based contribution rosters.

| Native observation | Expected and measured |
|---|---|
| Duplicate catalog keys 1/2 and 2/4 | One group, count 2 |
| Catalog key 2/3 with no readings | Count 0 |
| Out-of-catalog contribution 9/1 | No count group; ordinary decimal sum 18014398509481984.03 |
| Decimal tenths, including a repeated representation | Sum 0.3 |
| Guarded rational 1/10 + 2/10 = 3/10 | Pass |
| Reversed input order | Identical full extension payload |
| Perturbed claimed count | Native check exit 1 |
| Omitted catalog coverage | COUNT unavailable; independent SUM complete |

The previous ordinary Number check over two distinct literal decimal tokens reads JSON bytes, and exits 1 under both revisions. The entire versioned legacy report serialized identically on pre-milestone 6eee0b51 and the final numeric runtime. SHA-256 a195e2ce52d965a64eaa546f73793ff13175bc360fe6462899ae8badda161133. The pre-milestone intake log also records an absent zero, a rejected zero claim, and the Float-sum model refusal. The final native Float sum for 1e16, 1 and -1e16 is 1.0 in either input order. Both previous binary div and the new exact rational equality are verified on the public guarded interface. Nominal and negative typed writer/readback, numeric constraint membership, input limits and stale coverage are covered separately in the phase evidence.

NA1 records 154 initial focused passes, 1050 shared passes plus a transient checkout-copy failure and two optional deselections; the failed check passed in isolation. All 44 certificate checks passed. NA2 records 1078 shared passes with two optional deselections, 258 synthesis and Ossie checks, 51 semantic checks, and 20 final focused cases. NA3's 107 initial focused checks and 995 shared checks passed, two optional cases deselected for the latter. The final numeric suite covers candidate and bit limits, absent partial rows, mixed-kind refusals, nearest-even ties in both directions, signed underflow, minimum positive subnormal and binary overflow. The public projected-head test checks nearest-even rounding in a real native derivation.

All three independent phase reviews and the plan panel dispositions are retained under this milestone. The evidence establishes native Python behavior for standalone scalar roles, not external numeric execution, certificate expansion, deployment or release. Exact COUNT domains are explicitly refused by existing COUNT certificates and unsupported rules exports. Third-party reporter confirmation, external engine precision and performance outside the documented bounds are unverified.

The complete integrated replay ran against source 2ddb62575cee7fccfa5f2ffe291712c35145aa71, the same source packaged in the verification wheel. Running the replay against its extracted wheel contents with the existing interpreter dependencies produced byte-identical JSON. The wheel digest and both JSON reports are in evidence/integrated. The final NA3 focused selection passed 20. The independent reviewer used git archive of 01a447b9 and manually confirmed rounding, overflow and 10,001-contribution refusal. Subsequent unit tests and the post-review 105-test selection verify the fixes. The tests exercise both real default cardinality boundaries and a lower configured limit to force partial-path exhaustion across multiple groups.
