# Use GND from Python

Use `gnd.api` when your application already has a model and needs to validate
inputs, check candidate facts, explain them, or audit a state change. The API
returns ordinary dictionaries; your application decides how to display a
finding and what action to take.

The supported functions are `validate`, `check`, `check_with_receipt`, `transition`,
`verbalize`, `verbalize_rules`, `diff`, `witness`, `replay`, `why_not` and
`compose`, plus `verbalize_model`: twelve functions, the one count other pages refer to. The opt-in `EvaluationSession`
class reuses eligible work between calls. Code generation, experiment
orchestration, and model evolution have CLI and skill workflows described in
the [task guides](../advanced.md).

For a growth round, `gnd.api.verbalize_model(path, for_growth=True)` returns
the canonical compact inventory as a string. Its UTF-8 encoding is byte-identical
to `gnd verbalize model MODEL --for-growth`. Omitting the keyword gives the
ordinary full model review.
The growth option revalidates a loaded model because its nested rows can change.

For partial row rejection in unattended growth, `gnd.growth_rows.GrowthRowRepair`
keeps the gated reply. Its `repair_with` method sends the grower the rejected
slots and reasons, rechecks sparse corrections through the host gate, and
returns the cumulative state. Use `GrowthRowRepair.for_model(reply, gate, before_model, bindings=...)`
to validate numeric values in rows of pre-existing fact types. Supply source resolvers for unit conversions
and canonical identifiers when those depend on the input format. Use `accepted_reply()` for final application.

A changed composed vocabulary must be reloaded from its root before rendering.
For a round that may apply edits, capture its original root bytes and verify its include pins.

## Set up the examples

Install GND using the [quickstart](../quickstart.md), then run these blocks in
order from a fresh directory. Every block starts a new Python process; the
files on disk carry the examples forward. The data is synthetic and every
example runs locally without an API key or native compiler.

<!-- gnd-run expect=0 -->
```python
from importlib.resources import files
from pathlib import Path
from shutil import copytree

copytree(str(files("gnd") / "examples" / "dispatch"), "api-dispatch")
assert Path("api-dispatch/model.orm.json").is_file()
```

## `validate`: check the model before using it

<!-- gnd-run expect=0 -->
```python
from gnd import api

result = api.validate("api-dispatch/model.orm.json")
assert result["exit_code"] == 0, result
print("The model is structurally and semantically valid.")
```

`validate(model, *, unredacted=False, references=None)` accepts a string,
`Path`, or loaded `Model`. It checks the model's shape and semantic rules and
binds declared fixed references. It returns a report dictionary with
`exit_code`, issues/warnings as applicable, and versioned report metadata.
Success means the declaration is valid; it does not check a population or
establish that the domain rules are complete.

## `check`: inspect a failure and its repair

<!-- gnd-run expect=0 -->
```python
from gnd import api

model = "api-dispatch/model.orm.json"
failed = api.check(model, "api-dispatch/seed.pop.json", admission=True)
assert failed["exit_code"] == 1, failed
findings = [v for v in failed["report"]["verdicts"] if v["verdict"] == "fail"]
assert len(findings) == 1
assert findings[0]["constraint_ref"] == "constraints[1]"
print(findings[0]["message"])

repaired = api.check(model, "api-dispatch/repaired.pop.json", admission=True)
assert repaired["exit_code"] == 0, repaired
print("The repaired shipping facts satisfy the checked rules.")
```

`check(model, population, *, compiled_operations=False, unredacted=False,
anchors=None, document=None, population_bytes=None, admission=False,
references=None, composition=None, sources=None)` accepts paths or loaded
`Model`/`Population` objects. It returns the same payload as the CLI's
JSON check. The admission option also reports which asserted fact occurrences
are admitted or blocked; it does not edit or remove any facts.

For snapshot checking, band `0` means pass, `1` an alethic failure, `2` a
vacuous result, `3` invalid input, and `4` indeterminate. A deontic violation is
reported as a warning. Read the actual verdicts even when the band is zero.
Precedence when several conditions occur is `3 > 1 > 4 > 2 > 0`.

Anchors connect values to source document spans. Supply `anchors` and
`document` together; if using an in-memory population, supply its original
`population_bytes` so the source binding can be checked. A sidecar may be
version 1 or version 2 (several anchors per fact role, each of which must
hold); see [anchor sidecars](anchors.md). `composition` (a record path or the
record from `compose`) and `sources` (the composition directory) go together
and check a composed population against each source; they are refused with
`anchors`, `document`, `references`, `compiled_operations`, `admission` or
`population_bytes` (see [composition](composition.md)). The optional
`references` argument is a `BoundReferenceContext` for applications that
already manage fixed-reference binding. Path-based examples resolve declared
references beside the model automatically.

## Load a population with a byte bound

`gnd.population.load_population(path, *, model=None, max_input_bytes=None)` loads
JSON or YAML from a regular file. `load_population_bytes(data, *, source,
model=None, max_input_bytes=None)` applies the same bound to supplied bytes;
`source` supplies the suffix used to choose JSON or YAML. For a file's raw
bytes, use `read_population_bytes(path, *, max_input_bytes=None)`.

The default population bound is 10 MiB. Set `max_input_bytes` to an integer
from 1 through 268435456 (256 MiB), inclusive. The bound counts UTF-8 encoded
bytes, and a document of exactly that size is accepted. An invalid bound raises
`ValueError` before file access. Oversized input raises `PopulationLoadError`
with the effective byte cap. Omission also respects a separately lowered JSON
decoder default. The CLI keeps its own default and accepts no loader override.

```python
from gnd.model import load_model
from gnd.population import load_population

model = load_model("model.orm.yaml")
population = load_population("large.pop.json", model=model, max_input_bytes=64 * 1024 * 1024)
```

## Check a stream of populations

