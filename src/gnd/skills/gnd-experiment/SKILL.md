---
name: gnd-experiment
description: Initialize a data-driven experiment, run a bounded session, interpret its evidence or close the experiment. Close against declared questions and preserve a nonaccepted session outcome.
---

# GND experiment

Use the [session procedure](../gnd-dev-session/SKILL.md) for the contract version in the experiment. Initialize with `gnd exp init`, run with `gnd exp run`, or enter directly at `gnd exp close` for a closure request. Exit 15 records a well-formed nonaccepted run. Preserve its disposition and immutable attempts. Closure checks the declared questions and exits 14 for outstanding obligations. Record conclusions from the actual outcome. The [software walk](../gnd-solve/SKILL.md) halts at the experiment station on exit 15.
