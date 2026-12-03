# GF1 independent review findings

| Id | Finding | Reproduced | Class | Disposition | Repaired at | Notes |
|---|---|---|---|---|---|---|
| F1 | An unnamed included constraint has a composed-model location. The reference left the address space implicit. | yes | completeness | fixed | c2c9593c | Replayed the include example. The emitted constraints[2] resolves to includes[vocab] at $.constraints[1]. The extraction contract now explains the flat model and origin map. Regression: test_unnamed_included_declaration_uses_composed_location. |
| F2 | CLI help omitted the all-string eligibility condition for labelled declarations. | yes | completeness | fixed | c2c9593c | Inspected extract --help before and after the change. The CLI help pin captures the wording and test_advisory_exclusions_and_direct_targets covers mixed lists. |
