# Private DuckDB derivation session (phases 1–2)

The DuckDB derivation adapter is available only by explicit private registration.
The public duckdb backend name remains reserved and unqualified. Importing the
adapter does not import DuckDB or open a database.

A prepared snapshot owns one in-memory DuckDB worker. The first eligible request
starts it and loads covered, typed base relations. Later requests reuse those base
tables; derived tables are cleared after each request. Closing the snapshot closes
and reaps the worker. A timeout, malformed result or protocol failure invalidates
the session. The existing one-shot worker remains the path for other adapters.

C1 admits nonrecursive joins, Integer comparisons, clause union, ordered projection
and covered anti-joins. C2 also admits nonrecursive groups with count, sum, min,
max and avg over distinct ordered over bindings and evaluated values. A
declared count domain includes covered members with no contributions as zero.
The reference 10,000-row domain and extended numeric contribution limits
produce typed unavailable results. Both limits count joined bindings before
deduplication, including distinct proof paths. The aggregate runs before its
where filter. A post-aggregate filter may use only group and result variables.
Candidate joins are counted before SQL DISTINCT, so repeated proofs consume
work even when they collapse.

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
conversion. General Float division and unproved numeric paths are refused.
Term unavailability propagates to dependent heads while independent heads
can complete in the same batch.

SQL uses generated identifiers and bound constants. The worker has one thread,
a 256 MB DuckDB memory limit, zero spill, and disabled external access and
automatic extensions. Requests have a five-second deadline, a separate one-second
cleanup allowance, bounded intermediate work and bounded result transfer. The
caller’s row limit reaches the worker, which reads one extra row per head to
detect overflow. The private session never binds or writes a caller database.
The separate read-only check.duckdb constraint path is unchanged.

The native controls in tests/test_duckdb_derivations.py use the
derivation_oracle marker and require DuckDB 1.5.5. The default lane also
runs test_first_query when DuckDB is installed. Public enablement,
recursion and acceleration measurements remain phase 3 work.
