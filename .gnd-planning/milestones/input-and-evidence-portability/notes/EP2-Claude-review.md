I recommend changes to EP2 (CHANGES_REQUESTED). The read-bounding approach is sound and valid inputs come back unchanged, but the staged bytes break two architecture gates and two other tests. One growth-after-stat path also escapes the cap the inventory claims for it, and several public error strings changed.

**About the bytes.** Every hash in the brief matched when I started. Since then the working tree has changed under me: `src/gnd/commands/exp.py`, `cli-successors.json` and `tests/test_portable_input_acquisition.py` now differ from their listed hashes, and `src/gnd/exp/session_contract.py` (not listed) has new changes. The staged index still reproduces `diff.patch` exactly (same SHA `1b745cf3…`). I exported that index to `/tmp/ep2rev/tree` and ran everything below against it, comparing with a clean copy of `3c4799ff` in `/tmp/ep2rev/base`.

## 1. Findings

**F1. Two architecture gates fail** — `src/gnd/commands/exp.py:154`
- **What's wrong:** the new lazy `from gnd.safefs import read_bytes_bounded` breaks the entrypoint import rule.
- **Consequence:** `tests/test_rf5_commands.py::test_entrypoint_rule_covers_all_groups_and_rejects_forbidden_imports` and `tests/test_rf8_structure.py::test_graph_and_each_dirty_direction` both fail with the violation `{'from': 'gnd.commands.exp', 'to': 'gnd.safefs', 'kind': 'lazy', 'line': 154}`. Both pass at base.
- **Reproduce:** in the exported tree, `PYTHONPATH=src:tests pytest tests/test_rf5_commands.py tests/test_rf8_structure.py` → 2 failed, 276 passed.
- **Note:** the newer working tree has already switched this to `read_regular_bounded`, but that is not the reviewed change.

**F2. Session contract still accepts cap + 1 bytes when the file grows after stat** — `src/gnd/exp/session_contract.py:1311` (unchanged in the patch)
- **What's wrong:** `stream.read(MAX_SESSION_CONTRACT_BYTES + 1)` is never followed by a length check.
- **Consequence:** the inventory (line 14) says the contract reader uses a 1 MiB bounded descriptor, and the spec requires growth after stat to be bounded. With `session_replay` now reusing this reader's digest, an over-cap contract is accepted and hashed.
- **Reproduce:** `/tmp/ep2rev/probe/contract_growth.py` sets the cap to 20 and appends one byte during the read. It prints `ACCEPTED {'schema_version': 6} file bytes now 21 cap 20`; it should raise `SessionContractError`.
- **Note:** the newer working tree adds the missing check; the staged bytes don't have it.

**F3. Mutation pin left pointing at old code** — `src/gnd/architecture.py:188`
- **What's wrong:** adding `depth = 0` to `_preflight_yaml` removed the snippet that mutation `M-HELP-yaml-guard-gnd-architecture-preflight-yaml` (`tests/fixtures/rf1-pins/mutations.json:778`) looks for, and the pin wasn't updated.
- **Consequence:** `tests/test_rf1_pin_harness.py::test_mutation_table_rows_of_their_own` fails with `snippet occurs 0 times in src/gnd/architecture.py`. It passes at base.

**F4. Read-counting test now fails** — the new frontmatter reader in `src/gnd/exp/frontmatter.py:148` goes through `os.read`
- **Consequence:** `tests/test_exp_close_work_gate.py::test_an_oversized_result_is_refused_without_reading_past_the_cap` fails with `read 368 bytes … under a 64-byte cap`. The test patches `os.read` for the whole process, so the SPEC.md read and the result read (65 bytes, correct) are added together.
- **Assessment:** the product behaviour is right; the test's counting assumption is what broke. It is still a failing gate that needs updating (count only the result descriptor). It passes at base.

**F5. Standalone validator changed its public error text** — `src/gnd/skills/gnd-model-from-text/scripts/validate_model.py:134-138, 211`
- **What's wrong:** the spec says to keep historic error forms. The exit codes are kept; the text is not.
- **Reproduce (old vs new script, same inputs):**
  - Alias model, old: `… uses an anchor/alias ('*x') — aliases are rejected for untrusted input (alias-amplification defense)`
  - Alias model, new: `… uses a refused alias '*x'`
  - 10 MiB+4 model, old: `model file big.orm.yaml is 10485764 bytes, exceeding the 10485760-byte cap for untrusted model input`
  - 10 MiB+4 model, new: `model file big.orm.yaml exceeds the 10485760-byte cap`
  - The event-budget message also lost `for untrusted input`.
