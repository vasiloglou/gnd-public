# Local PyRel derivation projection

Phase 1 provides a private adapter for retrieving computed typed relations from
a local PyRel 1.30.1 and DuckDB 1.5.5 interpreter. Importing the adapter does
not register or enable the reserved public `pyrel` backend. An owner or test
must inject `PyRelAdapter` explicitly and provide an absolute interpreter path.
The worker runs with `-I` and a private temporary build directory. Its
environment contains only fixed `PATH` and private `HOME`, `TMPDIR`, and
`RAI_BUILD_DIR` paths. A bounded process group is reaped on every exit,
including timeout. It does not use a hosted connection.

The adapter receives the common derivation Plan after closure, coverage,
disclosure, and capability checks. It stages validated base rows once, defines
selected derived heads using the existing PyRel rule lowering, and queries each
computed relation in declared role order. Claimed semiderived rows are never an
answer source. A complete head with zero rows remains a complete empty result.

The response binds a digest of the request, schema version, exact runtime pair,
ordered head IDs, ordered role names and primitives, rows, and an intermediate
work charge. The parent bounds the read before JSON decoding, rejects duplicate
keys and extra or missing fields, validates all typed cells and rows, and
returns no partial result. Generated application check reports and their output
bytes are unchanged.

The phase admits String, Boolean, and signed 64-bit Integer roles and
positive acyclic definitions. Negation, filters, and grouped count may compile
through the existing rule builder; native qualification of those combinations
belongs to phase 2. It refuses unsupported constructs with
`unsupported-feature`. A conservative raw binding bound refuses excessive
work with `resource-limit`. Transport corruption yields `malformed-result`;
a stalled interpreter yields `timeout`. Per request ceilings are 256 heads,
1,024 clauses, 100,000 intermediate bindings and returned cells, 8 MiB of
wire output, and five seconds including startup and staging. The common
consumer separately enforces its default 1,000 returned rows per head.

The default test `test_first_query` checks compiled selection without requiring
optional packages. The `derivation_oracle` selection requires the pinned pair
and runs two isolated batches with different inputs. Phase 2 will determine
which additional rule combinations can be enabled through the public backend.
