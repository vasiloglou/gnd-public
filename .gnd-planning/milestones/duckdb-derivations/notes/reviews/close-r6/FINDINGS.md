# DuckDB close candidate remains blocked

One valid individual review reported a blocking concern. The previous phase review had treated this case as a possible coverage extension. The plan requires a large input with one surviving binding to remain eligible. The confirmed refusal prevents a broad eligibility claim. Keep the issue open and preserve the candidate work cap.

| Finding | Evidence | Disposition |
|---|---|---|
| F1 · [Codex](responses/codex.json) · selective Decimal filtering | With 100,001 pairs (i, 100000), i from zero through 100000, equality between the two columns selects exactly (100000, 100000). The Integer control returned it. The same canonical Decimal input gave resource-limit. The exact term path counts 100,001 candidates before filtering. | Reproduced, blocking. The DuckDB maintainer should apply proved exact comparisons before counting surviving bindings, preserve refusal on genuinely excessive work and compare both sides of the boundary to Python. Check other typed term paths and preserve overflow and refusal precedence. |
| [Qwen](responses/qwen.json) | Approved with no concerns. | Retained separately. |

No other review round contributes votes. The four-response gate and F1 remain outstanding. Qualification, release, branch publication and merge are pending.
