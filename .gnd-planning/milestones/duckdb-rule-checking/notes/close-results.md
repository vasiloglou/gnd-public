# DuckDB milestone results

DB1 implements #330 for connected, asserted, positive guarded existential snapshots in generated DuckDB rules. The same fixture passed or failed at the expected antecedent in GND and generated PyRel. DB2 implements #327 as api.check_duckdb for fixed declarative table/role mappings, and DB3 verifies the shared fragments against ordinary GND. No backend comparison here substitutes Python output for a DuckDB run.

| Guarded case | GND | Generated DuckDB report | Exit |
|---|---|---|---:|
| covered-empty | fail | has_approved_outcome  violated  {"$i": "A"} | 1 |
| inactive | vacuous | has_approved_outcome  vacuous  (no facts for it to apply to) | 2 |
| matched | pass | has_approved_outcome  OK | 0 |
| uncovered | unchecked | has_approved_outcome  not checked  (guarded-exists-coverage-missing: approved) | 4 |
| unrelated | fail | has_approved_outcome  violated  {"$i": "A"} | 1 |

The generated program digest is 67e9444957c962af483240661abe23be2a5d7810b9efd9807dc3a3f93bdf2055. Its installed Python/PyRel/DuckDB versions are 3.13.12, 1.30.1, 2.0.1. The base program hash 547bf37bb27e2cddefb08cba8ba2c976612920f2ed3d60132941f42ad5f0225c was unchanged for the older basics model. The DB1 work-limit control passes on both engines at 200 rows and returns unchecked on both at 500. A review repair refuses cross-primitive variable reuse before execution.

| Direct case | Uniqueness | Mandatory | Subset | Exit |
|---|---|---|---|---:|
| duplicate | fail | fail | fail | 1 |
| empty-fact | vacuous | vacuous | pass | 2 |
| repaired | pass | pass | pass | 0 |

The direct API used DuckDB 1.5.5 and Python 3.14.3. For the failing uniqueness key it returned all three offending physical tuples, including two identical tuples (7,a). With max_examples=1 it returns only (7,a), total 3 and truncated=true. A zero sample preserves totals. Missing mandatory membership was key 11, and missing inclusion was key 7. Native offending facts matched as multisets. The compound subset test confirmed that separately matching key components cannot satisfy a joint tuple.

Direct example counts and witness values are omitted under customer mode or model-declared protection. Restricted NULL, missing table, missing column, incomplete role projection and incompatible type are fixed input errors. An unbound required fact reports unchecked. The actual read-only connection refused an INSERT and the original database file retained its SHA-256. The deadline check failed explicitly without returning partial verdicts. Explicit binary collation restored native String equality on NOCASE input. An empty constraint set exits zero.

Run evidence/DB3/replay.py with the repository interpreter and pass the isolated PyRel interpreter as the sole argument. The retained results.json records all normalized witnesses, model, population, database, generated program and projection fingerprints. The script rebuilds the databases, so new physical files may have new database hashes while yielding identical semantic observations.

Omitting the listed fact binding produced [fail, unchecked, unchecked] in DuckDB. Materializing the corresponding native population with no listed relation produced [fail, fail, fail]. The adapter expresses missing source coverage explicitly. This is a documented difference outside the fully bound parity claim. The omitted-binding transcript includes both results and both file and projection identities. The same file kept its digest when only the mapping changed. Repaired rows changed the digest of the file under the same projection. Three fixed input errors are recorded from actual calls.
