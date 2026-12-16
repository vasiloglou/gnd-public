# C1 refactoring review

Retain the shared range validator, descriptor acquisition and validation pipeline. The new limit resolver, oversize diagnostic, bounded path read and bytes-to-model helper keep validation in one place. Resolve the option before opening and preserve the independent decoder default. The index scope covers a whole call and the nested model query reuses it. Moving the size refusal outside the numeric handler keeps malformed numbers distinguishable.

The index suggested model.loading, model.validation and infra.artifacts. The composed model loader follows model includes and the model YAML guard owns different limits. Keep both separate. The artifact reader takes a trusted root and verifies identity across descriptor and path lookups. Requiring that access contract here would change which regular population files are accepted. Reuse the existing safefs.open_regular route. The subsystem still checks a validated population against one model. No wider move is needed.
