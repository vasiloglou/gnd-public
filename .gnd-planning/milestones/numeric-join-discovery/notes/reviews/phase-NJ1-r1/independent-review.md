I made no edits. Two problems block approval. The comparator code itself held up against every counterexample I tried.

**Limits on this review:**
- **Hashes not computed.** This session had only read and search tools, so I couldn't run `shasum`. What I could check: the hashes recorded inside `calibration-03/manifest.json:2341-2345` for `worker.py`, `fixtures.py`, `calibrate.py`, `numeric_join.py` and `numeric_search.py` match your table. The manifest and certificate-bundle digests in `owner-signoff-r5.json` match both your table and `held-out-r5/manifest.json:11`. Treat the rest of the table as unconfirmed.
- **Nothing run.** Every finding comes from reading. The reproductions below are commands for you to run.
- **Held-out inputs untouched.** I read no held-out fixture through either policy.

## Findings

**F1 — blocking (C3). The signed manifest can be scored again.** `shipping_scorer.py:31-59, 104-391, 402`
- **What's wrong:** the scorer only looks at earlier experiments that were invalid, and only when they are passed in with `--invalid-history`, which defaults to empty. A valid experiment that ended `solver-free` because the candidate was vetoed leaves nothing behind: `archive_invalid` refuses to archive it (line 21).
- **Consequence:** a candidate that gave a wrong answer can be re-run on the same signed manifest under a new freeze, and the result is `ship-frozen-route`. The plan forbids this: §9.3 says "No repeat on those seeds", and §9.4 says a policy change needs a disjoint evaluation set. The same happens after an invalid run caused by a monitor or evidence defect: the comparator's identity doesn't change, so leaving out `--invalid-history` lets the same manifest ship.
- **Reproduction** (from the NJ1 evidence directory, using the test harness):
  ```python
  from test_shipping_scorer import Experiment, TINY; from evaluation_manifest import binding
  e = Experiment(); e.wins()
  e.records[TINY,0,"candidate","original"]["answer"]["support"] = 3
  r = e.score(); print(r["decision"], bool(r["candidate_veto"]))   # solver-free True
  e.records[TINY,0,"candidate","original"]["answer"]["support"] = 4
  e.freeze["policies"]["candidate"] = binding("candidate-v2")
  for (n,p,s,ph), a in e.records.items():
      if s == "candidate": a["policy_sha256"] = e.freeze["policies"]["candidate"]
  e.rebind(); print(e.score()["decision"])                         # expected from reading: ship-frozen-route
  ```
- **Possible fix:** a list of already-used manifests that is tied to the freeze or the signoff, and that the scorer requires.

**F2 — blocking (C2 and the NJ1 freeze). The comparator's recorded identity doesn't cover all the code the timed process runs.**
- **What's wrong:** the timed worker loads code that is neither hashed nor present at the recorded commit. The import chain is `worker.py:14` → `gnd.discover.service` (`service.py:39`) → `gnd.evolve.service`, which imports `gnd.model_verbalization` at module level (`evolve/service.py:30`). Git status shows `src/gnd/model_verbalization.py` as modified and uncommitted. `numeric_join.py` and `numeric_search.py` are untracked at `git_head` 6560f440.
- **Why it matters:** `comparator_policy_sha256` (`evaluation_manifest.py:167-180`) covers only `git_head`, the interpreter, the settings, four file hashes and `uv.lock`. It doesn't name the bytes that ran, and the cold A/A timings include those imports.
- **Consequence:** an NJ3 run on different checker, model or evolve code produces the same identity. The check at `shipping_scorer.py:140` cannot fire. The plan says a changed comparator requires a new A/A gate, and nothing would detect it.
- **Reproduction:**
  ```
  .venv/bin/python -c "import sys; sys.path.insert(0,'.gnd-planning/milestones/numeric-join-discovery/evidence/NJ1'); import worker; print('gnd.model_verbalization' in sys.modules)"
  git diff --stat 6560f440 -- src/gnd/model_verbalization.py
  ```
  Then compare with `calibration-03/manifest.json:2340-2347`, which lists six source files.

