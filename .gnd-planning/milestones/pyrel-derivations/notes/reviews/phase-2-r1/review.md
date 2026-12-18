# Review: pyrel-derivations phase 2 (packet-only, static analysis)

No execution environment was supplied, so every outcome below is either (a) verified by reading the packet's file texts and hand-simulating the code, or (b) a predicted outcome for a legal discriminating input. Line numbers are computed from the packet's file texts and diff hunk anchors; treat them as ±1–2.

## Findings

### F1 — HIGH (blocker): broken test kills the mandated verification command and a required negative control
- **File/line:** `tests/test_pyrel_derivations.py:926–950` (`test_isolated_interpreter_without_pyrel_refuses`, added in diff).
- **Evidence:** After the `missing-runtime` assertions, the function builds `summed = {"body": rule["body"], ...}` (line ~938) and then uses `roles` (lines ~945–946) and `document` (line ~948). None of `rule`, `roles`, `document` are defined in this function or at module scope — they exist only inside `test_integer_arithmetic_overflow_refuses_before_launch` (lines ~851–875) and `_manual_plan`. This block is a mis-merged copy of that test's setup.
- **Predicted outcome:** `NameError: name 'rule' is not defined` at the `summed = {...}` line. The test fails deterministically, so `uv run pytest -q tests/test_pyrel_derivations.py ...` (phase-2-spec.md, Verification) cannot pass, and the sum-overflow refusal control required by C2.1 ("Exercise sum ... only under proved exact bounds") never executes. Note the first half (isolated interpreter → `missing-runtime`) does run and would pass; the sum-bound negative control is dead code.
- **Fix shape:** define `roles`/`rule`/`document` locally as in the overflow test.

### F2 — MEDIUM: measurement driver's error path raises `NameError` instead of reporting
- **File/line:** `tools/measure_pyrel_derivations.py:245–250` (`main`, `except Exception:` with no `as error` binding, then `type(error).__name__`).
- **Evidence:** `except Exception:` does not bind `error`; no `error` name exists in scope.
- **Discriminating input:** run `--scale small` on a machine without `tutorials/runtimes/.venv/bin/python`. `run()` raises `RuntimeError("missing pinned PyRel interpreter")`; the handler then raises `NameError` instead of printing the JSON `{"scale":..., "complete": false, "error": "RuntimeError", "result_saved": ...}` line and returning 1. Exit is still non-zero (traceback), so it is loud, but the promised structured failure record is never produced.

### F3 — LOW: `_recursive_edge` body-order asymmetry (branch fitted to the fixture's atom order)
- **File/line:** `src/gnd/derivation_backend_pyrel.py:102–110`.
- **Evidence:** Line 103 admits either body order (`sorted(...) == sorted((edge, head))`), but lines 107–109 unpack positionally and require the edge atom first (`left != (first, middle)`).
- **Legal discriminating input (predicted):** extension clause with body `[reach(origin=$m, destination=$z), edge(start=$a, end=$m)]`, head `{origin: $a, destination: $z}` — the same closure as the admitted fixture with atoms swapped. Code returns: refusal `unsupported-feature` (middle `$z` equals `last`). Should return: same admission as the edge-first form, or the `sorted` check should be tightened and the order requirement documented. Fail-closed; no wrong answer, hence low.

### F4 — LOW: `supports("recursive", ...)` over-admits shapes the compiler refuses
- **File/line:** `src/gnd/derivation_backend_pyrel.py:529–540`.
- **Evidence:** recursive support is only `len(normalized) == 2` plus no negate/where/aggregate.
- **Legal discriminating input (predicted):** two-clause source where both bodies have two atoms (nonlinear), or a ternary head, with no where/negate/aggregate — `supports` returns `True`; `compile_projection` then refuses `unsupported-feature` via `_recursive_edge` (lines 65–80). Admission signal and compile policy disagree; refusal is still explicit, so low (mirrors the phase-1 pattern where `supports` is shape-level only).

### F5 — LOW: spec case "reordered role names" has no test; for recursion it can only be a refusal
- **File/line:** `tests/test_pyrel_derivations.py` (added block, lines 626–957); `src/gnd/derivation_backend_pyrel.py:98–101`.
- **Evidence:** C2.1 requires "reordered role names". No added test reorders declared head roles against body roles. For recursion, a head declared `(destination, origin)` against edge `(start, end)` is refused by `arguments(direct...) != (first, last)` (predicted: `unsupported-feature`), which is defensible per the doc's "use the two declared role orders", but the case is then missing as an explicit refusal test. Non-recursive reordering is only covered indirectly by phase-1's inert-names test.

### F6 — LOW: C2.2 counts in the driver are asserted constants, not measurements
- **File/line:** `tools/measure_pyrel_derivations.py:156–161, 190–196, 216–220`.
- **Evidence:** `worker_launches`, `program_creations`, `data_stagings`, `engine_initializations`, `compute_invocations` are incremented by 1 per completed batch by fiat; `processes_per_completed_native_batch` and `transfer_copies_per_completed_native_batch` are literal `2`. A regression that launched two workers per batch would leave the report unchanged. The docs partially disclose this ("the driver does not infer their individual durations"), but "count launches, copies, program creation, data staging" is not actually instrumented.

