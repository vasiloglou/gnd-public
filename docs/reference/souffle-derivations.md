# Soufflé derivation backend

The bridge runs a covered structured dependency closure through the existing
Soufflé exporter. Select `backend="souffle"` in the prepared API with
64-bit Soufflé 2.5 installed on PATH. To select a particular trusted executable,
supply its absolute path as `backend_runtime`.

```python
from gnd import api

with api.prepare_derivations(model, population, backend="souffle") as snapshot:
    result = snapshot.evaluate_result(fact_types=["reachable"])
```

Install the [qualified runtime](../runtimes/scenario.md) for your platform and confirm `souffle --version` reports version 2.5 and 64 bits. A missing or incompatible runtime refuses with `missing-runtime`.

The bridge retains the exact validated model and population bytes from a prepared
snapshot. For a strict selection, it retains the original source identity and
renders only the selected heads, their dependencies, and their base relations.
It refuses a projection that drops any constraint crossing the selected
boundary or an excluded guarded constraint. It retains selected constraints for
the exporter's normal support rules, closes retained object types over inheritance
and identifying value types, and prunes unrelated instances. A retained object
whose objectifying fact is excluded, or any reference-bearing source,
is refused as an unsupported closure. The prepared API admits standalone models
only, so a reference-bearing model cannot supply a legal bridge snapshot. Source
bytes must match the retained plan. Before work is bounded for either a whole
or projected bundle, the private bridge checks every selected head against the
source's normalized clauses, including component ownership, original indices,
complete coverage and typed literal values. A partial or changed private plan
is refused before rendering or native execution. It writes
the standard program and facts to a private exclusive bundle and verifies the
full bundle before execution. Execution verifies the bundle again,
checks the Soufflé 2.5, 64 bit tool identity, and decodes every selected relation
through the existing token registry. The private path rejects duplicate rows
before normalization, extra or missing outputs, unknown tokens and wrong roles.
It returns typed rows to the common result validator. It makes no proof or
constraint verdict; assurance remains `none`.

The existing export limits remain in force for projected input: 10 MiB per
document, 100,000 input rows, 400,000 cells, and a 30 second native ceiling.
The bridge classifies a projected document, row or cell overage as a resource
limit before rendering. An admitted original population can be larger than the
native document cap when its selected closure fits. A required oversized
relation is refused. Selected clauses, including their recursion and kind tags, are checked against
the normalized source before rendering. Filter operand, type and operator
eligibility is checked before projected input and join work limits, so an
unsupported filter retains its unsupported-feature refusal at either scale.
The bridge also refuses work whose conservative join,
count helper scan and recursive round bound exceeds 100,000 intermediate rows.
Aggregate results can enter a positive recursive component; the bound accounts
for the count values that can circulate there. It checks 100,000 returned cells and 8 MiB encoded output before returning
a private payload; the shared result boundary checks them again. The prepared API defaults to 1,000 returned rows per request. Native
execution uses one five second monotonic request deadline, followed by a
separate one second cleanup allowance. The parent terminates the Soufflé worker
group, reaps its worker, and waits for group disappearance within the remaining
cleanup allowance before removing its private directory. A surviving group or
failed cleanup makes an otherwise successful request fail; an earlier refusal
retains its original reason. This applies to the supervised Soufflé path.

The default smoke test uses an installed `souffle` on `PATH` when available and
otherwise uses a fixed protocol tool, so default CI has no native dependency.
The `derivation_oracle` selection requires the actual Soufflé 2.5 64 bit tool and
fails if it is absent. It compares native rows with independent literal answers.
The supported fragment includes covered joins, union of clauses, stratified
negation, positive recursive closure, grouped count without an explicit domain,
and bounded Integer comparisons. Numeric results are typed values. General
Decimal and Rational arithmetic, membership, count with an explicit domain, and
expression terms outside the exporter fragment are refused. A refusal never
falls back to Python. Public selection keeps the qualified fragment and bounds.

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
one case or include native engine grandchildren of the public worker. There is
no simultaneous process-tree memory peak or total process census. Process
counts are left unknown; the report names the expected private and public
process topology without presenting it as an observed census.
The small and large corpora have 6,200 and 620,000 asserted rows across 73
types. In the round six measurements, all 129 supported cases at each scale
consumed only 5–72 projected input rows each. All 30 aggregate heads declare an
explicit domain and were outside the supported fragment; those measurements
provide no native aggregate performance result. The JSON report keeps every
question in the denominator, records each fit or refusal, and pairs the 20 timed
questions at five or three repeats.
The bounded `test_benchmark` smoke covers six representative questions and
labels the other 194 as omitted. Timing medians cover only supported timed
questions; no speed claim applies to refused or omitted questions.
