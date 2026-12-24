# What changed against the plan

| Plan r4 | Delivered |
|---|---|
| One decision table per row, all rows in one table | Two tables: commands, and Python or session consumers. Skills carry no decision because nothing ran as a skill |
| Contract names, samples and table agree by a default test | The sample script checks this and stops on a difference. A default test would tie later milestones to this evidence |
| Vectors under one folder per case | One `vectors.json`, plus `pending.json` for owed refusals |
| Each excluded consumer has a passing refusal test today | True for command rows. `evolve` and `exp run` have a pending expectation only |
| `docs/compatibility.md` not named | It got one paragraph. `docs/release-notes.md` got a link repair that the strict build needed |

Question for the close: which consumers must support the first release? Delegated answer: `gnd check`, `gnd validate` and the Python API. All others refuse with a named cause until their support is shown.