- **Consequence:** exit codes stay 65 and 1, and the existing tests only look for the substrings `alias` and `parse-event budget`, so nothing catches it. Anyone matching the old text breaks.

**F6. Other validators changed their message text too (bands kept)**
- **`src/gnd/measure/service.py:98`:** a malformed `index.json` used to give `could not read <path>: <err>` and now gives `index.json is not valid JSON: <err>`; exit stays 3. Non-UTF-8 input is now handled; at base it would have escaped uncaught.
- **`src/gnd/fidelity/doccheck_service.py:116`:** an over-cap applicable set now prints `VIOLATION applicable-set: <path> exceeds the …-byte cap` in place of the old `… is not a readable applicable-set artifact (…)` text.
- **`src/gnd/rai_import.py:124`:** at depth 129 the message changed from `document nesting exceeds the 128-level import cap` to `ValueError: YAML depth cap exceeded`. The rule id `rai-import:parse` and the accept/refuse boundary are unchanged (shown by running base vs staged).
- **Severity:** low. I'd either accept these explicitly in the inventory or restore the wording.

**F7. Review finalize puts the same over-budget condition in two exit bands** — `src/gnd/review/service.py:250-256`
- **What's wrong:** an oversize synthesis caught at the stat check exits 3. One that grows past the cap after stat raises `ArtifactError` and exits 74 (`EXIT_IO`).
- **Severity:** I only read this, I didn't run it. The inventory scopes the exit-3 promise to "at preflight", so it is disclosed, but it conflicts with the spec goal that an over-budget input gets its owning validator's band.

**F8. Committed census does not match the reviewed tree** — `parse-sites.tsv`
- **What's wrong:** rerunning `intake_census.py` on the staged tree gives different line numbers in 5 rows:
  - `commands/exp.py`: 327/369, but the file says 328/370.
  - `session_contract.py`: 1331/1335/1706, but the file says 1328/1332/1703.
- **Consequence:** the TSV was generated from a different tree state, so it isn't reproducible from the bytes under review.

**Style (no breaking input found):**
- `rai_import.py:124` uses the literal `max_depth=129` where it could derive it from the 128-level constant.
- `verify_migration.py` hard-codes 64 and 1,000,000. Being standalone justifies duplicating the logic, not the unnamed numbers.

## 2. What I checked and found true
- `safefs.read_bytes_bounded`:
  - it reads at most cap + 1 bytes, also when the OS returns short reads (covered by the new test);
  - it follows symlinks and refuses FIFOs via `NotRegularFileError`, which is an `OSError`, so callers' existing `OSError` handling still applies.
- **Newline handling, compared against the old `read_text` behaviour:**
  - The `\r\n`/`\r` replacement in `read_utf8_bounded` matches Python's universal newlines.
  - Frontmatter files with CRLF and with lone CR line endings (including a block scalar and a multi-line quoted scalar) gave identical `(mapping, body)` under the base and staged readers.
  - `_is_fence` still works when the `\r` is kept.
- **Header cap:** it is checked before the alias/event/depth walk, and the first limit crossed in stream order wins (depth before alias and vice versa, per the tests).
- **Depth limits keep their old accept/refuse boundaries:**
  - RAI accepts 128 nested levels and refuses 129;
  - recovery accepts 64 and refuses 65;
  - the model guard's depth 64 matches the existing `_parsing.py` limit.
- **Callers that already refuse symlinks or check the path first:**
  - Install already refused a symlinked receipt, so the no-follow read doesn't change link policy.
  - `close.py` reads a path that `resolve_evidence_path` has already resolved, so `O_NOFOLLOW` only matters in a race.
- **Session replay:** its reused digest is computed over the same bytes the reader parsed.
- **Tests:**
  - `test_portable_input_acquisition.py` passes.
  - Across about 20 suites for the touched readers, 811 passed and 4 failed. Two of those failures (`test_mutation_table_covers_every_pin_node` and `test_existing_terminal_evidence[2]`) also fail at base, so they aren't caused by this change.

## 3. What I could not check
- **The working-tree revisions:** I judged the staged bytes the brief names, not the later fixes in the working tree.
- **The full test suite:** I only ran the targeted suites.
- **Linux:** I ran nothing on Linux (where `O_NONBLOCK` on FIFOs and `os.read` short reads behave differently).
- **Census completeness:** I didn't check that the census covers every reader beyond what its stated scan rule finds. The inventory itself says it is a bounded census, not a full list.

VERDICT: CHANGES_REQUESTED
