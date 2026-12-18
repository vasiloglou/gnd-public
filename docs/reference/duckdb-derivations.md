# Private DuckDB derivation session (phases 1–3)

The DuckDB derivation adapter is available only by explicit private registration.
The public duckdb backend name remains reserved and unqualified. Importing the
adapter does not import DuckDB or open a database.

A prepared snapshot owns one in-memory DuckDB worker. The first eligible request
starts it and loads covered, typed base relations. Later requests reuse those base
tables; derived tables are cleared after each request. Closing the snapshot closes
and reaps the worker. A timeout, malformed result or protocol failure invalidates
the session. The existing one-shot worker remains the path for other adapters.

C1 admits nonrecursive joins, Integer comparisons, String equality and inequality, clause union, ordered projection
and covered anti-joins. C2 also admits nonrecursive groups with count, sum, min,
max and avg over distinct ordered over bindings and evaluated values. A
declared count domain includes covered members with no contributions as zero.
The reference 10,000-row domain and extended numeric contribution limits
produce typed unavailable results. Both limits count joined bindings before
deduplication, including distinct proof paths. The aggregate runs before its
where filter. A post-aggregate filter may use only group and result variables.
Projection, aggregate operand and comparison types are checked against bound
roles before SQL runs, including when the source is empty. A malformed private
role map receives an unsupported-feature refusal.
Candidate joins are counted before SQL DISTINCT, so repeated proofs consume
work even when they collapse. For nonaggregate typed terms, ordered filters run
before the candidate count. The worker reads candidates in bounded batches and
stops after 100,000 surviving bindings, including duplicates. After each
stage charges its qualifying proofs, the worker stores distinct projected
head tuples for later strata. This also applies to aggregate heads whose group
results project to the same tuple. Typed JSON batches load these rows while
preserving canonical exact text, binary strings, signed Integer cells and
finite Float heads. Pure head projections with identical head-variable inputs
are evaluated once after all ordered filters and proof checks. Direct typed
Integer comparisons, Boolean equality and binary String equality may prune in
SQL across an ordered, statically total filter prefix. Canonical Decimal and
Rational equality or inequality may also prune for operands of at most 18
characters, including canonical bound literals: each cross product then fits
the 38-digit guard. A longer exact operand remains in the stream, and no
later SQL filter removes its row before exact evaluation can report a precision
failure. Numeric ordering outside the direct bounded Integer case uses exact
term evaluation. These controls cover the stated comparison shapes and the
measured two-filter 100,001-pair workload; they do not qualify arbitrary
predicates or literal forms.

Stored columns support String, Boolean, signed 64-bit Integer, canonical Decimal
and canonical Rational. Exact numeric columns use canonical text in SQL; no
implicit floating cast participates in identity or aggregation. Exact arithmetic
is bounded to 38 decimal digits in each numerator and denominator at every
fold step. After SQL DISTINCT, the worker proves a common integer scale and
a safe bound for every SQL HUGEINT cast and aggregate ordering. DuckDB computes
count, sum, min, max and the numerator of avg; an exact worker comparison guards
the native result. Integer results must fit signed 64-bit width. Width failures report
unsupported-precision; malformed exact wire values report malformed-result.
An average of Rational inputs can return a reduced Rational, such as 1/3.
Integer averages retain the reference's Fraction result and report
term:head-non-integral when projected directly as a nonintegral head value.
Decimal averages produce Rational results; a direct Decimal head is refused.
A final declared Float round projection uses the reference ties-to-even
conversion. A derived head containing Float may be returned as a final result;
a later clause reading that head through a body atom, negation or count domain
is refused before SQL executes. Direct Float filters are refused. General
Float division and unproved numeric paths are refused.
Term unavailability propagates to dependent heads while independent heads
can complete in the same batch.

SQL uses generated identifiers and bound constants. The worker has one thread,
a 256 MB DuckDB memory limit, zero spill, and disabled external access and
automatic extensions. Requests have a five-second deadline, a separate one-second
cleanup allowance, bounded intermediate work and bounded result transfer. The
caller’s row limit reaches the worker. For prepared DuckDB requests, it
collects requested heads in caller order after all dependency work, reads at
most one extra row against the remaining batch limit, and sends no rows for
unrequested or overflowing heads. A validated overflow marker preserves the
output-limit status; intermediate proofs still count toward the work limit.
Direct private Plans without a requested order retain their legacy bounded
row prefixes. The private session never binds or writes a caller database.
The separate read-only check.duckdb constraint path is unchanged.

