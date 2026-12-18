# Round eleven · final review dispositions

Five valid opinions in the single [review manifest](scope.md) satisfy the project threshold. Codex, Qwen, Gemini and Kimi approved. GLM requested one completeness clarification. Claude did not contribute a valid opinion. See [the finalized report](PANEL-REVIEW.md). All reviewed artifact digests remained unchanged.

## SF-C2-execution-counts · GLM · resolved

The [execution-count ledger](execution-counts.json) binds the committed raw [small](../../../evidence/phase-7/repair/small.json) and [large](../../../evidence/phase-7/repair/large.json) reports and the [native test output](../../../evidence/phase-7/native.txt). Both runs selected and accounted for all 200 cases. The driver completed 129 private native executions and compared each with hand-labelled expected answers. Each of those cases also completed through the prepared backend API and was compared to the expected and independent Python results. All 71 ineligible cases had matching private and prepared refusal classifications. There were zero mismatches and zero omitted cases. No required native test was skipped.

| Scale | Selected cases | Private native successes | Public prepared successes | Safe refusals | Omitted cases | Mismatches | Timed refusals | Successful timed samples per arm |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| small | 200 | 129 | 129 | 71 | 0 | 0 | 0 | 60 |
| large | 200 | 129 | 129 | 71 | 0 | 0 | 0 | 36 |

The twelve supported timing questions completed five paired repetitions on small and three on large. The eight excluded timing heads are explicitly named in the reviewed results, and remain in the full-case denominator. The separately selected native oracle ran all 15 required tests, with 90 default-lane tests intentionally deselected. Its benchmark test also completed. These are exact observations from the same measured application, summarized after review. No source or reviewed artifact changed.

## Ruling boundary

The round-ten range, type and role defects have been repaired and independently reviewed. Process counts and memory values are observed samples, not a complete process census or an enforced aggregate memory ceiling. Preserve all resource and supported-fragment limits. Keep the adapter private pending shared integration and registration under #443. Unsupported translations stop the affected task and use the documented coding-assistant handoff. No release or remote action follows from this local ruling.
