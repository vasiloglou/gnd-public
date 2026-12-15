# Accepted populations and reports v1

Run `gnd accept MODEL POPULATION [--view FILE]` before answering questions
that require complete entities. It writes one JSON report to standard output.
Choose a new path for the optional view. The command leaves the model, its
includes, fixed references and the original population unchanged.

## Which entities qualify?

A confirmed `mandatory` role requires each member of its entity type to play
that role. A confirmed `mandatory-disjunctive` constraint requires at least
one of its roles. Both alethic failures and deontic warnings name offenders.
Other constraint families, proposed rules and value types do not determine
eligibility. Continue to use `gnd check` for the full constraint report.

Start from the entity identities in asserted facts and explicit rosters,
including subtypes and fixed references. An observed subtype member also
belongs to each ancestor. Siblings sharing that identity share its disposition,
even if only one sibling has a requirement. The same identifier on unrelated
types denotes separate members. Each unreadable `$opaque` fact cell counts
once across the types it belongs to. Repeated labels cannot link cells.

Require the owner of each participating relation to declare coverage,
even for an empty relation. For a covered
empty relation the ordinary check can report vacuity. Acceptance asks the
registered family evaluator for the missing members of the subject roster.

The packaged model `gnd/policies/acceptance.orm.yaml` receives integer
identifiers for subjects and obligations. It derives the following results
from required checks, coverage, verdicts and witnesses.

- `unknown` means at least one requirement lacks conclusive evidence.
  Examples include missing coverage, an unchecked verdict, a breach without
  identified offenders and contradictory observations. Unknown takes
  precedence over an exclusion.
- `excluded` identifies a named offender with conclusive evidence for every
  requirement.
- `usable` identifies a subject with conclusive evidence and no offense.

The native rules operate on one snapshot. They cannot invoke the checker
on a reduced population or publish files. The host binds the evidence,
checks that every subject has exactly one result and repeats the check
after each round of exclusions. It uses the checker's population-local
identity semantics. No external key comparison between populations occurs.

## View

The view uses the [population format](../../gnd-orm-core/references/population-format.md).
Remove excluded members from rosters and all their participating rows.
Preserve asserted coverage, including relations that become empty. If a link
was the last mention of another governed member, keep that member on the
roster for the next check. Drop structured derivation claims and their
coverage. Rules recompute results from the retained facts. A requirement
that depends on dropped coverage cannot be proved from the view.

Reload and check each candidate until no exclusion remains. Fixed reference
rows stay in their own files. If an exclusion would require changing them,
withhold the view. Apply declared role protection in every disclosure mode.
Withhold identities and reasons for affected types, including inherited
identities and protected reference values. A model with protected roles
withholds the view even when an unrelated exclusion can be shown.
The result describes the loaded inputs. Publication
uses a fresh file and checks the input snapshots again before writing.
It does not lock files against subsequent edits.

## Report

`format` is `gnd-acceptance-v1`. `population_sha256` is the SHA-256 hex
digest of the input bytes. The top-level `unusable` and `unknown` counts
each count distinct subjects once. `kinds` maps each governed entity type
to its initial `instances` count, `usable` and `unknown` counts, and an
`unusable` list. A shared identity can occur under several governed types.
Each list entry has an `instance` and `reasons`. A reason gives the
constraint address in `rule`, its `type`, `modality`, optional declared
`id` and, for an inline rule, `fact_type`.

`view.status` is `ready`, `unknown`, `protected` or `fixed-reference`.
A ready view reports retained candidate `rows`, asserted `rows_left_out`
and the fact type IDs in `claims_left_out`. When written, `view.sha256`
identifies the exact output bytes. Pass that file to `gnd rules check`.

## Limits and exits

Allow up to 64 successive population checks, 100,000 cumulative work
units, 128 MiB of input work and a 32 MiB report including the newline.
Work includes subject and obligation pairs, rows and role cells, policy
inputs and outputs, derivation joins and fixed references. Disjunctive and
covered-empty evaluations also reserve roster comparison work. The checker
can evaluate a proposed rule even though it cannot exclude anyone. Guarded
joins reserve the product of the input sizes at each step, including
computed inputs. This conservative estimate can exceed the budget even if
few rows match. Each native policy selection shares the extension limit of
10,000 rows. Existing model, reference and population limits still apply,
including 10 MiB per population.

A completed report exits 0 even with exclusions. Exit 1 means a requested
view was withheld or evaluation could not complete within bounds. A limit
failure emits no partial report. Invalid inputs or an existing target exit 3,
missing input exits 66 and I/O failure including a publication race exits 74.
