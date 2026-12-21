# Confirmed value restrictions during row moves · [#468](https://github.com/vasiloglou/gnd-public/issues/468)

## Decision

An existing object-wide value rule already covers every use of its object type.
Adding an empty role introduces no instance and changes neither the rule nor its
authority. The ordinary restructuring approval suffices. Keep the checker's
`vacuous` verdict and the original rule, status and provenance. A later observation
still has to meet the restriction.

Adapt `evolve.consolidation` at the candidate sample check. Reuse
`evolve.population_check.sample_population_report`, `ConstraintSubjects` and
`ModelIndex` for verdicts, subject membership and resolution. The proposal
builder already refuses new confirmations and protects removed and rewired
declarations. Limit the exception to resolved, confirmed, model-level value
rules with only added facts among the affected subjects and zero observations
across **all** subjects. A missing verdict or dependency cannot qualify.
Keep the checker, rekey path, external population and include checks unchanged.

## Regression matrix

| Reviewed dispatch model | Required outcome |
| --- | --- |
| No Currency role, added role with omitted samples, added role with `[]` | Read-only preview and approved apply succeed. Verdict remains vacuous. Preserve the rule verbatim and create no currency rows or confirmation. |
| Empty new role and existing EUR/USD observations | Preserve the observations and require a passing verdict. |
| GBP or an unresolved dependency | Preview and apply exit 3 with no writes. |
| Confirmed rule on a removed or rewired fact, pinned inputs, external populations | Existing protections remain in force. |
| Proposed rules and both subset directions | Preserve #466 behavior. |

## Verification on beast-3

On `4e817044`, only the omitted and explicitly empty cases failed among
the initial nine controls. Both exited 3. With the change, 142 focused
tests and 577 affected tests passed in overlapping selections. The focused
selection included the restructuring suites, RF6 query policy and RF1 layering.
The changed Python files passed Ruff and the component index passed its strict check.

In a separate in-memory probe, removing the verdict, introducing an unknown
subject or object dependency, or supplying `unchecked`, `warning` or `fail`
refused both preview and previously approved apply with exit 3 and no file changes.
