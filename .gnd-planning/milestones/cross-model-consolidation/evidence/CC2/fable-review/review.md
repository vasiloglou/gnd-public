# CC2 diff review against the approved spec

**Verdict: changes required.** The transport, digest and journal layers read as sound, but discovery does not implement spec item 3, and several special cases give wrong or order-dependent results.

Nothing was executed. Each finding is tagged **[verified]** (read directly in the diff), **[traced]** (an input outside the tests followed through the code, conditional on unseen code where stated) or **[experiment]** (needs a run I could not do).

## Findings, by impact

1. **CC1 comparison is not applied to the combined inventory. [verified]** `cross_candidates.discover_bundle` imports only the two default limits from `candidates.py`.
   - Automatic discovery is exact normalized-reading buckets at a constant score of 90, so `--minimum-score` is inert; entity groups arise only from nominations.
   - Seed facts are skipped (`if readonly: continue`), so a root fact duplicating a seed fact's reading is never proposed.
   - The fixture test asserts a single group. None of the blind or frozen entity controls, intra-root duplicate, broader projection or chain endpoint appear in the test file.

2. **`_reading_slots` misbinds or drops legal templates. [traced; legality depends on unseen `_PLACEHOLDER` and validator]**
   - **Unnamed typed inverse is dropped.**
     - Input: root A fact with roles `[author:name, work:work]` and `inverse_reading: "{Work} was written by {Name}"`; root B fact with `reading: "{Work} was written by {Name}"`.
     - Trace: `names == ["", ""]`, the set differs from the role names, so the function returns `None`; the bucket holds only B and no group is emitted.
     - The binary reversal exists only for zero placeholders. Bare forward readings are skipped the same way.
   - **Named forward slots are ignored.**
     - Input: A has roles `[winner, other]`, both `name`, with `reading: "{Name:other} lost to {Name:winner}"`; B has `[loser, victor]` with `"{Name} lost to {Name}"`.
     - Trace: the forward branch returns `roles` positionally, so slot 0 binds A.winner with B.loser. The true slot 0 is A.other.
     - This is the spec's "swapped same-typed roles" class, and `_claims` then records the wrong binding in the ledger.

3. **A seed member is resolved through `bundle.sources[0]`, not its pin. [traced; assumes `semantic_schema` covers composed constraints]** In `cross_candidates._assess.resolve`, the root with the lowest digest supplies the schema context.
   - Input: roots A and B share seed S; A attaches a constraint to a seed fact; a leave is recorded on {A.x, S.method} while sha(A) < sha(B).
   - An unrelated `model_id` edit makes sha(A′) > sha(B); after `bind-successor` the resolver uses B's view.
   - `member_schema_sha256` changes, so the `_claims` digest changes and the leave no longer suppresses the group.

4. **`Source.aliases` is keyed by local ID without kind. [traced; depends on whether validation forbids an object and a fact sharing an ID]** The spec coordinate includes kind.
   - Input: object `review` and fact `review` in one root. In `consolidation_inputs.load_bundle` the fact alias overwrites the object's.
   - In `discover_bundle` the object is then inventoried under the fact's coordinate and the fact alias lands in `eligible`.
   - The fact itself hits `visited` and is skipped, losing its readings and rows, while the origin table still lists both.

5. **Seed ownership fails open. [verified divergence; trigger needs experiment]** `load_bundle` treats an element as seed-owned only when its provenance origin equals `f"includes[{id}]"`. Anything else falls back to the root digest via `ownership.get(local, identity)`. CC1's rule in the same diff is `origin != "model"`. Any other origin form (nested include, different spelling) makes a seed declaration root-owned, mappable and differently aliased per root. Unknown origins should be refused.

6. **Referenced populations. [verified deviation; experiment]** `load_bundle` refuses any root where `model.reference_populations` is truthy, even with dependency bytes present. The spec requires bytes only for population-dependent projections. If `bind_references=False` leaves that attribute empty, the guard never fires and rows, collisions and restriction previews are issued over an unbound reference.

7. **Restriction membership bypasses typed identity. [traced]** In `cross_mappings._selected_rows`:
   - `row.get(role) in members` uses Python equality, so `1`, `1.0` and `True` conflate, and a dict or list value raises `TypeError`. `discover_bundle` uses `identity_key` for the same values.
   - The `Population(model="source", source="tool-output", ...)` is hand-built, bypassing the loader.
   - `instances_of` scans the whole source, but only the mapped fact's rows are charged.
   - An unknown restriction role is reported as an unavailable predicate rather than refused.

8. **Role and qualifier targets share one namespace. [traced]** In `preview_mapping`, source A mapping `work` to role `work` and source B mapping it to qualifier `work` is accepted, and both players pool into `source_players["work"]`. Same-named qualifiers from two sources also merge, and `_review` then treats them as an entity comparison. No test uses `qualifier` or `drop`.

