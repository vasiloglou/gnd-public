# Extraction and answer scores v1

```sh
gnd score MODEL --rules RULES --cases CASES --expected GOLD --extracted RAW \
  --scoring SPEC [--needs NEEDS]
```

Use two original populations for the same model and an independent answer
key in the [cases](rules-format.md). Scoring measures the raw populations,
then runs cases on the [accepted extraction](acceptance-format.md). It
writes one JSON report to stdout and leaves the inputs unchanged.

## Choose a source unit

The UTF-8 YAML or JSON specification has exactly these fields.

```yaml
format: gnd-scoring-v1
kind: hire
source_unit:
  - {fact_type: hire_of_tool, role: tool}
one_value: {fact_type: hire_has_charge, role: charge}
```

`kind` names the entity to count. Each selector names an asserted fact
and a role beside exactly one subject role. Use one or more distinct selectors
for `source_unit`. The tuple of all their typed values locates one unit.
Each component must be single-valued per subject. Conflicting bindings
are invalid, even when they occur in different rows. A subject missing a
component still counts toward extraction but supplies no complete unit.
Every distinct complete unit in the expected facts enters the denominator
once, including units missing from the extraction.

Pool the distinct extracted values of `one_value` across instances at the
same unit. A repeated value counts once. No value and two different values
both earn zero. In the example, each tool is one unit. To count cells in
a report, select the document and the **full cell reference**, including
the column. Two cells on one printed line with only one extracted earn
1/2. Choosing a shared line identifier would earn 1 for that line. The
regression key's 19 printed lines contain 38 cells. The missing cell and
the cell with two measures leave 36/38, which reduces to the same 18/19
as the printed-line calculation. GND never infers a line by trimming text.

## Counts and credit

`gnd-scores-v1` has exactly `format`, `basis`, `scores`, `counts` and
`inputs`. Each member of `scores` below is the ratio of the corresponding
two nonnegative integers in `counts`. Shared names mean one count.
Denominators must be positive. A numerator cannot exceed its denominator.
Write the exact reduced fraction as text, including `"0"` and `"1"` for
whole numbers.

| Score | Numerator | Denominator |
|---|---|---|
| `recall` | `instances_right` | `expected_instances` |
| `precision` | `instances_right` | `extracted_instances` |
| `captions_on_one_measure` | `source_units_on_one_value` | `source_units` |
| `needs_that_rejoin` | `needs_that_rejoin` | `needs` |
| `rules_that_run` | `cases_with_rows` | `cases` |
| `answers_right` | `cases_right` | `cases` |

- **Extraction.** Include roster and subtype members, asserted facts and
  fixed references. Ignore old derived claims. Compare known subtype
  memberships from rosters and asserted roles, including their supertypes
  within the scored kind. Each instance contributes its complete set
  of facts with the fact type, its own role and all
  neighboring roles. Its own local identifier only groups the rows within
  one side. Compare values using the typed equality of the rules format.
  Directly identified neighbors use the declared reference value. External
  neighbors require the full confirmed alethic preferred key, including
  any parent key. An inheriting subtype uses its identifying ancestor's
  key. Scoring checks these key declarations for every asserted neighbor
  of the scored kind, even on empty relations. A cycle or invalid key
  declaration exits 3 before coverage, protection or case batch checks.
  Resolving a neighbor value requires coverage and an unambiguous
  asserted binding for each component.
  For each identical description credit the smaller of the two instance
  counts. A partial description earns nothing.
- **Cases.** Compare complete typed row sets across all projections.
  Keep all ties. A correct empty result earns answer credit alone.
  A row containing zero earns execution credit. A complete wrong answer
  is measurable. Incomplete evidence cannot establish an empty result.
- **Links.** With a [needs file](../../gnd-orm-core/references/needs-format.md),
  `basis` is `needs`. Count each declared need once, including unlinked
  needs. A question naming an undeclared need is invalid. A need earns
  credit if at least one question links to it and every linked question
  has cases and passes them all. Without the file, `basis` is `questions`.
  Count each declared question as its own unit and apply the same case
  requirement. A question with no cases earns zero. A file with no cases
  cannot supply either case denominator.

## Identity and readiness

`inputs` contains lowercase SHA-256 hex digests. Hash the exact input bytes
for `model` (the authored root), `rules`, `cases`, `expected`, `extracted`,
`scoring` and, only for the needs basis, `needs`. Two additional digests
use canonical JSON with sorted keys, compact separators, literal Unicode,
UTF-8 and one trailing newline.

- `answers` hashes the mapping from case ID to its supplied `expect` list.
- `context` hashes an object with `includes` and `references`, each the list
  of SHA-256 hex digests of the corresponding snapshots in model load
  order. Use empty lists for absent inputs.

Scoring rereads the bounded model root after binding and compares its
bytes with the original input. A detected change exits 74. This check
does not lock the file or detect every edit reverted between reads.

`gnd ontology run readiness RUN --scores FILE` checks the exact fields,
digests, basis, count bounds and all ratios against the counts. The model
and context must match. A run with needs requires the same file digest
and declared count. A run without needs requires the question basis.
Readiness adds the report under `scores` with `status` set to `historical`.
It cannot check the remaining inputs or authenticate a supplied grade.
Regenerate the measurement after any edit. Scores never change readiness.

## Evaluation and limits

The packaged `scoring.orm.yaml` joins occurrence ordinals for each complete
description, counts measures, finds missing and surplus answer rows and
checks every link. `readiness.orm.yaml` derives readiness from the required
needs, passing outcomes and checkpoint hold. Both use ordinary GND rules.
A model has fixed roles, while the measured facts and answer columns vary.
The adapter validates and interns typed values, descriptions and rows as
invocation-local integer IDs. It counts the selected credits and serializes
exact fractions. The IDs carry no source text and have no meaning across
runs. Ordinary joins still use the evaluator's wire identity. Typed final
comparison cannot recover a join the evaluator did not make.

Validate declarations, selectors, populations, links and typed case inputs
before running acceptance. Resolve case keys and set members only on the
accepted extraction. An external key in a parameter or expected answer
must resolve unambiguously there. A missing or ambiguous key makes the
case invalid (exit 3). A resolved key with a missing answer row earns
zero credit for the case. Require coverage for the scored relations and
their identifying evidence. Both disclosure modes withhold the whole
grade on protected evidence, opaque inputs needed for comparison,
inexpressible cases, unavailable results or a refused accepted view.
Only visible evidence can establish an empty denominator. A protected
relation cannot establish one, even when it has no rows.

Allow 1 MiB each for the specification, score report and attachment.
The rules and acceptance limits both apply, including their separate
128 MiB repeated-input limits. Across scoring allow 256 MiB of input work,
2 million additional operations and 100,000 rows. Charge input snapshots,
repeated checks, role and identity resolution, joins, case comparisons,
projected rows and policy evidence. Reservations are conservative and
may refuse a large input before the final result size is known. Each
native selection shares a 10,000-row cap across all requested relations.

A completed score exits 0 at any grade. Incomplete or over-budget
evaluation exits 1. Invalid inputs, empty denominators and malformed or
mismatched attachments exit 3. Missing files exit 66 and I/O failures
exit 74. A refusal prints no partial grade. A valid attachment preserves
the ordinary readiness exit.
