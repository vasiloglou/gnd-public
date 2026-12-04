# Local NJ1 phase-close checks

The owner signed the manifest ending in `50e84f2` before the review. Its full SHA-256, the approved workload and resource limits are in the [owner receipt](../../../evidence/NJ1/owner-signoff-r5.json). All 26 files matched the hashes in the review brief. The checks below used development or fabricated inputs, or replayed saved calibration observations.

## Checks that passed

- The 155 focused tests passed in 19.49 seconds. The selection included the exact-search and guarded-join tests, calibration controls, the shipping-scorer acceptance suite, and byte-for-byte regeneration of the signed manifest and offline certificates.
- Regenerating the calibration report from `calibration-03/attempts.jsonl` reproduced the stored report. A separate calculation from the raw integers checked the order and exits of all 2,120 attempts, both hard caps, the 212 pairs of lane medians and the r5 noise inequality for every replica. All checks passed. The largest difference used 53.2% of its permitted margin.
- Both exact search methods matched exhaustive enumeration on 192 additional development systems (384 comparisons, seed 903362). They included rank deficiency, inconsistent rows and one through four predictors.

## Reproduced gaps

Run `.venv/bin/python .gnd-planning/milestones/numeric-join-discovery/notes/reviews/phase-NJ1-r1/reproduce_local.py` from the repository root.

| ID | Expected under r5 | Observed on the reviewed bytes |
|---|---|---|
| L1 | A dispatch threshold needs a distinct reachable input on each side. A fixture can also belong to a control or another boundary. | A fabricated S1 win with one fixture ID, seed and input digest used for both sides of the same threshold produced `ship-frozen-route` with zero invalidations. The scorer checks both side labels and later coalesces the two rows by ID. |
| L2 | A forced sparse-search cutoff returns an incomplete sparse result and retains the completed direct comparisons (NJ1 spec acceptance table). | On the three-key development refund join, the direct scan yields equality and both order comparisons. Injecting a sparse-search timeout at the call site propagates an exception. The caller receives none of the three comparisons. There is no cooperative cutoff result in the comparator API. |
| L3 | Only a verified external cap can censor a decision or descriptive A/A replica. A broken observation invalidates the evidence. | A complete pair roster with an alleged memory stop, successful process exit and one-byte peak yields `unavailable` on a cap-censorable replica. The offline grader trusts the status string. The archived passing suite contained zero cap stops. |

L1 can change a future backend decision. L2 leaves a named NJ1 acceptance case unmet. L3 concerns validation of censored evidence. None of the reproductions used a held-out policy invocation.
