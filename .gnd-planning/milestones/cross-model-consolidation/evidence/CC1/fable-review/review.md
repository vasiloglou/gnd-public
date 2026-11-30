# CC1 phase review: implementation diff against the approved spec

**Verdict: changes required. Do not record the phase as passed.** Nothing was executed; every finding is from reading the diff, and anything that depends on code outside it is marked as needing execution.

## Findings

### Actual failures (traced from the diff)

**1. Medium-high: evidence digest ignores constraints held outside the cited declaration.** `nominations.py::_schema_digest`
- **Reproducer:** leave `uncertain {convoy, fleet}` citing the two facts. Then add a model-level exclusion or subset constraint over those facts' roles, or an exclusive-subtype constraint naming a member. Rebind the envelope.
- **Wrong result:** same `evidence_sha256`, so the driver returns `no-eligible-group`. The finder itself shows such constraints exist (`host is None` in the inventory loop).
- **Impact:** the spec's "changed evidence reopens the review" and "constraints where applicable" are not met. The reference value type's primitive (the key) is also unhashed.

**2. Medium: document verification refuses legal inputs.** `nominations.py::_verify_documents`
- **Reproducer:** `--document a.txt --document b.txt`, 6 MiB each. The second read gets `max_bytes` of 4 MiB and fails with exit 3, "input exceeds byte limit", even if `b.txt` is uncited.
- **Cause:** the 10 MiB cap is aggregate and order-dependent. The spec bounds each file, and the cap is undocumented.
- **Also:** every supplied document is read and decoded even when no citation needs it, so an uncited non-UTF-8 file raises `AnchorError("anchor:sidecar-invalid…")`. Whether that is caught is unverified.

**3. Medium: admission work and emitted evidence are superlinear and uncharged.** `nominations.py::_connection`, `_supertype_predecessors`
- **Reproducer:** a subtype chain e0←e1←…←eN, one fact played by e0, and citations of that fact for each member.
- **Wrong result:** each member caches a full ancestor map and each citation stores an O(depth) path that is emitted in the report. That is O(N²) time, memory and output before any `charge`. The post-admission charge is only `1 + members + citations`.
- **Impact:** breaks the standing rule "charge … emitted evidence".

**4. Medium: the inventory omits fields the skill needs.** `candidates.py::discover_candidates`, inventory block
- **Missing:** `inverse_reading`, `objectified_as`, `primitive`/`precision`/`scale`, sample rows and the include origin. The first three are fields `render_growth_view` already projects.
- **Reproducer:** an entity that objectifies a fact is indistinguishable from a plain entity. The agent also cannot see the key primitive it is told to discount.
- **Key collision:** `"kind": kind` is overwritten by the element's own `kind`, so rows carry `entity`/`value`/`fact`. The explicit key is dead for objects.
- **Sharing:** the "shared traversal" is only a sort (`sorted_vocabulary`). The two field allowlists are maintained separately.

**5. Medium: the extracted verifier changes two existing validators.** `anchors.py::excerpt_matches`, used by `bind_anchors` and `_unattended.py::_span_walk`
- **Change:** it now requires `0 <= start < end`. Previously only `end <= len` and the hash were checked.
- **Reproducer:** a span with `start == end` and the SHA-256 of the empty string passed before. It now gives `anchor:binding-mismatch` or `unattended:excerpt-mismatch`.
- **Open:** whether an earlier schema check already forbids such spans needs confirming. If not, this is a compatibility break outside CC1's scope.

**6. Medium: a reviewed restriction is lost through a merge survivor.** `consolidation.py::_contrary_evidence`
- **Reproducer:** leave `distinct {a, b}`. Merge near-name `{a, c}` with survivor `c`, then near-name `{b, c}`.
- **Wrong result:** the second merge shows no contrary evidence, because the leave's members intersect the group in only `b`.
- **Impact:** a and b are merged without supersession, against "a reviewed leave persists until explicitly superseded".

**7. Medium: no check for unverified includes.** `nominations.py::resolve_assessments`
- Any entity with `origin != "model"` is treated as a verified pinned member, in both admission and `eligible_nomination_members.read_only`.
- The spec refuses the whole file for an unverified include. Either the loader guarantees this (not shown) or the refusal is missing. There is no test either way.

**8. Low: the journal mislabels evidence.** `consolidation.py::_step_locked`
- `superseded_evidence` stores the whole `contrary` list. That includes non-conflicting records, such as an unreviewed `equivalent` claim that was not superseded.

**9. Low: refusal reasons are conflated.** `read_nominations`, `resolve_assessments`
- A malformed digest (uppercase or non-string) reports "stale", although the spec validates digest syntax separately.
- Unknown ID, value type and all-seed share one message. A same-set conflict reports "duplicate".
- A leave-only group records no reason, which the spec requires.

