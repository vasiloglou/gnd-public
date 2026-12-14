# Which refusal wins when an unsupported filter runs out of work?

Claude raised this question in [the close review](../close-r1/PANEL-REVIEW.md#divergent-views).
The [executable check](refusal_order.py) runs the same two-row fixture against
the pre-SF1 exporter and the final phase code. It asserts the exit code, reason
and empty file mapping for every case. Each run checks the imported module's
location. Run from the repository root with a fresh scratch directory.

```sh
scratch=$(mktemp -d)
git archive 91edba8245576e06f8881c81e5ae090704897b8e src/gnd | tar -xf - -C "$scratch"
control=.gnd-planning/milestones/souffle-integer-filters/evidence/close-controls/refusal_order.py
PYTHONPATH="$scratch/src" uv run python "$control" --original-src "$scratch/src"
uv run python "$control"
```

Both invocations exited 0 and printed the same line.

    20 refusal checks passed with empty file sets

| Comparison in the issue model | Visit limit | Before SF1 | Final phase code |
|---|---|---|---|
| String equality `$i = "a"` | 1, 18, 23 or 35 | 2 | 4 |
| Same | 36 or 1,000,000 | 2 | 2 |
| 24 nested additions followed by String equality | 1,000,000 | 2 | 4 |
| String equality followed by those additions | 1,000,000 | 2 | 2 |
| Integer membership | All six limits | 2, membership-unsupported | 2, membership-unsupported |
| Invalid zero-argument negation | All six limits | 3, input-invalid | 3, input-invalid |

For the first four rows, exit 2 means `fragment-unsupported` and exit 4
means `work-limit`. The previous exporter rejected all scalar filters on
nonaggregate rules during admission. The new one charges for bounds and
operands before it can classify the first String operand. The initial
charge is 18 visits. Six row cells, three body bindings, a head and a
copy edge, six more binding and column visits and one term node bring
this fixture to 36. The test at 23 exhausts the budget within the row scan.
The limit of 35 reaches the first term and runs out while charging it.

This distinction affects diagnostics. No out-of-scope expression is
executed, and no partial bundle is returned. Exhaustion can prevent
discovery of a second error even at the default limit. The
[close ruling](../../notes/close-ruling.md) decides this overlap explicitly.
