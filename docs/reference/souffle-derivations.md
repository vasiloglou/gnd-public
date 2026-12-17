# Private Soufflé derivation bridge

The bridge runs a covered structured dependency closure through the existing
Soufflé exporter. It is not registered as a public backend. The reserved
`backend="souffle"` name remains unavailable unless a caller explicitly injects
`SouffleAdapter` for a controlled run.

The bridge retains the exact validated model and population bytes from a prepared
snapshot. For a strict selection, it retains the original source identity and
renders only the selected heads, their dependencies, and their base relations.
It refuses a projection that drops an applicable guarded constraint. It writes
the standard program and facts to a private exclusive bundle and verifies the
full bundle before execution. Execution verifies the bundle again,
checks the Soufflé 2.5, 64 bit tool identity, and decodes every selected relation
through the existing token registry. The private path rejects duplicate rows
before normalization, extra or missing outputs, unknown tokens and wrong roles.
It returns typed rows to the common result validator. It makes no proof or
constraint verdict; assurance remains `none`.

The existing export limits remain in force for projected input: 10 MiB per
document, 100,000 input rows, 400,000 cells, and a 30 second native ceiling.
An admitted original population can be larger than the witness and native
document caps when its selected closure fits the projected limits. A required oversized relation is refused. The bridge also
refuses work whose
conservative join, count and recursive round bound exceeds 100,000 intermediate
rows. It checks 100,000 returned cells and 8 MiB encoded output before returning
a private payload; the shared result boundary checks them again. The prepared API defaults to 1,000 returned rows per request. Native
execution uses the five second request budget with a shorter worker allowance
for cleanup. Private bundle directories are removed on both success and failure.

The default smoke test uses an installed `souffle` on `PATH` when available and
otherwise uses a fixed protocol tool, so default CI has no native dependency.
The `derivation_oracle` selection requires the actual Soufflé 2.5 64 bit tool and
fails if it is absent. It compares native rows with independent literal answers.
The supported fragment includes covered joins, union of clauses, stratified
negation, positive recursive closure, grouped count without an explicit domain,
and bounded Integer comparisons. Numeric results are typed values. General
Decimal and Rational arithmetic, membership, count with an explicit domain, and
expression terms outside the exporter fragment are refused. A refusal never
falls back to Python. The public registry remains reserved pending integrated
qualification.

The native measurement driver uses the frozen 200-question generator and
independent expected answers. Run it with
`uv run python tools/measure_souffle_derivations.py --scale small --out small.json`
and then `--scale large --out large.json` on a host with Soufflé 2.5 64 bit.
The small and large corpora have 6,200 and 620,000 asserted rows across 73
types. The JSON report keeps every question in the denominator, records each
fit or refusal, and pairs the 20 timed questions at five or three repeats.
The bounded `test_benchmark` smoke covers six representative questions and
labels the other 194 as omitted. Reported high water memory is cumulative
process memory; no speed claim applies to refused or omitted questions.
