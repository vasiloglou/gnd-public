# R9 milestone execution readiness

Execution was requested with `auto=true` for **SAT and SMT for GND Rule Discovery**. The owner selected the maintained light six-seat panel for the r9 plan. The selection covers the r9 plan, NJ1 supporting spec and rubric. The plan SHA-256 is `e3952358461268fa2cf305baf233236f4df1f8e38d0cddcd0f12cec9a8ef6c4c`; the submitted NJ1 context SHA-256 is `05f4035bd469db1afc7ef4ac2ddc0766f5cf022e1f0fc4588c090ea6372c128f`. The historical r5 manifest receipt binds a different executable, policy and packet. The next held-out reservation requires the future integrated build and its signed packet.

| Phase | Prerequisite and evidence on entry | Remaining work |
|---|---|---|
| NJ1 | The standalone integer join, exact search and development tests exist. No NJ1 completion record exists. | Integrate the public selector and service, define candidate identity and partial-rule slots, prepare the r9 grader/custody path and verify the handoff. |
| NJ2 | Depends on NJ1. The two synthetic pilots accept hand-written rules. | Complete hypotheses that GND generated via optional standalone SAT and Z3 paths. Verify questions, nonnumeric rule interactions and checker results. Freeze the integrated candidate. |
| NJ3 | Depends on NJ2, an independent post-freeze draw, exact packet signoff and reservation. | Collect and grade the 216 numeric cases and the separately identified solver-feature cases. |
| NJ4 | Depends on NJ3 passing. | Compare both installations and all applicable sealed outputs, complete mixed-family coverage and document the shipped CLI. |

## Development checks on entry

- `.venv/bin/python -m pytest -q tests/test_numeric_join_baseline.py` exited 0 with 11 passed.
- `.venv/bin/python -m pytest -q tests/test_discover_guarded_join.py .gnd-planning/milestones/numeric-join-discovery/evidence/NJ1/test_close_repairs.py` exited 0 with 27 passed.

## NJ1 integration points

The existing public parser accepts `fact-type` and `guarded-join` as opt-ins. The service already batches admitted candidates for the ordinary GND checker. The numeric worker creates guarded comparison rules and retains source pairs on the matched bindings. Connect that worker to the existing service and preserve the default family tuple, candidate budgets, reference redaction and family-local refusal behavior. Existing guarded-join identity handles atom and absence consequents. Numeric comparisons need their own identity handling to avoid conflating keyed equality with projection-set equality.

Use the numeric baseline tests as the search oracle and add installed-entry-point tests for rule output, a conditional template with unfilled slots, mixed families, a refused join and missing optional solver packages. Test the baseline grader/custody on development cases, including an external stop and a rejected pre-freeze draw. Those tests do not open a held-out reservation.

A direct CLI probe on this checkout exited 64 during argument parsing and identified `numeric-join` as an unknown family. This reproduces the missing entry point independently of the passing helper tests. A successful NJ1 integration must admit the family, validate its role selections and reach the ordinary checker with real development facts.

The current checker can express a Boolean guarded fee through two ordinary guarded constraints with the same typed join and complementary Boolean role literals. A four-key synthetic development probe produced two passes with two bindings each. Increasing the total by one cent at key 3 preserved the inactive-branch pass and yielded one warning with offending key 3 on the active branch. This verifies a feasible checker representation. No solver generated the two rules in this probe.
