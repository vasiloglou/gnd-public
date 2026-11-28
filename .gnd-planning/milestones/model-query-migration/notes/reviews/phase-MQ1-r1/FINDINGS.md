# MQ1 independent review dispositions

The [Claude Code opinion](../../MQ1-Claude-review.md) verified all six inputs at 1ebe09b7 and requested changes. Its two ordinary probes exposed gaps in the controls.

| Finding | Observation and repair |
|---|---|
| F1 | A list-only selector passed the original role fixtures. The repaired pins require nonempty tuple, mapping, string and integer values to pass through by identity. Null, zero and empty containers receive a fresh list. |
| F2 | The original duplicate-ID tags were already in canonical content order. Reversing them discriminates stable ID sorting from content sorting. The test also checks live object identity and observes an in-place ID change. |

The direct process exited 0. The managed helper produced the brief. The repaired tests have no second independent phase opinion.
