# Local PyRel derivation projection

The private adapter compiles selected structured derivation heads and retrieves
complete typed relations from local PyRel 1.30.1 on DuckDB 1.5.5. It uses the
existing PyRel rule builders. The supplied semiderived claim never supplies a
computed answer. The reserved public `pyrel` name stays inactive; an owner or
test must inject `PyRelAdapter` with an absolute path to the pinned interpreter.
Installing packages alone does not activate the backend.

Public preparation performs closure, coverage, disclosure and capability checks
before execution. One isolated PyRel interpreter is launched for each selected
batch inside the common bounded controller. The worker uses `-I`, a private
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
transfer and startup; cleanup has a separate one-second allowance. The caller
applies `max_rows` separately (default 1,000 per head). A refusal never falls
back to Python.

Set up the optional runtime from the pinned project environment in
`tutorials/runtimes/.venv`. Run native controls with:

```sh
uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
```

The default native selection includes a bounded two-launch benchmark sample.
The explicit measurement driver uses the frozen
`tools/measure_prepared_derivations.py` generator and independent hand answers.
It records all 200 ordered heads, including each refusal, at 6,200 and 620,000
asserted rows. The Python reference uses one preparation and ordered requests
of at most 64 heads. Run the large scale on beast-3:

```sh
uv run python tools/measure_pyrel_derivations.py --scale both --out pyrel-measure.json
```

The driver writes one JSON file per scale with source and population digests,
supported and refused case IDs, paired Python/PyRel samples (five small, three
large), first classification launches, process and staging counts, deadline
misses and peak-memory labels. The first comparable fresh PyRel launch and later samples
use the same selected heads and preparation path. The first coverage result and first supported or timed out coverage attempt are recorded separately. A missed deadline leaves the
report incomplete and retains the case ID. Public evaluation calls and completed
batches are counted at the call site; the two processes, two transfers, one
program creation, staging, engine initialization and compute invocation per
completed batch are structural contract counts, labeled separately in
`structural_counts`. Timing includes preparation and cleanup. Internal engine
startup and compute durations are combined in the evaluation time; the driver
does not infer their individual durations. PyRel and direct DuckDB SQL share a storage engine and
are not independent corroborating engines. Standalone Ossie export keeps its
existing formula refusals.
