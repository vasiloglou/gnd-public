# Local PyRel derivation projection

The same selected interpreter also serves bounded prepared constraint and operation requests.
Prepared operation checks use the generated PyRel rule queries over states supplied by GND's transition walk. See [the selected operation API](python-api.md#check-selected-operations-on-a-prepared-snapshot) for the qualified fragment and whole-request refusal contract. The standalone PyRel plan runner keeps its own effect execution and output contract.

The constraint worker checks relationalai 2.5.0, DuckDB 1.5.6 and
ruamel-yaml 0.19.1. Select original positional references with
`check_constraints_result(constraint_refs=[...])`. Its application oracle
qualifies internal uniqueness, mandatory, unary top-level subset, top-level
object value enum and guarded rules over fully covered, typed physical facts.
Structured derived rules use native computed rows; a differing claimed extent
refuses. Unsupported families or shapes, incomplete coverage, runtime
mismatch and native disagreement return a whole-request refusal. The native
constraint path omits optional examples and counts.


The PyRel adapter compiles selected structured derivation heads and retrieves
complete typed relations from local PyRel 2.5.0 on DuckDB 1.5.6. It uses the
existing PyRel rule builders. The supplied semiderived claim never supplies a
computed answer. Select `backend="pyrel"` and provide the absolute path to
the pinned isolated Python interpreter as `backend_runtime`.

```python
from gnd import api

with api.prepare_derivations(
    model, population, backend="pyrel",
    backend_runtime="/absolute/path/to/pyrel-venv/bin/python",
) as snapshot:
    result = snapshot.evaluate_result(fact_types=["active"])
```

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
| Recursion | One positive binary transitive closure with a direct asserted edge and one linear edge plus reach extension over a finite active domain |
| Mutual, nonlinear, negative or aggregate recursion | Refused |
| Decimal, Rational, Float, Number, Binary and computed aggregate operands | Refused by the private projection |
| Domain counts, rounding and unproved arithmetic | Refused |

When several body atoms bind one Integer variable, their intervals must
intersect before arithmetic or aggregate proof. A disjoint intersection is
conservatively refused as `unsupported-feature`, even if the join would be
empty. Touching intervals remain eligible.

The recursion clause must preserve the endpoint types and use the two declared
role orders. Its variable names can differ from role names. A cycle terminates
under relation set semantics. The edge must have an asserted model declaration,
no derivation rule, and no computed head in the plan. A derived or semiderived
copy is refused before native execution even when its base entry is empty or
contains claimed rows. The work bound charges a finite-domain closure over the
asserted edge before launching an engine. Intermediate rows and returned cells each have a
100,000 limit. Encoded messages have an 8 MiB limit. Generated code has a
separate 1 MiB limit. The total request deadline is five seconds, including
compilation, transfer, startup, decoding and validation. Cleanup has a separate
one-second allowance. The caller
applies `max_rows` separately (default 1,000 per head). A refusal never falls
back to Python.

Create a dedicated derivation interpreter using the Python version
required by PyRel 2.5.0.

```sh
uv venv tutorials/runtimes/.venv-pyrel-250
uv pip install --python tutorials/runtimes/.venv-pyrel-250/bin/python \
  "relationalai==2.5.0" "duckdb==1.5.6" "ruamel-yaml==0.19.1"
tutorials/runtimes/.venv-pyrel-250/bin/python -I -c \
  "import importlib.metadata as m; assert m.version('relationalai') == '2.5.0'; assert m.version('duckdb') == '1.5.6'; assert m.version('ruamel.yaml') == '0.19.1'"
```

Keep `tutorials/runtimes/.venv` at its historical 1.30.1/1.5.5 pair for
tutorials. The native tests and measurement driver select only
`tutorials/runtimes/.venv-pyrel-250/bin/python`. Each isolated worker checks
both installed distribution versions before compiling generated code, and the
parent checks the response pair. The constraint worker returns a closed `unsupported-runtime` refusal if any of its three pinned packages is absent or incompatible. The derivation worker reports `missing-runtime` for an absent or incompatible pair; the public prepared derivation API preserves that reason with empty extensions.

The generated projection configures an in-memory local DuckDB connection with
an internal deployment schema and a public projection schema. It uses public
`Config`, `Model`, `Field`, `Relationship`, `where`, `define`, `select`, `to_df`,
aggregate and math calls shared with the existing PyRel exporter. Native query
results check compatibility with the pinned runtime pair.

Run the native controls with the following command.

```sh
uv run pytest -q -m derivation_oracle -rs tests/test_pyrel_derivations.py --tb=short
```

The native selection includes a two-launch, 6,200-row, single-head smoke
benchmark. Run that exact control with the following command.

```sh
uv run pytest -q -s -m derivation_oracle tests/test_pyrel_derivations.py::test_benchmark --tb=short
```

The separate measurement driver uses the frozen
`tools/measure_prepared_derivations.py` generator and independent hand answers.
It records all 200 ordered heads, including every refusal, at 6,200 and
620,000 asserted rows. The Python reference uses one preparation and ordered
requests of at most 64 heads. Run both scales with the following command.

```sh
uv run python tools/measure_pyrel_derivations.py --scale both --out pyrel-measure.json
```

The driver writes one JSON file per scale with source and population digests,
all 200 ordered coverage heads and refusal reasons, paired Python/PyRel samples
(five small, three large), first launch, deadline misses and peak-memory labels.
It also accepts module invocation with
`uv run python -m tools.measure_pyrel_derivations`.
It statically classifies the 20 timed heads before any native launch. The first
comparable 15-head batch runs before the coverage sweep. Each later batch starts
a fresh native worker. Every sample reports end-to-end, preparation and
evaluation with cleanup time. A missed five-second total or evaluation deadline
leaves the report incomplete. Failed attempts remain in `native_attempts`.
Snapshot preparation is outside the enforced request timer, although its
cost is included in each reported total. A supported batch that exceeds five
seconds end to end, including the first fresh call, fails the plan's timing
qualification. Heavy host contention can also cause a required success to time
out; a passing run elsewhere does not erase that failure.
The current C4 corpus has 30 domain-count aggregate heads per scale. All are
unsupported by this private adapter and remain in the coverage denominator.
Two high-fanout join heads are refused by a plan-dependent resource bound during
bounded serial compilation, before a native worker starts.

`observed_counts` records compiler launches and their input handoffs. Worker
request writes and launch attempts come from the request owner. Actual worker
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
staging and selected-head counts for completed batches. It does not
measure PyRel's internal copies or work on incomplete attempts. Compatible heads
with the same ordered primitive types share one tagged PyRel selection. Each
head keeps its own derived definition, roles, and independently validated rows. The event log
cannot distinguish a worker launch from an interrupted attempt without a
returned status. PyRel and direct DuckDB SQL share a storage engine and are
not independent corroborating engines. Standalone Ossie export keeps its
existing formula refusals.
