# AP1 independent review

Claude Code (Opus) approved the diff through 47c9911e. One reviewer, one
round, one style comment, zero blockers and no repair-related findings.
No second round. The review checked 13 hashes, report and producer boundaries,
patch sites, both control polarities and 15 pairs across four exit bands.
The parent ran pytest, profiles and the missing derivation probe.

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | Producer absence and opting out are different cases | yes | completeness | rejected | — | Forcing production_identity to raise OSError on available evidence also withholds assurance. The docstring describes permission to omit the computation. It makes no guarantee that invoking the computation succeeds. The original exception fallback stays in force for all consumers. |

The reviewer did not run the project gates or reach derivation. An additional
manual test used the model.orm.yaml and population.yaml pair in
`tests/fixtures/derivation-evaluation/cases/cost-chain-counted`. Assert that
the full service execution's surface is derivation, and compare both public
routes against its payload under ordinary and synthetic evidence. Both gave
band 1 with three derivations, with a scope digest only on the authenticated
fixture. These are the driver's own supplementary checks.
