# More of a written policy in trace rules

Draft r1 · December 24, 2026 · [Issue #493](https://github.com/vasiloglou/gnd-public/issues/493), part of [#425](https://github.com/vasiloglou/gnd-public/issues/425) · **Scope approved by the owner on December 24, 2026. The plan itself was not reviewed.** The gate review is done and merged (#494). Step 1 is merged (#495). Step 2 is built. It has no operator `=`, because a plain value already means equal.

**Goal.** The [gate](../../../../docs/how-to/gate-tool-calls.md) can state 6 of the 32 airline rules. It lets through 12 of the 33 labelled calls that the policy forbids or leaves open. After this work it states 12 rules and lets through at most 9 of those calls.

## What we add

Each addition is a small extension of the rule format in `trace_rules`. The gate and `gnd check --steps` share one evaluator, so both get it.

| Addition | Example | Airline rules | Calls it stops |
|---|---|---|---|
| 1. A rule type `forbids-earlier` | Do not cancel if an earlier answer showed a flown flight | `never_seen_flown` | `policy_flown_since`, `policy_flown_then_replaced` |
| 2. Comparisons with an earlier answer (`=`, `!=`, `<`, `<=`, `>`, `>=`) | The new bag count is at least the old one | `a05`, and parts of `a02` and `a04` | none alone |
| 3. `any_of` in `requires-earlier` | Cancel if booked in business, or insured, or within 24 hours, or cancelled by the airline | `a02`, `a04`, `a08` | `a02_25_hours` |

The sixth rule, `a06`, needs no new format. A probe on December 24 showed that today's gate allows and blocks it correctly once the tool description lists the passenger count.

**Verdicts.** Unknown never becomes permission.
- `forbids-earlier` fails on a matching answer. It is undecided if a matching call is unfinished, its field was not recorded, or the history is partial.
- A comparison with a missing value is undecided. Comparing values that have no order is refused when the model loads.
- `any_of` passes if one alternative passes. Otherwise it is undecided if one is undecided, and fails only if all fail.

**Format.** Model version 7 is in no release (v0.7.8 does not have it), so we extend it in place. After a release, this would need a version 8.

## Steps

| Step | Delivers | Done when |
|---|---|---|
| 1 | `forbids-earlier` | `gnd.gate` blocks the two flown-flight calls and `gnd check --steps` agrees |
| 2 | Comparisons and `any_of` | `a02_25_hours` is blocked and the other five rules hold on their labelled calls |

Each step is one pull request with its own tests, guide text and reference text. Each must also show that no labelled call that is allowed today becomes blocked, and that every existing trace and gate test still passes unchanged. Tests include legal inputs that are not in the airline set. The full suite runs once per step.

**Before step 1:** the Codex review of the current gate, with its findings fixed. **Review:** one round per step, by a tool other than Claude. **Stop and ask the owner** if a step adds more than 400 lines under `src/gnd`, or if the review finds a wrong allow that needs a redesign.

**Files:** `schema/orm-meta.schema.json` and its skill copy, `model/_trace.py`, `trace_rules.py`, `gate.py`, `report.schema.json`, `representation-format.md`, and the two how-to guides. Tools that refuse trace models keep refusing them.

## What we leave out

| Left out | Why |
|---|---|
| A duty that starts from an answer (`flown_then_transfer`) | None of the 12 calls needs it. The transfer does not name a reservation, and the request to cancel is said in conversation, not in a call. |
| `a15`, `a18` | A certificate names no flight or reservation, so any delayed flight would satisfy the rule |
| `covered_eligibility` (2 of the 12 calls) | Needs the cabin as booked and the customer's reason, which no tool returns |
| `seen_unflown_first` | `keyed_unflown` already blocks its labelled calls |
| Related reservations, lists, sums and counts (15 rules, 7 of the 12 calls) | Harder. They get their own plan if this one pays off. |

**Limits.** `a02` needs the host to supply the hours since booking, because no airline tool returns them. The labelled calls are few and were used to choose this work, so they show agreement, not accuracy. A live agent trial is separate and needs its own approval.

## Owner decisions, December 24, 2026

1. The scope is approved, including leaving out duties that start from an answer.
2. The next release waits until this work is merged, so that version 7 is published once.
3. The work may continue although the component admission check stops with `ambiguous_scope`. The check was **not passed**.

Merging each pull request needs its own approval.