C3 admits one binary linear transitive closure over a covered, asserted
String pair relation. The seed projects each edge. The recursive clause may
place the edge atom before or after the self atom, with one shared middle
variable. SQL deltas and set difference remove repeated proofs, including
diamond paths and cycles. Each candidate stage counts toward the 100,000-row
work limit. A limit reached before a fixpoint refuses the entire request;
no partial closure is returned. A later stratum may read the completed
closure, including through a covered anti-join. Mutual recursion, arithmetic
recursion, and other recursive shapes refuse as unsupported-feature.

Install the optional pinned runtime with `uv sync --group dev`. The adapter
requires DuckDB 1.5.5; a missing or different version refuses as
missing-runtime after explicit private registration. Without registration,
`backend="duckdb"` refuses as unqualified-backend even when DuckDB is installed.
No default backend or checker path selects this adapter. The worker loads
only base relations referenced by the model, from the validated private
snapshot. It never reads caller SQL or a caller database.

The public prepared API can be exercised in a controlled application or test
by explicitly registering `DuckDBAdapter()` in the private `_REGISTERED`
registry for the lifetime of one scope, then calling
`api.prepare_derivations(model, population, backend="duckdb")` and
`snapshot.evaluate_result(fact_types=["reach"], max_rows=1000)`.
Restore the previous registry entry when the scope ends. Public calls accept
at most 64 requested heads. A protected head returns `protected` unless the
call explicitly requests unredacted access under the disclosure policy.
An incomplete coverage or unsupported head remains unavailable. A qualified
request never silently falls back to Python.

| Capability | DuckDB 1.5.5 private adapter |
|---|---|
| Join, union, Integer filter, String equality and inequality, covered negation | Qualified C1 shapes |
| Distinct group count, sum, min, max, avg | Bounded C2 exact subset |
| Decimal and Rational | Canonical exact text and proved 38-digit bounds |
| Binary linear transitive closure | One String pair head over an asserted edge |
| Mutual or nonlinear recursion, general Float division | Refused |
| Worker and output | Five-second request, 256 MB engine memory, 100,000 work rows and cells, 8 MiB wire |
| No optional runtime or unqualified name | Deterministic safe refusal |

The native controls in tests/test_duckdb_derivations.py use the
`derivation_oracle` marker and require DuckDB 1.5.5. The independent full drivers are
`python -m tools.measure_duckdb_derivations --scale small --out small-ledger.json`
and
`python -m tools.measure_duckdb_derivations --scale large --out large-ledger.json`.
The ledger records the actual Python executable, script path and resolved output
path in `driver_invocation`; these commands are examples until the parent runs
them and saves the ledgers. The native `test_benchmark` is a smoke check only.
The full driver keeps the original 200 question generator and the
fixed 20 question timing subset at 6,200 and 620,000 rows, records refusals
per question, and compares completed typed answers with independent answers.
The report contains paired raw samples, physical ingest and compile times,
core execution time, collection and cell decode time, parent validation time,
per-group setup samples, and sampled cumulative process memory. Time fields
are seconds and memory fields are bytes. `cumulative_rss_sample_bytes` sums
one post-evaluation RSS sample for the live driver and worker PIDs. It is not
a worker peak; the driver-only `rss_process_high_water_bytes` is a separate
process high-water mark. `process_count_observed_at_sample` is a live PID count,
while `process_count_estimated_for_arm` is the expected topology, not a launch
or peak-process census. The worker has a 256 MB DuckDB engine limit, which does
not bound all process RSS. Collection includes the final SELECT and fetch; the
core execution timer excludes it and
compilation. Parent validation is timed separately. All 200 question outcomes
must complete before the report can claim acceleration, and the claim also
requires a lower median warm DuckDB batch time than prepared Python on the
same fixed 20 questions. Refusals and omissions remain in the full denominator
and make the run incomplete. A missing crossover remains visible in the
report. These measurements do not activate the default backend. Qualified scope is
limited to the typed joins, filters, aggregate forms and binary linear recursion
listed above; unsupported questions and resource refusals stay in the 200-head
denominator. Earlier full runs each refused 19 String-comparison joins. The
subsequent binary String comparison repair is controlled by the native
`test_c3_typed_string_filters_and_integer_control` cases for joined variables,
case-sensitive equality, inequality and Unicode data. Those earlier refusals
remain historical evidence, not successful results for the current bytes.
