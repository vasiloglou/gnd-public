# Derive facts and check changes

Snapshot checking answers “Are these facts consistent with the rules?”
Derivations answer “What follows from these facts?” Transition checking answers
“Do these declared operations explain this state change?” Choose the question
before choosing the command.

## Derive relationships instead of asking an agent to guess them

Suppose a shipping catalog says that warehouse A connects to B and B connects
to C. A structured derivation can compute that A reaches C. Similarly, BookRec
can derive eligible reader/book pairs from catalog and reading-history facts.
An application can then compare its proposed output with that derived set.

A structured rule binds variables in positive body atoms, optionally filters
or negates supported atoms, and projects its head. Multiple clauses describe
alternative ways to derive the same relation. Positive recursive rules can
compute a transitive closure. Negation must be stratified: a relation cannot
depend negatively on itself through a cycle.

Derived and semiderived claims differ. A `derived` relation's supplied claims
must match its computed extension; a `semiderived` relation permits additional
claims under its defined comparison semantics. Opaque derivation prose has no
executable rule. Choose these intentionally rather than treating every field
marked “derived” as mechanically computable.

Exact aggregates support `count`, `sum`, `min`, `max`, and `avg` over supported
integer inputs. Contributions are identified by the ordered `over` variables
and evaluated value, so duplicate proof paths do not inflate a sum. An empty
body produces no group: GND does not invent a zero-count row. An average stays
an exact rational; use supported explicit rounding before placing it in a
head. The [rule grammar](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#orm--derived-fact-types)
defines the supported expressions and resource bounds.

## Separate the candidate from fixed reference data

Use fixed reference populations for a catalog the candidate must not redefine:
approved warehouses, product lists, or dependency edges. A version-4 model
declares each reference's relative path, owned fact types, and exact raw-byte
SHA-256. The candidate and references have disjoint ownership.

Reference facts can help satisfy a rule, but they are not candidate production
credit. Missing, changed, or invalid reference files cause input refusal; they
do not become an empty catalog. Even reformatting a catalog changes its byte
identity. Keep the model and selected reference files together when copying
an example or deploying an integration.

Try the [dispatch quickstart](../quickstart.md), then change the candidate's
requested warehouse to one outside the approved relation. Compare that domain
failure with the input refusal caused by removing the reference file. They
require different application responses.

## Express calendar deadlines with supplied dates

The dispatch example checks `start + shipping window <= due date`. `Date`
uses a calendar day, and `Duration` represents a nonnegative day count.
`date_add` and `date_sub` provide calendar-day arithmetic; this is not a
wall-clock scheduler, timezone conversion library, or business-day calendar.
Supply the dates that your application intends to check.

Temporal checking is supported in validation, snapshot checking and the
documented transition/report surfaces. Support does not extend to every
consumer: temporal models are currently refused by `codegen`, conformance,
`extract`, `doccheck`, `synth`, `measure`, and `diff`. Rules over the history of
several steps are not supported by any tool; see
[what works today](../reference/trace-compatibility.md). Use the
[capability matrix](../reference/capabilities.md) before combining workflows.

## Audit a transition

A model can declare named operations, parameters, preconditions, effects, and
frame modality. A walk lists the operation invocations that allegedly carried
a pre-population to a post-population. Contextual commands for authored files:

```sh
gnd validate model.orm.yaml --trace
gnd check model.orm.yaml --pre before.pop.json --steps steps.json --post after.pop.json --format json
```

Use the text `--trace` output to obtain `model_digest` and
`operations_digest`; a steps document requires both. For `model_digest`,
either identity is accepted: the legacy value `--trace` prints, or the
canonical model identity `gnd validate model.orm.yaml --identity` prints,
which a caller can recompute without Python. Do not substitute the raw
file hash or add `--format json` expecting a JSON trace. Each step must name
a declared operation and bind exactly its parameters.

GND checks the pre-state, operation preconditions, intermediate states, and
the declared post-state. It also compares declared and computed changes for
fact types touched by the walk. An unrelated fact type outside that touched
set is outside the frame check; its constraints may still catch an invalid
change. Missing coverage for a touched relation is an input refusal.

Each step is judged against the state it starts from. To require that one action
happened before another, record the first as a fact and require it in the second.
[Rules over several steps](../reference/trace-compatibility.md) explains this and
its limits.

## Check a plan and its side effects

Two modes use the same walk format:

- **Plan mode** omits `--post`. GND computes the post-state, so an agent's proposed
  plan can be checked *before* anything runs. A failed precondition names the step,
  the operation and the binding.
- **Audit mode** supplies the claimed `--post`. GND compares every change in the
  claimed post-state with the changes the declared operations make. A change that
  no operation makes is an undeclared side effect, and the **frame check** fails it.
  That holds even when every fact in the claimed state is individually legal, which
  is exactly the case no snapshot check can see.

[Check an agent's plan](../agents/plans.md) runs both modes on the packaged
`approvals` example: a plan that skips the approval and Workday steps fails
`pre_submitted`, the revised plan passes, and a walk that silently flips a
bystander expense to `rejected` fails the frame check.

The [Python API reference](../reference/python-api.md#transition-audit-an-operation-including-its-side-effects)
contains a complete runnable activation walk. The
[expense tutorial](../expense/01-model.md) teaches application-side changes and
post-operation checks. Do not confuse an application changing a JSON file and
then calling `check` with a GND operation-walk audit; they verify different
things.

The authoritative [walk contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#walks--stepsjson-and-transition-evaluation)
defines digest binding, frame scope, dynamic rules, and evaluation order.

## Check compiled standing obligations in a snapshot

Use `gnd check MODEL POP --compiled-operations --format json`, or add the same
flag to `gnd check MODEL --populations DIR --format json`. In Python use
`api.check(model, population, compiled_operations=True)`. This is an explicit
assertion that eligible operational implications apply to the population.
Ordinary snapshots keep their current behavior. The generated failure reference
names its operation/precondition source, so single and batch callers can compare
identical obligation sets. The option cannot combine with occurrence admission.
See the [canonical compiled-obligation contract](https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md#compiled-obligations)
for coverage, uncertainty, work limits and the walk-only boundary.


## Check selected rules on a prepared snapshot

Sometimes a host needs a verdict for one specific rule. Load the
model and population once with `api.prepare_derivations`, then ask for exactly
the rules you name. The packaged `approvals` example shows the two kinds of
question, using expense 41 (Ada's €90 team dinner, still a draft):

- **A selected snapshot constraint** asks about the stored facts as they are
  now. “Does each expense have at most one status?” is the first constraint on
  `expense_has_status`. The result describes the loaded population before any
  plan runs.
- **A selected plan precondition** asks about the state the walk actually
  reaches at one step. “Does Workday have expense 41 when `reimburse_expense`
  runs?” is `pre_submitted`. It is step 1 of the first plan and step 3 of the
  corrected plan, so the same rule gets a different answer.

Copy the example as in [Check an agent's plan](../agents/plans.md#the-setup),
then run both questions on the Python backend:

```python
import json
from gnd import api
from gnd.address import positional_constraint_ref

MODEL, STATE = "approvals/model.orm.yaml", "approvals/state.pop.yaml"

def plan(name):
    with open(f"approvals/{name}", encoding="utf-8") as handle:
        return json.load(handle)

with api.prepare_derivations(MODEL, STATE, backend="python") as snapshot:
    stored = snapshot.check_constraints_result(
        constraint_refs=[positional_constraint_ref("expense_has_status", 0)],
    )
    first = snapshot.check_operations_result(
        plan("plan-draft-1.steps.json"),
        locators=["$.steps[1].preconditions[id=pre_submitted]"],
    )
    second = snapshot.check_operations_result(
        plan("plan-draft-2.steps.json"),
        locators=["$.steps[3].preconditions[id=pre_submitted]"],
    )

for result in (stored, first, second):
    print(result["status"], [v["verdict"] for v in result["verdicts"]])
```

The expected verdicts are `pass` for the stored constraint, `fail` for the
first plan and `pass` for the corrected plan. The selected constraint holds.
The first plan pays before Workday has the expense, and the corrected plan
approves and submits first. Select constraints by position, using the positional
reference for a labeled rule such as `one_status_per_expense`. Step numbers are
one based.

### Read the status before the verdict

Every result has a `status`. Only `ok` carries verdicts.

| Result | Meaning | What the host should do |
|---|---|---|
| `status: "ok"`, verdict `pass` | The selected rule holds | Continue to the full plan check |
| `status: "ok"`, verdict `fail` | The facts or the plan break the selected rule | Return the selected rule and step to the agent; use the full report for additional evidence |
| `status: "ok"`, verdict `warning`, `unchecked` or `vacuous` | The reference evaluator records a warning, an unevaluated obligation or a vacuous result | Interpret the modality and reason code in the full check |
| `status: "refused"` | No verdict; GND could not establish an answer for this selection on this backend | Do not proceed and do not report a violation |

A refusal has an empty `verdicts` list and a stable `reason` that contains no
data values. Treat it as an unanswered question. Ask again explicitly on the
Python backend where supported, or run the full check before paying expense 41.
A request is answered as a whole, so one unproved selection refuses every
selection in it.
There are no partial verdicts.

### The same request on a native backend

Select a qualified native engine with `backend=` and supply its runtime when
required, as described in the [Python API reference](../reference/python-api.md#reusing-one-validated-pair-for-derivations).
A native verdict is returned only when it agrees with GND's reference
evaluation; a mismatch, an unsupported shape or a timeout refuses instead.
Native profiles accept narrower types and shapes than Python, so do not expect
the whole approvals example above to return verdicts there. Its operation
selections refuse on DuckDB and Soufflé, and other parts may refuse too.

| Backend | Selected constraints | Selected operation rules |
|---|---|---|
| Python | All 16 registered constraint families, including `unchecked` and `vacuous` outcomes | Selected preconditions, dynamic rules and, with `compiled_operations=True`, standing compiled subsets |
| DuckDB | Internal uniqueness, internal mandatory, and top-level subset with one fact on each side and matching role sequences, over covered String, Boolean and signed 64-bit Integer values | Refused |
| [PyRel 2.5.0](../reference/pyrel-derivations.md) | Qualified internal uniqueness, mandatory, unary top-level subset, top-level object value enum and guarded constraints, with every fact relation covered; no examples or counts | Qualified preconditions, functional old/new dynamic rules and opt-in standing compiled subsets over compatible covered asserted String, Boolean and Integer states |
| Soufflé | Refused | Refused |

One Python limit matters for dynamic rules: selecting a dynamic rule whose
subject is derived refuses. The full walk (`gnd check --pre --steps` or
`api.transition`) still evaluates those rules.

### Still check the whole plan

A selected verdict covers only the rule you named. `pre_submitted` passing at
step 3 does not show that the other steps' preconditions hold, that
intermediate states are valid, or that nothing else changed. Before executing,
run the full plan check, and audit the claimed post-state so the frame check
can catch undeclared side effects. See
[Check a plan and its side effects](#check-a-plan-and-its-side-effects).

The Python reference defines the exact selectors, result fields, disclosure
rules and limits for
[selected constraints](../reference/python-api.md#check-selected-constraints-on-a-prepared-snapshot)
and
[selected operations](../reference/python-api.md#check-selected-operations-on-a-prepared-snapshot).

## Recheck related populations in one process

Create an explicit `api.EvaluationSession` when a host repeatedly checks related
validated snapshots. Current content and model bindings determine eligibility.
A change propagates through positive, negative and aggregate dependencies to whole
recursive components. Unchanged components reuse their private complete envelope;
dirty components calculate from current inputs. Constraint reuse keeps current
witness coordinates and final report composition. Unsupported modes run fresh.

```mermaid
flowchart LR
    V[Validate current snapshot and model] --> K[Compare typed ordered dependencies]
    K --> D[Dirty component and transitive dependents]
    K --> U[Unchanged component]
    D --> F[Recompute component from current inputs]
    U --> R[Reuse detached envelope and branch evidence]
    F --> C[Evaluate or reuse constraint findings]
    R --> C
    C --> P[Compose current report and atomically publish]
```

Full admission, operation obligations, intermediate snapshots, declared/computed
post-state checks and refusal precedence remain in place. Existing explicit
pre-receipts retain their narrower pre-check skip. Session results are not portable
assurance evidence. See the [Python contract](../reference/python-api.md#reusing-evaluation-work-across-snapshots)
for lifetime, caps and fallback counters, and the [host loop](../agents/dev-session.md#a-host-loop-in-one-python-process)
for observations validated before the next attempt. No row-delta recursion or
constant-time snapshot comparison is promised.
