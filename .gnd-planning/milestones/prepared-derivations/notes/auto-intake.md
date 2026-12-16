# Prepared derivations · execution scope

## December 15, 2026 · fresh intake

The owner invoked `/dvtm:process-milestone prepared-derivations auto=true` and separately selected “Approve these reviews once for prepared-derivations” and “Approve this controller once for this milestone” in the same conversation. Ordinary one-time intake applies. No external signed-grant host is connected. Verify these instructions before reuse. This note grants no authority.

- Scope covers delegated decisions for this plan, its four phases in order and its close on `codex/prepared-derivations`. Base is `b6e27ecb196ba81c736c9bd147e566d544991f79`. Use local commits.
- Run one maintained GND full panel for the plan and one for close. Each has six seats (Claude, Codex, Qwen via OpenRouter, Gemini, Kimi and GLM via Z.AI), at most 600 seconds per seat and 900 seconds overall. Require four valid reviews. Use the trusted launcher for its two provider credentials. One independent Claude diff review per phase has a 600 second limit. Send only the relevant repository material. No retries or extra reviews.
- Use the approved private Codex CLI 0.177.4 controller with gpt-6-sol on the existing ChatGPT account. One qualification and at most eight work turns, each up to one hour, in the attached milestone worktree. Keep matching usage observations and run metadata outside Git. No settings changes. Require actual entry and completion evidence for each implementation.
- No push, PR, merge, publication, certification, broad historical suite, maintenance, other models or successor work. The project uses the ordinary phase record protocol.

## Initial readiness

| Phase | Depends on | Evidence and next step |
|---|---|---|
| 1 | Plan review and ruling | Draft exists. Prepare the byte-bound corpus and separate spec decision after the plan gate. |
| 2 | C1 | No record. Verify one private load and base preparation across repeated calls. |
| 3 | C2 | No record. Verify pruning and result parity across dispatch modes. |
| 4 | C3 | No record. Freeze workload and host before comparing equivalent answers and elapsed times. |

The project inventory lacks source scope and exclusions. Admission is advisory. Verify all component assignments against source.

## December 15, 2026 · phase 1 entry pending

[001](../001-plan-gate.md) records the delegated plan decision. The controller qualification observed one usage event and completed with entry and stop. All eight work turns remain unused. The plan review allowance is spent. The four phase reviews and close allowance are untouched.

The installed dvtm 0.2.45 commit-checks inspector ran `install.py --phase-readiness --root . --target origin/main` at 748d8ad1 and exited 1. The private JSON has SHA-256 `f17344fe8d7ec612c8c7dc931b9087b9125cc8823cdbc4864a1a3cae13a0aff7`. Omitting machine paths, it reports

```json
{"hook":{"state":"missing","detail":"not installed in this clone"},"checks":{"index":{"configured":true,"installed":true},"project_rules":{"configured":false,"installed":true}},"reachability":{"state":"not_enabled","source":null}}
```

Phase entry requires a passing installation recheck or an explicit owner exception for the phase. The installer writes repository files and changes the clone's shared Git hooks path. Manual staged checks work but do not grant an exception. Keep implementation pending. On resumption verify the current owner selection, rerun readiness, retain each phase's original result and record any exception at its spec gate. Preserve the plan review and private qualification. The phase 1 corpus, spec approval and implementation remain pending.

### Baseline for the first phase

- `uv run python scripts/test_affected.py` exited 0 with `153 passed in 1.79s`. The strict component check against origin/main exited 0 with no fixes or warnings.
- The focused existing loader, RF7, extension and API consumers ran in a locked development environment on beast-3 against b6e27ecb source. `uv run pytest -q tests/test_population_load.py tests/test_rf7_input_policy.py tests/test_rf7_consumers.py tests/test_checked_extensions.py tests/test_incremental_extensions.py tests/test_public_api.py tests/test_ossie_relational.py tests/test_rf7_review_regressions.py --tb=short` exited 0 with `312 passed in 48.11s`. These tests predate C1.
- `uv run ruff check` exited 1 with `Found 116 errors.` on the execution checkout and an independent clean detached worktree at 748d8ad1bc248daea6fa24cc86d572d2274baba0. Output matched byte for byte, SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The same output appeared on beast-3. The errors occur in the shipped workflow copies, scripts/python_reach.py and tools/check_skill_upgrade.py. Recheck at the actual phase base and candidate. No lint waiver applies.

## December 15, 2026 · hook exceptions

The owner replied “approve” to the explicit request for the four phase-specific exceptions with manual staged checks. This applies separately to phase-1, phase-2, phase-3 and phase-4 of prepared-derivations. Run the installed commit-checks check.py --staged before every subsequent commit. Retain each inspection result. Keep shared Git settings unchanged. All earlier review and measurement limits stand.

## December 15, 2026 · independent reviewer amendment

The owner selected “Use Kimi k3.1-pro for each phase” after Claude reported a usage limit. Replace the four Claude diff reviews with one Kimi k3.1-pro review per phase through the installed helper. Keep the same 600-second ceiling and no retries. Use relevant repository files and the actual diff. The plan and close selections are unchanged. This supersedes the reviewer named at phase 1 intake and in its ruling. No phase review has run yet.

## December 15, 2026 · identical Ruff baseline

The owner answered “Allow only the identical Ruff baseline for this milestone” to the question about recording the same 116 findings for phases 1–4 and close. Preserve the nonzero exit. Check each phase base and candidate against the reference output SHA-256 a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. This decision covers no new findings and changes no lint rules.
