# Findings: phase 2, second review

Codex, read-only, over 97c543ac..afaa9c38, December 23, 2026. Verdict: changes requested. The raw log is not committed, by the owner's ruling of the same day. All repairs are in the commit that adds this file. No reviewer has read them.

| Id | Finding | Reproduced | Disposition | Notes |
|---|---|---|---|---|
| F1 | A rule with 1,200 facts crashes the evaluator | yes | fixed | The search has no recursion and pays for each step. `test_a_long_rule_ends_in_a_verdict` |
| F2 | The order of the facts in a rule changes the verdict | yes | fixed | `test_the_order_of_the_facts_does_not_matter`. The wrong answer was `unchecked`, not a pass. |
| F3 | A duty stays pending after work ran out elsewhere | yes | fixed | `test_work_that_ran_out_elsewhere_ends_every_duty` |
| F4 | A call log without trace rules now shows a decimal in its one spelling | yes | rejected | Intended. Call logs are new, so no released report changes. The state checks give a false `fail` with the other spelling. Schema 1 walks keep their bytes. The claim given to the reviewer was too wide. |
| F5 | A partial history hides the missing field | yes | rejected | The contract names the field only where it could decide the rule. In a partial history with a call that ends the evidence, no value could. |
| F6 | The unsettled write that could supply the fact is not named | yes | fixed | `test_an_unsettled_write_that_could_supply_the_fact_is_named` |
| F7 | The reference evaluator drops a call about another reservation | yes | fixed | `tests/support/trace_worlds.py`. No generated rule was affected. |
| F8 | `record` names another place for a broken text | yes | fixed | `test_a_broken_text_is_refused_at_the_same_place` |
