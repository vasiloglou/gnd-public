# Milestone 24 results for the readiness review

This is a readiness package, not a close. The plan keeps the milestone open until criterion C3 has evidence or the owner personally rules on it.

| Criterion | Evidence | Result |
|---|---|---|
| C2 · sourced hints, repeats, incomplete attempts | [phase 1 record](../../002-phase-1.md), `src/gnd/exp/repair_hints.py`, `src/gnd/exp/incomplete_attempt.py`, their tests | Met. Ranking, verdicts, report bytes and closed feedback are unchanged |
| C1 · trial fixed before any run | [phase 2 record](../../003-phase-2.md), `tools/repair_trial.json`, `tools/repair_trial.py`, `tests/test_repair_trial.py` | Met. Six development tasks, an empty evaluation pool, approved spend $0 |
| C3 · compare the three arms | none | **Not met. No trial was run and no benefit was measured** |
| Documentation | `docs/how-to/repair-agent-policy-failures.md`, `docs/reference/python-api.md` | Every command runs in a test. Strict build passes |

| Gate, on b6d2a5f9 | Exit | Output |
|---|---|---|
| Trial tests | 0 | 127 passed |
| Hint and session tests | 0 | 174 passed |
| Tutorial tests without the runtime groups | 0 | 108 passed |
| Structure guards | 0 | 276 and 140 passed |
| Development scaffold | 0 | 159 passed |
| Affected tests | 0 | 436 passed |
| `uv run ruff check` | 1 | 116 findings, as on main; none in files of this milestone |

The [dry run](dry-run.json) used a script instead of a model. It is not evidence.

## Known limits

- Codex reviewed each phase twice and asked for changes each time. No reviewer has read the last repairs of either phase, 7f7443b6 and 180983da.
- The component admission check was not passed (`ambiguous_scope`).
- With 153 tasks, 35% of them changing outcome, and a true gain of exactly 15 points, the trial calls the hints useful with a chance of 53%.

## Recommendation

Do not run the trial now, and keep the hints opt-in and experimental. The 153 independent tasks do not exist. The most the trial could cost at list prices of 2026-12-23 is $314.09 with Opus 5.6, $157.05 with Sonnet 5.6 or $7.86 with Haiku 5.5.

## Entries for the coordinating session

Milestone 24 did not edit these files. Each entry is ready to paste.

**`zensical.toml`**, in "How-to guides":

    { "Tell an agent which policy rule it broke" = "how-to/repair-agent-policy-failures.md" }

**Release note**, under `Unreleased:`:

```markdown
When an agent fails a policy check, you can now give it a repair hint: the rule it broke, the policy sentence behind that rule, and its remedy. You can also find a rule that keeps failing across attempts, and read a `gnd exp run` session that ended without success. See [Tell an agent which policy rule it broke](how-to/repair-agent-policy-failures.md).

These functions are experimental. Nobody has measured whether hints help an agent, and they change no verdict, ranking or session feedback. The idea of returning the failed check to the planner comes from [Soteria](https://arxiv.org/abs/2611.17880) (He, Desai, Malik and Gupta). The hints, the repeat count and the session reader are GND's own.
```

**Tutorial**, where a failed policy check is explained:

```markdown
To send the agent back with a reason, see [Tell an agent which policy rule it broke](how-to/repair-agent-policy-failures.md).
```

**`PROJECT.md`**: milestone 24 `trace-repair-feedback`: C1 and C2 met, C3 open. No trial was run and no benefit was measured.
