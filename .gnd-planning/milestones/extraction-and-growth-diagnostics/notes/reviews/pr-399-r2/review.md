**PR #399 at head `e78f4bba`: I found no release-blocking defects.** Both problems from round 1 are fixed. All three claims held up when I looked for cases that would break them. Three style notes are below.

`diff.patch` hashes to `f6038a89…a88a`, as the brief says, and the checkout is at the named head. I wrote nothing to the repository. The only file I wrote is the harness plan file. My experiments loaded models into memory and did not write files.

## 1. Findings

None of these has an observable wrong result.

- **S1 (style).** `src/gnd/extract/guidelines.py:115`: `code_dictionary` uses `json.dumps(codes)` with its default ASCII escaping. So the code `café` appears as `"caf\u00e9"` and `Ｃａｒ` as `"\uff23\uff41\uff52"`. The spelling is still exact as JSON, but an extractor reading prose sees escapes, not the words. A model whose codes are all non-ASCII (Greek, say) would show only escapes. I ran it on codes `["café","a\u2028b","x\ny","Ｃａｒ"]`. The upside is that the `splitlines()` at `guidelines.py:163` can never split inside a code.
- **S2 (completeness, docs).** `src/gnd/skills/gnd-extract/references/extraction-contract.md:51` still describes the `value_lists` binding as "Blind fidelity checks both the sidecar and supplied bundle." It doesn't mention:
  - the new `gnd verify` refusal when the sidecar and the bundle disagree (`verification_service.py:352`);
  - the different projection serialization. Only `SKILL.md` describes that.
- **S3 (style or hardening).** The disclosure binding depends on the two serializers producing different bytes (`extract/service.py:235`):
  - Blind bundles use the indented `canonical()`; disclosed bundles use the compact `wire.canonical_json_bytes`.
  - A future change that normalizes both to one form would silently remove the binding. The digest-inequality assertion in `tests/test_extract_value_lists.py` does guard this today.
  - Disclosed extractions made *before* this commit, whose sidecar leaves out the flag, still score as blind against a rebuilt blind bundle. That is outside C2, which only covers newly generated sidecars.

## 2. What I checked and found true

**C1: consolidation includes matching pinned and root facts, and pinned ownership is preserved.**
- I reran the round-1 F1 reproduction in memory: `mc1-includes/project.orm.yaml` plus a root fact `component_relies_on_component` reading `{Component} uses {Component}`.
  - `reading_collisions` and `discover_candidates` now report the same `identical` group.
  - The pinned member has `root_owned: False`, and the mixed group carries no `allowed_actions` restriction.
- Parity sweep: for all 262 loadable `.orm.yaml` models under `tests/fixtures` and `src/gnd/examples`, validate's collision groups equal the candidates' `identical` groups. There were 0 mismatches; 2 of those models use includes.
- Groups where every member is pinned get `allowed_actions == ["leave"]`. `_check_assessed_mutation` now enforces `allowed_actions` even when there is no assessment (`consolidation.py:138`). The only other place that sets `allowed_actions` is the nominated-group branch, which always has an assessment, so nothing that used to pass now fails.
- For mixed groups, ownership is protected because `before._included != after._included` raises, and a root model has no way to override or hide an included declaration. Duplicate IDs across scopes are refused (`model/_validation.py:398`). So a merge or demote can only remove the root member.
- The multi-model path (`cross_candidates._signal_model`) builds a `Model` without provenance. Its pinned set is therefore empty, and its behaviour is unchanged.

**C2: both projections enforce the same schema, and new sidecars are bound to their disclosure mode.**
- Across 255 projectable models, the indented and compact serializations parse to equal schemas. Their SHA-256 digests differ in all 255 cases, and the compact serializer raised no errors.
- The paths that are now covered:

  | Command | Bundle | Sidecar | Result |
  |---|---|---|---|
  | `gnd verify` | disclosed | flag omitted | refused, `extraction:binding-mismatch` |
  | `gnd verify` | blind | flag true | refused the same way |
  | `gnd fidelity` | any | flag true | refused before binding |
  | `gnd fidelity` | rebuilt blind | flag omitted, disclosed digest | refused on `projection_sha256` |
  | `gnd fidelity` | disclosed | any | refused (`blind=True`) |

- `verified_bundle` can't be `None` at the new check, because `--artifacts` is required earlier and a failed bundle check returns first.
- Include roots still compare the projection schema semantically, so either serialization passes.
- A `value_lists` value that isn't a boolean is now refused in both modes.

**C3: blind bundles stay compatible and reviewed v1 reports replay.**
- The blind projection still uses the unchanged `canonical()`; the verbalization and applicable set are unchanged.
- On apply, `cli_service.py:921-964` replays with the reviewed kind-report version and limit. Reading collisions are replayed only when the reviewed preview carried them, so previews made before this change still compare equal.

**Standing check (code fitted to its examples).**
- I searched the PR's added `src/` lines for `re.`, `split`, `startswith`/`endswith`, slices and `casefold`/`lower`. The only hits were:
  - `code_dictionary(...).splitlines()`. I ran it on codes containing U+2028, `\n`, `é` and full-width letters; it produced no break, because `json.dumps` escapes them (see S1).
  - The projection serializer swap, which isn't a matcher.
- `exact_reading_key` (`vocabulary.py:39`) is keyed by the rendered reading and the declared role order. The 262-model parity sweep found no divergence.
- The repair commit adds no regular expression or literal-name branch.

## 3. What I could not check

- I did not run the test suite or end-to-end `gnd extract`, `gnd verify`, `gnd fidelity` or consolidation `step`. They write files, which the brief's read-only rule forbids. I checked the binding paths by reading the code and testing the serialization and candidate logic in memory.
- On include-bearing models, a consolidation decision prepared before this change may no longer match the first group the loop selects, because a new score-100 `identical` group can now come first. By reading, that would be refused ("decision differs from the current model or selected group") rather than misapplied. I did not run it.

VERDICT: APPROVE
