# Private DuckDB derivation session (phase 1)

The DuckDB derivation adapter is available only by explicit private registration.
The public `duckdb` backend name remains reserved and unqualified. Importing the
adapter does not import DuckDB or open a database.

A prepared snapshot owns one in-memory DuckDB worker. The first eligible request
starts it and loads covered, typed base relations. Later requests reuse those base
tables; derived tables are cleared after each request. Closing the snapshot closes
and reaps the worker. A timeout, malformed result or protocol failure invalidates
the session. The existing one-shot worker remains the path for other adapters.

This phase admits nonrecursive joins, simple Integer comparisons, clause union,
ordered projection and covered anti-joins over String, Boolean and signed 64-bit
Integer columns. It uses generated SQL identifiers and bound constants. It refuses
unsupported features, excessive work and malformed values with fixed reason codes.
A covered empty relation is a valid input; an uncovered dependency has no SQL table.

The worker uses one thread, a 256 MB DuckDB memory limit, zero spill, and disabled
external access and automatic extensions. Requests have a five-second deadline,
a separate one-second cleanup allowance, bounded intermediate work and bounded
result transfer. The caller's row limit reaches the worker, which reads one extra
row per head to detect overflow. The private session never binds or writes a caller
database. The separate read-only `check.duckdb` constraint path is unchanged.

Run `tests/test_duckdb_derivations.py::test_first_query` in the default lane when
DuckDB is installed. The remaining native controls use the
`derivation_oracle` marker and require the pinned DuckDB 1.5.5 runtime.
