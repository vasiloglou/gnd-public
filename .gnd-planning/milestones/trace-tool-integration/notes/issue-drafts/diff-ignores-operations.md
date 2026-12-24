# Draft issue: `gnd diff` does not report changed operations

Status: draft, not posted.

**What happens.** GND 0.7.8. Two models that differ only in an operation get a report with no difference in it, and exit 0. The two model digests differ, but nothing says why.

**Reproduce** from a checkout that has `tests/fixtures/trace-compatibility/consumers.json`:

```sh
python - <<'PY'
import json
model = json.load(open("tests/fixtures/trace-compatibility/consumers.json"))["small_model"]
json.dump(model, open("a.orm.json", "w"))
model["operations"][0]["preconditions"][0]["modality"] = "deontic"
json.dump(model, open("b.orm.json", "w"))
PY
gnd diff a.orm.json b.orm.json; echo "exit $?"
```

In `a`, recording a fact without a permit is an error. In `b` it is only a warning. The output holds two digests and rows that say `implies`. It never mentions the operation, in text or in `--format json`.

**Why it matters.** Someone who compares two versions of a policy can read this report as "nothing changed" after a rule was weakened.

**Cause.** `src/gnd/diff.py` compares constraints and derivations. It never reads `operations`.

**Proposed fix, smallest first**

1. Say that operations differ and were not compared. Compare the two values of `gnd.transition.operations_digest`.
2. Later, list added, removed and changed operations, preconditions and dynamic rules by ID.

Whether step 1 should change the exit code or the `gnd-diff/1` format is a compatibility decision.

**Done when**

- [ ] Models that differ only in an operation produce a visible notice in text and JSON.
- [ ] Models with equal operations give the same report as today.
- [ ] `docs/reference` says what `gnd diff` compares.
