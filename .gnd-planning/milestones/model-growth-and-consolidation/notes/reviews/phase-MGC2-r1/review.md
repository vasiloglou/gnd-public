The changed test files are still running. The review is otherwise done, and I'll give the full answer when the run finishes.

The answer to the brief's question is yes: a legal display name can make the published readings misleading. It doesn't misbind a group or recover a different destination, but it does break one compatibility case. All 11 file hashes in the brief match, and the three changed test files pass (93 tests). I ran my probes from `/private/tmp/mgc2probe` and wrote nothing to the repository.

## 1. Findings

**F1: a display name that another type already uses is accepted without any warning.** (`src/gnd/evolve/publication.py:114-125`, `src/gnd/evolve/publication_model.py:339`)
- **What's wrong:** the name is only checked for form: it must be printable, trimmed, and free of `{`, `}` and `:`. Nothing checks it against the other type names in scope.
- **Observed:** I set `display_name: "Claim"` on the backend group and the preview was accepted. The merged rendering and each source's `published-model.txt` both read `{Claim:backend} relates {Claim:claim}`, although the two `Claim`s are different types.
- **Nothing reports it:** none of the `effects` fields says anything, and `effects_sha256` is the same as with the correct name.
- **Not caught by the tests:** the operator guide asks for a name "that is true in every source", but nothing enforces that. The new test `test_shared_entity_label_in_each_published_reading` previews this exact case but only checks that the approval changes.
- **What stays correct:** roles are still bound by position and ID, so no data is misbound. The harm is a misleading reading.
- **To reproduce:** `route(tmp, capsys, ["backend"])`, set the name to `"Claim"`, run `--preview`, and look in `verbalization/model.txt`.

**F2: running `--publish` again on a version 2 destination that is already installed now fails.** (`publication.py:407-414` together with `publication_model.py:334`)
- **What's wrong:** when the destination exists, `--publish` rebuilds the preview from the current choices. For a v2 group of entities with different names, that rebuild now refuses.
- **How I tested it:** I installed with the parent code by swapping in the old `Destination`, `_approval_choices` and `_type_equivalences` from c22b795c.

| Command | Parent code | Changed code |
|---|---|---|
| `--publish` again | `already-published` | exit 3 ("provide display_name in version 3") |
| `--recover` | `already-published` | `already-published` |

- **No workaround through version 3:** migrating the choices doesn't help, because they are part of the approval subject, so `--publish` then refuses with "different approval".
- **Impact is limited:** `--recover`, the documented path after an interruption, still works. But `--publish` is no longer idempotent, and the guide sentence "An already installed destination can be recovered using its original receipt" holds only for `--recover` without saying so.

**F3 (style, no observable consequence): names that look the same are not normalized.** A decomposed `"école"` and `"Language  Model"` (two spaces) are both accepted without normalization. I found no case where this breaks anything.

## 2. What I checked and found true
- **Role binding (N2):** the name is added to a copy of the matched group, so the review report is untouched. `_claims` hashes the members and assessment but not the name, so existing decisions still match. `origin-table.json`, `identities.json` and `occurrences.json` are byte-identical under two different names.
- **Readings:** forward readings bind by position and inverse readings by role name. `_reading_label` falls back to the type's ID when a name contains `{`, `}` or `:`.
- **Exact approval (N3):** the choices are inside both the approval subject and `reviewed-proposal.json`. Changing only the name makes the old approval exit 3.
- **Bad input:** a missing name, a non-string, a blank or untrimmed name, non-printable characters, unknown keys, a name on a scalar group, and a partial group all refuse before any destination is created.
- **Installed recovery (N4):** `--recover` returns `already-published` without rebuilding the preview. A stale v2 intent whose destination was never installed is refused by recovery. Installing it needs a new preview, approval and an explicit publish, as decision D3 requires.
- **Order of checks:** the new name checks run after the existing structural and source-scope refusals.
- **Matcher check (code fitted to its examples):** the name check matches the reading placeholder grammar in `vocabulary.py:16`, so I found no input it mishandles. I tried:

| Name | Result |
|---|---|
| `Language` + non-breaking space + `Model` | refused |
| `A` + zero-width space + `B` | refused |
| `Model (LLM)` | accepted |
| decomposed `école` | accepted |
| `Language  Model` (two spaces) | accepted |
| `x]y` | accepted |

- **Older formats:** version 2 entries that are not lists refuse with a clear message, and version 1 is unchanged.

## 3. What I could not check
- **The real ed7adf10 installation:** I didn't re-run the one the results note describes. I rebuilt an equivalent install from the parent's functions instead.
- **Wider checks:** I didn't run the full suite, Ruff or the component checks.

VERDICT: CHANGES_REQUESTED
