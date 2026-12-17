# Private Soufflé derivation bridge

The bridge runs a covered structured dependency closure through the existing
Soufflé exporter. It is not registered as a public backend. The reserved
`backend="souffle"` name remains unavailable unless a caller explicitly injects
`SouffleAdapter` for a controlled run.

The bridge retains the exact validated model and population bytes from a prepared
snapshot. For a strict selection, it retains the original source identity and
renders only the selected heads, their dependencies, and their base relations.
It refuses a projection that drops any constraint crossing the selected
boundary, retains selected constraints for the exporter's normal support rules,
and rejects source bytes inconsistent with the retained plan. It writes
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
execution uses one five second monotonic request deadline, followed by a
separate one second cleanup allowance. The parent terminates the Soufflé worker group, reaps its worker,
and removes its private directory on success, refusal and timeout.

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
independent expected answers. On the measurement host with Soufflé 2.5 64 bit,
the supplemental r5 scale-specific driver invocations were:

```sh
.venv/bin/python -m tools.measure_souffle_derivations --scale small --out r5-runtime/small.json
.venv/bin/python -m tools.measure_souffle_derivations --scale large --out r5-runtime/large.json
```

Those commands describe historical runs; the repaired driver requires fresh
measurements for the current source and records their identity in each report.

Each complete run records the resolved executable's SHA-256 and version before
and after its scale. A changed identity makes the report incomplete. Per-case
private launch times measure the two direct `Popen` calls; they do not isolate
engine initialization or public worker startup. The report records cumulative
driver and direct-child RSS high-water marks. It cannot attribute a peak to
one case or include native engine grandchildren of the public worker. Process
counts are left unknown; the report names the expected private and public
process topology without presenting it as an observed census.
The small and large corpora have 6,200 and 620,000 asserted rows across 73
types. The JSON report keeps every question in the denominator, records each
fit or refusal, and pairs the 20 timed questions at five or three repeats.
The bounded `test_benchmark` smoke covers six representative questions and
labels the other 194 as omitted. Timing medians cover only supported timed
questions; no speed claim applies to refused or omitted questions.
