# NI2 r1 review: v6 nested includes, `599f4098` to `3863df48`

**Short answer:** Mostly yes, but not fully. The v5 contract holds, unadapted consumers refuse v6 roots, and the limits and authentication order match the spec. Two parts of the "authenticated bounded composition" claim break on legal inputs (F1 and F2 below).

**Hash check:** all nine files named in the brief match their SHA-256. I edited no repository file. Two side effects: `uv run` created `.venv/` in the tree, and my probe inputs are in temporary directories under `/private/tmp/ni2*`.

## 1. Findings

**F1 — `src/gnd/model/_includes.py:412-417, 474-481` (important).** The check that stops a child from being the root's own file compares path spellings only. `seen_paths` holds the root as `Path(Path(source).name)`. The root's device and inode are never added to `seen_inodes`, so a child that names the root's file by another spelling gets through.
- **Inputs (run on this Mac):** I called `load_model_bytes_composed` inside `nested_resolution()` with in-memory v6 root bytes, `source=<dir>/paper.json`, and one include pinned to the on-disk `paper.json`.
  - Path spelled `paper.json` (the committed test): refused with `include:cycle`.
  - Path spelled `PAPER.json`, which the case-insensitive filesystem resolves to the same file: **accepted**, with `included=[('["loop"]','PAPER.json')]`.
  - Path `other.json`, a hard link to `paper.json`: **accepted**. This happens on any filesystem.
- **Consequence:** the guard the test `test_ancestor_path_guard_after_authentication` documents only works for one exact spelling. The spec asks for device/inode identity for live aliases. Inside the tree the inode check does catch the same aliases: an in-tree `A.json` alias was refused with `include:shared-dependency`.

**F2 — `_includes.py:161-163`, reached through 506-507.** When an intermediate layer attaches a constraint to a fact type that doesn't exist, the refusal path is `$.fact_type_constraints[0]` with no layer named.
- **Input:** a root with no `fact_type_constraints` includes `area`. `area` includes a vocabulary and attaches a constraint to `fact_type: "missing"`.
- **Output:** `('include:unknown-target', '$.fact_type_constraints[0]')`.
- **Consequence:** the error points at the root, which has no attachments. The spec says refusal locations must "include the declaring path and faulting edge". The path should carry `includes[["area"]]`.

**F3 — `_includes.py:412` (low, latent).** The resolver takes the root's identity from the bare file name, which assumes `source` sits directly in the `root` directory.
- **Input:** `load_model_bytes_composed(..., source=t/sub/paper.json, root=t)`, with a distinct vocabulary at `t/paper.json` pinned as `paper.json`.
- **Output:** v5 accepts. v6 refuses with `include:cycle`, which is false.
- Today only `validate` enables nested resolution, and it goes through `load_model`, where `source` is always directly under the root directory. So nothing current hits this, but the public bytes entry point mis-resolves when a caller turns nesting on.

**F4 — `src/gnd/api.py:949-954` (low, mismatch with the docs).** `gnd diff` on a v6 include root exits 3 with `ERROR: diff:invalid-model:ModelValidationError` in both text and `--format json`. The new section of `representation-format.md` says consumers without nested support refuse with `include:unsupported-route`. Diff does refuse, but the documented code never appears.

**F5 — style.** At `_includes.py:428` and `:513`, the `invalid-included-model` detail keeps only the rule id. The v5 path at 249-253 also gives the issue path and a default hint. This only makes diagnostics less specific.

## 2. What I checked and found true

**Tests**
- `tests/test_nested_model_includes.py`: 15 passed.
- v5 include, flatten, VG3 and validation suites (11 files): 489 passed.
- `test_T22_scaling_and_quadratic_mutant` (a timing test) failed once while running alongside the other suites. It passed 3 of 3 times on its own, so I read it as load-sensitive rather than a regression.

**v5 contract**
- The v5 `compose` path is untouched apart from `parse_declarations` now accepting 6. A v5 document never reaches that change, because version 6 is routed off first.
- `_merge` with `inherited=None` behaves as before.
- A v5 root still refuses a v6 child.

**Unadapted consumers (CLI runs on a copy of the corpus)**
- `validate` exits 0.
- `coverage`, `synth`, `codegen`, `extract` and `flatten` exit 3 with `include:unsupported-route`.
- `diff` exits 3 with the code described in F4.
- No `--out` directory was created by any of them.
- Every other direct `parse_declarations` or composed-view caller still reaches `compose` without nested resolution enabled, so each refuses: `evolve/_includes`, `consolidation_inputs`, `judgments`, `discover`, `publication_checks`.

**Resolver behaviour**
- Limits: the depth check (`len(parent.ids) >= 8`), the 64-edge count before any read, 8 children per layer from `parse_declarations`, and the per-file cap `min(10 MiB, 32 MiB − total)`.
- Order: hash checks run before parsing across a sibling set, and graph discovery is breadth-first before postorder validation.
- Composition: own elements come before child subtrees, and attachments run from the innermost layer outward. In my probe, the root attached to a grandchild fact and got the `model` origin, while grandchild elements kept `includes[["area","v"]]` with their authored addresses.
- Source rules: an unattended grandchild is refused at `includes[["area","u"]]`. A collision between sibling subtrees names both owners.
- A v2 child that declares `includes` is refused.
- A v6 root with attachments but no includes is refused by the schema rule `fact_type_constraints → includes`. Its code is `jsonschema:required`, not v5's `include:declaration`. That is a difference, not something I'm calling a defect.
- The two schema files are byte-identical.

**Standing check (code fitted to its examples)**
- No new regular expression was added.
- The identity keys are built with `json.dumps` over an id tuple, and ancestry is a tuple-prefix comparison. Both are sound.
- The path comparison `child.path in seen_paths` was the one suspect matcher. The case-alias and hard-link inputs in F1 break it for the root, and the subdirectory-source input in F3 breaks it for the root's identity. In-tree aliases are covered by the inode check.

## 3. What I could not check

- **Historical (captured-bytes) v6 resolution:** no current route reaches it; it belongs to NI3.
- **Peak memory on the deep and wide shapes:** I only observed wall time; the whole test file ran in 2.7 s.
- **Case-sensitive filesystems such as Linux:** not run. F1's case-alias input there would read a different, non-existent file, but the hard-link input applies everywhere.
- **Full default suite:** not run.
- **Code-path inventory beyond the CLI routes above:** not done.

VERDICT: CHANGES_REQUESTED
