# PyRel: audit release approvals and write relational queries

Prepared selected constraint and operation checks use a separate local interpreter profile:
relationalai 2.5.0, DuckDB 1.5.6 and ruamel-yaml 0.19.1. See the
[prepared Python API](../reference/python-api.md#check-selected-constraints-on-a-prepared-snapshot)
for its bounded qualified shapes and refusal contract. Prepared operation checks execute existing generated rule queries on GND-authored step states and require native/reference agreement. The standalone
tutorial below retains its own runtime and report contract.


Use this when you want a relational report explaining incomplete or conflicting
business facts. Continue from [the shared setup](scenario.md). The result is a
local approval audit and a developer-owned reporting program, not a deployment.

## Export a standalone policy audit

<!-- gnd-run expect=0 -->
```sh
gnd export pyrel release-governance/policy/model.orm.json --out release-policy.py
```

The export embeds the model and translation runtime. It imports no GND module at
execution time. Open `release-policy.py` to inspect its PEP 723 dependency header
and its supported constraint translation. Export alone requires no PyRel runtime.

The export first validates the model as `gnd validate` does. A model that
`gnd validate` rejects exits 3 with the same message, and no program is written.
If the model declares `reference_populations`, keep those files beside it, at
the paths it declares. A flat model moved away from its reference files used to
export and is now refused; the error names the missing file or folder.

| Exit | `gnd export pyrel MODEL --out PROGRAM` |
|---|---|
| 0 | the program was written |
| 3 | `gnd validate` rejects the model, or this export does not support it |
| 66 | the model file is missing |
| 11 | the output path already exists |
| 70 | the output could not be written, or an internal fault |

The following two commands need the isolated **PyRel 1.30.1** interpreter:

<!-- gnd-run expect=0 lane=pyrel -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-policy.py release-governance/policy/invalid.pop.json --out invalid-audit.json
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-policy.py release-governance/policy/repaired.pop.json --out repaired-audit.json
```

Both commands return **zero**, even though the first report contains violations.
Zero means the report completed. The first snapshot has three violated constraints:
missing REL-103 approval, two REL-104 approvals, and unauthorized Alice/Zoe values.
The repaired snapshot has three satisfied constraints.

<!-- gnd-run expect=0 lane=pyrel -->
```python
import json
from pathlib import Path

bad = json.loads(Path("invalid-audit.json").read_text())
good = json.loads(Path("repaired-audit.json").read_text())
assert bad["backend"] == "duckdb-local" and bad["package"]["version"] == "1.30.1"
assert [r["status"] for r in bad["verdicts"]] == ["violated"] * 3
assert [r["witnesses"] for r in bad["verdicts"]] == [[["REL-103"]], [["REL-104"]], [["Alice"], ["Zoe"]]]
assert [r["status"] for r in good["verdicts"]] == ["satisfied"] * 3
print("Report completion is separate from policy satisfaction; all witnesses match.")
```

| Rule | Witness | Repair |
|---|---|---|
| Mandatory release coverage | REL-103 | Add Maya's approval |
| Unique release approval | REL-104 | Retain Maya and remove Noah's conflicting approval |
| Authorized reviewer subset | Alice, Zoe | Use Noah for REL-101 and REL-105 |

This model's subset rule catches Alice because she is unauthorized. It does not
encode the distinct-requester policy: an authorized requester could still approve
their own release. The next native query checks that separate business question.

## Read the rules as PyRel requirements

The audit above is a translator you run, not a program you read. To see the
model's rules written as PyRel logic, export them as **requirements**: each rule
becomes `m.where(<domain>).require(<check>)`, where the domain is the facts the
rule talks about and the check is what must hold for each of them. GND writes
two versions from the same rules:

| Version | Each rule is | Enforced by |
|---|---|---|
| `--rules lqp` | an executable `require` | a RelationalAI engine (the logic reasoner), which reports every violation |
| `--rules duckdb` | the same `require`, shown as a comment, plus its violation query `m.where(<domain>, <not check>)` | PyRel on local DuckDB, which does not enforce `require` itself |

The logic reasoner's direct LQP compiler lowers a requirement to that same
violation condition, so both programs state the same rules. The DuckDB version
also reports vacuous rules and uses GND's exit codes; the LQP version only
relays the engine's reports.

<!-- gnd-run expect=0 output=stdout -->
```sh
gnd export pyrel release-governance/policy/model.orm.json --rules duckdb --out release-rules.py
gnd export pyrel release-governance/policy/model.orm.json --rules lqp --out release-rules-lqp.py
```

```text
Exported the model's rules as PyRel requirements (duckdb version) to release-rules.py
Exported the model's rules as PyRel requirements (lqp version) to release-rules-lqp.py
```

Open `release-rules.py`. The authorization rule reads:

```python
# authorized_approval (must): Synthetic release governance policy supplied by the tutorial.
#   rule:      m.where(approval(String.ref(), k0)).require(authorized(k0))
found['authorized_approval'] = rows(m.where(approval(String.ref(), k0), not_(authorized(k0))).select(k0))
```

Run the DuckDB version on the invalid snapshot. It prints the same witnesses the
audit reported:

<!-- gnd-run expect=1 lane=pyrel output=stdout -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-rules.py release-governance/policy/invalid.pop.json
```

```text
approval_required  violated  ["REL-103"]
one_approval  violated  [{"release": "REL-104", "reviewer": "Maya"}, {"release": "REL-104", "reviewer": "Noah"}]
authorized_approval  violated  ["Alice"]
authorized_approval  violated  ["Zoe"]
```

The LQP version needs an engine to enforce anything. Without one, `--compile`
shows how PyRel compiled each requirement. That checks the program is well
formed, not that the rules hold:

<!-- gnd-run expect=0 lane=pyrel output=stdout -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-rules-lqp.py --compile
```

```text
3 requirements compiled for 3 rules (expected 3)
Require{…} domain Logical release_any(string::String) check Logical approval(string::String, string_2::String)
Require{…} domain Logical approval(string::String, string_2::String) approval(string::String, string_3::String) check Logical =(string_2::String, string_3::String)
Require{…} domain Logical approval(string::String, string_2::String) check Logical authorized(string_2::String)
```

With an engine connection named in your `raiconfig.yaml`, run
`release-rules-lqp.py SNAPSHOT --connection NAME`. That path is not exercised
here: it needs a RelationalAI engine, which this tutorial does not use.

Both versions cover these rule families:

- mandatory and inclusive-or (mandatory over several roles);
- internal uniqueness and internal frequency;
- subset, equality and exclusion;
- exclusive-or over single roles;
- value lists and value ranges;
- every ring variant, including acyclic through a recursive closure;
- object and role cardinality;
- guarded rules;
- derived facts: joins, negation, comparisons, several clauses, recursion,
  `count`, `sum`, `min` and `max`, and the arithmetic `add`, `sub`, `mul`,
  `neg` and `abs`;
- dates and durations: Date roles, Date ranges, date comparisons, and
  `date_add` and `date_sub` in guarded comparisons;
- reference populations.

Dates are PyRel `Date` values, and `date_add(x, n)` becomes
`std_date.add(x, days(n))`. A rule whose computed date would fall outside
years 1 to 9999, or that needs more than 10,000 date calculations, is reported
as not checked by the DuckDB version, as GND reports it; the LQP version
states such rules for the engine and does not classify them. Reference populations are verified with
GND's own checks when the program is generated, and embedded in it; its header
names each file and its SHA-256. A plan that restates a reference-owned fact
type is refused, as GND refuses it.

A derived fact type becomes PyRel `define` rules, and GND's derivation check
becomes two requirements: every computed fact is in the input, and every fact
the input states is computed. A derived fact type that is not in `covers` is
reported as not checked by the DuckDB version, as GND reports it.

Textual rules and anchored rules are listed as not checked, as GND lists them
when it checks without a sidecar: each program prints the rule's id and the
reason, and a must-rule listed this way gives exit 4 when the program checks
a population and no rule is violated (a violation gives exit 1) (`--compile` only compiles, and exits by its compilation). An anchored rule ties a
value to a span of a source document; `gnd check --anchors SIDECAR --document
DOC` decides it, and the programs read no sidecar. The export's success line
says how many rules are listed.

External uniqueness is checked over GND's shared-entity join: the referenced
fact types join on their other roles by object type, and two join rows with
the same referenced values break the rule. A join whose fact types share no
such object type is listed as not checked, and both versions report it
vacuous when all its fact lists are empty, as GND does. Over a derived fact
type, whose emptiness only the engine could compute, the LQP version refuses
such a join when you export; the DuckDB version checks it. A join that is
ambiguous (one fact type with two other roles of one object type) is an
invalid model, refused when you export, as `gnd check` refuses it. Two
differences from GND: GND accepts any scalar as the value of an externally
identified entity, and the programs need strings, so a number there is
refused (exit 3); and GND accepts a role named twice in `role_refs`, which
the programs refuse when you export.

A value constraint scoped to a role (`role_ref`), written at the top level
or on a fact type, checks only the values in that role, as GND does: the
same value in another role of the object type, or in its instances roster,
does not count, and the rule is vacuous when the role has no facts. A value
constraint on a fact type without `role_ref` covers the object type's
values everywhere, like the top-level form.

`Number` is typed like `Float`: GND admits a finite integer or float there
and checks no precision or scale, and the programs hold it as a binary
float. An integer beyond 2**53 in a `Number` or `Float` cell cannot be held
exactly that way, so the program refuses it (exit 3), and a model whose
allowed values, range bounds or comparison literals hold such an integer is
refused when you export. GND keeps those integers exact.

External frequency, exclusive-or over multi-role sequences, subtypes, disconnected guarded
antecedents, opaque derivation rules, `avg`, division, rounding, the other
non-exact functions, arithmetic on Float or Number values and times of day (`DateTime`)
are refused by name when you export. So is a fact type
whose name the program needs for a helper relation, such as `likes_reverse`.

### What the programs print when they do not check a rule

A rule the programs list as not checked prints its id, `not checked`, and a
reason. The reasons this milestone added are:

- `source anchor: gnd check decides it with --anchors and --document; the rules programs read no sidecar`
- `textual rule: <expression>`
- `join-disconnected: <fact types> share no anchor object type` (or
  `vacuous` when all those fact lists are empty)

The DuckDB version also prints GND's other not-checked reasons: `no claim:
<head> is not in covers` for a derived fact type, `term:date-out-of-range`
and `term:temporal-work-limit` for date arithmetic, the guarded-filter
coverage reason, and, in plans, the reasons for nonfunctional dynamic rules.

An input the programs cannot represent exactly is refused with exit 3, and
the message names the cell or rule:

- `GND accepts any scalar for an externally identified entity; the rules programs need strings`
- `an integer beyond 2**53, which a <Float or Number> here (a binary float) cannot hold exactly; GND keeps it exact`
- `a number that is not finite; GND refuses it`
- `duplicate rows in <fact type>: PyRel relations are sets, so repeated facts cannot be checked here; GND reports them`
  (also when two rows differ only as `1` and `1.0`, one number to GND)

A model the programs cannot represent exactly is refused when you export,
exit 3:

- `the integer <N> is beyond 2**53, which a Float or Number value here (a binary float) cannot hold exactly; GND keeps it exact`
- `arithmetic next to a Float or Number value is exact in GND and binary in PyRel; the rules programs refuse it`
- `a sum over or into a Float or Number value is exact in GND and binary in PyRel; the rules programs refuse it`
- `a float literal compared with an Integer value is exact in GND and binary in PyRel; the rules programs refuse it`
- `<variable> is an Integer value written into the Float or Number role <role>; PyRel would round it beyond 2**53, so the rules programs refuse it`
- `arithmetic on Float or Number values (...) is exact in GND and binary in PyRel; the rules programs refuse it (later phase)`
- `external frequency is a later phase of the rules programs`
- `role_ref must be a {fact_type, role} mapping`
- `role_ref <fact type>.<role> is not played by <object type>`
- `external uniqueness needs role_refs, a non-empty list of {fact_type, role} mappings`
- `fact type <fact type> has no role <role>`
- `role_refs name <fact type>.<role> twice; the rules programs refuse that`
- `the shared-entity join is ambiguous in <fact type> (two anchor roles of one object type); gnd check refuses it too`
- `a disconnected join over the derived fact type <fact type>; the LQP version cannot tell whether it is vacuous without the engine, so it refuses it (the DuckDB version checks it)`
- `a population is a JSON object`, and `<fact type>: a fact list is a JSON array of objects` (input, exit 3)

For a model with operations, the DuckDB version also checks plans (the LQP
version takes a single population):

```text
python RULES.py --pre STATE.json --steps PLAN.steps.json
```

It validates the plan as `gnd check --pre --steps` does: the digests, the
operations and their arguments, and the coverage of the pre-state. It then
builds every state of the plan and checks them all in one PyRel model: each
step's preconditions on the state before it, each rule on the state after it,
and GND's step checks (retracts with a target, redundant asserts, fresh
creates, dynamic rules). Failures are printed with GND's locators, such as
`$.steps[3].preconditions[id=pre_offered]`. A declared after-state (`--post`,
GND's frame comparison) is refused by name.

Add `--emit-post AFTER.json` to write the plan's last state as a population:
its facts plus the derived facts PyRel computed for it. The file is created
fresh, whatever the verdict; the caller publishes it only on exit 0. If it
can't be written, the program reports the verdict and exits 74. The
[plan apps](https://github.com/vasiloglou/gnd-public/tree/main/src/gnd/examples/plan_apps)
use it to execute an accepted plan without GND at run time.

The DuckDB version reads every fact list in the input, as GND does. A mandatory
or inclusive-or rule is vacuous when a fact type it needs is missing from
`covers`. It also refuses an input that repeats a fact, because PyRel relations
are sets. Its report uses GND's witnesses, in GND's order, and GND's exit codes:
1 for a broken rule, 4 for a rule it can't check, 2 for a vacuous rule, 0 otherwise.

## Build your own report with public PyRel APIs

`pyrel_queries.py` declares four relationships, defines supplied rows, joins the
request/approval/owner facts, uses `not_` for unauthorized reviewers, and groups
reviewer workload using **`count(release).per(reviewer)`**. Omitting `.per` computes
a global count and repeats it beside reviewers; a plausible table can be wrong.

```python
--8<-- "src/gnd/examples/release_governance/pyrel_queries.py"
```

`String.ref()` creates query variables; shared variables join rows. Python
`and`/`not` do not express PyRel logic: pass expressions to `where` and use `not_`.
`to_df()` executes the selected relation on local DuckDB. The program explicitly
supplies its local configuration, so it does not discover a remote connection.

<!-- gnd-run expect=0 lane=pyrel -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-governance/pyrel_queries.py release-governance/scenario-invalid.json --out native-invalid.json
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-governance/pyrel_queries.py release-governance/scenario-repaired.json --out native-repaired.json
```

<!-- gnd-run expect=0 lane=pyrel -->
```python
import json
from pathlib import Path

bad = json.loads(Path("native-invalid.json").read_text())
good = json.loads(Path("native-repaired.json").read_text())
assert bad["self_approval"] == [["REL-101", "Alice"]]
assert bad["conflicting_releases"] == [["REL-104"]]
assert bad["unauthorized"] == [["REL-101", "Alice"], ["REL-105", "Zoe"]]
assert bad["reviewer_workload"] == [["Alice", 1], ["Maya", 2], ["Noah", 1], ["Zoe", 1]]
assert len(bad["joined_approvals"]) == 5
assert all(not good[k] for k in ("self_approval", "conflicting_releases", "unauthorized"))
assert good["reviewer_workload"] == [["Maya", 3], ["Noah", 2]]
assert good["joined_approvals"][0] == ["REL-101", "checkout", "Alice", "Noah", "Alice"]
print("Native joins explain self-approval and conflicts; repaired workload is Maya 3 / Noah 2.")
```

The missing approval does not appear in an inner join. This is why the generated
mandatory audit and the native reporting query answer complementary questions.
Neither report substitutes for the other. Reviewer counts are distinct release
counts, not an occurrence audit of duplicate identical input rows.

Now isolate self-approval from authorization: add Ben to the allowlist and let
Ben approve REL-102. The exported rules still pass; the separate native question
must detect self-approval. This prevents a successful subset check from being
mistaken for a complete business policy.

<!-- gnd-run expect=0 -->
```python
import json
from pathlib import Path
root = Path("release-governance")
scenario = json.loads((root / "scenario-repaired.json").read_text())
scenario["authorized_reviewers"].append("Ben")
scenario["approvals"][1] = ["REL-102", "Ben"]
Path("authorized-self.json").write_text(json.dumps(scenario))
population = json.loads((root / "policy/repaired.pop.json").read_text())
population["facts"]["authorized"].append({"reviewer": "Ben"})
population["facts"]["approval"][1]["reviewer"] = "Ben"
Path("authorized-self.pop.json").write_text(json.dumps(population))
```

<!-- gnd-run expect=0 -->
```sh
gnd check release-governance/policy/model.orm.json authorized-self.pop.json --format json
```

<!-- gnd-run expect=0 lane=pyrel -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-policy.py authorized-self.pop.json --out authorized-self-audit.json
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-governance/pyrel_queries.py authorized-self.json --out authorized-self-native.json
```

<!-- gnd-run expect=0 lane=pyrel -->
```python
import json
from pathlib import Path
audit = json.loads(Path("authorized-self-audit.json").read_text())
native = json.loads(Path("authorized-self-native.json").read_text())
assert [r["status"] for r in audit["verdicts"]] == ["satisfied"] * 3
assert native["self_approval"] == [["REL-102", "Ben"]]
assert native["unauthorized"] == []
print("Authorization passes; the separate self-approval finding remains.")
```

## Recognize unsupported execution

<!-- gnd-run expect=0 lane=pyrel -->
```sh
"${GND_TUTORIAL_PYREL_PYTHON:?set the isolated interpreter}" release-policy.py release-governance/policy/repaired.pop.json --mode require --out reserved-require.json
```

<!-- gnd-run expect=0 lane=pyrel -->
```python
import json
from pathlib import Path
rows = json.loads(Path("reserved-require.json").read_text())["verdicts"]
assert len(rows) == 3
assert all(r["status"] == "unsupported" and r["reason"] == "require-mode-needs-lqp-runtime" for r in rows)
print("Require mode is reserved; it did not check the policy.")
```

`require` is not an available enforcement backend here. Named remote connection
execution is also unavailable through this GND exporter. Unsupported results must
not become satisfied or violated verdicts. The default program refuses temporal
models at export; the `--rules duckdb` and `--rules lqp` programs accept them.

A v5 or v6 model with includes is exported through its flat model, the bytes
`gnd flatten` writes. The program then carries two constants:
`FLATTENING_RECORD_SHA256`, the SHA-256 of the version-selected flattening record, and
`MODEL_INCLUDES`, each include's `(id, path, sha256)` pin. For v6, the id encodes the ordered include-id path as JSON and the path starts at the outer root. An include changed
and pinned again gives a different record digest. A program that is already
exported does not notice later changes to its includes.

This tutorial teaches the supported local exporter and separate native code, not
Snowflake deployment or every PyRel capability.

## Read checkpoints and try an exercise

If you skipped native steps, inspect `checkpoints/pyrel-*.json` and their
[recorded provenance](decision.md). They are supplied results, not a local run.

Exercise: change Maya's REL-102 approval to Ben. Predict both unauthorized and
self-approval findings. Run the native program against a new snapshot and a new
output path. Then repair it; do not edit the generated export to suppress a rule.

> Use `gnd-export` to export the supplied non-temporal policy model. Stop after
> inspecting the generated program. I explicitly hand off native reporting to
> application development: implement the supplied joins using public PyRel APIs,
> keep its findings separate from GND verdicts, and check the expected workload.

Continue with [dependency analysis in Soufflé](souffle.md). For broader native
modeling and query APIs, see the [official PyRel guide](https://docs.relational.ai/get-started/start-building-with-pyrel).
