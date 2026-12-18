# Independent review of phase 7

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| 1 | Tighter typed filters | yes | hardening | deferred | — | The [prepared controls](comparison-probes.txt) on beast-3 show Python returns False for a False row filtered by flag less than true. DuckDB refuses unsupported-feature. Boolean equality returned True through both. Ordered Boolean filters are outside the admitted Integer comparison and Boolean equality subset. Accept this explicit restriction under F2. The integration maintainer owns any expansion before public registration under #443. The predicted Decimal versus Rational case failed original model validation in both routes. Same-type Decimal equality returned 0.5 through both. |
| 2 | Repeated requested-head checks | yes | hardening | deferred | — | Review of the three sites shows request construction and validation on both sides of a process boundary. Preserve independent checks. The integration maintainer should consider a shared predicate when reconciling writers under #443. The malformed payload tests passed. |
| 3 | Mismatched projection types | yes | hardening | rejected | — | [Independent private probes](../../../evidence/phase-7/repair/probes.txt) refused malformed projections on both empty and populated inputs. This is the required F2 behavior. No valid supported counterexample was reported. |

The reviewer approved by static inspection. Probes followed review and used only temporary test registration. The measurement ledgers are summarized in the reviewed results. The patch contains implementation, tests, inventory and written evidence. Raw logs and samples remain separately bound.