9. **Routing and CC1 compatibility in `run_candidates` and `consolidation.main`. [verified unless marked]**
   - `--document` without nominations used to exit 64 before reading. It now reads the file first, so a missing model gives 66.
   - On the multi-source route the same flag combination is silently ignored.
   - `--mappings` with one model exits 3 with "could not load the model".
   - The driver's refusal for `--mappings` alone says "--group-id requires…".
   - The finder sniffs for an envelope only after the ORM reader fails; the driver sniffs first. Every envelope run pays a failed ORM load. The spec says the declaration determines the route.
   - **[experiment]** An envelope over 10 MiB reaches `envelope_at` only if the ORM reader's size error is one of the five caught types.
   - **[experiment]** The driver's `decision-limit` result has no `budget` or `work`; if that reason is in `LIMIT_REASONS`, `main` raises `KeyError`.

10. **Malformed inputs that escape as tracebacks or are accepted.**
    - **[verified]** The journal is loaded with no shape or version check, so `{}` raises `KeyError`.
    - **[verified]** `by_alias[cite.member]` raises `KeyError` for a bare local ID unless hidden `resolve_groups` code prechecks; the adjacent line uses `.get`.
    - **[experiment]** An envelope `path` has no type check before `_relative`, unlike `base64`.
    - **[traced]** A decision with `"group_id": ""` or `null` skips the filter in `_review` and is recorded against the first unhandled group. Equality with `group["group_id"]` is never checked.
    - **[verified]** `load_bundle` hand-parses `provenance.sample_spans` as a list of `{row, span}` while `discover_bundle` uses `located_spans`. Any shape the latter accepts and the former does not refuses a valid source or desynchronizes table and witnesses.

11. **Ledger dead ends in `cross_review._review`. [traced]**
    - After binding A→A′, restoring A is refused ("already belongs to a recorded lineage") although the lineage is the same.
    - Adding or removing a root, or changing two roots, returns `needs-source-binding` with no acceptable decision.
    - Any pin change permanently refuses the ledger.
    - An accepted correspondence cannot be reversed.

12. **Limits. [verified]**
    - `_metadata_size` is a second encoder whose agreement with `canonical_json_bytes` is assumed.
    - The reference form counts `path` strings toward the 10 MiB metadata limit and the inline form does not, so the boundary differs by form.
    - The 10, 100 and 256 MiB limits are borrowed generic constants; I could not confirm their values.
    - No boundary test exists for any byte limit.

13. **Pin compatibility is exact set equality. [verified]** A root with no includes, or a superset, alongside a seeded root is refused. Check this against the plan's meaning of "compatible".

14. **Collision report. [traced]**
    - A subtype with two reference-bearing ancestors (`thing ← work ← paper`) gets no scheme, so its keys are never reported.
    - A seed row and a row from a root that includes that seed are reported as two "roots".

15. **Refactoring and wasted work. [verified]**
    - Alias and coordinate maps are rebuilt in `discover_bundle`, in `preview_mapping` per mapping, in `_claims` per group scanned, and in `_review`.
    - The origin table is serialized about five times, twice through pure-Python `iterencode`.
    - Subtype lookup is a reverse linear scan, and the `Population` is rebuilt per restricted source.
    - `index.reference_value_types()` is called per object.
    - `_relative` is called twice per path, and `pins` is a dict of key to itself.
    - New modules import private names: `_composed_view`, `_relative`, `_PLACEHOLDER`, and `_digest` re-exported as `digest`.
    - `reason` is both a loop variable and the exit reason.
    - `discover_bundle` and `_review` are single functions of 130 lines or more.
    - **[experiment]** The `resolve_groups` extraction hides about 20 moved lines; confirm none still reference closure variables.

16. **Evidence gaps. [verified]**
    - No test passes `--document` or cites a span, so the "actual text" validation is unexercised on the new route.
    - The v2 `nomination_schema` is untested.
    - The fixture files and `CC2/dynamic-query-successor.json` are referenced but not in the patch.
    - No recorded Ruff, structure or review exits are in the patch.

## Equivalence of the four forms

- **Order-invariant by reading. [verified]** `load_bundle` sorts paths, keys roots by digest, sorts every table section, and `identity` contains no paths. A+B and B+A differ only in argument order.
- **Residual differences between forms.**
  - Inline roots are parsed under a synthetic `<digest>.orm` name. If parsing dispatches on suffix, JSON-only constructs such as surrogate-pair escapes could parse differently from `A.json`. **[experiment]**
  - The metadata boundary differs between reference and inline (finding 12).
  - Envelope forms depend on the ORM reader failing with a caught exception type (finding 9).
  - If nested includes exist, the separate form resolves them from disk while `historical` is keyed by direct includes only. **[experiment]**

## Unrelated source edits

- **Reading and nominated claims** survive a `bind-successor` through lineage coordinates; the test covers a `model_id` edit. They break under a digest-order flip (finding 3).
- **Mapping claims never survive.** The claim hashes the whole evidence, including raw aliases and `carried_facts`, so any byte change in any root re-offers the mapping first at score 95. The code comment says this is deliberate. Contrary-leave detection still fires through lineage members, so the outcome is redundancy rather than unsafety.
- **Nomination and mapping files** go stale on any edit and must be re-authored with new aliases.
