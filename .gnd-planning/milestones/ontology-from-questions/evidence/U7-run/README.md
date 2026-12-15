# The U7 run: from four questions to a model that answers them

One run on made-up material (a marina), by a fresh agent that read only the
packaged skills and the how-to. `questions.md` holds the questions,
`agent-report.md` the agent's report, `commands.log` every `gnd` command it
ran with its exit code (`RUN` is its run folder, `REPO` the repository).

| File | What it is |
|---|---|
| `vocabulary.orm.yaml`, `references/` | the vocabulary model of the specification, with its catalogue |
| `questions.needs.yaml` | the needs file as the skill says to write it; question 4 is a computed count |
| `questions-rows.needs.yaml` | the workaround: question 4 returns the rows to count |
| `marina-spec.md`, `round-01.reply.json` | the specification document and the one round's reply |
| `run-b/` | the grown model, its reviewed include, the decisions, the resolutions and the run record |
| `marina.pop.json` | a small made-up population |
| `needs-check-*.json`, `readiness-*.json` | the reports of the two checks on the grown model, for each needs file |

To check the vocabulary again, from the repository root:

```
gnd needs check EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions.needs.yaml        # exit 4: one need unchecked
gnd needs check EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions-rows.needs.yaml   # exit 0
gnd catalogue check EVIDENCE/vocabulary.orm.yaml                                  # exit 0
gnd needs review EVIDENCE/vocabulary.orm.yaml EVIDENCE/questions.needs.yaml       # exit 0
```

The run folder's working files (proposal, preview, packets, records) were
not kept; the run record names them by digest.
