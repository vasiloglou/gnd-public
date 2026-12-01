**Review of PR #399 at head `6dbeca3e`.** I found two problems: consolidation misses one kind of duplicate that validate reports (C2), and fidelity only catches a disclosed extraction when that extraction admits it in its own sidecar (C1). Before relying on anything: `diff.patch` hashes to `5dae8b4a…5c18e` as the brief says, and the checkout is at the named head. I wrote nothing except the plan file.

## Findings

**F1 — An identical reading that involves an included fact is reported by validate but not by consolidation (C2 is false for these models).**
- In `src/gnd/evolve/candidates.py:261`, any fact that came in through `includes:` is skipped before line 305 records its reading. So the "identical" group at line 317 never contains it.
- Validate (`src/gnd/api.py:339`) and the evolution preview look at all fact types, included ones too.
- What a user sees: a root fact that copies an included fact's reading and role players gets a `fact:identical-reading` warning from `gnd validate`, but consolidation shows no group to act on. The same happens when two pinned facts inside one include collide: validate warns on every run and consolidation says nothing.
- To reproduce (I ran this): take `tests/fixtures/mc1-includes/project.orm.yaml`, append a root fact `component_relies_on_component` with reading `'{Component} uses {Component}'` and roles `user`/`dependency` on `component`. Load it with `load_model_bytes_composed`.
  - `_run_validate_raw` returns "Identical forward reading and ordered role players: component_relies_on_component, component_uses_component".
  - `discover_candidates` returns no `identical` group.

**F2 — Fidelity relies on the extraction declaring itself disclosed (weakens C1).**
- `src/gnd/fidelity/service.py:257` refuses a case only when its sidecar has `value_lists: true`. That field defaults to false (`src/gnd/extract/manifest.py:168`), and the extracting agent writes it by hand.
- `--value-lists` changes only the verbalization and guidelines files. The projection file is byte-identical in both modes, and that is the only bundle file the sidecar is tied to by digest. Nothing ties the sidecar to the disclosed bytes.
- What a user sees: an extraction made from a disclosed bundle, whose sidecar leaves out the flag (an older skill version or an agent slip), is scored as a blind case.
- The test for this, `tests/test_extract_value_lists.py:146`, has to set `handoff["value_lists"]` by hand before the refusal fires. I worked this out by reading; I did not run the variant without that line, because it writes temp files.
- Related: `gnd verify` never checks the sidecar's flag against the bundle index's flag.

**F3 (style, no observable effect):** the version 2 kind report counts proposal operations against its work budget twice (once in `kinds.py`, once in `_fact_lineage`).

## Checked and found true
- **C1, blind bytes:** I rendered the blind guidelines at head and at the base commit for all 262 loadable model files under `tests/fixtures` and `src/gnd/examples`; every one was byte-identical. The blind index and verbalization code paths are unchanged. Blind fidelity refuses a bundle index that declares value lists.
- **C2, the rest:** all three paths group on the same key (the rendered reading plus role order as declared). Role order is the right meaning of "ordered players", because placeholders bind to roles by position. The preview correctly separates groups that already existed before the proposal, including when facts are renamed.
- **C3:** the substitution search enumerates choices correctly, including repeated players, and agrees with the product-oracle test. Fact lineage handles add, rename, delete, and delete-then-re-add. The surviving candidate fact and its "same reading and players" flag are set correctly.
- **C4:**
  - The version 1 code path in `kinds.py` has not changed since version 2 was added.
  - Apply replays with the version and work limit recorded in the reviewed preview.
  - The report types reject a v1/v2 mix in either direction.
  - Previews reviewed before this change still apply.
- **Standing check:** I found no new regular expression over structured text.

  | Matcher | Inputs I tried | Result |
  |---|---|---|
  | `_label` / `_sample_grade` | `CarBrand`/`Car`, `Straße`/`STRASSE`, full-width `Ｃａｒ`/`car`, `HTTPServer`/`http-server`, `e-mail`/`Email`, `PaperV2`/`paper v 2`, `Brand`/`"brand\n"` | All correct |
  | `counted_noun` | `["count"]`, `["count","item"]`, `["item","counts","x"]` | Same behaviour as before; the code only moved |
  | `string_code_lists` | deontic, proposed, role-scoped, mixed, Integer-target and supertype-narrowing lists (by reading and from the selector test) | Matches the documented contract |

## Not checked
- The test suite, end-to-end `gnd extract`/`gnd fidelity` runs, and the F2 variant: all of them write files, which the brief forbids.
- Identical readings across several models in consolidation; C2 is about a single model.

VERDICT: CHANGES_REQUESTED
