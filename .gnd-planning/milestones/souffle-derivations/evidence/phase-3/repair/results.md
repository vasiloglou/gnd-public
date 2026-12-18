# Soufflé repair candidate

Both scales produced 129 matches, 69 unsupported features and two resource refusals over 200 questions. No answer mismatched. Twelve of the 20 fixed questions could run on both engines. Each repetition sums 12 separate calls on prepared snapshots. No timed request was refused.

| Asserted rows | Repetitions | Median summed Soufflé time (s) | Median summed Python time (s) |
|---:|---:|---:|---:|
| 6,200 | 5 | 7.211 | 0.080 |
| 620,000 | 3 | 26.967 | 0.114 |

These are totals for 12 calls. The five-second deadline applies to each individual request. The current invocation strategy showed no speed advantage.

## Changes against the fifth review

- F1. The swapped-count projection previously allowed an oversized join while an unrelated recursive domain was rejected. Each aggregate clause now has its own contribution to the head bound. Independent recursion retains its own domain. Both regressions pass.
- F2. The parent owns the request directory and supervises the process group. The native invocation uses the remaining request deadline. Controls cover a hung child, a partial response frame, the 4,999 and 5,000 ms boundary and cleanup. The persistent DuckDB session is outside this change.
- F3, F7 and F8. The full driver checks identity before and after execution and records native launch observations when available. The executable SHA-256 is `0933066a5a05c5260c154e88c629ccb3f9c7b42737f786b99f73d528b7ba810c`. Startup durations, child counts and memory high-water marks have distinct scopes. Missing observations are unknown. Child high-water marks do not establish a simultaneous tree peak.
- F4 and F5. Tests retain a selected constraint, exclude unrelated constraints and reject an unproved crossing. An intermediate revision accepted a malformed local guard. The final regression also checks changed bindings, changed filters, changed asserted rows and re-preparation of a legal edit.
- F6. Native controls cover signed endpoints, one beyond each bound and three proofs over two distinct keys.
- F9 through F11. The default, native and additional selections exercise the adapter, shared process, exporter, public consumers, layer and query checks. See the exact test commands and hashes below. The earlier alias-free YAML fixture remains covered by the direct projection test. An interim benchmark used an earlier projection module. Its final comparison to the working copy detected that edit, so only fresh runs with matching source hashes are reported here.

The capability matches with recovery verification, application execution and semantic projections were considered. Those routines operate on recovery artifacts, application commands and semantic rows respectively. They cannot supply source-bound bundle admission, typed native decoding or closure validation. The adapter continues to use the existing Soufflé exporter and verifier.

## Verification and remaining decisions

The [verification record](verification.json) binds the candidate `4bf128526a5c4397f5cd3798575b695f5df080f5`, the focused tests before and after each edit, and the final checks. The labels red and green identify test stages. The actual outcomes include intermediate failures. The owner approved three measured work turns and one qualification. All four completed. The supervisor regenerated the component and RF6 inventories, including exact occurrence counts. The prior inventory and query ceilings remain in force.

The [small](small.json) and [large](large.json) ledgers use the fixed 200-question generator on beast-3. Other jobs ran concurrently, so timing comparisons apply to these runs only. The launcher checked all tracked src and tools files before the runs and after each scale and compared them with the local source. The ledgers use $RUN and $RUNTIME for private directory prefixes when present. The verification record retains the raw and normalized digests. The scale commands use the isolated project interpreter with the candidate source first on the import path.

The [repair gate](../../../notes/phase-3-gate.md) permits the byte-identical pre-existing Ruff output only. The 116 findings reproduced with SHA-256 `a228167ee9ccf48cec0950601c129798304cac8a7ae8c4872c0eab0feacdea6f`. The strict component checks passed. The optional project rules check exited 2 because dev/components/rules.json is absent. It did not run. Manual staged checks passed for the candidate.

The [fifth panel](../../../notes/reviews/close-r5/FINDINGS.md) reviewed earlier code. Independent review of this diff and four valid reviews of the updated close evidence remain pending. This note records a local candidate only. Backend admission, integration and closure of #443 remain outside this decision.
