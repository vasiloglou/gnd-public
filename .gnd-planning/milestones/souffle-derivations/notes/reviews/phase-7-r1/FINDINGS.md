# Independent phase 7 review dispositions

The [static review](review.md) approved the measured repair. The phase checks exercised the reviewed code on beast-3. The remaining finding concerns a direct internal helper call outside prepared model intake.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Uncaught KeyError if an internal preflight caller supplies a forged clause role or missing fact | no | hardening | deferred | — | The reviewer traces a direct preflight call bypassing the source validator. In prepare_bundle, project verifies component/head roster, normalized source clause identity, dependency membership and every selected role tuple before filter admission. The prepared API constructs the plan from its validated snapshot. The final private forged-role tests and normal empty controls passed. No incorrect result through the admitted route is shown. The integration maintainer owns defensive validation of any new direct preflight consumer under #443. |

The reviewer raised a verification limit for primitive resolution. The actual plan base uses extensions._relation_roles, ordered_declared_roles and universe.resolve_primitive. The latter calls primitive_for with variant="strict" on the model's object declarations. The projection calls the same ordered roles and strict primitive resolver. Ambiguous inherited reference types resolve to None under the same policy. The common support check refuses an unresolved primitive. Existing inherited reference, renamed role and signed endpoint controls passed. These are source and gate observations; the reviewer did not execute code. The independent review preceded the final process-tree measurements, which the close panel will receive.
