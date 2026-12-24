# Project rules: an optional check on the components

The index script checks the form of the index. It has no way to say "the core must not
import the command line" or "nothing new may join a loop of imports". A project that
wants such rules writes them down once, and `rules_check.py` checks them against the
catalog and the import graph before a PR.

The checker is [GND](https://github.com/vasiloglou/gnd-public), which judges a set of
facts against a set of rules. It is optional: without it `check` prints `skip:` and
exits 0, and nothing else in the workflow depends on it.

**Status: a trial.** It has been run on two codebases and not yet adopted by a project.
Use it where the user asked for it; do not add it to a project on your own.

It does not check the index itself. Run `components_index.py --check --strict` and
`changed` first: a module that no component covers has no facts, so its imports break
no rule.

| File | What it is | Edit? |
|---|---|---|
| `docs/components/layers.toml` | A rank for each area and the forbidden pairs of areas | By hand |
| `docs/components/rules.json` | The rules. `init` writes four starter rules | By hand |
| `.claude/skills/components/scripts/rules_check.settings.json` | `gnd_command` (how to run GND), `index_script` (where the index script is) and `phase_script` (where the phase tool is, for [rules about plans](#rules-about-plans)) | In `.devtools.toml` A file the script cannot use (an unknown key, not a JSON object) stops it with exit 2 |

Both files live beside the catalog, in the index script's `docs_dir`; a project that
moved the catalog finds them there.

## Set it up

1. Install GND where the check will run (Python 3.11 or newer). The check needs release
   0.2.0 or newer, the first with the rule-check flags (`--rule-ids`, `--baseline`,
   `--allow-vacuous`):

   ```bash
   uv tool install "get-nick-done[synth] @ git+https://github.com/vasiloglou/gnd-public@a3d23770ee9cff395b18614345e26040d0ffb7bf"
   ```

   The search requirement is tested with GND 0.7.4. Release 0.3.1
   introduced the checks of a rule itself and the suggestion command. The `synth`
   extra is needed only for the cases GND builds from a rule. The script asks each
   command's `--help` whether a check is there and works as before when it is not, so
   0.3.0 from PyPI (`get-nick-done==0.3.0`) can still run the original architecture rules.
   The opt-in search rules use the pin above. A project that would
   rather not install it sets
   `gnd_command = "uvx --from 'get-nick-done[synth] @ git+https://github.com/vasiloglou/gnd-public@a3d23770ee9cff395b18614345e26040d0ffb7bf' gnd"`. The script
   stops (exit 2) when GND has no `--rule-ids` (release 0.1.0), and on a report of a
   version it does not know.
2. Write the starter files (neither is overwritten if it exists):

   ```bash
   .devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py init
   ```

3. Say in `layers.toml` which areas may use which. An area is the first part of a
   component id: `core.sizes` is in `core`.

   ```toml
   [rank]            # a component may use components of its own rank or a lower one
   core = 0
   store = 1
   cli = 2

   [[forbid]]        # one pair that is never allowed, whatever the ranks
   from = "store"
   to = "report"
   ```

   An area with no rank is not judged by rank. An area that no component is in is an
   error, so a misspelt name cannot pass quietly. With a newer GND,
   [`suggest`](#suggest-rules-from-the-code) lists the directions the code already keeps,
   to start from.
4. Run the check on the whole project once and read what it prints:

   ```bash
   .devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py check
   ```

   An existing project will not be clean. That is expected: from here on the check runs
   against a base, and only what a change adds is reported.

## Before a PR

```bash
.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py check --base <base branch>
```

- `fail: <rule id>: <the components> (<one import behind them>)`, then `remedy:` with
  the rule's advice. A `must` rule the change broke. Fix the import, or move the module
  to the component it belongs to. Do not edit the rule to make the line go away; a rule
  changes only with the user's go-ahead.
- `warn:` A `should` rule the change broke. Fix it, or say why not in the PR body.
- `[new import]` at the end of a line: the change added the import the line names. For
  each rule these come first, and they are where to start. A line without the mark is
  new for another reason: an import that was already there and that a new one pulled
  into a loop (one import that closes a loop puts every import of the loop on the list),
  a status or a rank that changed, a `tests:` line that was removed.
- `… +N more for <rule>, M of them through imports that were already there` Ten lines
  are printed for a rule; `--format json` has them all.
- `reread: rules changed in this change: <file>` The rules or the layers were edited in
  this change. Both revisions are judged by today's rules, so a loosened rule hides what
  it used to report: say in the PR body what changed and why. With a newer GND, the next
  lines say what the edit hides (see [Test a rule](#test-a-rule)).
- `reread: <rule> was removed in this change; …`, `reread: <rule> was edited in this change
  and no longer reports N finding(s) …`, `reread: <rule> went from must to should …`
  What an edit of `rules.json` stops reporting on today's code. Each needs the user's
  go-ahead, named in the PR body.
- `reread: <rule> matched nothing: …` and `reread: <rule>: '<value>' is not a value … can
  hold` A rule that judged nothing, or names a value no fact of its kind can hold: most
  often a typo. See [Test a rule](#test-a-rule).
- `reread: no catalog at <commit>` The base has no component index, so everything
  broken counts as new.

Exit 0 when no `must` rule is newly broken, 1 with a `fail:` (and with `--strict`, a
`warn:`), 2 when the check did not run: a line starting `rules_check:` says why, and it
is not a pass, though it prints no `fail:`. `--require` turns a missing GND from a skip
into a failure, for a CI job that must not pass by not running. With `--base`, exit 0
says nothing about what was already broken: the summary line counts it as `standing`.

## The starter rules

| Rule | Level | Says |
|---|---|---|
| `no_forbidden_area_use` | must | No component uses a component of an area its own area is forbidden to use |
| `no_use_of_a_higher_rank` | must | No component uses a component of a higher rank |
| `no_import_inside_a_loop` | should | No import between components is part of a loop of imports |
| `canonical_component_has_a_test` | should | Every `canonical` component lists a test |
| `private_module_stays_in_its_component` | should | No file imports a private file (its name, or a folder above it, starts with `_`) that another component holds |
| `plan_names_the_components_it_touches` | should | A [rule about plans](#rules-about-plans): only `check --phase` judges it |

The first two say nothing until `layers.toml` has pairs or ranks. Delete a rule the
project does not want, or change its `level`.

## Write a rule

A rule is one object in the `rules` list of `rules.json`:

```json
{
  "id": "canonical_does_not_use_experimental",
  "level": "must",
  "remedy": "A canonical component uses an experimental one: finish it first, or mark the caller experimental",
  "type": "guarded",
  "antecedent": [
    {"fact_type": "component_uses", "bind": {"caller": "$a", "callee": "$b"}},
    {"fact_type": "component_has_status", "bind": {"component": "$a", "status": "canonical"}}
  ],
  "consequent": {"absence": {"fact_type": "component_has_status", "bind": {"component": "$b", "status": "experimental"}}}
}
```

- `id`: lower-case letters, digits and `_`; unique, and not the name of a fact type.
- `level`: `must` (a `fail:`) or `should` (a `warn:`). Default `must`.
- `about`: `components` (the default) or `plans`. A rule about plans is judged by `check --phase NN` and
  left out of every other `check`; see [Rules about plans](#rules-about-plans).
- `remedy`: what to do when the rule is broken; printed under each line. GND keeps it
  on the rule and repeats it in its own reports.
- Everything else is a GND constraint as GND writes it, of a kind GND allows at the top
  level of a model (`guarded`, `subset`, `equality`, `value` and others). The kinds GND
  writes inside one fact type (a ring constraint such as acyclic, or a uniqueness or
  mandatory constraint on a single fact type) cannot be written here. A `guarded` rule reads "for
  every way the `antecedent` facts fit together, the `consequent` holds". A name
  starting with `$` stands for any value and means the same value wherever it appears;
  anything else is a literal. The `consequent` is one of:
  - `absence`: this fact must not exist;
  - `atom`: this fact must exist;
  - `exists`: some facts must exist, with names of their own (`{"atoms": [...]}`);
  - `comparison`: two values compared with `=`, `!=`, `<`, `<=`, `>`, `>=`.
  - `any_of`: at least two alternatives. Each can use `atom`, `absence`,
    `exists` or `comparison`. The search rules accept either a qualifying
    decision or a scoped override this way.
- The script adds what GND also wants on a rule (its modality, source, status and
  provenance); do not write those.

What the script does itself is small: it turns the facts file into a GND model and
population, runs `gnd check` with `--rule-ids --allow-vacuous`, and with `--base` adds
`--baseline` so that GND marks each violation new or standing. GND's own account of
those flags: <https://github.com/vasiloglou/gnd-public/blob/main/docs/how-to/adopt-rules-with-a-baseline.md>.

In a guarded rule the positive `antecedent` atoms bind the variables. A
`negate` list beside the antecedent excludes a binding when one of its
atoms matches. A `where` list keeps bindings that satisfy its comparisons.
Both filters use variables already bound by positive atoms. Declare the
relations used by negative filters in the population's coverage so GND can
judge whether matching rows are absent.
The component a line's import is read from is the first `component_uses` (or
`component_uses_in_cycle`) fact in the antecedent, so put it first.

The full constraint language is in GND's own reference, section "Guarded constraints":
<https://github.com/vasiloglou/gnd-public/blob/main/src/gnd/skills/gnd-orm-core/references/representation-format.md>.

The facts a rule can name (`.devtools/bin/dvt-python scripts/components_index.py facts` prints them all):

| Fact | Roles | Meaning |
|---|---|---|
| `component_is_listed` | `component` | The catalog has this component (subsystems are not components) |
| `component_has_status` | `component`, `status` | `canonical`, `experimental`, `deprecated`, `external` or `duplicate-of` |
| `component_in_area` | `component`, `area` | The first part of its id |
| `component_uses` | `caller`, `callee` | A module of one imports a module of the other at run time |
| `component_uses_in_cycle` | `caller`, `callee` | That import lies inside a loop of imports (the imports a package `__init__` makes are not counted) |
| `component_runs` | `caller`, `callee` | A module of one loads or starts a module of the other by its path, or the caller's entry states it (`also_runs`); what the script reads as such a load is listed in [`build.md`](build.md), "What the script reads between components". Declared in every project, with no rows where there is no load. Not counted by `component_uses` or the cycle facts, so a rule about imports judges what it judged before |
| `component_has_test` | `component`, `path` | A path on its `tests:` line |
| `subsystem_has_member` | `subsystem`, `component` | A component on a subsystem's `components:` line |
| `area_has_rank` | `area`, `rank` | From `[rank]` in `layers.toml` |
| `area_must_not_use` | `source`, `target` | From a `[[forbid]]` in `layers.toml` |
| `component_has_module` | `component`, `path` | A package file the component holds |
| `module_imports` | `importer`, `imported` | One file imports another; a component holds each |
| `module_is_private` | `path` | The file's name, or a folder above it inside the package, starts with one `_` (`__init__.py` and `__main__.py` are not private) |
| `module_runs` | `runner`, `run` | One file loads or starts another by its path, read from the code; a component holds each |

| `module_stores_attribute` | `path`, `attribute` | A Python module contains a direct attribute store, including augmented assignment |

The module facts are facts about files (`facts --modules` prints them). `check` asks for them
only when a rule it judges names one, so a project whose rules name no file is judged on
the component facts alone, as before.

After adding a rule, give it examples and run `test` ([Test a rule](#test-a-rule)), then run
`check --format json` with no base and read what it reports: one that reports hundreds may
say more than was meant.

### Reserve an allocation counter

The repository’s `examples/ledger-ownership.rules.json` shows a rule a project can put in its
component catalog's `rules.json`. Assign the owning modules to `app.ledger` or change that
component literal in the example. A statement such as `ledger.allocation_counter += 1` adds
a `module_stores_attribute` fact for its source module, including a counted module without an owner. GND requires that module to belong
to `app.ledger`. A read creates no store fact. The rule applies to a reserved attribute spelling
and leaves receiver identity, reflective writes and computed attribute names outside its scope.

## Test a rule

A rule that never fires looks exactly like a rule the code obeys. A misspelt value, a role
bound to the wrong name, an antecedent that cannot match: each gives a quiet pass for
ever. Five things catch it.

**Examples, written by the rule's author.** A rule may carry facts it must fail on and facts
it must pass on:

```json
"examples": {
  "fails":  {"component_has_status": [{"component": "core.sizes", "status": "canonical"}]},
  "passes": {"component_has_status": [{"component": "core.sizes", "status": "canonical"}],
             "component_has_test": [{"component": "core.sizes", "path": "tests/test_sizes.py"}]}
}
```

Each of `fails` and `passes` is one set of facts, `{fact type: [rows]}`, or a list of them.
A fact type the set leaves out has no rows. Then:

```bash
.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py test
```

judges each rule alone on each set. `wrong:` a failing set that does not break the rule, a
passing set that does, or a set naming a fact type that does not exist. `note:` a passing set
the rule matched nothing in: it shows only that the rule is quiet with no subject, as for
`no_import_inside_a_loop`, which reports every import inside a loop. `skip:` a rule about
plans where the phase tool is not installed: its fact types come from that tool, so it is
left out here, of what `gnd synth` is given too, and judged where the tool is. Exit 1 on a
`wrong:`, 2 when it could not run. Rules without examples are listed. Every starter rule has one
example of each kind. This works with GND 0.3.0; the reason a rule matched nothing needs
0.3.1.

The next three need GND 0.3.1 and appear in `check` by themselves:

- **A rule that matched nothing** (`--guarded-diagnostics`). When every fact a rule names
  has rows and still no binding gets through its antecedent, the line names the first atom
  that emptied it. A rule can be right and have no subject today: read it, do not delete it.
- **A value nothing can hold.** The script adds the values the vocabulary fixes (the five
  statuses, the task types, the test kinds, the `plan_declares` keys, the areas the catalog
  has) as value lists with ids that start with `devtools_`, a prefix a rule's id may not use.
  GND then names a literal in a rule that lies outside them, in the antecedent or the
  consequent alike.
- **What an edit hides** (`--baseline-model`). With `--base`, when `rules.json` changed,
  today's facts are judged by the base edition of the rules and by today's, rule by rule,
  and the lines say what the edit stops reporting. A rule that was added, or that reports
  more, needs no line: the ordinary output shows it.

The fifth is in `test`, with GND 0.3.1 and its `synth` extra (`gnd synth --guarded-cases`). **Cases GND builds from the rule as written**, a failing one and a passing
one. Where it can build none, the rule itself is wrong:

- `wrong: <rule> can never fail` (`no-failing-case`): whatever matches the antecedent already
  meets the consequent, so the rule only ever passes.
- `wrong: <rule> can never apply` (`antecedent-unreachable`): no facts can match the
  antecedent. Not repeated for a rule already noted for a value nothing can hold.
- `note: <rule> can never pass once it applies` (`no-passing-case`): right for a ban, written
  as a guard whose consequent cannot hold; otherwise reread it.

A shape GND builds no cases for, or a search that ran out, says nothing about the rule and
prints nothing. The cases come from the rule, so they cannot show it means what its author
meant: the examples do that.

## Suggest rules from the code

```bash
.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py suggest
```

It reads the code, not the rules: GND's `guarded-join` discovery (`gnd discover`, GND
0.3.1) over which component uses which and the area each is in. Nothing is written.

- `almost: <a> uses <b> in N of its M use(s)`, with one of the uses and its import. GND reports a
  pair as a near miss when the uses are at most 5% of the area's, and at most 32. Those
  that close a loop (`<b> uses <a> K time(s)`) come first: a low layer reaching up is the
  usual layering mistake. Read each one: fix the import, or decide the use is meant. A pair
  `layers.toml` already forbids is left out, since `check` reports it. An area with fewer
  than 20 uses has no near misses.
- `kept: <a> never uses <b>, … (each uses it)` Directions the code keeps that `layers.toml`
  does not say yet: `<b>` uses `<a>` and never the other way. A pair of areas that do not use
  each other at all is not listed. `--format toml` prints these as `[[forbid]]` lines: keep the
  ones the project means, with the user's go-ahead, and the starter rule
  `no_forbidden_area_use` holds them from then on.

A direction kept today is a fact about today's code, not a decision: a suggestion becomes a
rule only when someone means it. `--format json` lists every near miss with the uses behind
it. Exit 0 when it ran, 2 when it could not; without such a GND it prints `skip:` (exit 1 with
`--require`).

## Prerequisites for a first result

To select a milestone or roadmap phase, put one unfenced declaration on its
own line in the canonical milestone plan or the phase’s `NN-CONTEXT.md`.
Replace REV with the full lowercase Git ID of the input commit and TREE and
DIGEST with lowercase SHA-256 values.

```text
dvt-prerequisites {"version":1,"outcome":"list","input":{"revision":"REV","path":"sample","sha256":"TREE"},"command":"python scan.py sample","edges":[{"requires":"reader","proof":{"path":"evidence/reader.json","sha256":"DIGEST"}}]}
```

### GND-first

Use `phase_tool.py adoption` to read the project mode. Native applies before
the first commit and covers all applicable decisions. Incremental applies
afterwards and covers new or materially changed decisions. An explicit setting
wins, including Legacy to opt out. Retain approved scope on resume.

**Before coding or delegating, in either lane**, compare the requested public
outcome with the baseline. Name each affected decision, its consumer and one
input with an independently expected result. Use the existing plan or spec,
or one line in the fast-lane response. If no decision changes, say
`Procedural` and why, then proceed without a model or extra paperwork.
A policy encoded in data, configuration or a helper still counts.

Create or update each supported rule in the pinned model before its consumer.
Pass the rule and example to any coder. Keep I/O in code and return the model's
verdict. Surface unsupported decisions to the owner before proceeding.

**Evidence lane.** Use the approved plan's decision, consumer and action.
For a milestone, run the following command with the plan's values. For a
roadmap, replace `--milestone NAME` with `--phase NN`. Keep the same selector
for `--verify`. If the approved scope is missing, ambiguous or rejected,
stop before coding and ask the owner. Never fall back to `--fast-lane`.

```sh
phase_tool.py adoption --milestone NAME --permit first --rule renew library.py:renew reserved=false
```

**Fast lane.** Start with the requested behavior. For example, allow renewal
only when the book is unreserved. Run from the project root before coding.

```sh
phase_tool.py adoption --fast-lane renew --permit first --rule renew library.py:renew reserved=false
```

**Both lanes.** For each Boolean decision supply `--rule ID FILE.py:FUNCTION FACT=true|false`
with the allowed value. Use `[a-z][a-z0-9_]*` for executable IDs. This creates a guarded rule in
`.devtools/gnd-decisions/ID.json`. An identical request reuses it. Review edits
to an existing rule and update its expected input alongside the constraint.
Keep the public consumer in a self-contained Python file that accepts one
Boolean. Put the installed `components/scripts` directory on the application's
Python import path. The check supplies it during replay.

```python
from rules_check import decide

def renew(reserved):
    return decide("renew", reserved=reserved)
```

**Before completion**, inspect the actual diff against the declaration, including
any procedural claim. Trace each changed public outcome to its decision owner.
Stop on an undeclared policy, an ignored verdict or missing proof. Resolve it
in the same work, within the approved scope. Use the existing diff review or
the driver's own inspection in the fast lane. No new record or review round.

For each `--rule` command above or in a plan, repeat it with `--verify` in an
isolated environment authorized to execute the consumer. Require exit 0 and
the selected IDs in `verified`. This checks existing rules without creating
them. It runs the working-tree consumer on the allowed and opposite inputs,
then reverses the constraint on a disposable copy with the original input
fixed. Report the observed results. Reuse proof for unchanged inputs.
Stage rule and consumer together when committing. For richer models use
`--route-only` for inspection and prove the same cases through the application
skill. A route or repair packet alone cannot satisfy verification.

**Static coverage.** A clean static check cannot establish completeness.
The staged and range gates replay affected registrations and also check
new or changed top-level Python functions taking one
positional input for Boolean returns, including results stored in local
variables. For dictionary literals and `dict()` calls, the check follows values
returned by indexing or `.get()`, including edits to a module-level table.
This includes local lists and tuples of key-value pairs passed to `dict()`.
Register each decision separately, even in the same file.
Only registered consumers run during replay. Unchanged functions, tests,
comments and docstrings need no new registration. A change to Legacy takes
effect for decisions in subsequent commits.

**Plans.** For Incremental or Native add an `adoption` member to the JSON above.

```json
{"mode":"incremental","decisions":["renew"],"consumer":"library.renew","application":"first"}
```

List unique nonblank decision IDs and their first consumer. The existing
`input` binds the baseline. Use `"decisions":[]` and `"application":"none"`
only for work with no applicable decision. For a decision, run
`phase_tool.py adoption --permit ACTION` with the plan's `--milestone NAME`
or `--phase NN`. The action must match the declaration.

In either lane, follow the returned skill. Choose `first` to recover just the
affected behavior in an existing project or `extend` for a connected model
(`gnd-existing-applications`). Choose `new` only for a new application in an
empty destination (`gnd-application`). The route grants no write permission.
Stay within the owner's request and leave unrelated decisions alone.

List every proposed prerequisite once in `edges`. Each nonblank `requires`
names a prerequisite of this outcome. Use `"proof":null` for an unsupported
edge and `"edges":[]` for a completed scan that found none. Use strict JSON
with unique keys and literal project-relative paths free of symlinks.

Bind the tracked input directory at an ancestor commit (which may be HEAD).
For each file, pair its path relative to that directory with the SHA-256 of
its bytes. Sort the pairs by path and hash their compact UTF-8 JSON array
(Python `json.dumps(pairs, separators=(",", ":")).encode()`). The current
input must match in membership and bytes.

Each proof is a regular file outside the input directory. Its JSON object
repeats `outcome`, `requires`, `input` and `command` exactly. Add the fields
for one kind of proof. Every file reference binds a path and its byte digest.

- **Omission.** Add the fields shown below. Freeze the required output, run
  the same comparison with and without the prerequisite, and retain the
  expected bytes and both stdout captures at distinct paths. The baseline
  must exit 0 and match exactly. The completed omission must miss those bytes
  with exit 0, or exit 1 from the locked comparison with a recorded mismatch.
  A matching omission gives no support. Hold an incomplete trial or tool failure.
- **Constraint.** Add `"kind":"constraint"` and
  `"ruling":{"path":"evidence/constraint.md","sha256":"R"}`. Commit the prior
  scoped ruling with one unfenced `dvt-constraint` line. Its JSON object
  repeats the same four fields and adds `"decision":"owner approved"` and a
  nonblank `reason`. A proposal checks the ruling bytes at `HEAD`. The committed
  plan ruling or roadmap plan-set approval must retain those bytes from at least
  one of its parents. Later checks read the bytes bound by that approval.
  The owner authenticates the ruling.

```json
{"kind":"omission","expected":{"path":"evidence/expected","sha256":"E"},"baseline":{"exit":0,"stdout":{"path":"evidence/full","sha256":"B"}},"omitted":{"exit":0,"stdout":{"path":"evidence/without","sha256":"O"}}}
```

Before approval, run the phase tool’s `check --prerequisites --milestone NAME`
or `check --prerequisites --phase NN` from the project root. The direct check
requires the declaration. The installed checker accepts the observed facts via
`rules_check.py check --prerequisites POPULATION --format json`. GND must judge
the complete inventory even for zero edges. An unsupported edge, stale input or
unavailable judge exits 1. Defer the edge or correct its evidence and recheck.
CLI usage errors exit 2. Exit 0 completes the planning check. Entry still requires the approved inputs,
current core proof and separate authority. Treat the command in evidence as
data. Under Legacy the unfenced declaration opts the unit into this check.

#### Selective discovery

If the requested result could change through a policy input, follow the first
consumer to the input and its decision owner before fixing the scope. Use the
component index to find candidates and read the source to confirm the link.
Use the existing reuse or premise notes, or the fast-lane response, for the
affected and protected results. Stop tracing once scope is clear.

For the unchanged renewal CLI, removing `requires_unreserved` lets a current
reserved loan renew. The related checks confirm that overdue loans stay denied
and summary stays the same.
Confirm that `renew_available` in the existing model owns the decision.

If a summary heading changes only the display, say why it is procedural
and continue as ordinary work with no additional dependency trace.

Start with one input, its expected result, the behavior to protect and what can wait.
Prefer existing verified results. When scope grows, a repair repeats or you reach
75% of an available estimate, ask what requirement remains. Choose the cheapest
decisive check. If the requirement is satisfied, stop expanding and finish
verification. Do not create an estimate or a checkpoint for this advice.
Keep authority and safety checks in force. Once renewal is verified, skip
hypothetical future policy and keep the check that denies overdue loans.

## Selected repairs

At the spec gate the owner compares the proposed paths with the approved
baseline and selects the new or materially changed decisions. Record their IDs,
consumers and invariants. During implementation, diff review and verification
compare the actual changed paths with that selection. Resolve omissions with
the owner. Evidence applies only to the selected bytes and decisions. A selected
change must resolve its own missing proof or second decision owner before
acceptance. Earlier work outside its scope has no new obligation.

| Duty | Evidence for the affected decision |
|---|---|
| GND-first | Identify the single decision owner. Trace typed facts to their sources and check completeness. Give supported constraints and decisions to the pinned model. Bound any unsupported predicate as described below. |
| MVP-first | Start with one real input, a public action, expected output, cheap check and checkpoint. Keep prerequisites backed by an omission result or scoped ruling. Hold expansion on a missed checkpoint. |
| Structured inputs | Identify the format reader and its consumers. Parse once and pass typed values. Audit the selected reader for a second parse of rendered output. |
| General repairs | Name the failed invariant. Reproduce the original case. Change one legal input with the model fixed, then change the model with the original input fixed. Both challenges must change the public output. |
| Reuse first | Search existing components, readers and pinned GND capabilities. Cite the implementation or search evidence behind the choice to reuse, adapt or add a component. |
| Executable evidence | Specify the expected public results independently of the implementation. Exercise an allowed case, a refusal and a bypass that the test detects. Retain the actual results. |

### Worked repair packet

For a selected modeled repair, run the following from the evidence project
root with the pinned GND installed and configured. This example uses the
prerequisite decision. The first input proposes one supported edge. The
changed input adds an unsupported edge. The changed rule rejects the original
edge. The public result recorded here is the command exit and its JSON `ok`
value.

```bash
.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py --root . check --repair-evidence repair.json --format json
```

Use strict UTF-8 JSON with unique keys. The version 1 packet selects at least
one unique decision. Every file reference names a project-relative regular
file without symlinks and the lowercase SHA-256 of its exact bytes. These
digests refer to the recorded files before formatting for display.

```json
{"version":1,"decisions":[{
  "id":"edge","invariant":"A prerequisite needs model support.","owner":"edge rule",
  "reuse":{"choice":"reuse","component":"prerequisite_supported",
           "evidence":{"path":"pack-0.json","sha256":"82d6cd13dd682717426ac06ec7d7af3628bd98bf0eec750d8fae32411aa236a8"}},
  "observations":{"path":"observations.json","sha256":"dbfc970c00e2d021bb7d146d22181382ab6e634708bf12b1a8ae075e1175b220"}
}]}
```

The reuse choice is `reuse`, `adapt` or `new`. The observations file binds the
same decision to three cases. Each expected result pairs exit 0 or 1 with a
non-null JSON output.

```json
{"decision":"edge","cases":{
    "original": {
      "input": {"path":"population-0.json","sha256":"ef82f086a60dc224411e9ba603320974b13a0631127296fff27607dcc952a564"},
      "model": {"path":"pack-0.json","sha256":"82d6cd13dd682717426ac06ec7d7af3628bd98bf0eec750d8fae32411aa236a8"},
      "expected": {"exit":0,"output":true},
      "replay": {"path":"edge-original.json","sha256":"57c56db3748c6b653df646f9449abfbc844dc071c04cbb5e2643106b24d60c71"}
    },
    "changed_input": {
      "input": {"path":"population-1.json","sha256":"48926518f0ce75eb10f6c727ada0b5cae5f3d20163ea506b2a69a0febd2c57b7"},
      "model": {"path":"pack-0.json","sha256":"82d6cd13dd682717426ac06ec7d7af3628bd98bf0eec750d8fae32411aa236a8"},
      "expected": {"exit":1,"output":false},
      "replay": {"path":"edge-changed_input.json","sha256":"8f0ad654e1f6bce104681a243d46a4c2978473d10f679f1d57858bb2c4091fc1"}
    },
    "changed_model": {
      "input": {"path":"population-0.json","sha256":"ef82f086a60dc224411e9ba603320974b13a0631127296fff27607dcc952a564"},
      "model": {"path":"pack-1.json","sha256":"55a9068c5eda2544ab1aacd339dae9fb6ca843216a66321b318b1031ceea2275"},
      "expected": {"exit":1,"output":false},
      "replay": {"path":"edge-changed_model.json","sha256":"7c29b543182f4e05b2b08ffd2c0cbb1db6c2fe42ab06dbafc054b618f942a50a"}
    }
}}
```

Each replay names its case and records the two byte digests and actual public
result. For example, the changed-model replay contains

```json
{"decision":"edge","challenge":"changed_model","input":"ef82f086a60dc224411e9ba603320974b13a0631127296fff27607dcc952a564","model":"55a9068c5eda2544ab1aacd339dae9fb6ca843216a66321b318b1031ceea2275","result":{"exit":1,"output":false}}
```

If a capability is unsupported, add `external` to the decision with three
members. Its `predicate` object gives nonblank strings for `unsupported`,
`input_contract`, `result_contract`, `unavailable` and `owner`. Its
`regression` reference binds a file with `decision` (the ID), the same
`predicate`, and a `case` in the shape above. Use a selected model, expect
exit 1, and name the replay challenge `unavailable`. Its `ruling` reference
binds a file repeating `decision`, `invariant`, the decision's `owner`,
`observations`, `predicate` and `regression`, with `approved: true` and a
nonblank `approved_by`. The owner confirms the approval covers these bytes.

GND checks agreement for every case and changed output on each varied axis.
Require one binding per required rule for each decision. Exit 0 records complete
agreement. Exit 1 holds a repair, including missing GND, stale files, an
unsupported exception or an incomplete judgment. Exit 2 reports CLI misuse.
Inspect the rule, binding and remedy for each finding. The checker reads
recorded data without executing commands from it. The owner verifies provenance,
independence of expected results, coverage of changed paths and the meaning of
the public observations. Matching digests and counts establish none of those
judgments by themselves.

## Rules about plans

For a project that uses the phase workflow. The same rules file can hold rules about the
plans of a phase: which components a task may change, what a plan has to name, what kind
of task an area needs. They are judged while the plans can still be edited, before the
plan gate:

```bash
.devtools/bin/dvt-python .claude/skills/components/scripts/rules_check.py check --phase NN
```

- It judges the rules marked `"about": "plans"` and no others. There is no `--base`: a plan
  is judged as written, and every line is about it.
- A line reads `warn: <rule id>: <what the rule bound> (<the plan file>)`, then `remedy:`.
  Fix the plan, or say at the plan gate why the line stands. Exit codes are those of `check`.
- It is not `phase_tool.py check --plans NN`. That check holds the rules the workflow fixes
  for every project (two plans of one wave that name a file, a `depends_on` that cannot
  hold) and needs nothing installed. This one holds the rules a project writes for itself.
- **Status: a trial**, like the rest of this file. It has run on plans written to test it
  and on no real project's plans. No step of the workflow requires it.

`init` writes one such rule, `plan_names_the_components_it_touches` (should): a task that
names a file of a component, in a plan whose Reuse section names neither that component
nor a subsystem it belongs to.

The facts such a rule can name are the component facts above and these. The first group is
what the plans say (`phase_tool.py facts --phase NN` prints them); the second is added by
`check --phase`, from the plans and the index together.

| Fact | Roles | Meaning |
|---|---|---|
| `plan_in_wave` | `plan`, `wave` | The plan's `wave`, a whole number |
| `plan_depends_on` | `plan`, `earlier` | A plan its `depends_on` names |
| `plan_runs_after` | `plan`, `earlier` | Every plan before it through `depends_on` |
| `plan_names_requirement` | `plan`, `requirement` | A REQ id in its `requirements` |
| `plan_reuses_component` | `plan`, `component` | An id on the `reuse:` line of its Reuse section |
| `plan_adds_component` | `plan`, `component` | An id on a `new_component:` line |
| `plan_declares` | `plan`, `key`, `value` | `golden_impact`, `llm_dependency`, `gap_closure`, `autonomous` or `prove_method`, as written |
| `task_in_plan` | `task`, `plan` | The plan a task is in |
| `task_has_type` | `task`, `type` | `auto`, `checkpoint:decision` or `checkpoint:human-verify` |
| `task_turns_green` | `task`, `test` | A test id, with its folder |
| `task_names_file` | `task`, `path` | An entry of `files` or `unit_tests`, as written: a path, a folder ending in `/`, or a pattern with `*` |
| `task_reads_first` | `task`, `path` | An entry of `read_first`, as written |
| `test_is_in_contract` | `test`, `kind` | A test of the Traceability table: `contract` or `guard` |
| `task_touches_component` | `task`, `component` | An entry of the task's files names a file the component holds |
| `task_reads_component` | `task`, `component` | The same, for `read_first` |
| `task_adds_file` | `task`, `path` | A plain path among the task's files that does not exist yet |
| `plan_names_component` | `plan`, `component` | The plan reuses or adds the component, or reuses a subsystem it is in |
| `component_has_module` | `component`, `path` | A package file the component holds (`components_index.py facts --modules`) |

Three rules a project might write. Each was run through GND 0.3.0 before it was put here.

```json
{"id": "no_task_changes_a_retired_component", "about": "plans", "level": "should",
 "remedy": "A task changes a deprecated component: change the component that replaces it, or say in the plan why this one",
 "type": "guarded",
 "antecedent": [{"fact_type": "task_touches_component", "bind": {"task": "$task", "component": "$c"}}],
 "consequent": {"absence": {"fact_type": "component_has_status", "bind": {"component": "$c", "status": "deprecated"}}}}
```

```json
{"id": "billing_changes_are_checked_by_a_person", "about": "plans", "level": "must",
 "remedy": "A task changes the billing area: make it a checkpoint:human-verify task",
 "type": "guarded",
 "antecedent": [{"fact_type": "task_touches_component", "bind": {"task": "$task", "component": "$c"}},
                {"fact_type": "component_in_area", "bind": {"component": "$c", "area": "billing"}}],
 "consequent": {"atom": {"fact_type": "task_has_type", "bind": {"task": "$task", "type": "checkpoint:human-verify"}}}}
```

```json
{"id": "a_task_reads_the_callers_of_what_it_changes", "about": "plans", "level": "should",
 "remedy": "A task changes a component and does not read one that uses it: add a file of the caller to read_first",
 "type": "guarded",
 "antecedent": [{"fact_type": "task_touches_component", "bind": {"task": "$task", "component": "$c"}},
                {"fact_type": "component_uses", "bind": {"caller": "$d", "callee": "$c"}}],
 "consequent": {"atom": {"fact_type": "task_reads_component", "bind": {"task": "$task", "component": "$d"}}}}
```

The third is what the Plan step asks for in words. It is loud for a component many others
use, which is why it is an example and not a starter: add a rule only when its lines are
ones someone will act on.

What a pass here does not show, beside the limits below:
- **Only what the plan writes down.** A task that changes a file its `files` does not name
  breaks no rule here; `phase_tool.py check --scope NN` looks for that after the work.
- **Only files a component holds.** A file no component has claimed gives no
  `task_touches_component`, so run the index checks first, as for any rule.
- **A new file has no component yet.** It gives `task_adds_file` and nothing else.

## What a pass does not show

- **Only what the index script sees.** The facts come from the catalog and from `import`
  statements. An import made at run time from a name in a string breaks no rule. Neither
  does a call through a registry.
- **A renamed file is a new fact.** A rule that names a file fact sees a moved or renamed
  file as another file. Against a base, a line that was standing can come back as new
  after a rename; say so in the PR body and go on. Rules over components are not affected.
- **Component ids, not folders.** A module that sits in `tools/` and is listed under a
  `platform.*` component counts as `platform`. If a line looks wrong, check which entry
  owns the two files before changing the code.
- **A regrouping can look new.** Moving a module from one entry to another makes its old
  imports new facts. `changed` knows the file imported the same thing before; this check
  does not.
- **The rule is only as good as its sentence.** GND checks the facts against what was
  written, not against what was meant.

## Hand-off populations

`rules_check.py check --handoff POPULATION --format json` judges a receiver's
facts with the three shipped rules in `handoff-rules.json` beside this file.
A violation reports the rule and remedy. `rules_check.py test --handoff --require`
exits 0 when each required rule produces both expected example verdicts.
The hand-off command uses the installed GND executable. The tested pin is
`get-nick-done[synth] @ git+https://github.com/vasiloglou/gnd-public@a3d23770ee9cff395b18614345e26040d0ffb7bf`.

## Search requirements

Set `require_search` to true in the index settings to require evidence in
changes and coder briefs. `growth_lines` defaults to 50 added lines. A staged
check reads Git's index, including its decisions and receipts. A working-tree
check uses `changed --base REF`. A range uses `changed --range BASE..TIP`.
Inspect the judged populations with `facts --search --staged` or
`facts --search --range BASE..TIP`. Each comparison lists the head and base
facts, label, any project rules and advisory notes. With `require_search` off,
the staged and range commands exit 0 silently. The existing catalog check
continues to run through `changed --base REF --strict`.

The shipped `search-rules.json` declares module, added, grown, assigned,
decision-file, decision-receipt, receipt eligibility, observed and omitted
paths, unresolved receipt counts, overrides and brief facts. A decision
must resolve all cited receipts. For an addition, at least one eligible
receipt must omit the new path. A later confirming search may also be cited.
The module rule accepts a matching decision or a scoped override.
GND reports a missing decision already present at the base as standing. A
grown module or new brief is judged against the facts of this change.
New or grown modules also need an assignment.

Copy the shipped rule file to `<docs_dir>/search-rules.json` to change a remedy
or set a rule's `level` to `should`. The check names missing starter ids.
Run `rules_check.py test --search --require` to exercise both examples for
each rule. `rules_check.py check` accepts `--staged`, `--working-tree BASE` and
`--range BASE..TIP` for the three views. Exit 1
reports a new mandatory finding. Exit 2 means the judgment could not run.

An override is `<docs_dir>/overrides/<id>.json`. Record `version: 1`, a
`files` array and a nonempty `reason`. When the configured planning directory contains a decision register,
also record its decision id in `decision`. The check prints each applicable
override. Commit it with the change. A scoped override excuses a missing or
late search. Assignment and brief checks continue to apply.

For existing adopter workflows, follow the [copied CI pin procedure](https://github.com/vasiloglou/dev-tools/blob/main/skills/commit-checks/SKILL.md#check-the-gnd-pin-in-copied-ci-workflows).
