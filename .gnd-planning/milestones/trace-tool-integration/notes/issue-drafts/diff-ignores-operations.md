# Draft issue: `gnd diff` does not report changed operations

Status: posted by the coordinating session as [issue #490](https://github.com/vasiloglou/gnd-public/issues/490), with the owner's approval. This is the draft; the issue may differ.

**What happens.** GND 0.7.8. Two models that differ only in an operation get a report with no difference in it, and exit 0. The two model digests differ, but nothing says why.

**Reproduce** in an empty folder:

```sh
python - <<'PY'
import json
ex = {"source": "explicit", "status": "confirmed", "provenance": {"csdp_step": 7, "user_quote": "Needs a permit."}}
fact = lambda name: {"id": name, "reading": "{Token} is " + name, "roles": [{"object_type": "token", "role_name": "value"}]}
model = {
    "version": 2, "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
    "object_types": [{"id": "token", "name": "Token", "kind": "value", "primitive": "String"}],
    "fact_types": [fact("recorded"), fact("permitted")],
    "operations": [{
        "id": "record", "reading": "{Token} is recorded", "parameters": [{"name": "x", "object_type": "token"}],
        "preconditions": [{"id": "pre_permitted", "modality": "alethic",
                           "require": [{"fact_type": "permitted", "bind": {"value": "$x"}}], **ex}],
        "effects": [{"assert": {"fact_type": "recorded", "bind": {"value": "$x"}}}],
        "frame": {"modality": "alethic"}, **ex}],
}
json.dump(model, open("a.orm.json", "w"))
model["operations"][0]["preconditions"][0]["modality"] = "deontic"
json.dump(model, open("b.orm.json", "w"))
PY
gnd diff a.orm.json b.orm.json; echo "exit $?"
```

In `a`, recording a fact without a permit is an error. In `b` it is only a warning. The output holds two digests and no difference. It never mentions the operation, in text or in `--format json`.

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
