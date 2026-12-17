# Round six findings

**Phase 3 and closure remain blocked.** Four valid reviews in the same panel meet the minimum. The [finalized report](PANEL-REVIEW.md) accounts for all 16 concerns in the [synthesis](synthesis.json). Qwen's two citations did not resolve automatically. Both concerns were reproduced locally and the other three reviewers cited the same problems. The [independent review](../phase-3-r1/FINDINGS.md) remains separate. None of these findings grants implementation or release authority.

| Fix | Reviewers | Finding and disposition |
|---|---|---|
| F1 | Codex, Qwen, Gemini, GLM | Blocking, reproduced on Darwin. Worker exit before its first frame raised PermissionError in ten of ten runs. Reap and preserve the original failure. Check live descendants as well as dead leaders. |
| F2 | Gemini | Blocking investigation. Confirm the legality of same-component aggregate recursion before assuming the claimed 200,000-pair counterexample. Verify the distinct-row and helper-scan bounds separately. A repeated scan cannot be inferred from an emitted clause alone. |
| F3 | Gemini | Blocking investigation. Test a projected one-atom input over 10 MiB, too many cells and a negated relation over the row cap with small positive work. Check the refusal code before rendering. |
| F4 | Gemini | Blocking investigation. Projection currently copies the population and retains unselected instances. Check inherited and objectified references and crossing guards against a legal source before narrowing it. |
| F5 | Codex, Qwen, Gemini, GLM | Hardening, reproduced. A version line with trailing space was accepted by the bridge and rejected by the driver. Share the identity policy. |
| F6 | Gemini | Hardening, investigate. Primitive checks precede work but follow projection. Check unsupported syntax combined with excessive work and confirm shared refusal precedence. |
| F7 | Gemini | Confirmed limited scope. The 129 fitting cases consumed 5 to 72 projected input rows per case on each scale. All 30 explicit-domain aggregate questions refused. The large snapshot contains 620,000 asserted rows. Those rows were never all passed to a single native program. The timing includes setup and projection. No causal attribution or speedup follows. |
| F8 | GLM | Phase base f100d0901fcf24beb680312583b2f56c189df034 and application 4bf128526a5c4397f5cd3798575b695f5df080f5 both ran uv run ruff check with exit 1. The byte comparison passed with digest a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f. Only this identical exception is authorized. |
| F9 | GLM | The results describe a candidate before the independent review. Two open independent findings prevent phase completion. Keep both visible in subsequent results. |
| F10 | GLM | Open evidence limitation. Direct child cumulative RSS and startup observations cannot prove a simultaneous process-tree peak or total process count. Revisit attribution or retain explicit omissions. |

The backend maintainer owns the next repair and the separate qualification decision. Keep #443 open. No shared registration, push or merge.
