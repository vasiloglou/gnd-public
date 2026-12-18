# Phase 4 independent review

GLM-5.4 approved the repair with five observations. The independent reviewer read the packet, including test outcomes, without running the code. Supervisor checks below ran on the same application bytes. The earlier review concerned a different revision.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Conservative add and subtract refusal | yes | hardening | deferred | — | At two equal Decimal operands of 10^-37 the reference gives 2 times 10^-37 and zero. The private guard returns unsupported-precision for each because the unreduced denominator is 10^74. The 38-digit intermediate proof admits no such product. Consider a common denominator proof before extending eligibility. |
| 2 | Decimal mod bypasses intermediate checks | no | hardening | rejected | — | terms.analyze_term returned semantic:term-argument-type on the Decimal operand pair. The exact-kind branch at terms.py lines 428–435 excludes Rational mod too. Only Integer mod is required. |
| 3 | Pre-filter work in the exact term path | yes | completeness | deferred | — | A relation of pairs (i, 100000) for 0 through 100000 filtered by equal columns returned (100000, 100000) with Integer. Canonical Decimal text gave resource-limit. The term path would transfer 100001 candidates before filtering. The phase requires the Integer case and retains a 100000 work ceiling. Record this limitation for close and revisit safe SQL predicate pushdown before broadening coverage. |
| 4 | Public and private refusal order at 10001 rows | no | hardening | rejected | — | extension_request rejects max_rows 10001 with ValueError before public dispatch. A direct private String less-than request returned resource-limit at 10001 and unsupported-feature at 10000. The predicted public unsupported-feature at 10001 is unreachable. |
| 5 | Recoverable reasons repeated | yes | hardening | deferred | — | Both sides in derivation_backend_process.py lines 179 and 269 use the same three reasons. Centralize them during joint supervisor integration and retain refusal reuse tests. |

No demonstrated wrong answers. The measurement ledgers are bound separately. The close panel should evaluate the exact-term coverage limit against the original plan and assess admission independently.
