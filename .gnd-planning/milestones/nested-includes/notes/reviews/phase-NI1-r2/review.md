## NI1 phase review (r2): the confirmation round over `3dc2778e` → `86168f45`

**Answer:** All six earlier findings (F1–F6) are backed by the repaired diff. Three NI1 criteria still lack support:

- **Case H:** it is only covered indirectly.
- **Phase exit record:** the recorded gate outcomes and the owner decisions have no home yet.
- **Case A:** the inventory still cites no test by name.

Everything else I checked holds. The open items are completeness gaps, not correctness defects.

**Hash check:** all 13 files match the SHA-256 values in the brief. The committed `diff.patch` is byte-identical to `git diff 3dc2778e HEAD` once the untracked r2 directory is excluded.

### 1. Findings

**F1: Case H is only partly supported (completeness).**
- **Where:** `notes/NI1-inventory.md:19` ("H uses IR2 T1, T10 and T11 plus the new wire digest assertions") against spec §8, row H.
- **What's missing:** the spec asks for the same root flattened twice into separate directories, with the sidecar's root and include digests compared against an independent SHA-256. No test does either.
  - IR2 T1 compares the CLI output with in-process `flatten_model`. That is one CLI run, not two runs into separate directories.
  - IR2 T10 checks the stdout JSON digests, not the fields inside the record.
  - The new test in `tests/test_mc1_model_includes.py` pins the whole record as one constant SHA-256 (`ee21b5dc…`). That fixes the embedded `root_sha256` and `includes[].sha256` only indirectly. The values were recorded from the output, not derived independently.
- **Behaviour today:** I ran the probe `/private/tmp/ni1r2-probes/probe_h.py`. Two flattens into `a/` and `b/` gave identical flat and record bytes. The record's `root_sha256` (`2aaa790a…`), its `includes[0].sha256` (`d136fc51…`) and its `flat_model_sha256` (`17eef09d…`) equal independent SHA-256s of the files.
- **Consequence:** the behaviour is fine, but nothing asserts the comparison H names. A contributor following the inventory cannot point to it.
- **Fix:** about five assert lines in the layered test: flatten a second time to `out2`, compare the bytes, and compare the parsed record fields with `hashlib.sha256` of the root and the vocabulary.

**F2: the spec's exit-record items have no home in the diff (completeness).**
- **Where:** spec §7, §8 ("Record exact outcomes and test paths for A–H"), §10 and §11, plus plan §10.
- **What's missing:**
  - **Gate outcomes:** no file records the outcomes of the focused pytest run, the structural guard, `test_affected.py` or `ruff`.
  - **Ruff baseline:** `evidence/NI1/baseline-ruff.txt` reproduces exactly (see §2), but no file references it, and it doesn't record its command or commit.
  - **Version number:** the inventory calls v6 "proposed" without labelling it ruled or open.
  - **Unattended layers:** "The imported source policy reuses…" is the only text on this decision, and it links no evidence.
  - **Diff size:** no measured diff size is recorded.
- **Consequence:** under spec §6 the phase can't exit yet. Neither owner decision due at NI1 exit has its evidence linked. If the phase record is planned for phase close, this is expected rather than an error.

**F3 (minor): Case A still names no test.**
- **Where:** `NI1-inventory.md:19`, "Case A uses MC1's composed and attachment origin cases". This text was not touched by the repair.
- **Candidates:** `test_T1_composed_content` (:118), `test_T7_attachments` (:179), `test_T39_metadata_and_origins` (:274) and `test_T44_anonymous_origin_and_source_direction` (:569).
- **Consequence:** a reader has to guess. This is the same kind of gap r1-F4 fixed for Case F.

**F4 (minor): the route-identity table leaves out deontic notes and publication ownership.**
- **Where:** `NI1-inventory.md`, the "Route identities and rollout witnesses" table.
- **What's missing:** the first table lists "Consolidation, deontic notes and publication ownership". The new table keeps only "Consolidation". Spec §6 asks for this "for every route".
- **Consequence:** NI3 has no witness assigned for deontic-note or candidate ownership.

### 2. What I checked and found true

- **r1-F1 is supported.** The test now re-includes the flatten record as a fourth child. It pins `include:forbidden-section: includes`, the same refusal as the nested root, so the fact that the two can't be told apart is now recorded.
- **r1-F2 is supported.** I tested the inventory's statements about current v6 behaviour:
  - A real-path v6 root refuses at `parse_declarations` (`_includes.py:63`). `validate`, `flatten`, `extract`, `check` and `coverage` all exit 3 with `ERROR at $: include:declaration`.
  - `flatten` and `extract` create no output directory.
  - Unrooted `load_model_bytes` returns `include:unresolved`.
  - `declares_includes` (`_includes.py:57`) tests whether the key is present before any version check.
- **r1-F3 is supported.** `MAX_MODEL_BYTES = 10*1024*1024` is at `_parsing.py:27`. The cap of `32*1024*1024` at `_includes.py:216` sums the bytes of the direct includes and excludes the root, matching "direct include set".
- **r1-F4 is supported.** `test_same_malformed_child_hash_precedes_parse` writes `{` once and changes only the pin. The stale pin gives `include:hash-mismatch` and the correct pin gives `include:parse`. Both exit 3 with empty stderr, matching spec §4's ordering rule.
- **r1-F5 is supported.** `python3 static_shapes.py` prints `chain 3 3 1 413` and `wide 64 2 8 11024`, matching the inventory.
- **r1-F6 is supported.** stdout is compared verbatim and stderr must equal `b''`.
- **Test runs:**
  - The three focused suites ran in a scratch copy: 200 passed. Two tests (`T50`, `T51`) failed only because the copy had no `.git`. With `GIT_DIR` pointing at the real repository, both pass.
  - The two new or changed NI1 tests pass.
- **Ruff:** `ruff check` on the copy reproduces `baseline-ruff.txt` byte for byte (16 errors, none in changed files). The changed files are clean.
- **Code fitted to its examples (standing check):**
  - No production code changed.
  - The test's matchers are exact-equality comparisons and pathlib's `relative_to(...).as_posix()`. They contain no regex, split or slice.
  - `static_shapes.py` only builds JSON; it parses nothing.
  - I ran the exact stdout comparisons against a v6, a v4 and a v5 root. Each refused with a distinct line, or loaded in the v5 case, and none of these false-matched.
  - Its "peak fan-out" column prints the input parameter (`max(fanout)`) rather than a measured value. That is style only; I found no input where it differs from the real topology.

### 3. What I could not check

- **Full structural guard and `test_affected.py`:** not run. They are suite-wide and aren't needed to answer this question.
- **The owner's or coordinator's rulings:** I found no phase or exit record (see F2).
- **Disclosure of side effects:** my first `uv run` created an empty, gitignored `.venv` in the reviewed tree. `git status` is unchanged. I then did all runs in the copy at `/private/tmp/ni1r2-review-run`, with probes in `/private/tmp/ni1r2-probes`. Nothing was edited, staged or committed.
- **Pre-existing behaviour, not in this diff:** under a symlinked parent, such as macOS's `/var/folders` from `tempfile.mkdtemp()`, `validate` reports `include:unreadable` for v4, v5 and v6 alike. That is the loader's fallback route at `model/__init__.py:469`. Anyone reproducing the refusals should use a real path, as pytest's `tmp_path` does.

VERDICT: CHANGES_REQUESTED
