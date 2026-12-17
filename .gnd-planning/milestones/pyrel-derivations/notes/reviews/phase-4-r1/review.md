**Scope:** static review of the cumulative diff (phase‑4 base → final phase‑5 candidate). Performance figures treated as historical; the close panel is out of scope.

**Findings**

1. **Low (availability, fail‑closed)** — `src/gnd/derivation_backend_pyrel.py:607–641` (`_run_worker`, double `_group_exists` EPERM probe ~625–629). Input: a worker that exits 0 while Darwin returns EPERM on *both* probe calls (test `test_exited_leader_eperm_probe_is_reaped` forces EPERM on only the first). Expected: `succeeded`. Predicted: `group_alive` stays true → `_stop_group` → `killpg` EPERM → `cleanup-failed` → public `execution-failure` despite a valid result. Never publishes unsafely; spurious refusal only.
2. **Low** — `src/gnd/derivation_backend_process.py:94–152` (`_compile_pyrel_bounded`). Input: request owner killed during compilation. Expected per "outer controller exits first": child reaped, private dir removed. Predicted: the spawn-context compiler child is not session/group-supervised, runs to completion, and `gnd-pyrel-compile-*` leaks. The *native* group obligation is met; this process is new in phase 5. Also `process.start()` (~line 103) is not deadline-interruptible.
3. **Low, evidence-limited** — `src/gnd/derivation_backend_pyrel.py:295–314` (`_parse_json_document`). Input: `.json` model with `"unused_metadata": 1e400`. JSON parses this to `inf` without invoking `parse_constant`; the walk checks int bit-length, depth, count — not float finiteness. Expected per the "finite number … preserved" claim: refusal. Predicted: accepted at this layer. Cannot confirm `input_policy.loads` behavior or upstream model validation (sources not in packet).
4. **Info (style)** — `compile_projection` ~325–329 branches on literal `".json"`; `MODEL.JSON` legally falls back to the YAML reader — same semantics, slower. Not a defect.

**Verified statically**

- Grouped selection identity: partition by ordered primitive signature (`(String,Integer)` ≠ `(Integer,String)`), per-head derived definitions preserved, `head_id` tag stripped before output, per-head init `[]` preserves empty heads, tag check is exact tuple membership, `{head!r}` repr safely quotes Unicode/quote names, `_derived`/internal-name collisions refused (`__gnd_row` added to reserved set). Tests cover renamed roles, one-empty, empty-typed, mixed aggregate/String batches.
- Deadline: one `end` spans compile → native run → decode → validation; at-or-beyond = timeout (boundary test 15.0−1e‑6 vs 15.0); worker-side skew conservatively overridden by the owner's post-checks; late writes discarded on timeout.
- Supervision/cleanup: direct child, new session, SIGTERM→SIGKILL within the separate 1 s allowance, only the private pgid is signalled, `cleanup-failed` never claims success, `close()` failure overrides an answer, temp dirs removed, subsequent call clean.
- Output: digest, runtime pair (old pair refused), head/role order, cell types, dedup, cell/byte caps intact on both grouped and singleton paths.
- Earlier 1.30.1 misses (5.334 s timeout; 5.001/5.039/5.137 s) are retained evidence of failed attempts, not defects in the final 2.5.0/1.5.6 revision, whose final run met 5 s.

**Could not check:** `input_policy.loads` strictness, `_Names.relation` mangling, real PyRel define/select behavior, Ruff-baseline byte identity, verification.json contents.

VERDICT: APPROVE