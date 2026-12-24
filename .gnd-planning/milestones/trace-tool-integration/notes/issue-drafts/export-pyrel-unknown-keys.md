# Draft issue: `gnd export pyrel` accepts models that `gnd validate` rejects

Status: posted by the coordinating session as [issue #489](https://github.com/vasiloglou/gnd-public/issues/489), with the owner's approval. This is the draft; the issue may differ.

**What happens.** GND 0.7.8. A model with a key the schema does not know is refused by `gnd validate` (exit 3). `gnd export pyrel` exports it with exit 0 and no warning. The exported program embeds the key, and its own admission step accepts the model too.

**Reproduce** from the repository root:

```sh
python - <<'PY'
import json
model = json.load(open("tests/fixtures/public-transition-trace/expense/v2_expense.orm.yaml"))
json.dump({**model, "trace_rules": [{"id": "read_before_cancel"}]}, open("unknown.orm.json", "w"))
PY
gnd validate unknown.orm.json; echo "exit $?"
gnd export pyrel unknown.orm.json --out unknown.py; echo "exit $?"
```

| Command | Result |
|---|---|
| `gnd validate` | `Additional properties are not allowed ('trace_rules' was unexpected)`, exit 3 |
| `gnd export pyrel` | `Exported PyRel program to unknown.py`, exit 0 |

The same happens when the key is inside an operation. `gnd export pyrel --rules duckdb`, `--rules lqp`, `ossie`, `souffle`, `lean` and `ilp` all refuse such a model.

**Why it matters.** Someone who misspells a rule's key gets a checker that silently does not check it. It will matter more when the model format grows: this export would accept and ignore a rule type it does not support.

**Cause.** `render_pyrel` in `src/gnd/export/emit.py` parses the document itself and calls the normal loader only for include roots and unattended sources. `admit_model` in `src/gnd/export/pyrel_runtime.py` does not look at unknown keys.

**Proposed fix.** Validate every model with the normal loader before rendering and exit 3 with its message. Decide separately whether the exported program should also refuse unknown keys, since it is meant to run without GND.

**Done when**

- [ ] A model that `gnd validate` rejects is never exported, for a key at the top level and inside an operation.
- [ ] Programs exported from valid models are byte-identical to today's.
- [ ] `tests/test_trace_tool_compatibility.py` expects a refusal in its `export-pyrel` rows.

Not tested: running the exported program under PyRel.
