# DuckDB rule checking close, 2026-11-28

Accept DB1 through DB3 for #327 and #330 on the topic branch under the owner's six-milestone auto delegation. The close panel received all six valid opinions, exceeding the four-reviewer project requirement. The validated synthesis covers every concern. The final evidence changes have no second independent opinion.

- Both direct and generated checks were genuinely executed. The direct adapter used DuckDB 1.5.5 and Python 3.14.3. Generated PyRel 1.30.1 programs ran on Python 3.13.12 with DuckDB 2.0.1 and again with DuckDB 1.5.5. Every guarded observation and the capped sample agree across the two generated runs. Direct and generated checks implement their respective fragments; no LQP, hosted or universal backend equivalence is claimed.
- The final replay pins native GND source by its Git tree, the input populations, guarded model, generated Python, original compressed physical database and normalized projections. The replay in evidence/DB3 now has a --verify option and passed against the retained transcript. Physical identities after a database rewrite can legitimately change. The transcript records those identities, and the replay verifies which input changed independently of checking its observations. The Python and PyRel interpreters are explicit arguments or recorded program metadata.
- The failing uniqueness case preserves repeated identical physical rows. Additional native probes compare 125 failures against deterministic DuckDB prefixes at 0, 1, 20 and 100. The generated program prints exactly 100 of 125 antecedent bindings and reports truncation. The direct adapter's NOCASE regression verifies native binary string comparison. The bound fixture uses a table containing a period and columns containing a space and a quote.
- The resource tests record real engine settings, a real read-only write refusal, deadline refusal, and a real DuckDB out-of-memory exception produced under a deliberately reduced memory budget. No workload was sized to exhaust 256 MB in production. The guarded ceiling is 200,000 native candidate-row, probe and merged-prefix operations. In the two-atom fan fixture with N antecedents, N candidates in each consequent relation, the first-stage join has N² partials. At N=200 the budget permits a verdict; N=500 exceeds the limit before completing the join. Mixed bound primitives, disconnected rules, LQP and nonempty existential filters have refusal tests. New functionality is documented in docs/reference/capabilities.md, docs/reference/python-api.md and docs/reference/disclosure.md.
- The explicit roster contains 7 and 11. With no rows in the applicable fact, native mandatory participation and the database adapter both report vacuous/2. With the listed table unbound, its same-object role could contribute to the universe. The database adapter reports both dependent constraints unchecked. Native GND checks a materialized population with the listed fact omitted and returns definite failures; both outcomes are retained. This is an explicit limit on parity. Ordinary exit 2 denotes vacuity, exit 1 a violation, exit 4 indeterminate, and exit 3 unusable input.
- DB3 broad checks passed 904 with 41 deselected and two disclosure-inventory failures. After updating the exact successor the affected RF6 and differential selection passed. The close repairs passed all three direct parity/resource tests. No merge or release decision is included.

Reproduction from the milestone checkout:

```sh
p=.gnd-planning/milestones/duckdb-rule-checking/evidence/DB3
.venv/bin/python "$p/replay.py" "$GND_TUTORIAL_PYREL_PYTHON" --verify "$p/results.json"
.venv/bin/python -m pytest -q tests/test_duckdb_bindings.py tests/test_duckdb_backend_parity.py tests/test_duckdb_rule_checking_phase1.py
```

- notes/duckdb-rule-checking-plan.md 08f71ecac776be870799c1d19b8427119bb1fa7eacfd29dba13ae58472e26fdb
- notes/close-panel-r1.md 9fec87a692c3746b34890ede44122490d91f134257c2fa819c0b08fea39b6d98
- evidence/close-review-r1/run.json a65192835d4f07a33a3c9961489617833e9c22949f312cde2f4d13a5b7cdd5da
- evidence/DB3/results.json 33a032815fbfdff3f82c10ae9c0482b13ba83ec87ad997094255cb6f080fc576
- evidence/DB3/fixture.duckdb.gz 2c1709fa3df592488cc6ac7f4e079faa174e20f7959f11182cba20cfb494e81d
