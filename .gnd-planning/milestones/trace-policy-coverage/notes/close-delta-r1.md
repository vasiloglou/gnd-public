# Milestone 19 close: what changed against the plan, and what remains

## Differences from the plan

- Section 5 (documentation) and the 24-to-29 rule map were added by a delegated plan delta. No panel read that delta.
- The clause table has no status or provenance column, because it was frozen first. `policy-map.md` states both for the whole table. "Unsupported" there means no printed formula covers the clause. It does not mean GND cannot check it.
- Four policy rules beyond the printed formulas were added, then a fifth, so that the frozen labels could be compared exactly.
- Codex reviewed phase 2 twice and found 13 problems. All were repaired with cases. **The last five repairs have no independent reader yet; this panel is the first.** They are:
  1. A10, A11 and A09 stay `unchecked` when payment methods are declared incomplete (`helper` branch that names `profile` and `method`).
  2. Only flight number and date identify a leg.
  3. Unflown evidence must concern the latest flights (`seen_unflown_first`).
  4. The packaged example refuses a cancellation after a later "no" (`never_cancel_after_no`).
  5. Both cabin readings of H02 must be present in the cases.

## Residuals

| Item | Next owner |
|---|---|
| Original or current cabin after an upgrade | repository owner |
| One call's result cannot be marked unknown | milestone 21 |
| A compliant history exits 4 when a computed helper is used; helpers treat what they read as complete | milestone 21 |
| 36 policy clauses with no printed formula were not tried | none planned; listed in the guide |
| Navigation entry for the guide and the roadmap entry in PROJECT.md | coordinating session |

## Not claimed

No proof that a rule equals its formula, no live agent, no blocking of calls, no Retail or Toolathlon replay, no accuracy figure.
