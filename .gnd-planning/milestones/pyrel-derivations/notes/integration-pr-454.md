# PR 454 · integrate DuckDB and PyRel

The owner approved merging #453, #454 and #455 in order. The incoming main commit is 3f940b674023f2be2fa4d36aba76f1e90ec9b9b2, the merge of #453. The independently reviewed PyRel branch tip is 82524adc5b965d806c9a4931b4dd9e0222ef076d. This merge preserves both histories.

The common process boundary retains DuckDB's snapshot session, validated output errors and backend-specific precision refusal, and PyRel's bounded compiler and native request owner. PyRel's compiler and direct execution paths use the same checked refusal protocol. Both module assignments remain in the layer inventory. Component pages were regenerated from combined source and retain both hand-written component entries.

The active dynamic lookup chain extends the DuckDB phase 7 successor using the [exact integration fixture](../../../../tests/fixtures/derivation_backends/integration/pyrel-dynamic-query-successor.json). It records 10099 distinct rows and 12516 occurrences, with 61 added entries and 0 removed entries. Its digest is 6e2426dbc88a5902cd25410470bf34f5087e5a28740e28ce8be5e41f406df766. The original PyRel phase 1–6 fixtures retain their digests at their reviewed commits and are preserved as historical branch evidence. The last reviewed PyRel fixture digest is a8044d0bad516bf22bbc35a663ab41133958989c14c5e327316064c950a209cf. The new successor reconciles the merged tree rather than chaining two independent forks without a new baseline.

On beast-3 the integrated source passed 204 focused policy, layer and scaffold checks, 464 affected tests and all 129 native cases across DuckDB and PyRel. Ruff matched the approved 116-finding baseline. Strict component checks passed. No production registration is enabled. #443 remains open.
