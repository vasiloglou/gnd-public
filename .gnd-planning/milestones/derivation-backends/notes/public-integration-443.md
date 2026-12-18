# #443 public derivation backend integration

The owner explicitly delegated public API integration on December 18, 2026, with automatic execution and closure of #443 after integration. Constraints and operation rules stay with [milestone #31](../../rule-backends/notes/rule-backends-plan.md). The integrated base is c42c6ab9ba2a1bd2b035f25b103d4f251fa6ea8b. This is an issue follow-up to the three merged private qualifications, with the existing public entry point and the reserved backend names. No existing qualification record is rewritten.

The public [prepared API](../../../../docs/reference/python-api.md#reusing-one-validated-pair-for-derivations) constructs one fresh adapter for each qualified selection. DuckDB requires 1.5.5 in the GND environment. PyRel requires an explicitly selected absolute interpreter with relationalai 2.5.0 and DuckDB 1.5.6. Soufflé requires 64-bit 2.5; its trusted executable can be on PATH or explicitly selected. The default remains Python. Missing or incompatible runtimes, unsupported combinations and resource failures produce safe refusal without partial rows or fallback. The shared snapshot worker now reads complete reply frames within its deadline and validates the DuckDB version again at worker startup. No dependency was promoted into the base package.

## Integrated public parity on beast-3

The existing synthetic model generator and independent answers were reused with the complete 200-question model and the same 20 fixed timing heads at both scales. Each head was requested through the public API without a private registry entry. Every returned typed relation matched the hand answer and every refusal matched its recorded reason. There were zero mismatches.

| Asserted rows | Engine | Matched heads | Unsupported | Resource refusal |
|---:|---|---:|---:|---:|
| 6,200 | DuckDB | 20 | 0 | 0 |
| 6,200 | PyRel | 15 | 3 | 2 |
| 6,200 | Soufflé | 12 | 6 | 2 |
| 620,000 | DuckDB | 20 | 0 | 0 |
| 620,000 | PyRel | 15 | 3 | 2 |
| 620,000 | Soufflé | 12 | 6 | 2 |

This public integration comparison is the fixed subset. Full 200-question results, measured latency and resource limitations remain in the [DuckDB](../../duckdb-derivations/evidence/close/results-r10.md), [PyRel](../../pyrel-derivations/evidence/close/results-r7.md) and [Soufflé](../../souffle-derivations/evidence/close/results-r11.md) closure reports. These reports use different timing units and cover synthetic models only.

The new public adapter test failed on the untouched base with `unqualified-backend`. With integration in place, 142 focused API, policy and layer checks and 147 native checks passed, including actual public execution on all three engines. The affected run passed 573 tests and exposed a pre-existing four-argument private worker call incompatible with the merged process-group signature. Default arguments restored that compatibility; a targeted rerun passed 31 tests, and reference closure passed. The untouched-base Ruff output contained 116 findings, and the candidate adds none. The strict component index passed.
