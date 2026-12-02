Both repairs fix what they were meant to fix. The installed-replay repair (F2) holds, including against a real install made by the pre-change code, and C1 is met: only a verified installed destination can bring back the old display name. Fresh publication and changed approvals still refuse. The name-collision repair (F1) catches exact matches but misses names that look identical and differ only in their Unicode code points. I'd treat that as hardening, not a blocker.

All 16 files listed in the brief match their SHA-256 values, so I read the bytes the brief names. I wrote nothing to the repository; my probes ran in `/private/tmp/mgc2r2`.

## 1. Findings

**F1 (hardening): names that look the same but are encoded differently get no collision warning.** `src/gnd/evolve/publication.py:305-312`
- **What's wrong:** the new collision check compares names character for character. Two names that are the same Unicode text in different encodings count as different. So do look-alike letters from another alphabet.
- **What I ran:** two entity groups (`work` and `backend`) in the public fixture, each given a display name.

| Names chosen | `display_name_collisions` | How the merged model reads |
|---|---|---|
| `"Modèle"` (NFC) and `"Modèle"` (NFC) | both target IDs listed | two types called `Modèle` |
| `"Modèle"` (NFC) and `"Modèle"` (NFD: `e` + combining accent) | none | two types called `Modèle`, identical on screen |
| `"Scholarly Work"` and `"Сlaim"` (first letter Cyrillic С), next to the existing type `Claim` | none | `Сlaim` and `Claim`, identical on screen |

- **Consequence:** an approver sees the same misleading reading that F1 in round 1 described, and the advisory the amendment added stays silent. The format check accepts both names, because a combining accent counts as printable.
- **Why only hardening:** the spec amendment asks for exact matches only, and keeping the author's spelling is still right. The fix would be to normalise only the *comparison key* (NFC, perhaps with case folding) and leave the published name alone. That does not conflict with rejecting the round-1 normalisation finding (F3).
- **To reproduce:** `route(tmp, capsys, ["work", "backend"])`, set the two display names to `unicodedata.normalize("NFC", "Modèle")` and `unicodedata.normalize("NFD", "Modèle")`, run `--preview`, and look at `effects`.

**F2 (test coverage, style; no observable consequence):** `tests/test_authored_model_acceptance.py:682-707`. The new regression fakes the old install by patching `_merge_equivalent`. It never tests that a tampered tree, reordered choices, a different destination, or an approved-but-unpublished intent refuses. All four refuse in my probes below, so this is a gap in the tests, not in the code.

## 2. What I checked and found true

- **Tests:** the changed test files pass, together with `test_consolidation_publication.py` and `test_consolidation_measurement_review.py` (109 passed).
- **Real replay across versions:** I extracted `c22b795c` with `git archive` and ran preview, approve and publish of a version 2 unequal-name `backend` group with the old code. That installed `LlmBackend`. Then, with the new code:

| Case | Result |
|---|---|
| `--publish` again | `already-published`, same receipt digest |
| `--recover` | `already-published` |
| Same members in reversed order | exit 3, "provide display_name in version 3" |
| One byte appended to `verbalization/model.txt` | exit 3, "publication tree differs from the committed receipt" |
| Byte restored | `already-published`, receipt unchanged |
| Same version 2 choices against a different destination (`--preview` and `--publish`) | exit 3 asking for `display_name`; nothing created |
| Approved under the old code but never published (destination absent) | `--publish` exits 3 asking for `display_name`; `--recover` exits 3 with "no durable publication intent" |

- **C1 reading:**
  - Old names are rebuilt only when publish meets an existing destination (`publication.py:419-423`), after `_inspect` has checked the receipt digest against the journal intent and the whole file tree against the receipt.
  - The choices must equal the installed approval's choices and every entry must still be a plain member list (`:279-280`). An install approved under version 3 can never trigger it.
  - The rebuilt preview must still match the intent's `preview_sha256` and the recorded approval.
  - Fresh, absent-destination and recovery paths never pass `installed_choices`.
  - A numeric value that Python treats as equal but that serialises differently (`1` vs `1.0`) would change the preview digest, so it fails closed.
- **F1 discharge for exact names:**
  - The advisory goes into `effects`, so `effects_sha256` binds it to the approval.
  - Both groups choosing the same name, and a name matching an existing type (`Claim`), list all the target IDs.
  - Choices without a display name never add the key, so the bytes of installed version 2 previews are unchanged, which is what keeps the replay above byte-identical.
- **Matchers I tried (code fitted to its examples):**
  - The new code adds no regular expression, split or slice.
  - The collision check is a dictionary lookup on the exact name. I tried exact, case-differing (`"claim"` vs `"Claim"`: no warning, but visibly different, so not a finding), NFD-vs-NFC and Cyrillic homoglyph names; the last two are F1.
  - The replay gate `isinstance(entry, list)` holds for every legal version 2 entry.

## 3. What I could not check

- I didn't use the `ed7adf10` installation the results note describes. I made an equivalent real install from `c22b795c`, which I believe has the same publication code.
- I didn't replay an interrupted rename (destination present, intent not yet completed) across versions. Reading the code, it takes the same verified path as a completed install.
- I didn't run the full suite, Ruff or the component-index check.

VERDICT: APPROVE