Load the model once and validate each candidate against it. This example
compares the complete reports from both APIs. In your own loop, choose
`api.check` for independent checks or an [evaluation session](#reusing-evaluation-work-across-snapshots)
to reuse work across related snapshots.

<!-- gnd-run expect=0 -->
```python
from contextlib import closing
from importlib.resources import as_file, files

from gnd import api
from gnd.model import load_model
from gnd.population import load_population

approvals = files("gnd") / "examples" / "approvals"
with as_file(approvals / "model.orm.yaml") as path:
    model = load_model(path)

def candidates():
    for name in ("state.pop.yaml", "claimed-post.pop.yaml"):
        with as_file(approvals / name) as path:
            population = load_population(path, model=model)
        yield population

with closing(api.EvaluationSession(model)) as session:
    for population in candidates():
        direct = api.check(model, population)
        reused = session.check(population)
        assert direct == reused
        print(direct["exit_code"])
```

Both APIs look for assurance evidence on every check. When evidence is
unavailable, they automatically skip the scan of installed code and schemas
used to identify the producer. Reports still list uncovered applicable scope IDs.

With authenticated evidence, GND scans the installed files to verify evidence
freshness and scans them independently to identify the producer.
`check_with_receipt`, `check_with_extensions`, transitions and CLI checks
still compute a fresh producer identity. The time saved depends on the
installation and workload.

## `verbalize`: display the supplied facts

<!-- gnd-run expect=0 -->
```python
from gnd import api

result = api.verbalize(
    "api-dispatch/model.orm.json", "api-dispatch/repaired.pop.json"
)
assert result["exit_code"] == 0, result
assert result["rows"], result
print(result["rows"][0])
```

`verbalize(model, population, *, anchors=None, document=None,
population_bytes=None, unredacted=False)` returns
`{"rows": [...], "exit_code": ..., "error": ...}`. Each row describes a
supplied fact using the model's reading. This is useful for an inspection page
or a review screen. It performs no LLM call and does not turn a sentence into a
checker verdict. This function verbalizes a **population**; `verbalize_rules`
below renders the model's derivation rules.

## `verbalize_rules`: read a derivation rule back as text

<!-- gnd-run expect=0 -->
```python
from gnd import api

result = api.verbalize_rules("api-dispatch/model.orm.json")
assert result["exit_code"] == 0, result
rule = result["rules"][0]
assert rule["status"] == "rendered", rule
print(rule["fact_type"], ":", rule["text"])
```

`verbalize_rules(model, *, fact_types=None)` returns one entry per derived fact
type, in id order. A rendered entry's `text` is the sentence the full model
verbalization prints for that rule, so an application can compare a rule with
the question it was written for without keeping its own renderer. A rule
written as prose comes back as `unsupported` with reason `prose-rule`. The
payload and its rules are in the
[rule verbalization reference](rule-verbalization.md).

## `compose`: one population from several documents

`compose(model, directory)` reads a composition directory (a manifest and,
per source, a population, its anchor sidecar and its document), and returns
the composed population and a value-free record of each composed fact's
source facts. It writes nothing. `check(model, population,
composition=RECORD, sources=DIRECTORY)` re-derives the composition first and
names each offending composed fact's sources. The layout, the manifest and
the record are in the [composition reference](composition.md).

## `diff`: compare rules over the same vocabulary

The following comparison uses a catalog-only variation of the dispatch model:
shipping requests must name an approved warehouse. It changes that rule from
hard enforcement to advisory feedback. Both compared models retain the same
vocabulary. Temporal models are currently outside the diff consumer's support;
the date/window vocabulary is removed before either comparison model is saved.

<!-- gnd-run expect=0 -->
```python
import json
from pathlib import Path
from shutil import copytree
from gnd import api

copytree("api-dispatch", "api-diff")
root = Path("api-diff").resolve()
document = json.loads((root / "model.orm.json").read_text())
keep = {"dispatch_request", "dispatch_allowed", "dispatch_leg", "dispatch_reachable"}
document["fact_types"] = [f for f in document["fact_types"] if f["id"] in keep]
document["object_types"] = [t for t in document["object_types"]
                            if t["id"] in {"dispatch_type_job", "dispatch_type_node"}]
document["constraints"] = [document["constraints"][0]]
(root / "model.orm.json").write_text(json.dumps(document))
document["constraints"][0]["modality"] = "deontic"
(root / "advisory.orm.json").write_text(json.dumps(document))
populations = Path("diff-populations").resolve()
populations.mkdir()
candidate = json.loads((root / "repaired.pop.json").read_text())
candidate["facts"] = {k: v for k, v in candidate["facts"].items() if k in keep}
candidate["population"]["covers"] = list(candidate["facts"])
candidate["facts"]["dispatch_request"][0]["node"] = "WH-C"
(populations / "unapproved.pop.json").write_text(json.dumps(candidate))

result = api.diff(
    root / "model.orm.json", root / "advisory.orm.json",
    populations=populations, seed=7,
)
report = result.get("report", result)
assert report["schema_version"] == "gnd-diff/1", report
assert report["populations"], report
assert api.check(root / "model.orm.json", populations / "unapproved.pop.json")["exit_code"] == 1
assert api.check(root / "advisory.orm.json", populations / "unapproved.pop.json")["exit_code"] == 0
print("Compared the same unapproved warehouse under hard and advisory rules.")
```

`diff(model_a, model_b, *, populations=None, unredacted=False, seed=0,
references=None, references_b=None)` compares compatible vocabularies. Its
`gnd-diff/1` report has `entailment`, `populations`, and `not_derivable` rows;
models with references wrap that report under `report` with binding metadata.
The base diff report does **not** share the check payload's `exit_code` field.
Bad or incompatible inputs can raise `gnd.diff.DiffError` or model-validation
exceptions; do not handle this
function as though every failure were a returned check report.

Entailment rows use a bounded catalogue of syntactic comparisons. `undecided`
does not mean a counterexample exists. Observations on a supplied population
describe that population, not every possible application state.

## `transition`: audit an operation, including its side effects

This complete fixture has one unary fact, “a token is active,” and an operation
that activates one token. It starts with `alpha`, adds `beta`, and checks the
declared post-state. The ordinary CLI trace supplies the required model and
operation digests; the example does not implement its own digest algorithm.

<!-- gnd-run expect=0 -->
```python
import json
import subprocess
import sys
from pathlib import Path
from gnd import api

root = Path("api-transition")
root.mkdir()
provenance = {
    "source": "explicit", "status": "confirmed", "modality": "alethic",
    "provenance": {"user_quote": "An active token occurs once."},
}
model = {
    "version": 2,
    "model_id": "urn:gnd-tutorial:activation@1",
    "source": {"kind": "text-conversation", "confidence": "standard", "mode": "one-shot"},
    "object_types": [{"id": "token", "name": "Token", "kind": "value", "primitive": "String"}],
    "fact_types": [{
        "id": "active", "reading": "{Token} is active",
        "roles": [{"role_name": "token", "object_type": "token"}],
        "constraints": [{"type": "uniqueness", "roles": ["token"], **provenance}],
    }],
    "constraints": [], "rejected_proposals": [],
    "operations": [{
        "id": "activate", "reading": "{Token} becomes active",
        "parameters": [{"name": "token", "object_type": "token"}],
        "effects": [{"assert": {"fact_type": "active", "bind": {"token": "$token"}}}],
        "frame": {"modality": "alethic"},
        "source": "explicit", "status": "confirmed",
        "provenance": {"user_quote": "Activation adds the requested token."},
    }],
}
(root / "model.orm.json").write_text(json.dumps(model))
for name, tokens in [("pre", ["alpha"]), ("post", ["alpha", "beta"])]:
    population = {
        "population": {"model": "model.orm.json", "model_id": model["model_id"],
                       "source": "fixture", "covers": ["active"]},
        "instances": {}, "facts": {"active": [{"token": t} for t in tokens]},
    }
    (root / f"{name}.pop.json").write_text(json.dumps(population))
trace = subprocess.run(
    [sys.executable, "-m", "gnd", "validate", str(root / "model.orm.json"), "--trace"],
    check=True, capture_output=True, text=True,
).stdout
digests = {}
for line in trace.splitlines():
    fields = line.split()
    if len(fields) == 2 and fields[0] in {"model_digest", "operations_digest"}:
        digests[fields[0]] = fields[1]
assert len(digests) == 2
steps = {"steps_schema": 1, "model": "model.orm.json", **digests,
         "steps": [{"op": "activate", "bindings": {"token": "beta"}}]}
(root / "steps.json").write_text(json.dumps(steps))
result = api.transition(root / "model.orm.json", root / "pre.pop.json", steps, root / "post.pop.json")
assert result["exit_code"] == 0, result
print("The activation walk agrees with the declared post-state.")
```

`transition(model, pre, steps, post=None, *, unredacted=False,
references=None)` accepts a steps path or mapping. It checks the operation
bindings, preconditions, intermediate states, and declared effects. Supplying
`post` requests an audit; omitting it asks GND to compute the final population.
The function returns the versioned transition report dictionary. Frame checks
cover fact types touched by the walk, so audit application changes outside that
set separately. See [data and transitions](../guides/data-and-transitions.md).

## `witness`: explain one derived fact with a finite proof

The dispatch catalog includes a route from `WH-A` through intermediate
warehouses to `DEST-D`. Request a proof for that specific reachable pair. Tuple
order and primitive names must agree with the model's role order.

<!-- gnd-run expect=0 -->
```python
import json
from pathlib import Path
from gnd import api

targets = {"version": 1, "targets": [{
    "fact_type": "dispatch_reachable",
    "tuple": [{"primitive": "String", "value": "WH-A"},
              {"primitive": "String", "value": "DEST-D"}],
}]}
Path("targets.json").write_text(json.dumps(targets))
result = api.witness(
    "api-dispatch/model.orm.json", "api-dispatch/repaired.pop.json", "targets.json"
)
assert result["exit_code"] == 0, result
assert result["results"][0]["status"] == "proved"
assert result["certificate"]["nodes"]
Path("route-certificate.json").write_text(json.dumps(result["certificate"]))
print("The requested route has a finite derivation witness.")
```

`witness(model_path, population_path, targets_path, *, reference_root=None,
composition=None)` uses file paths; `composition=` names the record of a
composed population and yields a version-2 certificate
([composition](composition.md#trace-a-derived-fact-back-to-its-sources)). It returns `exit_code`, per-target `results`, `certificate`,
`reason`, and bounded `work` information. With no disclosure mode set, the Python result contains raw values
in the certificate; the CLI's default witness view removes them. Under
`GND_DISCLOSURE=customer` the result is the default view with no
`certificate` (see [disclosure](disclosure.md)). Store or
display the raw certificate only when those values are appropriate for your
audience.

## `replay`: check that proof independently

<!-- gnd-run expect=0 -->
```python
from gnd import api

result = api.replay(
    "api-dispatch/model.orm.json", "api-dispatch/repaired.pop.json",
    "route-certificate.json",
)
assert result["exit_code"] == 0, result
assert result["results"][0]["status"] == "proved"
print("The route proof replayed against the bound inputs.")
```

`replay(model_path, population_path, certificate_path, *,
reference_root=None, composition=None)` checks a raw finite certificate with an independent
inference kernel and returns the same witness-result envelope. The certificate
binds the model, candidate, and fixed references; changed inputs can invalidate
that binding. The witness/replay bands have their own meaning: `0` all targets
proved, `1` invalid proof, `2` missing/unknown/unsupported, `3` invalid inputs,
and `4` work bound reached. A missing proof does not establish a false fact.

## `why_not`: find where a derivation stops

The seed population has no route from `WH-A` to `DEST-E`. Ask why that row is
not derived.

<!-- gnd-run expect=0 -->
```python
import json
from pathlib import Path
from gnd import api

row = {"version": 1, "targets": [{
    "fact_type": "dispatch_reachable",
    "tuple": [{"primitive": "String", "value": "WH-A"},
              {"primitive": "String", "value": "DEST-E"}],
}]}
Path("why-not-row.json").write_text(json.dumps(row))
result = api.why_not(
    "api-dispatch/model.orm.json", "api-dispatch/seed.pop.json",
    "dispatch_reachable", row_path="why-not-row.json",
)
assert result["exit_code"] == 0 and result["status"] == "blocked", result
direct, onward = result["clauses"]
assert direct["blocker"]["fact_type"] == "dispatch_leg"
assert direct["blocker"]["samples"] == [{"source": "WH-A", "target": "DEST-E"}]
assert onward["blocker"]["samples"] == [{"source": "WH-B", "target": "DEST-E"}]
print("No leg from WH-A to DEST-E; the onward route stops at WH-B.")
```

`why_not(model_path, population_path, fact_type, *, row_path=None,
reference_root=None)` uses file paths. Without `row_path` it asks why the fact
type has no rows at all. The result's `status` is `derived`, `blocked`,
`unsupported`, `unavailable` or `refused`. For each clause, `clauses` gives the
binding count after each step and the first step that left none. When that
step is a derived fact type, `descent` explains its row in turn. With no disclosure
mode set, the Python result carries raw values; the CLI's default view removes
them. Under `customer` the function returns the redacted view. The
[why-not reference](why-not.md) defines the steps and the exit bands.

## Repair hints for a failed check

!!! warning "Experimental, and the benefit is not measured"

    These functions may change in any release. Nobody has measured whether
    hints help an agent repair its work. Verdicts, rankings and session
    feedback do not use them.

A hint says which rule failed and quotes the policy sentence that the rule's
author recorded. The guide [Tell an agent which policy rule it broke](../how-to/repair-agent-policy-failures.md)
shows the whole path:

<!-- gnd-run expect=0 -->
```python
from pathlib import Path

import gnd
from gnd import api
from gnd.exp.repair_hints import build_hints, render_hints, repeated_failures
from gnd.model import load_model

policy = Path(gnd.__file__).parent / "examples/tool_policy"
model = load_model(policy / "model.orm.yaml")
report = api.check(policy / "model.orm.yaml", policy / "later_no.pop.yaml")

hints = build_hints(report, model, audience="candidate")
assert [hint["rule"] for hint in hints["hints"]] == ["never_cancel_after_no"]
assert repeated_failures([hints, hints])[0]["failures"] == 2
print(render_hints(hints))
```

`build_hints(report, model, *, audience, first=None)` takes the JSON document of
`gnd check` or `api.check` and returns a `gnd-repair-hints/1` document. It
refuses a report made with another model, a walk made with other operations, a
validation, and a report whose findings are missing or do not match its totals.

| Field | Meaning |
|---|---|
| `exit_code` | The check's own code. An empty `hints` list with code 1 is still a failure |
| `audience`, `model_digest`, `report_sha256` | Who the document is for, and the model and report it was made from |
| `kind`, `modality` | The kind of finding, and whether the rule is a strict or a soft one |
| `key` | What failed, without the step number, so it stays the same when a plan changes |
| `state` | `violated` for a `fail` or `warning`. `undecided` for `unchecked`: evidence is missing, and nothing is known to be wrong |
| `where` | The part of the report, with step and operation for a walk, and the reason for an undecided result |
| `basis` | `rule`: the text is the rule's own. `operation`: the finding is about an effect, which has no text, so the operation's is shown. `derivation` and `none`: there is no text |
| `rule`, `source`, `status`, `quote`, `remedy` | Copied from the model. Null when the model has none |
| `repair_first` | Violated rules that the caller declared must come first |

- **Values.** A hint never contains a population value. It does contain the text
  your model's author wrote, so customer [disclosure mode](disclosure.md) refuses it.
- **Audience.** `candidate` is for the agent under test. It gets no hints for an
  operation walk, because that feedback is closed, and rules with another `owner`
  are left out. `operator` gets everything.
- **Order.** `first={"balance": ["known_card"]}` puts `known_card` before
  `balance`. Hints otherwise follow the model. No order is guessed.
- **Text.** `render_hints(document)` returns plain text for a prompt.

`repeated_failures(documents, *, threshold=2)` takes one hint document per
attempt, oldest first, with `None` for an attempt that was not checked. For each
rule violated in the latest checked attempt it returns `key`, `failures` (how
many times in a row), `first_attempt` and `repeated`. An undecided attempt
neither adds to the count nor clears it. A `vacuous` result clears it.

### Read a session that did not finish

`gnd.exp.incomplete_attempt.describe_run(experiment_root, run_id)` replays a
kept `gnd exp run` session (contract version 7 or 8) and describes it without
writing anything.

- `accepted` is true only when the recorded result says so and the replay agrees.
  `accepted_attempt` then names the attempt that was accepted.
- `disposition` is null when the session has no recorded result.
- `best_attempt` names the attempt the contract's ranking puts first. A custom
  ranking can prefer an attempt that was not accepted, so read `accepted_attempt`
  for the accepted one.
- Each case of the best attempt gives `accepted` and the operator hints. When the
  check passed but the contract asked for more, `missing_facts`,
  `unmet_operations` or `judgment_admitted: false` says what is missing.
  `judgment_admitted` is null for a case without a judgment gate.

It raises `RunRefused` for an unknown run, changed evidence, or a session that
was stopped in the middle of an attempt. The message names no retained file or
value; the exception's `__cause__` has the details. The output is for the operator: do not
show it to the agent.

## Under a disclosure mode

The functions read `GND_DISCLOSURE` when they are called. Under `customer`
the witness has no certificate, why-not returns the redacted view, and a
request for values raises `DisclosureRefused`:

<!-- gnd-run expect=0 output=stdout -->
```python
import os
from gnd import api

os.environ["GND_DISCLOSURE"] = "customer"
proof = api.witness("api-dispatch/model.orm.json", "api-dispatch/repaired.pop.json", "targets.json")
print(proof["exit_code"], "certificate" in proof)
answer = api.why_not("api-dispatch/model.orm.json", "api-dispatch/seed.pop.json", "dispatch_reachable")
print(answer["status"], answer["view"])
try:
    api.check("api-dispatch/model.orm.json", "api-dispatch/seed.pop.json", unredacted=True)
except api.DisclosureRefused as error:
    print(error)
```

```text
0 False
derived redacted
unredacted=True is refused in customer disclosure mode
```

## Integrate reports deliberately

- Keep the model and its fixed reference files together, and treat malformed
  input separately from a failed domain rule.
- Branch on documented fields and `schema_version`. Reference and temporal
  features select report variants; do not assume one version for all models.
- Model-based redaction applies by default to checking, verbalization, and
  diff reports. `unredacted=True` is an explicit request to retain source
  values. Under the [disclosure mode](disclosure.md) `internal` it is granted
  without asking; under `customer` it raises `DisclosureRefused`.
- Wrong Python argument types can raise `TypeError` before evaluation. Returned
  report failures are not a substitute for ordinary exception handling.
- A mechanical pass checks supplied facts against supplied rules. Assurance
  metadata is a separate result; missing or stale evidence remains unavailable.

The current signatures live in
[the public API module](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/api.py).
The [format index](formats.md) points to the authoritative contracts for each
report and input family.

### Compiled snapshot operation obligations

`api.check(model, population, compiled_operations=True)` adds eligible standing
operation subsets to a snapshot check. Default checking still excludes operations.
Known alethic violations appear as `compiled-subset` verdicts and band 1; missing
coverage/unknown inputs appear as unchecked. Reports carry no proof-backed
assurance for this new mode. `admission=True` cannot be combined with it. Use
`api.transition` for step, dynamic, intermediate-state and frame obligations.

## Reusing a checked pre-state

`check_with_receipt(model, population, *, unredacted=False)` accepts loaded objects
and returns `(payload, receipt)`. The payload is the same as `check` produces.
Pass the receipt as `transition(..., pre_receipt=receipt)` to skip the pre-state
check. Intermediate and post checks still run.

A receipt says that a state was checked. It can be used any number of times, so do
not treat it as permission for one action.

The `CheckReceipt` docstring defines the receipt contract. GND alone mints these
opaque values. Reuse binds the same model object and unchanged model content,
a validated population with the same content, the stored report and branch ids,
and default check options. Exit 0 or 2 can be reused; anchored models and models
without a cacheable key cannot.

Invalid reuse raises `ReceiptRefused`, a `ValueError` with a `reason` attribute.
The first failing guard wins, in this order:

| Reason | Meaning |
|---|---|
| `foreign` | GND did not mint this receipt |
| `path-inputs` | Model or pre-state is a path |
| `not-reusable` | The check failed or its route cannot be reused |
| `options` | References or different check options were requested |
| `model-object` | A different model object was supplied |
| `model-changed` | Model content changed, including operations |
| `population-unvalidated` | The pre-state lacks a current validation marker |
| `population-changed` | Validated pre-state content differs from the receipt |

Receipts stay in one process and cannot be serialized. There is no CLI option.
Only default check options are supported; compiled operations, admission,
anchors and references are outside this feature.


## Reusing evaluation work across snapshots

`EvaluationSession(model, *, max_rows=100000, max_bytes=33554432)` takes a loaded
`Model`. Load every population with that same model. `session.check(population)`
and `session.transition(pre, steps, post=None)` return the ordinary API payloads;
`session.check_with_receipt(population)` returns the ordinary payload/receipt pair.
The normal stateless functions, CLI, batch and experiment defaults remain fresh.

The session rechecks current validation markers, model content including operations,
ordered facts, rosters, coverage and supported options. A no-op can reuse eligible
extension components and constraint findings. A change recomputes the dirty
component from current inputs, including whole recursive components; it preserves
current witnesses, lineage, unavailable/possible states, branch evidence and report
ordering. Admission and every required root/intermediate/post check still run.
Snapshot comparison remains proportional to input size. This is component reuse,
not a promise of work proportional only to added rows.

Reference, anchored, witness/observer, compiled/admission and unknown dependency
modes select fresh work as applicable. Custom family hooks with unclassified
external dependencies also run fresh. Unsupported keys or resource bounds never
substitute an empty relation for unavailable data. `check` accepts the normal
semantic keywords; `transition` accepts `unredacted`, `references` and `pre_receipt`.
Results are detached from stored findings. A receipt's mutable public report also
cannot change the private snapshot later consumed by a transition.

A session retains one committed generation, up to the configured projected bytes
and retained fact/witness rows. Oversized/unmeasurable units run fresh. The byte
projection bounds cache content, not Python RSS or caller-owned inputs. A completed
violation can publish valid units; errors/indeterminate checks discard staged cache
work. Exceptions/cancellation before publication preserve committed cache and
feedback sequence. One active call per session is permitted; overlapping calls
raise `ValueError`. Independent sessions may interleave. `reset()` clears retained
work; `close()` releases it and rejects future work. Sessions cannot be serialized.

`stats()` is diagnostic and stays outside reports/feedback. `lookups` counts each owned unit lookup once. `hits`, `misses` and
`bypasses` are overlapping event counters: a computed miss may also bypass storage
because of a bound. Their sum is not a lookup denominator; use `bypasses/lookups`
for that fraction. A zero denominator means no rate was measured. `session_calls`/`session_fresh_calls` count
completed or attempted facade evaluations under ownership; `extension_context_calls`
and `extension_context_fallbacks` count context requests/refusals; `constraint_calls`
and `constraint_fallbacks` count finding routes/fresh eligibility refusals. These
are different denominators:0 unit bypasses does not establish whole-call eligibility.
`entries`, `rows`, `bytes` describe retained content; `generation` counts published
cache generations. Reset preserves lifetime diagnostic counters and feedback numbering.

Use `observe(population, replacements)` and
`check_with_feedback(population, *, attempt)` for a host loop. The
[offline two-attempt example](../agents/dev-session.md#a-host-loop-in-one-python-process)
explains whole-relation replacement, bounded counts, explicit availability/overflow,
strict feedback versioning and retry order. This wire is separate from persistent
experiment sessions and never serializes cache handles.


Measured on the frozen public reporter replay (13 calls), receipts executed 4,878
rule bodies and sessions with receipts executed 179, with matching reports and
ordered logical calculation results. In the initial IE5 three-round interleaving on a
shared macOS/Python3.11.15 host, medians were 5.83 s with receipts and 6.79 s with
sessions plus receipts. The session was slower on this fixture despite less rule
work. Course/localized controls were also slower. These are workload-specific
observations, not a reason to change existing defaults or a prediction for the
unsupplied 547-program workload. Maintainer evidence records ranges, cold/no-op/
dirty cases, bounds and source identities in the incremental-evaluation milestone.


IE6 reduces repeated policy-size traversal with bounded immutable accounting
summaries and exact builtin fast paths. Live signature hashing, mutable/code guards,
private cloning and current-content admission remain in place. A separate balanced
same-host comparison (three samples per arm, one warmup per worker) measured:

| Workload | Pre-IE6 session + receipts | IE6 session + receipts | IE6 full + receipts |
|---|---:|---:|---:|
| Reporter | 9.59 s | 9.03 s | 8.50 s |
| Course | 2.41 s | 1.99 s | 0.86 s |
| Localized | 0.574 s | 0.541 s | 0.423 s |

Session medians improved by about 6%, 17% and 6% against the archived pre-IE6
implementation in that comparison; all remained slower than full evaluation with
receipts. These are shared-host observations with small samples and recorded ranges,
not guaranteed speedups. Compare arms within a run; the earlier IE5 numbers use a
separate measurement and must not be chained into a speedup claim. The missing
547-program workload still prevents downstream performance acceptance.

### Reading a snapshot verdict

Pass the versioned result of `api.check` to `api.snapshot_verdict(report)`. It returns `status`, `exit_code`, `constraints`, `derivations`, `warnings` and `diagnostics`. It accepts plain check schemas 7, 9, 10, 11, 13 and 15–17 and reference wrappers 12 and 14. Unknown versions return `unsupported-schema`. A malformed or unrelated report returns `invalid-report`. A missing population returns `invalid-input` even if all counts are zero. Other statuses are `accepted`, `violated`, `inadequate`, `vacuous`, `unchecked` and `internal-error`. Inspect individual verdicts for mixed outcomes. The accessor preserves the original report. Customer mode exposes only the closed verdict labels and run status, since the supplied report may have been produced under a different policy.

```python
from gnd import api

report = api.check("model.orm.yaml", "facts.json", allow_vacuous=True)
decision = api.snapshot_verdict(report)
```

The Python keyword matches `gnd check model.orm.yaml facts.json --allow-vacuous`. It defaults to false, applies to plain snapshots and changes only the acceptance of an otherwise vacuous run. Each vacuous verdict stays visible. For “every requested item has an outcome”, bind the item in a `requested` antecedent and require a matching `outcome` in a guarded existential. With a known request, a covered empty outcome relation violates the rule. Missing outcome coverage leaves it unchecked. A role-local mandatory constraint on outcomes alone can be vacuous for an empty outcome extension.

The vacuity override uses the CLI's plain schema-7 model policy. Reference-bound, temporal and declared-redaction models are refused by that policy. Anchored, admission, composed and compiled checks cannot be combined with the override.

### Reading inferred rows from the check that computed them

Use `api.check_with_extensions(model, population, fact_types=["active"], max_rows=1000)`. The `report` field contains the ordinary check result, including findings about asserted claims. The `extensions` field contains one result per requested identifier, in request order. A missing claim can be unchecked while its inferred rows are complete.

A complete relation includes `rows`, which may be empty. Unknown, non-derived, incompletely covered and uncomputable relations return `unavailable`. Declared protected roles or inputs return `protected` under the ordinary applied disclosure policy. This decision precedes the row cap. Each request accepts 1–64 distinct identifiers and a total output budget of 0–10,000 rows. A complete relation that would overflow the remaining budget returns `output-limit` and consumes zero rows. Source and rule evaluation use the checker's ordinary work limits.

For a semiderived head, complete describes the inferred extension alone. Caller-asserted rows remain in the input snapshot.

### Reusing one validated pair for derivations

`api.prepare_derivations(model, population, *, max_input_bytes=None, backend="python", backend_runtime=None)` accepts two
text paths to a standalone model and population. It loads and validates each
once and owns a private snapshot; the optional byte bound applies to the
population only (default 10 MiB, maximum 256 MiB). The model keeps its own
10 MiB cap. The default and explicit `backend="python"` selections use the
same Python calculation and limits. The explicitly selected names `duckdb`,
`pyrel` and `souffle` run their qualified derivation fragments. Each
preparation constructs its own adapter. Unknown names and absent runtimes
refuse before reading the model or population.

| Backend | Qualified runtime and selection |
|---|---|
| `python` (default) | Built-in reference evaluator. |
| `duckdb` | Install `duckdb==1.5.5` in GND's Python environment. |
| `pyrel` | Install `relationalai==2.5.0` and `duckdb==1.5.6` in a separate Python environment. Supply its absolute executable path as `backend_runtime`. |
| `souffle` | Use 64-bit Soufflé 2.5 on PATH, or supply its absolute executable path as `backend_runtime`. |

See the [DuckDB](duckdb-derivations.md), [PyRel](pyrel-derivations.md) and
[Soufflé](souffle-derivations.md) pages for supported rule shapes and runtime
setup. Use trusted runtime executables. PyRel and Soufflé verify their exact
runtime identities when a native request starts. `backend_runtime` applies
only to PyRel and Soufflé. A missing or incompatible runtime refuses with
`missing-runtime`. Each selected backend either returns its verified typed
relations or refuses with a stable reason.
Live Model or Population objects, includes and reference
populations are unsupported. Both paths are checked for symlink loops before
either file is loaded; the loaders receive the caller's paths so their suffix
and relative-path semantics are preserved.

`snapshot.evaluate(*, fact_types, max_rows=1000, unredacted=False)` returns a
list in request order, with `fact_type` and `status`. It accepts 1–64 distinct
names and a shared 0–10,000 row budget. Each call evaluates the union of
requested structured heads and their rule dependencies, including recursive
components. It does not check claimed rows or constraints. A per-call graph walk selects relevant typed inputs. Model-wide exact and
fixpoint dispatch and domain coverage preflight still run before rule bodies. Complete results
have fresh `rows` (possibly empty). `protected` and `output-limit` omit
rows and reasons. Only `unavailable` has a `reason`: `unsupported-head`,
`incomplete-coverage`, a calculator's exact reason, `opaque-value`, or
`missing-relation`. Protection takes precedence over coverage and limits.
The ordinary disclosure mode is resolved on every call; `unredacted=True`
is refused in customer mode. Opaque asserted rows make dependent heads
unavailable with `opaque-value`, even when calculation over the remaining
safe rows fails. Failures in unrelated heads retain their exact reasons.

`snapshot.evaluate_result` accepts the same keyword options and returns
`{"backend": "python", "status": "ok", "reason": null, "extensions": [...]}`
on success. Its extensions have exactly the ordered `evaluate` item shapes.
A whole-request backend refusal instead has `status: "refused"`, a stable
safe reason and an empty extensions list. `evaluate` raises
`gnd.derivation_backends.BackendRefused` on that refusal; the exception
contains only the backend and reason. Invalid requests, disclosure refusals,
closed snapshots and concurrent use retain their existing exceptions.
The optional adapter boundary checks complete dependency components, clause
capabilities, role primitives and typed output before publishing any rows.
Each engine has its own qualified primitive domains and combinations. A
translation that cannot preserve the reference semantics refuses, with no
approximation or automatic fallback. Optional per-request work is bounded by
256 heads, 1024 clauses, 100,000 intermediate rows, 100,000 returned cells and
8 MiB of output. Supervised execution uses a five-second deadline and a
separate one-second cleanup allowance. Preparation, input validation and
parent-side admission also have costs that are outside the native request
timer.

Use `with api.prepare_derivations(model, population) as snapshot:` to close
on exit, or call `close()` explicitly. Closing twice is safe. A closed or
concurrently used snapshot raises `RuntimeError`. A refusal leaves the
snapshot open. A DuckDB timeout, malformed result or failed cleanup
invalidates its underlying session and requires a fresh preparation.
Reopen from paths to see changed files. Results never expose the
snapshot's internal relations.

For a terminal example that accepts a model, a population and one or more
head names, run `python examples/prepared_derivations.py MODEL POPULATION HEAD
[HEAD ...]`. It prints JSON in input order, splits requests into batches of at
most 64, and explicitly allows up to 64 MiB of population input. A minimal
Python call is:

```python
from gnd import api

with api.prepare_derivations("model.orm.yaml", "facts.json",
                             max_input_bytes=64 * 1024 * 1024) as snapshot:
    answers = snapshot.evaluate(fact_types=["eligible", "reachable"],
                                max_rows=10000)
print(answers)
```

After installing DuckDB 1.5.5, explicitly select it with
`backend="duckdb"` in the same call. For PyRel supply
`backend="pyrel", backend_runtime="/absolute/path/to/pyrel-venv/bin/python"`.
For Soufflé select `backend="souffle"` and optionally specify the trusted
executable path. The exception from `evaluate` is the signal to stop an
unsupported translation and obtain a provably equivalent rule.

The [prepared derivations comparison](https://github.com/vasiloglou/gnd-public/blob/main/.gnd-planning/milestones/prepared-derivations/evidence/phase-4/comparison.md)
reports the fixed synthetic workload and paired timing arms. Each repetition
compares 20 individually loaded single-head models, one full combined model,
one prepared snapshot queried one head at a time, and one prepared snapshot
queried as a batch. The table records the two scale medians and stage costs.
Each nearest-rank p95 has an explicit unit of work. Cold p95 covers one whole
question including loads and projection. Combined p95 covers the full 20-head
pipeline. Prepared singles p95 covers one evaluate call, and prepared batch p95
covers one batch evaluate call. The full pipeline's unattributed stage is a
timing residual, while prepared teardown times an explicit close. RSS is the
process's cumulative high water, not memory attributed to one arm. A separate
200-head correctness sweep
compares fresh individual models, the combined model and prepared singles and
batches against independent expected rows. These figures describe that corpus
and host; they do not measure other applications.

### Proofs using grounded absence

A finite witness can use negative premises over covered asserted inputs. Each negative role is grounded by a positive premise or an admitted literal. The proof records the rule, clause, positive premises and exact bindings. Replay reconstructs the entire correlated negative tuple against the bound snapshot. Uncovered and opaque inputs cannot establish absence. An edit invalidates the snapshot binding. Use `why_not` with ordered targets to inspect related blocked tuples against the same loaded inputs.

### Persistent local evaluator

Run `python -m gnd.snapshot_worker` in the evaluator environment. Send one UTF-8 JSON object followed by a newline on stdin. Read one JSON response per line on stdout. A version-1 request contains exactly these fields:

```json
{"version":1,"id":"check-1","model":"inventory.orm.yaml","population":{"population":{"model":"inventory.orm.yaml","source":"host","covers":["listed"]},"facts":{"listed":[]}}}
```

The model path is local to the worker. Local path aliases resolve to the same canonical file before the bounded read. The caller supplies the population as JSON data. The response echoes the supplied request ID and returns `status="evaluated"`, `model_sha256`, `model_reused` and the ordinary versioned check report. An evaluated population can violate constraints. Interpret its report with `snapshot_verdict`. A protocol or input failure returns `status="error"` with a stable error code. An unusable request ID is returned as null. Maximum input is 4 MiB per physical line, including its newline, and IDs contain 1–128 characters.

The worker rereads model bytes for each request, reuses one loaded standalone model and EvaluationSession, and replaces both when the model path or digest changes. Reference-population and include-dependent models require their bound inputs and are outside protocol v1. Closing stdin exits the worker. After a process failure, launch a new worker and resend the entire request. Its first valid request loads the model. Use one writer per worker and the ordinary disclosure environment for the intended audience.

The wheel accepts Pydantic >=2.12.5,<2.14. The installed-worker and derived-row examples were exercised on Python 3.14.3 with Pydantic 2.12.5 and 2.13.4. The repository lock retains 2.13.4.

### Check selected operations on a prepared snapshot

Pass a validated GND steps mapping to `check_operations_result(steps, *,
locators, compiled_operations=False, max_examples=20, unredacted=False)`.
`locators` contains 1–64 distinct exact references to step occurrences, such as
`$.steps[1].preconditions[id=pre_permitted]` and
`$.steps[2].dynamic_rules[0]`, or a standing reference from
`compiled_entries(model)[0][1]["locator"]`. The step number is one based.
The supplied `model_digest` and `operations_digest` must match the prepared
model. A supplied `pre_digest` refuses because the prepared population is already
loaded and the original file bytes cannot be verified through the transition
digest contract. The ordinary step coverage guards and GND transition walk
construct the actual states, including states reached after a failed precondition.

The result uses `{"backend": ..., "kind": "operations", "status": "ok",
"reason": null, "verdicts": [...]}`. Each ordered verdict has `locator`,
declared `operation`, `step` (null for standing), `kind` (`precondition`,
`dynamic-rule`, or `compiled-subset`), `modality`, `verdict`, and
`reason_code`. A refusal has an empty verdict list and a value free reason.
`check_operations` returns the list or raises `BackendRefused`.
`compiled_operations=True` is required to select a standing compiled subset.
Python uses the existing transition and compiled checker. DuckDB and Soufflé
operation selections refuse. PyRel uses the selected local interpreter and
generated rule queries over GND's actual ordered states. It admits only
compatible covered asserted String, Boolean, and Integer states with exact
primitive identity, functional old/new dynamic subjects, and a matching native
outcome. Unchecked, uncovered, derived, duplicate, opaque, unrepresentable,
oversized, and unsupported selections refuse on PyRel. Optional examples are
omitted because a matching witness projection is not established.

For a mixed step and standing request:

```python
import json
from gnd import api
from gnd.compiled_obligations import compiled_entries
from gnd.model import load_model

model_path = "model.orm.json"
model = load_model(model_path)
with open("plan.steps.json", encoding="utf-8") as handle:
    steps = json.load(handle)
standing = compiled_entries(model)[0][1]["locator"]
with api.prepare_derivations(model_path, "pre.pop.json", backend="python") as snapshot:
    result = snapshot.check_operations_result(
        steps,
        locators=["$.steps[1].preconditions[id=pre_permitted]", standing],
        compiled_operations=True,
    )
```

### Check selected constraints on a prepared snapshot

The same validated model and physical population can answer a selected constraint
request. Use positional references for both fact constraints and top-level
constraints: `positional_constraint_ref("pair", 0)` and
`positional_constraint_ref(None, 0)`. Named rule IDs are labels, not selection
references. For example:

```python
from gnd import api
from gnd.address import positional_constraint_ref

with api.prepare_derivations("model.orm.json", "facts.json",
                             backend="duckdb") as snapshot:
    result = snapshot.check_constraints_result(
        constraint_refs=[positional_constraint_ref("pair", 0)],
        max_examples=1, unredacted=True,
    )
```

The result is `{"backend": "duckdb", "kind": "constraints", "status": "ok",
"reason": null, "verdicts": [{"constraint_ref": "...",
"constraint_type": "uniqueness", "modality": "alethic", "verdict": "fail",
"reason_code": null, "examples": [[7, "a"]], "violation_count": 3,
"truncated": true}]}` for a three-row violating example. Verdicts follow
the requested order. A refusal has `status: "refused"`, a stable value-free
`reason`, and an empty `verdicts` list. `check_constraints` returns the
verdict list or raises `BackendRefused` with that reason. Python uses the
existing checker for all 16 registered families, including its `unchecked`
and `vacuous` outcomes. DuckDB uses the existing direct evaluator for
internal fact uniqueness, internal mandatory participation, and top-level
subset with one fact on each side and matching role sequences. Other selected
DuckDB shapes refuse the whole batch before execution. Mixed supported and
unsupported requests also refuse as a whole. PyRel uses the selected isolated
2.5.0 application oracle for qualified internal uniqueness, mandatory, unary
top-level subset, top-level object value enum and guarded constraints. The
selected model must fit the bounded application profile and every fact relation
must be explicitly covered. Profile and coverage admission occurs before the
full reference check; unsupported selections refuse without launching native.
The native result supplies a structured status;
its polarity and vacuity must agree with the reference. PyRel omits optional
examples and counts. Derived claims must exactly match native computed rows.
Unqualified families and mixed selections refuse the whole request.

The request accepts 1–64 distinct references, `max_examples` from 0 to 100,
and a Boolean `unredacted`. The prepared snapshot retains physical duplicates,
declared coverage and instance rosters. Mandatory needs coverage of every fact
that contributes the object type's universe; a missing object key in
`instances` means an empty roster. Missing fact coverage refuses even if the
reference checker reports vacuous. DuckDB admits only value types with String,
Boolean or signed 64-bit Integer cells, without subtype or derived fact
bindings. The adapter compares real native verdicts, exact violation counts
and up to 100 deterministic typed example rows against the reference. A
mismatch, unsupported shape, malformed native result or timeout refuses with
no partial verdict. Raw examples and counts require per-call authorization
(`unredacted=True` or `internal` disclosure mode) and no declared protected
role in the model. Without that authorization, optional evidence fields are
omitted. Customer mode refuses raw opt-in.

Requests cap physical input at 100,000 cells and 8 MiB of string payload,
and the reference model at 256 constraints. One five-second request deadline
covers synchronous Python reference evaluation and native work; the deadline is
checked when the reference call returns. DuckDB uses 256 MB memory, no disk
spill, 100,000 returned cells and 8 MiB of native result. The legacy
`api.check_duckdb` database report and `api.check` retain their contracts.

### Bind a read-only DuckDB snapshot

Install DuckDB in the caller's Python environment (direct checks exercised with 1.5.5). Supply exact names of local main-schema base tables and columns. For example, the following maps the two roles of a fact to the corresponding database fields.

```python
report = api.check_duckdb("model.orm.json", "snapshot.duckdb", bindings={
    "version": 1,
    "facts": {"assignment": {"table": "assignments", "roles": {"person": "person_id", "team": "team_id"}}},
    "instances": {"person": {"table": "people", "column": "person_id"}},
}, max_examples=20, timeout_seconds=30)
```

The gnd-duckdb-check/1 report supports fact-level uniqueness and mandatory participation, and single-fact projections on each side of subset rules. Bind every role of each participating asserted fact. Mandatory participation requires an explicit roster and coverage of other facts involving that object type. The supported model uses value types without subtyping; the supported columns are VARCHAR, BOOLEAN and signed integer types. NULL, views, incomplete columns and incompatible types produce fixed input errors. An unbound required relation produces an unchecked constraint. The adapter preserves repeated physical facts for uniqueness. An empty applicable fact scope produces vacuous. A successful evaluation returns the model, file and projection digests plus the DuckDB version. Keep the database checkpointed. The connection is read-only, with external access disabled, one worker thread, 256 MB engine memory and no disk spill. The deadline is 1–120 seconds. Witnesses use role order and deterministic typed ordering, with a cap of 0–100 rows per rule. Customer mode or a model with restricted roles omits counts and examples.

### Bounded path counts

An ordinary edge sequence visits each vertex at most once. An explicitly terminal edge can finish the sequence even when it returns to a visited vertex. Both ordinary and terminal-completed routes ending at the target count; an empty path never counts. Edge IDs are globally unique, and parallel edges have distinct IDs. The example minimizes length, then the entire edge-ID sequence. IDs order by Boolean, numeric, then text domain; equal numeric values share identity. Maximum hops includes a terminal edge. Reaching the hop bound defines an exact bounded result. Running out of edge examinations returns an indeterminate result with no partial count or example. Default limits are 16 hops and 100,000 examinations, with ceilings of 64 and 1,000,000 respectively. Normalization separately limits input to 16,384 edges and 16 MiB of identifier payload.

Use the same relation binding for both directions of an ordinary edge, naming the applicable source and target roles. For the shipped bounded-graph diamond:

```python
from pathlib import Path
from gnd import api

fixture = Path("tests/fixtures/bounded-graph")
edge = {"fact_type": "edge", "id": "id", "source": "s", "target": "t"}
report = api.graph_paths(fixture / "model.orm.yaml", fixture / "diamond.json",
                         1, 4, edges=edge, max_hops=2, max_work=4)
assert report["count"] == 2 and report["shortest_edge_ids"] == ["a", "c"]
```

A missing relation in the population's coverage gives `indeterminate`. A covered relation with zero rows contributes no routes. An opaque bound value gives `indeterminate`; a stale population or incompatible role mapping gives `refused`. Customer disclosure or model-declared protection gives `withheld`, omitting coverage, count, work and example. The operation supports asserted candidate relations and named scalar roles.
