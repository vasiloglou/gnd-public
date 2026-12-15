# The regression case

A small made-up world for testing how an ontology is grown from questions.
Every firm, division, business, name and number here is invented; the roster
is in `names.yaml`. Nothing in this folder comes from a real company or a real
document.

## The world

Three firms publish quarterly results. Alderbrook Pantry plc prints its
amounts in millions, Birchmoor Haulage plc in thousands and
Cobwell Instruments plc in units. Each report has a publication time, a table of
quarterly figures, a breakdown of one quarter's revenue, and a few sentences
of narrative. Two of the firms acquired stakes in other businesses.

Fourteen question templates ask about this world: totals and breakdowns of
revenue, two kinds of profit, acquisitions, the latest reported quarter, a
division that two firms each have, and four comparisons across firms.

## The inputs

| Path | What it is |
|---|---|
| `questions.yaml` | the question templates and the instances asked |
| `needs.v0.yaml` | the data each question needs, with a binding to each model |
| `spec/` | four specification documents written from the needs, and an amended issue of the first |
| `reports/` | the three reports |
| `growth/seed.orm.yaml` | the empty model the growth starts from |
| `growth/round-NN.reply.json` | the grower's reply to each document, with the defects the case studies |
| `growth/round-NN.proposal.json` | each reply as an evolution proposal |
| `growth/round-04-gap.reply.json`, `growth/round-04-rerun.*` | round 4 held for a gap in the specification, and rerun after the amendment |
| `growth/repaired/` | replies that grow the repaired model from the same documents |
| `grown/model.orm.yaml` | the model the four defective rounds leave |
| `repaired/` | the same world modelled so that every need can be answered, with its reference populations |
| `pinned/` | a root that includes a reviewed model by pin |
| `nominations/` | a reviewer's nomination of one family of overlapping fact types |
| `populations/` | small populations in the grown and repaired shapes |

The grown model is valid and wrong in ways a validator does not see. The
repaired model is one way to put it right in today's format.

## The answer key

The folder `expected/` holds the answer key: the gold facts, the answers, the
ledger of defects, the finder's output and its classification, and the
targets. A reader who wants to work the case blind stops here and does not
open it.

## Running it

```bash
uv run pytest -q tests/test_oq0_regression_case.py
```

The derived files (the proposals, the grown model, the populations, the
nominations and the finder's output) are regenerated from the authored ones
with:

```bash
PYTHONPATH=tests uv run python -m support.oq_regression_build
```

The tests compare the committed files with a fresh run, so a change to an
authored file needs this command before the tests pass again.
