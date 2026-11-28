All 22 file hashes match the brief. HEAD is now `d003c307`, and the only untracked file is the review note. C1 holds: completed searches exit 0 with unchanged JSON, and partial searches exit 19, including on the cumulative journal path. I found two low-severity issues.

## 1. Findings

**F1 (low, performance): `src/gnd/discover/service.py:688`**
- **What's wrong:** `json.dump(report, sys.stdout, …)` replaced `print(json.dumps(…))`. In CPython, `json.dump` always uses the pure-Python encoder, because the C encoder only runs for `dumps`. The bytes come out the same, but writing them is slower.
- **Consequence:** the new default limits (20,000,000 items, 1,000,000 pairs) make very large reports likely, so writing a large report takes several times longer.
- **Reproduce:** I built a synthetic report shaped like the real one (100,000 groups, 108 MB, non-ASCII names). `json.dumps` took 0.43 s and `json.dump` took 1.63 s, with identical output.
- **Fix:** write `json.dumps(...) + "\n"` in one call. That also restores all-or-nothing output if the write fails, instead of truncated JSON on stdout.

**F2 (low, usability): `src/gnd/evolve/consolidation.py:442` and `src/gnd/evolve/candidates.py:249`**
- **What's wrong:** when the decision driver runs out of budget across past decisions, it returns `{"reason": "items-limit", "work": {"items": 0, "pairs": 0}}`. The warning then says "This scan used 0 items and 0 pairs… Increase the limiting budget." The work already charged to completed decisions (`spent`, computed in `_step_locked`) and the remaining budget appear in neither stdout nor stderr.
- **Consequence:** the output names the limit to raise but gives no number to raise it to. The user has to read `.gnd-consolidation/…/decisions.json` or keep guessing. The new test `test_cumulative_search_limit_exit_and_retry` asserts exactly this "used 0 items" output. I found this by reading the code and that test; I didn't run it.

## 2. Checked and found true
- **Exit 0 and stdout:** a complete search (`reason == "complete"`) exits 0 with stdout byte-identical to the old `json.dumps(sort_keys=True, ensure_ascii=False) + "\n"`. My probe confirmed the bytes are the same. Zero groups still exits 0.
- **Partial reasons:** `_Limit(kind)` is only raised from `charge` with `kind` set to `items` or `pairs`. So `LIMIT_REASONS` covers every partial reason, and nothing else can reach exit 19.
- **Both limits:** each limit raises its own reason, and `work` always reports both counters.
- **Boundary:** `charge` raises only when `amount > limit - used`, so a budget equal to the work needed completes. The 189/4 → 0 and 188-or-189/3 → 19 cases are consistent with this.
- **Ranking:** a group whose `emit` charge fails is never appended. Partial groups are sorted by score (descending), then group ID, the same way as complete ones.
- **Cumulative path:**
  - `spent` sums `work` over completed decisions only.
  - `max(0, limit - spent)` can't go negative.
  - A partial search returns before the decision is validated or journaled, so nothing gets written.
  - The `already-completed` and `decision-limit` checks run before discovery and still exit 0.
  - Pending recovery skips discovery.
  - Every result dict has a `reason` key, so the `in LIMIT_REASONS` check can't raise `KeyError`.
- **Exit registry:** 19 isn't allocated anywhere else. The CLI binding, `__all__`, the golden-file overlay and the shipped registry all agree.
- **Help text:** shows `20000000` and `1000000` through `%(default)s`.
- **Standing check (code fitted to its examples):** the change adds no regex, split or slice over structured text. The only matcher is set membership against `LIMIT_REASONS`, which comes from the same module that produces the reasons. Within the two probes I was allowed, I checked one other legal input: a non-ASCII, multi-group report through both encoders. The output was the same.

## 3. Not checked
- I ran no test suite, as the brief asked, so I haven't confirmed that the new tests pass.
- I didn't time startup. `gnd.evolve.candidates` is now imported eagerly when the CLI builds its parsers; it used to be imported lazily inside `run_candidates`. The cost is probably negligible, but I didn't measure it.
- I didn't measure real-model report sizes under the new defaults, so F1's real-world impact is an estimate from the synthetic report.

VERDICT: APPROVE
