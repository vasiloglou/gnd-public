---
phase: "{{PHASE}}"
plan: "{{PHASE}}-01"
title: "<plan title>"
wave: 1
# NN-01 only. Replace the example with the exact locked contract node and claim it in a task.
mvp_case: tests/acceptance/p{{PHASE}}_<slug>/test_<capability>.py::test_<behaviour>
depends_on: []
requirements: []            # REQ ids, non-empty
turns_green: []             # locked acceptance test ids this plan makes pass
manifesto_refs: []          # T ids
skills: []                  # product or dev skills touched
migration:
  shims_added: []
  modules_frozen: []
  modules_deleted: []
golden_impact: none         # none | regenerate(<reason>)
metrics_expected: {}        # {<metric>: {target: , baseline: , source: PT|DEC-NNN}}
llm_dependency: none        # none | fake | replay
gap_closure: false
autonomous: true
# When this plan automates a prove.md step, uncomment both lines; NN-EVIDENCE/parity/<goal id>.md is then required.
# prove_method: G1
# budget_basis: same-asset   # or: scaled from G1 (<formula>)
---

# Plan {{PHASE}}-01: <title> (Phase {{PHASE}}: {{TITLE}})

<!-- Independent review defaults to zero rounds. If selected, put the owner's
     dvt-plan-review line in NN-01 only. See references/plan.md §5. -->

## Objective
<!-- What this plan delivers, in one paragraph, and which acceptance tests it turns green. -->

## Obligations and estimated additions
<!-- Replace the examples with one line per stable ID and one dvt-estimate for this plan.
     Omit unknown categories. A zero upper bound means no additions expected.
     dvt-obligation {"id":"list","producer":"01","consumer":"01"}
     dvt-estimate {"source":[20,40],"tests":[10,30],"fixtures":[0,0],"generated":[0,0]} -->

## Reuse
<!-- components skill, Consult. `check --plan` requires searched: and external:, plus reuse: with existing COMPONENTS.md ids or new_component: with a reason. -->
searched: <queries (${CLAUDE_PLUGIN_ROOT}/skills/components/scripts/components_index.py search ...), git grep on earlier phase branches>
external: <dependency names checked, with version>
reuse: <component or subsystem ids, e.g. area.capability (adapt: ...)>
new_component: <area.capability because <reason no existing component fits>; delete this line when nothing new is built>
<!-- Add one capability: JSON row for each task addition. See references/plan.md for candidate and negative-search examples. -->
Proven method: <prove.md section this plan automates, with its measured cost, time and agent turns as the budget; a heavier existing step is not reuse>.

## Constitution check
| Thesis / rule | Touched? | How it is respected |
|---|---|---|
| Locked tests unchanged | yes | no file under tests/acceptance/p{{PHASE}}_* is edited |
| Project invariants (`.devtools/project.md`) | | |
| Software contract | | |

<tasks>

### {{PHASE}}-01-T1 — <task title>
- **type:** auto
- **turns_green:** `tests/acceptance/p{{PHASE}}_<slug>/test_<capability>.py::test_<behaviour>`
- **unit_tests:** `tests/unit/<pkg>/test_<topic>.py` (written first, must fail)
- **read_first:** `src/<package>/...`
- **files:** `src/<package>/<pkg>/<module>.py`
- **adds:** []
- **action:** <concrete change>
- **verify:** `.venv/bin/python -m pytest tests/unit/<pkg>/test_<topic>.py -q` plus directly affected acceptance ids
- **acceptance:**
  - <checkable statement>
- **done:** [ ]

</tasks>

## Deferred
<!-- Items this plan leaves out and where each goes (NN.1 or a todo), so a budget checkpoint can cut further without a redesign. "None" if nothing is deferred. -->
-

## Validation

Use focused red/green tests for each fix and reuse valid results. After fixes are
complete, the phase has one final full regression run in Verify. No separate
replay, evidence-review, fresh-verifier or duplicate suite loop.

## Risks and rollback
