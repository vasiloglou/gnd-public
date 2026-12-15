# Question rules, cases and reports v1

`gnd rules check MODEL RULES --population FILE --cases FILE` reads a
[model and population](../../gnd-orm-core/references/representation-format.md)
and two UTF-8 YAML or JSON documents. The command writes one JSON report to
stdout. It never modifies any input. See the [worked rules](../examples/questions.rules.yaml)
and [worked cases](../examples/questions.cases.yaml).

## Rules

`format: gnd-question-rules-v1` requires `fact_types` and a nonempty
`questions` list. Optional `object_types` and the fact types use the model's
declaration syntax. They extend the root for this check only. Includes
and pinned reference populations keep their owners. Use fresh identifiers.
The model loader checks all declarations, including unused helpers.

Each question has a unique nonblank `id` and may list up to 128 distinct
`needs` IDs. Links are annotations here. Supply either an `inexpressible`
reason alone alongside those fields or all of the following rule information.

- `answer` is `reported` for direct readings and joins, or `computed`.
  A reported answer may have no aggregate, comparison, negation or
  non-variable head in any clause or dependency, including the base model.
- Optional `sets` maps parameter names to `{fact_type, role}` coordinates
  on distinct unary asserted facts declared here. Declare every temporary
  set used by each projection. Several questions can share a set declaration.
- `results` lists 1 to 20 projections. Each names a structured derived
  `fact_type` declared here. Optional `parameters` maps scalar names to
  distinct filter roles. Required `returns` maps one or more output column
  names to roles. All projections use the same scalar names, disjoint from
  set names. A shared parameter or column has the same role player throughout.

## Cases and equality

`format: gnd-question-cases-v1` requires a `cases` list. Each case holds a
unique nonblank `id`, a declared `question` ID, optional `parameters`
(default empty) and `expect`, a list of nonempty row mappings.
Supply exactly the declared parameters. Give a set as a list, possibly
empty. Order and repetitions have no significance. A typed member uses the
matching identity from unprotected asserted facts or rosters for joins.
Ambiguous matches are refused. Without a match, each case supplies its
own representation. If several spellings of one value occur in that set,
the first in canonical JSON byte order represents it after population
number normalization. Joins use the model's identity rules even when
two spellings compare equal as answers. Inexpressible questions have no
projection to compare.

Filter rows on every scalar parameter, then union the projections as sets.
Rows agree only on identical column names and equal values in every column.
An extra or missing column in an expected row is a mismatch. A row holding
zero differs from no row. Duplicate rows contribute once. A value outside
its declared type is invalid input.

Use population values for the role's resolved primitive. Integer, Duration,
Float and Number answer keys can also use quoted JSON numeric text of the
appropriate kind. Decimal and Rational use the model's exact text forms.
Numbers compare by admitted value. Boolean, string and numeric domains
remain distinct. Leading zeroes in strings matter. Compare zoned DateTime
values by instant, keeping unzoned values separate. Supply all fields of a
declared composite value.

For an externally identified role supply the complete identifying key
as a mapping from each identifying fact type to its identifying roles
and values, for example
`{branch_in_city: {city: Leeds}, branch_has_name: {name: Central}}`.
The identifying external uniqueness must be preferred, confirmed and
alethic. The model's reference scheme selects the key and component types.
Each component must resolve through an unambiguous asserted fact to a direct value. The checker joins the components on
the local identity and returns the full key. All declarations are checked.
Only questions with cases require population key resolution. An unresolved
or ambiguous key is refused. A protected component withholds the answer.

## Limits and precedence

Read rules, then cases, validate the extended model and all projections,
admit the original population, and check case inputs before any evaluation.
Reject duplicate keys, unsupported tags, aliases, nonfinite numbers and
unknown structural fields. Apply the shared guarded reader and JSON value
limits. Each sidecar is at most 4 MiB. Names and case strings are at most
512 characters and case integers at most 256 bits. Each field map has
at most 64 entries. Allow up to 2000 declarations of each kind, 500
questions, 5000 cases, 1000 members per set and 10000 expected and 10000 returned rows per case.

Group cases by the sets injected into the population, including their
value representations. Allow 256 distinct evaluations, each requesting
at most 64 extensions and 10000 rows combined. Count up to 100000 rows
across expected input, selected extensions and distinct projected rows
returned across cases. The file has a 2 million unit work budget for
dependency and type resolution, repeated input scans and row-by-role
comparisons. Repeated encoded model, population and pinned reference bytes may
total at most 128 MiB. Reuse the validated reference context for all
cases. Serialized report evidence is limited to 32 MiB. An exceeded
command limit refuses the entire report.

## Report and exits

`gnd-question-rules-report-v1` contains the number of `questions`, outcome
`counts`, ordered `cases`, sorted question IDs `without_a_case` and
`inexpressible` questions with their reasons. Each case gives `case`,
`question` and `outcome`. Complete answers include the `answer` class,
`rows` and counts of `missing` and `surplus` rows. Equal sets pass.
Different sets fail. Inexpressible cases carry the declared reason.
Unavailable or protected cases expose no rows or differences. Missing
coverage, indeterminate computation and hidden data cannot prove emptiness.
[Disclosure](https://github.com/vasiloglou/gnd-public/blob/main/docs/reference/disclosure.md)
applies in every mode.

| Exit | Meaning |
|---|---|
| 0 | Every question has cases and all pass |
| 1 | Some case is fail, unavailable, protected or inexpressible, or a question lacks cases |
| 3 | Invalid input or command limit exceeded |
| 66 | Missing input file |
| 74 | I/O error |

Input errors produce a diagnostic on stderr and no report.
