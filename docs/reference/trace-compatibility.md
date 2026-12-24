# Rules over several steps: what works today

Some policies are about order. "Cancel a reservation only after checking that
no flight was flown" cannot be judged from one action. You need to know what
happened before it.

GND checks a **walk**: a starting state and a list of steps. It judges each
step against the state it starts from. It has no rule type for the history of
several steps. This page calls that missing type a **trace rule**.

This page shows what you can do now, how each GND tool behaves, and what to
expect when trace rules arrive. It describes the version after GND 0.7.8.

!!! warning "Trace rules are not supported"

    No version of GND has them. If you add your own `trace_rules` key to a
    model, every command in the table below refuses the model.
    In GND 0.7.8 and earlier, [`gnd export pyrel`](#programs-exported-by-gnd-078-or-earlier)
    accepts it.

## Write an order rule today

Record the earlier action as a fact, then require that fact.

| Part | Reservation example |
|---|---|
| Effect of the check | Assert "a check of R01 found F01 not flown" |
| Precondition of the cancellation | Require that fact for the reservation's current flight |

`gnd check` then refuses a cancellation whose check is missing, came too late,
was for another reservation, or was for a flight that has since changed.

The packaged `approvals` example works the same way. An expense can be paid only
after it was submitted, and submitting it records a fact. This plan pays without
submitting first:

<!-- gnd-run expect=0 -->
```python
from importlib.resources import files
from shutil import copytree

copytree(str(files("gnd") / "examples/approvals"), "approvals")
```

<!-- gnd-run expect=1 output=stdout -->
```sh
gnd check approvals/model.orm.yaml --pre approvals/state.pop.yaml --steps approvals/plan-draft-1.steps.json
```

```text
...
STEP 1 (reimburse_expense)
...
  [fail] $.steps[1].preconditions[id=pre_submitted]: step 1 (reimburse_expense) requires expense_submitted_to_workday to hold for {'expense': 41, 'submission': 'WD-8041'}, and it does not
...
```

[Check an agent's plan](../agents/plans.md) repairs the plan and runs it again.

There are two limits.

- **The result is a claim.** Your program types "not flown" into the step. GND
  checks that the claim fits the rule. It does not see the real answer.
- **A missing result cannot be left open.** Every parameter needs a value, so a
  walk with an unrecorded answer is refused with exit 3. It does not get an
  `unchecked` verdict.

## How evidence flows

<div class="app-figure" markdown="1" role="region" tabindex="0" aria-label="From a policy sentence to a finding and back">

![An author writes the policy sentence as a quote on a rule in the model. The calls of a program become a walk. gnd check reads both and writes a report with the step number, rule ID and verdict. gnd exp run can keep the report and replay it offline. The rule ID leads back to the sentence in the model. The program makes the real calls outside GND.](../assets/trace-evidence-flow.svg)
</div>

- **A finding does not quote the policy.** It names the operation and the rule
  ID. Look that rule up in the model to find its quote. A finding about an
  effect, such as removing a fact that is not there, has a location but no rule ID.
- **GND blocks an action only if your program asks it first.** Send each tool
  call through [the gate](../how-to/gate-tool-calls.md). None of the commands
  below stops a call.
- **A check receipt is evidence, not permission.** You can reuse it as often as
  you like. Do not treat it as approval for one action.

## What each tool does

"Unknown rule" means a model with an extra `trace_rules` key, at the top or
inside an operation. "Refused" means exit 3.

| Tool | Walks and operations today | Unknown rule |
|---|---|---|
| `gnd check --pre --steps` | Judges the walk | Refused |
| `gnd.api.transition` | Same report as the command | Refused |
| `gnd validate`, `gnd validate --trace` | Checks operations; `--trace` prints the digests a walk needs | Refused |
| `gnd check` on one population | Ignores operations without saying so, unless you add `--compiled-operations` | Refused |
| `gnd coverage` | Lists operations | Refused |
| `gnd coverage --transition` | Refuses the walk reports that `gnd check` writes today | Refused |
| `gnd verbalize model` | Describes every operation, with its quote if it has one | Refused |
| `gnd verbalize population`, `gnd why-not`, `gnd verify`, `gnd synth` | Ignore operations without saying so | Refused |
| `gnd diff` | Does not report a changed operation | Refused |
| `gnd compose` | Works on facts only | Refused |
| `gnd evolve` | Adds operations; refuses to change one (exit 18) | Refused |
| `gnd extract`, `gnd codegen` | List operations and parameters; leave out their preconditions and effects without saying so | Refused |
| `gnd conformance` | Reports "no drift" for a project that has no operation rules | Refused |
| `gnd export pyrel` | Carries the operations and never uses them | Refused |
| `gnd export pyrel --rules duckdb` | Writes a program that takes a walk | Refused |
| `gnd export pyrel --rules lqp` | Writes a program that takes no walk | Refused |
| `gnd export souffle` | Leaves operations out; the bundle's manifest says so | Refused |
| `gnd export lean` | Refuses a model with operations (exit 2) | Refused |
| `gnd export ossie` | Leaves operations out; the loss report says so | Refused |
| `gnd export ilp` | Leaves operations out without saying so | Refused |
| `check_operations_result` | Judges on Python; refuses on DuckDB and Soufflé; PyRel needs its own setup and was not tested here | Refused |
| `gnd exp run` | Keeps a rejected walk and an accepted retry; replays them offline | Refused |

The Lean, Soufflé and PyRel engines were not run for this table. It describes
what GND writes for them.

### See a refusal

This adds an unknown rule to the packaged example and shows that `gnd validate`
refuses it.

<!-- gnd-run expect=0 -->
```python
import json
from importlib.resources import files

from ruamel.yaml import YAML

model = YAML(typ="safe").load((files("gnd") / "examples/approvals/model.orm.yaml").read_text(encoding="utf-8"))
model["trace_rules"] = [{"id": "approve_before_submit"}]
with open("unknown.orm.json", "w", encoding="utf-8") as handle:
    json.dump(model, handle, default=str)
```

<!-- gnd-run expect=3 output=stdout -->
```sh
gnd validate unknown.orm.json
```

```text
...
ERROR at $.version: 2 is not one of [7] [jsonschema:enum]
```

### Programs exported by GND 0.7.8 or earlier

`gnd export pyrel` now runs the same model check as `gnd validate`. If the check
fails, it exits 3 and writes no file.

GND 0.7.8 and earlier skipped that check for most models. They exported a model
with an unknown rule and gave no warning. The exported program does not check
either, so a program from those versions can hold a rule that it never uses. The
same is true if you edit the model inside an exported program.

If you have such a program, run `gnd validate` on its model and export it again.
On 0.7.8 or earlier, always validate first:

```sh
gnd validate model.orm.yaml && gnd export pyrel model.orm.yaml --out rules.py
```

## When trace rules arrive

The plan is that `gnd check`, `gnd validate` and the Python API support them
first. Every other tool should refuse a model with trace rules, and say why,
until it supports them. This is a plan and can change.

### Upgrade

1. Run `gnd validate` and your checks on the current version. Keep the reports,
   and a copy of the model, population and walk files and generated projects.
2. Upgrade GND. Models and walks without trace rules need no change.
3. Run the same checks again and compare the reports.
4. Read which commands the release notes list as supporting trace rules.
5. Add trace rules to one model and run `gnd validate`.
6. Make everything that depends on the model again: walk files, generated
   projects and exports.
     - `gnd check` refuses an old walk file and `gnd conformance` reports drift for
       an old project. Both only say that the model changed. They tell you nothing
       about trace rules.
     - **An exported program does not notice.** It holds its own copy of the old
       model and keeps running with the old rules. Delete it.
7. Run every GND command your project uses on the new files. Each command that is
   not on the list must refuse, and its message must name the trace rule.
8. **Stop if such a command succeeds, or refuses for another reason.** Do not use
   its output. It may have ignored your rule. Roll back, or stop using that command
   for this model.
9. Keep the recorded-fact version of a rule until the trace rule gives the same
   answer on your own walks.

### Roll back

1. Remove the trace rules from the model, or restore the version without them.
2. Install the earlier GND version.
3. Run `gnd validate`. If you missed a trace rule, it refuses the model.
4. Run your walk checks again with the walk files you kept in step 1, and
   compare the reports with the ones you kept. `gnd validate` does not look at
   walks, so it cannot tell you that a walk belongs to another model version.
5. Restore the generated projects you kept, and export again anything you
   exported while the trace rules were in the model.
   In GND 0.7.8 or earlier, `gnd export pyrel` does not notice a leftover rule.

Walks, reports and session evidence made without trace rules stay valid in both
directions.

## Test cases for tool authors

The repository has nine short walks for two rules, with the expected answers:
[`vectors.json`](https://github.com/vasiloglou/gnd-public/blob/main/tests/fixtures/trace-compatibility/v1/vectors.json).

- **Tested today:** each walk runs on a model without the rule and on one that
  records the earlier check as a fact.
- **Pending:** the answer a trace rule should give. No GND version has run these.
  [`pending.json`](https://github.com/vasiloglou/gnd-public/blob/main/tests/fixtures/trace-compatibility/v1/pending.json)
  lists the refusals that each tool still owes.

Three of the cancellations fail the narrow rule "check first" although the
airline policy allows them, because other evidence already shows that no flight
was flown. A missing check and a wrong action are different findings.

## Where the idea comes from

Rules over the history of an agent's tool calls, and their enforcement while the
agent runs, are the subject of *Soteria: Formally Verified Planning with Runtime
Enforcement for Safe LLM Agents* by Mike He, Ankush Desai, Sharad Malik and Aarti
Gupta ([arXiv:2611.17880](https://arxiv.org/abs/2611.17880),
[code](https://github.com/TrustedAgents/Soteria), Apache-2.0). The cancellation
walks above are our own, written for the airline policy that its benchmark uses.
GND does not include Soteria's code.
