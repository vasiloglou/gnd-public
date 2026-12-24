# Milestone 24 delta for the readiness review

Base e7549599. The local merge 3414273e brought in milestones 19 and 20 and issue 489; those files are not part of this delta.

| Path | Change |
|---|---|
| `src/gnd/exp/repair_hints.py` | New. `build_hints`, `render_hints`, `repeated_failures` |
| `src/gnd/exp/incomplete_attempt.py` | New. `describe_run` |
| `tools/repair_trial.py`, `tools/repair_trial.json` | New. Protocol, development tasks, runner without a model client |
| `tests/test_repair_hints.py`, `tests/test_incomplete_attempt.py`, `tests/test_repair_trial.py` | New |
| `docs/how-to/repair-agent-policy-failures.md` | New guide |
| `docs/reference/python-api.md`, `formats.md`, `capabilities.md` | New section and rows |
| `tools/gnd_layers.json`, `tools/run_tutorials.py`, `dev/components/**` | Inventory rows |
| `tests/support/pyrel_application_successors.py`, `tests/test_rof4_accept_identities.py`, `tests/test_development_scaffold.py`, `tests/test_documentation_tutorials.py` | Inventory rows |

No existing module under `src/gnd` changed. No report, schema, session contract, ranking or feedback format changed.