**10. Low: CLI edges.** `service.py::run_candidates`, `consolidation.py::main`
- `--document` without `--nominations` is silently ignored, and empty groups skip document checks.
- Discovery now runs inside the `try`, so any internal `ValueError` prints "could not load the model".
- With nominations, raw loader error text is printed.
- `cli.md` still says a declaration count precedes index setup; `resolve_assessments` now builds the index first.

### Test defects and missing evidence

**11. High (evidence): freshness fixtures are absent from the diff.** `test_physical_locator_checks_documents_and_only_attached_bindings`
- It reads `model.json`, `nominations.json` and `source.txt` from `.gnd-planning/…/evidence/CC1/freshness/`. Only `dynamic-query-successor.json` is added there.
- Tests and `DYNAMIC_SUCCESSORS` now depend on the planning tree rather than `tests/fixtures`.

**12. Medium: the large-group test is probably vacuous.** `test_large_equivalence_stops_before_expanding_all_pairs`
- Names `concept0…concept1999` likely exhaust `max_pairs=1` in the legacy near-name pass, so the nominated loop is never reached.
- It would pass even with `list(combinations(...))`. The `< 8 s` bound is uncalibrated wall-clock.

**13. Medium: refusal order is not pinned.** `test_invalid_file_refuses_without_changes`
- It asserts only exit 3. Its "no journal" assertion is vacuous because the finder never writes one.
- Missing from T3: missing/oversize/malformed/NaN nominations, non-array members, all-seed groups, unverified includes, stale digest with an unknown member, and all driver-CLI exits.

**14. Medium: spec tests with no evidence in the diff.**
- T2, T10, T11, T12, T13 and T16 (blind, installed-skill, growth-handoff and grader runs).
- T4 and T8.
- T6's leave → unrelated merge → rebind sequence.
- T9's shared-pair deduplication and cumulative two-decision run.
- T15's unreviewed-claim case.
- Growth-view byte pinning.

**15. Medium: the packaged link inventory may be wrong.** `test_packaged_skills.py`
- `gnd-consolidate/SKILL.md` gains a link to `references/nominations.md`, but `RELATIVE_LINKS` gains only the two growth edges and the count rises by 2.
- If the inventory covers intra-skill links, this test fails.

**16. Low-medium: skill text gaps.** `SKILL.md`, `nominations.md`
- Missing from the spec's instructions: edition/identifier distinctions, "document tags do not establish meaning", carrying match limits into the rationale, and verbatim-copy rebinding rules.
- "All six signals" is stale.
- "550,000 charged items … about 36 decisions" puts an observed corpus cost in normative text.
- Eligibility rules are stated twice in the skill and again in the reference. `cli.md` does not link the reference.

## Needs execution to settle

- **Exception types:** whether `AnchorError`, `ArtifactError` and `input_policy.loads` errors are caught (exit 3) or traceback.
- **Driver exit code:** what the driver CLI returns for the `FileNotFoundError` from `_verify_documents`.
- **`_digest` in `candidates.py`:** it is used but not imported in the diff.
- **`compared` key shape:** whether the legacy keys match `("object", a, b)`, which pair deduplication depends on.
- **`emit` on unusual members:** an entity with a tokenless or placeholder name.
- **Scalar `subtype_of`:** `member in "work"` would be a substring test, and `set(new.get("subtype_of", ()))` breaks on `null`.
- **ID collisions:** an object and a fact sharing an ID; `declarations` lets the fact shadow the object.
- **Lint and guards:** unused `hashlib` in `_unattended.py`, and the successor ledger, which omits the removed `_span_walk` slice.

## Verified from code

- **Compatibility:** output and work are unchanged with no nominations or an empty list. Decision IDs are unchanged because `_payload` omits unset fields.
- **Refusal order:** stale digest precedes members and documents. Structure precedes document bytes. Document refusal precedes the budget.
- **Recovery:** pending and completed decisions take precedence over a stale sidecar.
- **Identity:** symmetric reordering and a reworded rationale keep the digest. Subtype direction, bearing and binding changes alter it.
- **Permitted actions:** enforced through `allowed_actions`, plus the pinned-survivor and narrower-root rules.
- **Pair expansion:** lazy, and charged per pair.

## Refactoring

- **Reader placement:** move `read_input` out of `nominations.py`; `discover.service` uses it to read the model.
- **One admission function:** resolve assessments (file, model and documents) in a single function called by both entry points. Pass the result to `discover_candidates`, keeping I/O out of the finder.
- **Index reuse:** pass the index or objects through instead of a second `object_types_by_id()` deepcopy. `_check_assessed_mutation` deep-copies all objects just to read keys.
- **Duplicated traversals:** `_locators` duplicates `_locations`. `foreign` is computed twice with different filters.
- **Test helpers:** move `policy._op` and `loop.decision` into `tests/support`. Delete the dead first write in `test_reviewed_leave_restricts_merge_without_nominations`.
- **Component index:** restore the dropped behaviours in the `evolve.consolidation` entry.

## To pass

Fix 1–7, supply the fixtures for 11, repair 12–13, and record the missing runs in 14. Then rerun the two pytest targets, the guards, Ruff and the component-index checks.
