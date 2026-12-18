# Round eight findings

**Keep the milestone open.** Two of six reviewers returned valid reviews. Both requested revision. The [manifest](run-manifest.json) and [scope](scope.md) identify the evidence and exclusions. Claude reported a weekly usage limit. Gemini timed out via agy at the seat deadline. Kimi ended the prompt with an error. GLM returned no valid JSON object. The independent phase approval counts separately. No votes were carried forward.

## Blocking evidence gaps

- [Codex](responses/codex.json) raised close-fit-population. The original packet lacked the explicit reason breakdown and ordered list of timed heads. The [post-review audit](workload-audit.md) binds both original ledgers, verifies 200 complete answers at both scales with zero refusals, and lists the same 20 predeclared supported heads in order. This supplement has not been reviewed.
- Codex raised close-memory-peak and [Qwen](responses/qwen.json) raised peak-memory-reported-as-sampled-rss-proxy. Confirmed. The driver high-water mark and sampled aggregate RSS answer different questions. A fresh probe confirmed the worker setting. The process-tree peak remains open and requires separate measurement before making that claim.

## Additional findings

- Qwen raised paired-timings-overlapped-concurrent-tests. Confirmed. The audit gives the actual paired times. The slowest large warm DuckDB evaluation took 0.040912 s versus 0.592358 s for the fastest Python evaluation. The small selection favored Python. Timing under isolated load remains untested. Limit any comparison to the recorded workload and environment.
- Qwen raised lint-requirement-exception-outside-packet. Confirmed. The audit gives the decision digest and verified baseline. The permitted exception covers identical output only.

The application remains private. The milestone owner retains the memory and review gates. The next decision requires four valid reviews in one newly authorized run. Keep #443 open for integration.
