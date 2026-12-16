# One phase · GND CI performance

## 1. Status
Owner-decided (2026-12-15) under the recorded auto delegation.

## 2. Provenance
[Plan ruling](../001-plan-gate.md) binds r2 §§0–10. Full panel review covered 94ab57b80fe3420cac6d7dd26b3d3a208f2c5d3f2c5e0b0fd82bd5cf902d77d4 only. Neither r2 nor this spec carries a fresh opinion. No earlier phase.

## 3. Obligations

| Owner | Source | Discharge |
|---|---|---|
| G1 | §§1–4,6,9,10 | §6 capture and validation, §8 independent replay (r1) |
| G2 | §§0,2,4,6,9 | §6 membership and outcome checks, §8 early demonstration (r1) |
| G3 | §§3–5,7–9 | §6 integration and §8 acceptance checks (o) |

## 4. Standing rules

- Totality belongs to the function. Bound reads and reject bad types, JSON depth, oversized or nonfinite numbers and incomplete timings before replacing a file.
- An input cap bounds the document. Use one pass through phase rows and sort module weights. Guard against per-module rescans on large inputs.
- Validation order is part of the design. §6 defines refresh ordering and negative cases in §8 protect it.
- A policy governing N element kinds uses one walk. Treat setup, call and teardown in one outcome model.
- Normative prose has exactly one home. CONTRIBUTING.md owns refresh instructions.
- Resolve contested representation questions by measurement. Use measured module totals once and compare on an independent run. No census substitutes for pytest outcomes.

## 5. Goal

Exit 0 on checks. Preserve exact selection and phase outcomes. Require lower replay peak and hosted maximum elapsed Linux job ≤90% of the fixed baseline including collection and setup.

## 6. Design

| Capability | Index searches and git grep | Choice |
|---|---|---|
| Scheduling | shard, timing, module_shards | Adapt scripts/ci_shards.py |
| Capture and replay | timing, shard, pytest_collection_modifyitems | Extend the same plugin. Experiment reporting has a different workload. |
| Contract | shard, timing, ci_shards | Extend tests/test_pull_request_policy.py and development.yml |

In scripts/ci_shards.py (150–320 lines) retain module_shards(counts, slow_seconds) as the baseline. Extend it with optional selection-aware timing. Record revision, run, shard, full post-filter membership and actual phase rows with node IDs, outcome, xfail status and duration. Validate identity and shape, exact coverage of one unsharded run or four shards, then valid phases and finite nonnegative costs before summing. Refresh by atomic replacement only on a complete default selection. Bind each measured module total to its matching node multiset. Fall back to 0.2 seconds per item on misses. Use longest first, path then lower runner, preserving order after normal filtering. Retain the original weights until the independent replay qualifies.

Use the existing push-only Linux step and pinned upload action to retain phase reports (8–20 lines). Document replay, refresh and reproduction in CONTRIBUTING.md (15–40 lines). Compare both assignments using the same independent trace. Keep all existing acceptance commands and dependencies.

## 7. Decisions

| Decision | Ruling under delegation · 2026-12-15 |
|---|---|
| D1 | Reusing top-20 data as complete weights would double count or omit costs. Retain legacy scheduling while collecting complete traces. |
| D2 | A lower replay peak permits a candidate only. Confirm job elapsed time on main before claiming a gain. |
| D3 | Missing or mismatched evidence fails the comparison. Never skip a lane to meet the target. |

## 8. Tests

- G2 first two hours. Run the plan's shard command. Use measured imbalance, more modules than workers and an unseen module. Require repeatable lower peak and zero self-gain. Exercise actual pytest selection after filters and compare unsharded membership to all four shard collections, including multiplicity. Compare focused executions by node and phase. Reject duplicate substitution and swapped outcomes.
- G1 run the timing command. Exercise single and combined traces, changed selection at equal count, missing, repeated, unexpected, negative, nonfinite, invalid and oversize inputs. Keep previous bytes after failure. Verify measured cost is counted once.
- G3 run the policy suite and affected command, structural guards from project.md, full ruff check and strict changed index. Assert PR commands, Linux and macOS selections, candidate identity, both wheel lanes on each OS and phase2 conjunction. Require exit 0 on positives and refusal on negative controls. Full default execution runs on main (o).

## 9. Out of scope

No fixtures, assertions, filters, product semantics, additional runners, cached verdicts or historical golden replay changes.

## 10. Size

dvt-estimate {"source":[160,365],"tests":[115,320],"fixtures":[0,0],"generated":[0,0]}

## 11. Approval instrument

Use [the delegated byte-bound ruling](phase-1-gate.md), private measured entry and completion, test first, independent Gemini phase review, refactoring review and manual checks. Close separately after evidence, question sweep and Full review.
