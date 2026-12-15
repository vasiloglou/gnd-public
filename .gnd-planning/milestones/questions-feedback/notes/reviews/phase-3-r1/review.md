# GLM phase diff review — Phase 3 (decisions, ownership, readiness)

**Verdict: pass.** No blocking finding. I attempted to break recovery, ownership attribution, readiness counting and the legacy tails against the obligations in §§3–7 and found no legal input on which the changed code produces a wrong result or a spec breach. Four hardening items and four completeness items follow. This is inspection only; nothing was executed.

## Numbered findings

### Blocking
None.

### Hardening
1. **Staging files can leak, and cleanup can mask the real error** — `_validate_staged` in `src/gnd/decisions.py` now appends to `created` only *after* `stream.write(data)` succeeds, and `finally` withdraws via `_remove`, which refuses any file whose content differs from `data`. Legal input: a full disk during the staged write. Expected (old behavior): the partial `.decide-staging-<hex>-` sibling is unlinked. Actual: it is neither appended (write failed) nor removable by `_remove` (content ≠ data), so it stays on disk. Similarly, a rival write to a staging file between creation and `finally` turns a model-validation refusal (exit 3) into `InstallError` (exit 74), because `_remove` raises inside `finally` and replaces the original exception.
2. **Completed checkpoint plus raced backup cleanup reports an interruption that did not happen** — in `decide` (src/gnd/decisions.py), if all three writes succeed and a rival edits `.<root>.decide` before `_remove`, the caller gets exit 74 with "retry the same decisions", and that retry then exits 3 demanding restoration, although the checkpoint is fully applied and valid. The safe stop is correct under D1 and is what `test_p3_recovery_refuses_out_of_order_and_cleanup_race` pins, but the 74 message implies an interrupted publication.
3. **Recovery refusals lose their specific reason** — `_resume`'s `except (ValueError, ...)` catches `DecisionsError` itself, so "unknown bytes or order", "checkpoint differs" and the symlink refusal all surface as the generic "cannot verify interrupted decision". The cause is chained and the exit stays 3, but diagnosis of T2's defect combinations relies on `__cause__`.
4. **Ownership lookup can crash or silently default** — `_families` in `src/gnd/runrecord.py` builds `owners` from `origins.get(f"$.fact_types[{position}]", "root")` and then indexes `owners[member]` raw. A finder family member that is not an active composed fact type raises a bare `KeyError` (not `RunError`); a fact type with no provenance entry is silently attributed to `root`, which is a confident wrong answer to "who owns this member" rather than a loud failure. Address-formatted lookup itself is sound (a constraint or object type with the same id cannot supply an owner).

### Completeness
5. T1's "confirmation through a foreign include refused" and "a first checkpoint without a confirmation refused" are not evidenced in this diff; they appear to rest on pre-existing refusal behavior and prior coverage, which I cannot inspect here.
6. T5's CLI leg — from-reply, preview and apply on an included vocabulary with identifier reuse and unchanged pin — has no test in this diff; the additions cover only the collision directions and the name-blind constant candidates.
7. T3 asks to "record actual figures"; `test_p3_guarded_decisions_comment_runs` only `print`s timings (captured unless `-s`). "Report a shared parser regression separately" is unverifiable from the diff.
8. T2's concurrent-edit-during-retry case is covered only through the shared `_publish` on the fresh path (`test_p3_changed_log_after_publication_stops_before_reviewed`); no test races a resume's own publication.

## Checked and confirmed
- **Recovery binding.** `_original` binds the backup to the decisions' `root_sha256`, enforces three fixed slots with per-file limits, rejects zero/oversized sizes, trailing bytes, and any header/preimage mismatch; `header["after"]` and the name hash are enforced by the full `saved != _backup(writes)` byte comparison after rederivation, so a forged or relocated backup is refused. No path or replacement content is taken from the backup.
- **Prefix rule.** `_resume` accepts only an exact prefix of (log, reviewed, root): each file equals the derived new bytes, and from the first non-final file onward every file must equal the verified original, absence included; out-of-order states are refused with bytes untouched.
- **No replay, one copy.** A fully applied retry removes the backup and returns the original report without a new log entry; a log-only commit is re-derived as the same no-op rather than duplicated; replay after completion is refused (3).
- **Legacy tails.** `_prepare` rederives an unfinished pre-backup tail from its own logged decisions and requires byte-exact log (and, for a first confirmation, reviewed) reproduction; foreign/forged reviewed bytes and hand-edited tail rules are refused (3) with restoration guidance. The relaxed `include is None` guard in `_derive` is unreachable without passing this check or `_own_include`'s log-vs-include cross-checks.
- **Keeps-only byte preservation** (`reviewed_bytes = held`) is principled, not example-fitted: rejects target root proposals, keeps change nothing, so reviewed content cannot change; the pin stays exact (T1's re-proposal assertions confirm pins and log bytes unchanged, no `rejected_proposals`, no suppression).
- **Publication.** Whole-set preflight before each guarded write, identity-checked `atomic_write`, content-guarded rollback that restores only files still holding this call's bytes and never deletes a rival's file; backup written first and withdrawn last; a killed rollback leaves a state the prefix rule either resumes or safely refuses.
- **Readiness.** `unchecked` counts per-need `unchecked` outcomes inside `failed = total - passed`; exits are 0 only for nonempty/all-pass/clear, 1 for held or unready, 3 for an empty needs list; the 3/1/2/1 and no-file zero cases match the doc.
- **Ownership output.** Logical include ids only (no host paths, asserted), nested `includes[["shared","base"]]` form, historical consolidation rows carry no map, kept/tied/awaiting-review rows do.
- **Bounded work.** Backup read ≤ ~28 MiB + 1 KiB; rederivation bounded by the same caps; header ≤ 1 KiB by construction; `_check_current` re-reads are bounded and the 28 MiB case is time-boxed by test.
- **Scope and contracts.** Only `decisions.py` and `runrecord.py` changed in source (no catalogue/gapreport/reply-translation edits, no scanner rewrite, no new grammar); `decide`, `checkpoint`, `readiness` signatures and report key order preserved; `gnd-decide-report-v1` doc corrected to match the existing constant; exit conventions 3/74/66 retained as far as visible; components, graph, module table, successor fixture and `DYNAMIC_SUCCESSORS` updated consistently.
- **Tests.** Negative controls are genuine (independent second missing definition; mirror-pairing discriminant; both disclosure modes with no private-material leak; refusals leave directory snapshots unchanged). No new regex, split or example-fitted special case in source; the string replaces and `ljust` padding are test-side forgery/limit tools only.

## Could not verify by inspection
- `MAX_MODEL_BYTES` is 10 MiB (inferred from `_LIMITS` and the test's "28 MiB" label), and `safefs.artifact_read_regular_bounded` / `artifact_remove_regular_if_unchanged` provide no-follow, bounded, identity-checked semantics.
- `model._provenance` exists with `composed_address` over the composed `$.fact_types[N]` sequence and loader-formatted origin strings; `origin != "model"` correctly separates root declarations.
- `run()`'s mapping of `DecisionsError`/`InstallError`/`OSError`/`FileNotFoundError` to 3/74/66, and `parse_decisions`' minimum of one decision (the new `1..MAX_DECISIONS` log rule would refuse a zero-decision checkpoint if one were ever producible).
- That the added tests pass, and pre-existing coverage for items 5 and 6.

Now, per the harness requirement that I record a plan file before finishing in plan mode, I'll write the review deliverable there and then exit plan mode.
