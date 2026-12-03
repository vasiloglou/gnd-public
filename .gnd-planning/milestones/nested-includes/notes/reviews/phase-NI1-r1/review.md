# NI1 review (phase-NI1-r1)

**Answer:** Only partly. The claim C1 holds for the three refusals the test exercises. But the "nested" refusal is not specific to nested models, and the inventory leaves out several things the spec requires. I'm asking for changes.

All four files match the SHA-256 values in the brief. Change under review: `e97b986a`..`3dc2778e`, which adds 65 lines: the inventory note and one test.

## 1. Findings

**F1 — the "nested" refusal is not specific to nesting, and the second emitted file was never included.**
- **Where:** `tests/test_mc1_model_includes.py:785-795`, with the check itself at `src/gnd/model/_includes.py:224-230`.
- **What's wrong:** The forbidden-section check runs before any structural check. So any JSON child with a top-level `includes` key is reported as `include:forbidden-section: includes`. That includes the flatten record `project.orm.flattening.json`, which is not a model at all.
- **Spec gap:** Spec §6 asks for "re-inclusion of both emitted bytes". The test only re-includes the flat model, not the record.
- **Consequence:** I pinned the record under the same `paper.orm.json` wrapper with its real SHA-256. `validate` and `check` both exited 3 with `ERROR at includes[area]: include:forbidden-section: includes [include:forbidden-section]`. That is byte-identical to the nested-root case. So this message cannot tell nesting apart from pinning the wrong kind of file. NI1 also leaves no baseline for how that refusal will change once NI2 allows `includes`.
- **Reproduce:** Run the new test's steps with `child = out/'project.orm.flattening.json'`.

**F2 — the route inventory is missing the per-route fields the spec requires.**
- **Where:** `NI1-inventory.md:7-17`.
- **What's wrong:** Spec §6 says "For every route record its current version behavior, wire identity, existing witness, interim v6 refusal and the NI3 test that would authorize support." The table has three columns: consumer, evidence/owner, and V6 verification.
- **Consequence:** No row states what the route does today with a v6 input, which wire digest identifies it, or which NI3 test unlocks it. A contributor cannot rebuild the inventory to the spec's own exit test.

**F3 — the current size caps are not recorded.**
- **Where:** `NI1-inventory.md` as a whole.
- **What's wrong:** Spec §4 says "Record the current per-file and set caps for NI2's at-limit and timed cases." The inventory gives neither value:
  - 10 MiB per file (`src/gnd/model/_parsing.py:27`, `MAX_MODEL_BYTES`)
  - 32 MiB per include set (`src/gnd/model/_includes.py:216`)
- **Consequence:** NI2's at-limit cases have no recorded baseline.

**F4 — the Case F mapping is wrong and ambiguous.**
- **Where:** `NI1-inventory.md:19`.
- **What's wrong:** Case F is "wrong pin on malformed child versus correct pin on the **same** malformed child".
  - MC1 T10 corrupts a well-formed child by appending a newline. That child is not malformed.
  - "T21" names four tests: lines 186, 298, 671 and 714.
  - The correct-pin parse refusal is in `test_T12_parse` (line 156), which the inventory does not cite.
  - No test uses one malformed child for both outcomes.
  - The input-band-3 exit code is only covered by `test_refusal_cli_matrix`, which is also not cited.
- **Consequence:** A reader following the inventory cannot find Case F's evidence.

**F5 — the workload measurements cannot be regenerated.**
- **Where:** `NI1-inventory.md:21-27`.
- **What's wrong:** No generator is committed. The text does not fix the leaf's keys, the model ids, the include ids or the paths, and the byte counts depend on all of them.
- **Consequence:** A literal reading gives a different number. Leaf `{version:4, model_id, object_types:[], fact_types:[]}`, with intermediates pinning `<id>.orm.json`, serialized as sorted, compact JSON plus a newline, gives 364 bytes for the chain, not 413. The exit test says "another contributor can regenerate…".

**F6 (style) — refusals are checked as substrings, not verbatim.**
- **Where:** `tests/test_mc1_model_includes.py:795`.
- **What's wrong:** The test checks for a substring anywhere in stdout and stderr together. It does not check the verbatim refusal line, the stream it appears on, or the issue path `includes[area]`. Spec §6 asks for verbatim refusal output.
- **Why only style:** With a single include I found no input where this lets a wrong result through.

## 2. What I checked and found true

- **The three refusals are distinct on genuine pins.** The pins are SHA-256 of the actual bytes, otherwise `hash-mismatch` would fire first. The nested root, the flat projection and the derivative give `forbidden-section: includes`, `forbidden-section: rejected_proposals` and `invalid-included-model: version`. All exit 3 under `validate`, and under `check` for the first two.
- **The `version` detail really means "version only".** `_includes.py:237-238` emits the bare `version` detail only when there are no structural or semantic issues. Probes on the same derivative:
  - version 4 is admitted (exit 0)
  - version 6 or `"5"` → `jsonschema:enum at $.version`
  - version removed → `jsonschema:required`
  - version 5 with a bad role → `semantic:role-ref…`
  
  None of these match the Case D assertion, so it does discriminate.
- **The record is consistent with the pinned files.** Its `flat_model_sha256` and its include `sha256` equal the pinned flat and vocabulary digests. The pinned record hash therefore fixes them, although the test does not derive them separately.
- **The schema claims hold.** `src/gnd/schema/orm-meta.schema.json` and `src/gnd/skills/gnd-orm-core/references/orm-meta.schema.json` are identical (`01368ad6…`). They allow versions 1–5. `operations` allows {2,3,4,5}, `reference_populations` allows {4,5}, and `includes` requires exactly 5.
- **The cited cases exist and do what's claimed:** VG3 T1 and T4, MC1 T25, and IR2 T1, T10 and T11.
- **Tests pass:** the new test plus MC1 T10, T21 and T25 (7 passed).
- **Standing check (code fitted to its examples):** there is no production change. The new test adds no regex, split or slice over structured text; `relative_to(...).as_posix()` uses pathlib. The one matcher is the `message in output` substring. I tried it against v4, v6, string `"5"`, missing version and v5 with a bad role (all correct), and against the record re-inclusion, which is F1.

## 3. What I could not check

- **Phase record, owner rulings, full test runs.** I found no phase record, so I couldn't check:
  - whether the owner rulings on the version number and on reusing unattended vocabularies (§7) are recorded as rulings or left open — the inventory only says "proposed";
  - whether the full structural guard, `test_affected.py` and `ruff` were run. I did not run them myself, to keep the review read-only.
- **Exact measurement shapes:** I couldn't confirm the shapes behind 413 and 11024 bytes (see F5).

VERDICT: CHANGES_REQUESTED