### F7 — INFO: untested special branches in `_term_interval`
- **File/line:** `src/gnd/derivation_backend_pyrel.py:146–175`.
- Only `add` is exercised (overflow test). I hand-verified the rest: `sub` low/high = `a.low−b.high`/`a.high−b.low` (correct); `mul` endpoint products (correct); `neg` = `(−high, −low)` (correct); `abs` zero-crossing branch (correct); `abs`/`neg` at `SIGNED_MIN` correctly overflow into `unsupported-feature`. Correct but regression-unprotected.

### F8 — INFO: first-vs-later launch comparison is not like-for-like
- `first_native_launch` is a single-head call inside one shared preparation (lines 130–162), while `later_fresh_launch_seconds` are 20-head batches with fresh preparation (lines 174–201). Recorded, partially disclosed, but the numbers are not directly comparable. Also `ALLOWED_REFUSALS` excludes `timeout`, so one deadline miss aborts the whole coverage sweep after recording a single miss (line 146–148).

## Spec-case coverage (C2.1/C2.2/C2.3) — what the tests actually cover
- **Covered (statically confirmed):** join/union/negation/filter/count/sum/min/max with hand literals + Python parity + native (`test_native_mandatory_nonrecursive_fragment`, populated and empty-typed); four-edge four-hop and cycle closure with correct hand answers (I verified the cycle closure {a:bcde, b/c/d/e:cde} against edges a→b→c→d→e, e→c); empty recursive relation; integer endpoints −2⁶³ and 2⁶³−1; add-overflow refusal; nonlinear/negative recursion refusal; domain/computed-operand/membership/float refusals; worker distinct-cell counting (100001 duplicates → 1 row, `MAX_CELLS` not tripped); isolation (no relationalai in test env, `missing-runtime` from bare interpreter); wire-fault table, reaping, digest-in-byte-limit from phase 1 unchanged.
- **Untested cases found:** sum-overflow negative control (dead — F1); `sub`/`mul`/`neg`/`abs` proof branches (F7); recursion with Integer endpoints (admitted by code — `head_roles[0][1] == head_roles[1] == "Integer"` passes — never run natively); swapped atom order (F3); reordered head roles (F5); count with a string operand bound nowhere (`of: "$unbound"` passes the proof since `fn == "count"`; runtime behavior depends on shared lowering, which is not in the packet).
- **Hand-verified bound math:** recursion charge `|domain|²·max(1,|edges|)` (cycle fixture: 25·5=125 ≤ 100000; >316 distinct nodes → `resource-limit`); sum bound `(min(0, low·product), max(0, high·product))` is conservative; empty Integer base range `(0,0)` is vacuously sound; the broken control's intended case (values 2⁶³−1 and 1, product 2) would refuse `unsupported-feature` as the test expects.

## Standing check (example-fitted code) — matchers tried
- `_recursive_edge` sorted-vs-positional body matcher: tried swapped-atom-order closure → refused (F3).
- `supports` recursive shape matcher: tried nonlinear two-clause rule → True then compile refusal (F4); tried 3-clause union+recursion → `supports` False.
- Head-role order matcher (`arguments(...) != (first, last)`): tried `(destination, origin)` head → refused (F5).
- `_term_interval` fn dispatch: tried `div` in an Integer head → refused by proof; in a String head → not checked by the proof, relies on `pyrel_rules._clause_lines` rejecting it (the "rounding" control depends on lowering I cannot see — see limits).
- Aggregate operand matcher (`isinstance(of, str)` + count exemption): tried `of: "$unbound"` → proof passes; lowering behavior unverifiable.
- Worker dedup: tried 100001 identical rows → single row (existing test; simulated).
- No regex/string-splitting over rendered output was found in the changed code; generated code is built line-by-line and `ast.parse`d, not pattern-matched.

## What I verified
- Gate ledger hash for `phase-2-spec.md` (`5cce851d…`) matches the packet file's sha256.
- Successor chain: the new `pyrel/phase-2/dynamic-query-successor.json` declares predecessor `pyrel/phase-1/...` with sha `f7e30f25…`, and `DYNAMIC_SUCCESSORS` appends it immediately after that path — chain ordering is consistent.
- Docs policy table rows each map to a concrete code check (domain refusal, computed-operand refusal, count-only-without-domain, sum/min/max interval proofs, binary closure admission, 100k/8MiB/1MiB/5s/1s limits).
- Component inventory line claims are consistent with my hand counts within ±2 (e.g., worker `main()` 126, adapter `supports` 529).

## What I could not check
- Anything requiring execution: both mandated pytest commands, the native lane, Ruff baseline, issue 171 guards, strict component index against main/base, staged checks, GLM review.
- `tools/measure_prepared_derivations.py` (frozen generator): 200 heads / 20 timed / 73 types, `SCALES` repeats (5/3), `expected_answers`, `MIX["recursive"]`, and the hardcoded `recursive_chain_depth` of 5.
- `gnd.export.pyrel_rules` semantics: `normalize_derivation_clauses`, `_clause_lines` treatment of `div`/dict head terms and of aggregate `over` grouping (the literal hand answers `tally=(g,2)`, `total=(g,23)` assume a grouping semantics I cannot confirm from the packet; the native tests' Python-parity assertion would catch a mismatch only if the tests run).
- `expected.json` content/hash, the phase-1 successor file's actual bytes, and the successor delta counts (12413/10027).
- Whether any of these tests were ever run green — F1's `NameError` is deterministic, so the packet as supplied cannot pass its own verification command.

VERDICT: CHANGES_REQUESTED