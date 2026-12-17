# Local PyRel derivation projection

The private adapter compiles selected structured derivation heads and retrieves
complete typed relations from local PyRel 1.30.1 on DuckDB 1.5.5. It uses the
existing PyRel rule builders. The supplied semiderived claim never supplies a
computed answer. The reserved public `pyrel` name stays inactive; an owner or
test must inject `PyRelAdapter` with an absolute path to the pinned interpreter.
Installing packages alone does not activate the backend.

Public preparation performs closure, coverage, disclosure and capability checks
before execution. Bounded compilation runs in a serial project process that exits
before the native worker starts. One isolated PyRel interpreter is launched for each selected
batch as a direct child of the PyRel request owner. The worker uses `-I`, a private
build directory and only fixed `PATH`, `HOME`, `TMPDIR` and
`RAI_BUILD_DIR` values. It has no hosted connection or caller program input.
The process group is reaped on timeout. The request digest, exact package
versions, schema, ordered heads, ordered roles and typed cells are checked before
a complete answer is exposed.

| Construct | Private adapter policy |
| --- | --- |
| Join, union, negation, Integer filters | Admitted over String, Boolean and signed 64-bit Integer roles |
| Grouped distinct count | Admitted with a source variable operand and no domain clause |
| Sum, minimum, maximum | Admitted only when Integer intervals prove every input, intermediate and output stays signed 64-bit |
| Recursion | One positive binary transitive closure: a direct asserted edge and one linear edge plus reach extension, over a finite active domain |
| Mutual, nonlinear, negative or aggregate recursion | Refused |
| Decimal, Rational, Float, Number, Binary and computed aggregate operands | Refused by the private projection |
| Domain counts, rounding and unproved arithmetic | Refused |

The recursion clause must preserve the endpoint types and use the two declared
role orders; its variable names can differ from role names. A cycle terminates
under relation set semantics. The work bound charges a finite-domain closure
before launching an engine. Intermediate rows and returned cells each have a
100,000 limit. Encoded messages have an 8 MiB limit; generated code has a
separate 1 MiB limit. The total request deadline is five seconds, including
compilation, transfer, startup, decoding and validation; cleanup has a separate
one-second allowance. The caller
applies `max_rows` separately (default 1,000 per head). A refusal never falls
back to Python.

Set up the optional runtime from the pinned project environment in
`tutorials/runtimes/.venv`. Run native controls with:

```sh
uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
```

The native selection includes a two-launch, 6,200-row, single-head smoke
benchmark. Run that exact control with:

```sh
uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
```

The separate measurement driver uses the frozen
`tools/measure_prepared_derivations.py` generator and independent hand answers.
It records all 200 ordered heads, including every refusal, at 6,200 and
620,000 asserted rows. The Python reference uses one preparation and ordered
requests of at most 64 heads. Run both scales on beast-3 with:

```sh
uv run python tools/measure_pyrel_derivations.py --scale both --out pyrel-measure.json
```

The driver writes one JSON file per scale with source and population digests,
all 200 ordered coverage heads and refusal reasons, paired Python/PyRel samples
(five small, three large), first launch, deadline misses and peak-memory labels.
It also accepts module invocation with
`uv run python -m tools.measure_pyrel_derivations`.
It statically classifies the 20 timed heads before any native launch. The first
comparable 15-head batch runs before the coverage sweep; each later batch starts
a fresh native worker. Every sample reports end-to-end, preparation and
evaluation with cleanup time. A missed five-second total or evaluation deadline
leaves the report incomplete; failed attempts remain in `native_attempts`.
Snapshot preparation is outside the enforced request timer, although its
cost is included in each reported total. A supported batch that exceeds five
seconds end to end, including the first fresh call, fails the plan's timing
qualification. Heavy host contention can also cause a required success to time
out; a passing run elsewhere does not erase that failure.
The current C4 corpus has 30 domain-count aggregate heads per scale; all are
unsupported by this private adapter and remain in the coverage denominator.
Two high-fanout join heads are refused by a plan-dependent resource bound during
bounded serial compilation, before a native worker starts.

`observed_counts` records compiler launches and their input handoffs. Worker
request writes and launch attempts come from the request owner; actual worker
starts, input reads and response writes come from the worker. Returned statuses
and output reads come from the request owner. It includes refused attempts.
`observed_counts.timeline` retains monotonic clock timestamps for request-owner
launch and return, worker module load and main entry, input read, runtime check,
program compile, build start, model creation, relation declaration, base staging,
rule definition, selection start and completion, program return and response
write. Subtract adjacent timestamps within one launch to locate cost. The
interval from request-owner launch to worker module load includes process creation,
Python startup and worker imports. These milestones are appended as they occur,
so a timed-out
worker can leave a partial trace. Timestamped tracing runs only for explicit
measurement. `structural_estimates` gives nominal compiler and worker processes, boundary handoffs, build,
staging and selected-head counts for completed batches; it does not
measure PyRel's internal copies or work on incomplete attempts. Compatible heads
with the same ordered primitive types share one tagged PyRel selection; each
head keeps its own derived definition, roles, and independently validated rows. The event log
cannot distinguish a worker launch from an interrupted attempt without a
returned status. PyRel and direct DuckDB SQL share a storage engine and are
not independent corroborating engines. Standalone Ossie export keeps its
existing formula refusals.
