**Method:** Static review only; no commands or tests executed. All "predicted" results are from reading code; recorded outcomes come from verification.json.

## Findings

1. **Low (residual)** — `src/gnd/derivation_backend_process.py:~137–160`. After `process.join(0)` reaps the leader, `killpg(group, …)` targets a leaderless pgid. If the group empties and the pgid is recycled before signaling, an unrelated group could be signaled. Input: none constructible statically (timing race); predicted harmless ms-window; not in results.md's caveats.
2. **Low (residual)** — same file `:~155–163`. Group SIGKILL is unconfirmed before `private.cleanup()`; a dying descendant could touch the parent directory during removal. Test polls afterward; runtime does not. Cleanup exceptions masking the original refusal is pre-existing, unchanged.
3. **Info (evidence)** — results.md F1's Darwin 10/10 exit-7 probe has no transcript in verification.json. Reading `_receive` (EOF→execution-failure) plus reap-first and `PermissionError` catch (`:137–146`) supports the claim; the Darwin run itself is unverified.
4. **Info** — F3's 100,017-row negation probe is uncommitted; committed equality/one-over tests hit the same `prepare_bundle` branch (`derivation_backend_souffle.py:~260–266`). Acceptable.
5. **Info (matcher)** — `supports_runtime_version` (`export/souffle_runtime.py:36–46`). Tried: `"Version: 2.5 \n"` accepted (fixes F5, both callers); `"Version: 2.50"`, `"version: 2.5"`, `"Version: 2.5 (build x)"` rejected. Flat-token grammar, shared helper; real 2.5 output acceptance rests on the 15 recorded native passes, not my execution. Not a fitted-matcher defect.

## Verified by reading

- **Refusal order:** `_clause_supported` preflight (`derivation_backend_souffle.py:78–98, 253–258`) precedes byte/row/cell resource checks and `_work_bound`; membership, expression terms, explicit-domain counts → unsupported-feature before resource-limit; stale model bytes → malformed-result via `project()`.
- **Aggregate bounds:** SCC-internal aggregate refused (`:146–149`); helper charged n²+2n (`:211–220`; 315→99,855 passes, 316→100,488 refuses); count-value widths added to Integer/Number domains (`:180`); distinct-row and scan bounds separated.
- **Projection:** closure over parents, value/measure types and children; excluded objectifier, crossing and excluded guarded constraints refuse fail-closed (`derivation_backend_souffle_projection.py:45–61, 150–190`); instances pruned to retained objects; `reference_populations` refused.
- **Deadline/cleanup:** request deadline checks unchanged; cleanup bounded by `cleanup_end`; 5s+1s preserved; early exit yields execution-failure with group_ready gating killpg; partial frame → execution-failure or timeout.
- **Admission:** shared fingerprint with O_NOFOLLOW, setuid/sgid refusal, post-version and post-run identity rechecks; driver catches `SubprocessError`.

## Could not check

`named_elements` object-type vocabulary completeness; component-doc line numbers; cumulative `count_value_width` clamp saturation beyond 100k (no legal under-bounding input found by reading); benchmark ledgers (separate panel); Ruff-exception and inventory counts (taken from verification.json).

VERDICT: APPROVE