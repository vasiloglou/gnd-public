# Plan review round 1 · no panel result

One light run at high effort over the plan at commit `79068cea`, plan SHA-256 `2242106d839c5d23a9ce6f556f3bbea7524d20b49a32251c749ca7b969328c15`. The command exited 16. Two of six seats returned valid responses and three are required, so there is no panel opinion and nothing was finalized. The reviewed file did not change during the run.

| Seat | Status | Cause |
|---|---|---|
| codex | success, approve | No concerns |
| qwen | success, revise | One completeness concern, below |
| claude | nonzero at the capability probe | Process-cleanup race in `gnd.process`, below. The seat was never asked to review |
| glm | nonzero at the capability probe | The same race. It uses the same executable |
| gemini | nonzero | The vendor says this client is no longer supported for the account type |
| kimi | malformed | The reply put text before an approval, which the parser refuses. Not counted |

| Seat | Id | Class | Reproduced | Action | Disposition | Notes |
|---|---|---|---|---|---|---|
| qwen | close-c1-command-omits-proof-marker | completeness | no | reject | rejected | The reviewed `dvt-close` line already reads `uv run pytest -q -m proof tests/test_decision_proof.py --tb=short` |

## Why the Claude and GLM seats failed

`_group_exists` in `src/gnd/process.py` returns true when `os.killpg(pid, 0)` raises `PermissionError`. On this Mac an exited process group answers that way for a few milliseconds; one measurement was 6.6 ms. The harness then reports a finished `claude --help`, exit 0 with full output, as forcibly terminated.

Repeated with the harness's own `run_bounded_process`, two at a time, 30 runs each. These calls use no model.

| Executable | Clean exits |
|---|---|
| `claude` 2.1.355, first on PATH | 0 of 30. A second batch stopped on an uncaught `PermissionError` |
| `claude` 2.1.348, Homebrew | 17 of 30 |
| `qwen` | 30 of 30 |
| `kimi` | 30 of 30 |

The raw run directory stays outside Git because it holds reviewer transcripts. The manifest and both valid responses are kept beside this file.
