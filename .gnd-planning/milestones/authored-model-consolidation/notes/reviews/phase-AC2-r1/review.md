I found no defects. Type identification did not change a carried fact's key, scope, identity or later checker verdict in any case I tried, and it did not get past an existing publication refusal. All seven file hashes match the brief, and `diff.patch` is byte-identical to `git diff efb5e2cd` over the working tree, so I reviewed the bytes the brief names.

## 1. Findings

No finding has an observable consequence.

- **F1 (style only):** `src/gnd/evolve/publication.py:248-249` and `src/gnd/evolve/publication_model.py:737-739`. A mapped fact gets excluded twice: once through `mapped_fact_aliases` when `Destination` is constructed, and again by the `must_carry ∩ selected` check in `build`. Both paths raise the same message, so the first is redundant. It is harmless, and the test at line 416 exercises both.

## 2. What I checked and found true

**Tests:** all 57 tests in `tests/test_consolidation_publication.py` pass. I ran them with `PYTHONPATH=src` and the interpreter of the sibling checkout `/private/tmp/gnd-ac1-diff-review/.venv`, because this checkout's `.venv` has no pytest.

**Probes:** for inputs the fixtures lack, I called `Destination(...).build([])` directly, then loaded the published model and ran `gnd.checker.check` over it:

| Probe | Input | Result |
|---|---|---|
| P1 | Two keys on one fact in A (`[item]` and compound `[item, category]`), plus a different key `[value]` in source B | Published. Each key is kept on its own source fact; all verdicts pass. |
| P5 | Compound key over roles that the merged type does not play, two rows | Published; verdict pass. |
| P6 | Internal uniqueness plus an internal `frequency` on the same fact (a multiply constrained fact) | Refused: "constrained source fact". |
| P8 | Object-scope `cardinality` on the merged scalar type | Refused. |
| P3 | Scalar case: A's code has a `unit-based` reference, B's code has none | Refused: "matching reference and declaration semantics". |
| P4 | Scalar case: identical references with keys in a different order | Published. This is correct, because the comparison digests canonical JSON. |
| P7 | Keys in both sources and the same entity key `S` in both | Without an identity pair: refused. With an approved identity pair: published, both verdicts pass, and each source's rows stay on their own fact. |
| P9 | Only the value type is identified, not the entity | Published, key unchanged. |

**Why the key and verdict cannot change:**
- **Key and scope:** `_is_carried_internal_key` (line 110) accepts only an internal, host-attached `uniqueness`:
  - with no `role_refs`,
  - with its roles a non-empty subset of the host fact's declared roles,
  - on a fact that the source owns and that no mapping selects.

  Any other rule on that fact or in its scope (mandatory, frequency, value, cardinality, external) puts the fact into `equivalence_blockers`, and the old refusal still fires.
- **Carried in full:** every fact that no mapping selects is carried with all its rows (`build`, the `range(len(samples))` call). Retained "leave" groups are left out of both `mapped` and `selected`, so they are carried in full too.
- **Identity:** `SourceIdentities.translate` always returns `source_value` as the target value. Identity pairs must come from different sources and have equal typed keys. So identity approval cannot merge two distinct rows of one source, and the carried fact's tuples, and therefore its uniqueness verdict, stay as they were.
- **Mapped, pinned and shared facts:** a fact selected for any mapping (restricted or not) is refused, both early and in `build`. Pinned or shared hosts fail the `origin == source.sha256` test. The later "rule directly over one source type" check at lines 225-230 is unchanged.
- **Scalar references:** a value type's `reference` is now part of the compared structure, so differing units are refused. Before this change they were silently ignored, which this change fixes. Entity reference handling is unchanged.

**Standard check (code fitted to its examples):** the change adds no regular expression, string split or slice. The only new matching logic is a set containment over parsed role names (`set(key) <= declared`) and dictionary lookups, which I exercised with P1, P5 and P9. The line numbers rewritten in `dev/components/modules/evolve.md` match the source (326, 125, 133, 400, 483, 736).

## 3. What I could not check

- I did not run the full CLI preview-and-publish path for my probes; I called `Destination` directly. The tests already cover the CLI path for the cases they include.
- I did not test the interaction with `lift_constraints` / `scoped_mandatory_rules` together with type equivalence. Those rules apply only to mapped facts, and this change does not touch that code.
- I did not run the repository's own consistency checks (`gnd doctor`, the layer map, the components regeneration tool).

## Side effects

I made no edits to tracked files. My first `uv run --no-sync` created an empty, gitignored `.venv` in the repository root. My probe scripts are in `/private/tmp/ac2-probe-scripts/`, outside the repository. I did not write the plan file, so that the review stays read-only.

VERDICT: APPROVE
