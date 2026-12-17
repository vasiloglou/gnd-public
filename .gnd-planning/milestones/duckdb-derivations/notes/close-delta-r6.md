# Changes since round five

The approved plan is unchanged. [Phase 4](phase-4-spec.md) supplements the original criteria. Use the current results and checks for every assertion about execution. Earlier measurements, acceptance decisions and reviews describe earlier revisions only. The phase repair remains distinct from a joint backend release. The earlier round is [recorded here](reviews/close-r5/FINDINGS.md).

## Independent review of the repair

GLM-5.4 reviewed the code diff and tests, with the benchmark summary and verification. One reviewer is one reviewer. The owner authorized this review separately from the original repair decision. The pending labels in the immutable verification record describe the point before this review. The raw ledgers are linked from the current results. The following disposition is the supervisor's assessment.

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

## What the measurements cover

DuckDB 1.5.5 uses a private prepared snapshot, one thread, a 256 MB engine limit and no spill. The request has five seconds and a separate second for cleanup. Candidate work before deduplication and returned cells are each capped at 100,000. A session can hold a larger asserted relation. Look for a selective filter in the large input control. A clean reset leaves base tables available after ordinary refusals. The worker can read one extra row to expose overflow to the public caller. The encoded transfer cap is 8 MiB.

The covered exact terms must stay within 38 decimal digits on both numerator and denominator, including nested intermediate results before cancellation. Integer storage uses signed 64 bits. Count, sum, min, max and average use distinct contributions and guarded native arithmetic. A specified count domain includes zero contributors. Extended numeric and explicit domain limits apply at 10,000 bindings. Neither general floating division nor arbitrary recursive SQL is claimed.

Recursion covers one binary linear closure over asserted String pairs. Cases include diamonds, cycles, an empty input, later negation and refusal before returning an incomplete closure. A private registry exercises the public API. Other engines, admission to the default registry and the existing constraint path are outside this independent decision. Earlier reports each lost 19 String joins. Only current, complete reports justify the workload comparison. Cumulative live RSS is sampled and cannot show a process tree peak.

## Source and test evidence

- docs/reference/duckdb-derivations.md at f18b9725eb69a3b521cf117beda04d0993adae3f71c6fd2c012a060bdda18233
- src/gnd/derivation_backend_duckdb.py at 35f4df363bf0beb1d2406cf1a03c49975ec786eac4b0b7280dc84480eddc9240
- src/gnd/derivation_backend_duckdb_numeric.py at e23e563aecad2f30fa8b64a23f37b2df73072f048c7f9541408ff4e7905ebadc
- src/gnd/derivation_backend_process.py at ba351ac6aab3581e4db65e0122c7899ceeed6ba190affdbc87bfc84dc765152b
- tests/fixtures/derivation_backends/duckdb/phase-4/dynamic-query-successor.json at 4fb3c7bd9e05c655eacc83f7b6a3f3cad118c3942567ed042d6a8088d3e0115f
- tests/support/pyrel_application_successors.py at ea313740686c4c6a9a1ed8ef0f57d8bfe629e6c5464f5a74a4c2ccb51d28a0b0
- tests/test_duckdb_derivations.py at c7e686f5e4f07464bf2b539136d83c1b302af416ecac46cd0b1566700da8f450
- tools/measure_duckdb_derivations.py at 5cebe7e7c29952ed8fbb97326eb33fb9948e18e11c067aecb3ccf849893638be

## Historical audit

Each record was checked against its introducing commit and each bound file against the blob at that commit. Later changes do not alter earlier findings. The manual staged checks and identical Ruff exception apply to this phase. The ontology scope and exclusions are missing, so ontology admission remains advisory. Keep #443 open. Four valid responses in this round are required.

- 001-plan-gate.md introduced by 0867e9398c7e61f27ac4b5b7bc283cc48ae799a1. Record SHA-256 989c964c7f1491eb57fbfcfe3198e124eb1fd67b78d3848aebcf16e040e489bd.
- 002-phase-1.md introduced by 9329bbc4f32834c161fe7312e908946926890b1e. Record SHA-256 b40ab6e2c1568514171554058d04b620bdcafa72f09295d87df3593f97a720ca.
- 003-phase-2.md introduced by 6685c5571cc2f04de8e43490de42bd381802124a. Record SHA-256 690a13e9ce7a2b58111560c7bae5a691e947d0ed54a1e4ca11134f70bb5cc58c.
- 004-phase-3.md introduced by eed8b002195ca4b84b603424b55c8e61e2f71ff6. Record SHA-256 e36966ade656bfd64e18633be20942cb952d1ad718f1dab9d21902020430dc54.
- 005-phase-4.md introduced by 76d1d3de573597cdaab0107b2eef853bc1bbb6b6. Record SHA-256 d3bfb7a03522a36eac810d711af5e7cf0119e3265ae90bf2506ecb165f464701.