**F3 — not blocking now; must be resolved before NJ3. The scorer is pinned to the NJ1 calibration run.** `shipping_scorer.py:134`, `evaluation_manifest.py:185-199`
- The scorer requires `freeze.calibration` to equal the scores hash of `calibration-03`.
- But `calibrate.py` records don't carry the fields the scorer requires, such as `monitor_ok`, `monitor_stop`, `position`, `route`, `solver_loaded` and `freeze_sha256`. NJ3 therefore needs a different harness. The plan treats that as a changed timing setup, which requires a new A/A run.
- The scorer then rejects the new receipt (or accepts A/A evidence from a setup that no longer exists), and the policy identity doesn't include the monitor at all.

**F4 — not blocking; needs a decision. Some NJ1 spec test rows have no implementation or test.**
- There is no sparse cutoff or incomplete status anywhere: `Search` (`numeric_search.py:10-20`) has no field for it. That leaves the spec rows "A forced search cutoff instead returns an incomplete result" and "Completed direct candidates survive a sparse cutoff" undischarged.
- There is also no test for "swapped values across two keys" (set equality preserved while the keyed rule warns), and no differential test that renames roles.
- The comparator's search space is bounded by the grammar, so this doesn't affect A/A. It should either get an owner decision or move to NJ4.

**F5 — low.** The scorer takes `approved_cells` and `route_in_scope` from the freeze on trust (`shipping_scorer.py:142-147`). It never reads `owner-signoff-r5.json`, so "the route stays inside the approved population" is a boolean the author sets. The signoff approved all four cells, so the current consequence is small.

**F6 — low.** Ranks are checked only off the enumerate path (`calibrate.py:111`). 1,030 of the 2,120 calibration runs, including every two-predictor inconsistent control, never had their rank or augmented rank verified.

**F7 — low.** The beyond-2⁵³ evidence is a single full-rank case (`tests/test_numeric_join_baseline.py:24`). The free-enumeration branch, the inconsistent branch and the cached span test never see large integers. From reading, the arithmetic is exact (`Fraction` and `int`), so I expect no wrong result, but the exit gate names this explicitly. Proposed cases with n = 2⁵³+1:
- `[(n,n,2n),(2n,2n,4n)]` should give `(0,2)`.
- `[(n,1),(n+1,1)]` should be inconsistent.

## What I checked and found true

**C1, the comparator:**
- The RREF (reduced row-echelon) invariant holds, and the cached span test is exact, with denominators cleared.
- Treating the target column as a pivot correctly signals an inconsistent system.
- Free-coefficient enumeration is complete: at most four free nonzeros, values in ±1/±2, and pivots recovered exactly within the bound.
- The ranking key (term count, then absolute sum, then the signed tuple) matches plan §2 on both paths.
- Restoring zeros for constant predictors keeps the lexicographic order.
- The dispatch only affects speed: both paths are exact.

**Certificates:**
- `fixtures.py` imports nothing from `gnd`.
- The per-axis certificates are sound because of the unit witness rows.
- C1 needs five terms, so it has zero legal fits. C2 and S2 each have exactly one fit. S1 has a canonical three-term fit.
- The replay perturbations break exactly the operators the certificates expect.

**C2, the A/A evidence:**
- There are exactly 2,120 records and all are `complete`. All 212 scores are `pass`.
- Class counts are 80 narrow, 80 wide, 40 decision and 12 descriptive.
- The search paths add up: 400 free-enumeration (the decision cells), 90 full-rank, 600 inconsistent and 1,030 enumerate.
- `grade()` implements the half-margin threshold exactly. I recomputed the worst replica: 20×25,455,667 / 957,073,875 = 0.532.
- Leaving boundary replicas to NJ2 matches the spec.

**C3, the scorer:**
- Veto and invalidation are raised as independent flags, including on refusal fixtures.
- Memory credit uses `10 × peak ≤ 9 × ceiling` only in the credit row.
- The probe logic, the latency regression rule, the 8-of-10 same-credit rule with 50 required candidate completions, and the speed-only requirement for complete comparator runs all match the plan.
- A comparator repair under the same manifest is rejected because the comparator's identity changes.

**Other:**
- The two layer registrations are present (`tools/gnd_layers.json:354-360`).
- The held-out refusal certificates carry the four frozen reasons.

## What I could not check
- SHA-256 values other than the matches noted above, the test suites, and the reproductions, all because I had no shell.
- The owner signoff's authority. It records "owner, in this conversation" and there is no separate artifact.
- The hardware class ("M5 Max"), and whether the 5 ms memory sampling could miss short peaks.

VERDICT: CHANGES_REQUESTED
