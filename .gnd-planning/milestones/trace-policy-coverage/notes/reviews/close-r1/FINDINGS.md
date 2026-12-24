# Close panel, round 1

Light panel, `high` effort, bound per run for Claude and Codex only. Three valid responses: Codex approves, Claude and Qwen ask for changes. Gemini and Kimi exited nonzero, GLM timed out. The owner's bar is three.

| Reviewer / concern | Class | Disposition |
|---|---|---|
| claude / eligibility-uses-replaced-flights | blocking | fixed: `covered_eligibility` judges the latest lookup and the latest flights. Cases policy_ground_from_replaced_flights, policy_ground_from_current_flights, policy_ground_replaced_without_lookup, policy_downgraded |
| claude / helper-advice-false-pass | blocking | fixed: the guide now gives both directions; guard rule `payments_known`; case a09_payments_incomplete. The false pass goes to milestone 21 |
| claude / old-no-blocks-replaced-flights | hardening | fixed by stating the reading: any earlier "no" blocks. Case policy_flown_then_replaced. Listed as an owner question |
| claude / check-reservation-not-in-call | hardening | fixed: stated in the guide. Checked in the pinned source: `check_no_flown(flights)` takes no reservation |
| claude / untested-clause-list-incomplete | completeness | fixed now because the page is public: the groups were rebuilt from all 36 clause rows |
| qwen / c1-anomaly-detection-undocumented | completeness | answered in the close record: `test_inventory_and_duplicate_substitutions` does this |

No reviewer has read these repairs.
