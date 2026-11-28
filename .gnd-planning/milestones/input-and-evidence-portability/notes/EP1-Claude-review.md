C1 holds for the coordinates the matrix lists, but the claim that missing or altered fields must fail does not hold in general. The digest matcher leaves out some digest fields entirely, and the five factor trials (host, extension, contract, candidate, clock) never check which files exist, so a missing file can go unnoticed.

The SHA-256 of all three named files matches the brief. The tests pass as committed: `.venv/bin/python -m pytest tests/test_session_evidence_portability.py` gave 4 passed in 49s. Some probes ran the test module's own `measure`, `digest_coordinates` and `differences` inline from stdin; I wrote no scratch files. The only file I wrote is the plan file, which plan mode requires; it holds a short copy of this review.

## Findings

**F1 — `tests/test_session_evidence_portability.py:28` and `:32`: the matcher misses legal digest shapes that the evidence actually contains.**
- **What's wrong:** a value counts as a digest only if its key ends in `sha256` or the value is exactly 64 lowercase hex characters. Digests stored under `*_digest` keys or written with a `sha256:` prefix are never pinned. I ran the real baseline evidence and found these:
  - `sha256:<hex>` values under `model_digest`, `operations_digest` and `transition.model_digest`. These are in `attempts/0002/verifier/walk.json` and `candidate/steps.json` (v6) and `verifier/work.json` (v7).
  - `invocation.version = "<version:sha256=<hex>>"` in v7's `attempt.json`.
  - Null `assurance.*_digest` fields (`scope_digest`, `semantics_digest`, `proof_digest`, …) in the verifier and feedback files.
  - The null entry inside `case_payload_sha256s`, because that key ends in `sha256s`, not `sha256`.
- **Inputs I ran directly through `digest_coordinates`:**
  - `{"model_digest":"sha256:<hex>"}` returned `{}`. It should return one coordinate.
  - `{"version":"<version:sha256=<hex>>"}` returned `{}`.
  - `{"case_payload_sha256s":[["w",null]]}` returned `{}`.
  - `{"scope_digest":null}` returned `{}`. Going from `{"assurance":{"scope_digest":null}}` to `{"assurance":{}}`, `differences` raised nothing. This is the exact "absent vs. null" case that `test_comparison_detects_absent_and_null` claims to guard; it only works for keys ending in `sha256`.
- **Consequence:** if a factor changed a model or operations digest, or one of these fields disappeared, the test would stay green.

**F2 — `:124` and `:105`: which files exist is pinned for the baseline only.**
- **What's wrong:** no trial's file set is compared with `matrix["leaves"]`, and comparisons only look at fields inside JSON files that carry digests.
- **What I ran:** I removed one digest-free JSON file from the real `candidate` trial output, `attempts/0001/verifier/walk.json` (v6) and `attempts/0001/candidate/candidate.pop.json` (v7). `differences` raised nothing.
- **Also unasserted:** the extension trial's expected file change (`portable.txt` → `portable.bin`). It does happen, but nothing checks it.
- **Consequence:** a trial that silently drops or adds an evidence file passes.

**F3 — `:130–143`: fields that are not digests are never compared.**
- **What's wrong:** comparing the real trial outputs with the baseline, I found fields that change but are only covered indirectly through digests, or not at all:
  - host and extension change `media_type`, `path` and `launch_intent.size_bytes`;
  - clock changes `elapsed_seconds`, `started_monotonic` and `ended_monotonic`.
- **Consequence:** if a factor changed one of these fields in a way no digest covers (for example `elapsed_seconds` in the host trial), nothing would fail. The claim holds only for the digest coordinates, not for "fields" in general.

**Style (no observable failure):**
- The extension trial is not a single factor. Renaming the file to `.bin` also changes its `media_type`, so the matrix can't separate the effect of the path from the effect of the media type.
- Coordinates are addressed by array index, for example `candidate_inventory.files[3]`. The extension trial passes partly because `.bin` and `.txt` sort into the same position. A rename that changed the sort order would move entries between indices.

## Checked and found true
- The root (relocated) trial produces evidence byte-identical to the baseline.
- Every coordinate listed in the matrix moves only under the factors it names and stays the same under the others. This covers host, candidate, clock and contract (`:131`) plus extension (`:143`), for v6, v7 and v8.
- `changed` is non-empty for every trial.
- A pinned field that goes missing, or whose value changes (including null to a digest), fails through `differences`' key-equality check.
- A misspelled factor name in the matrix fails on its own, because that coordinate would then be expected to stay unchanged.
- Uppercase hex under a key ending in `sha256` is still captured.
- The patched `mimetypes.guess_type` really takes effect, since the host trial does change the outputs.

## Not checked
- Whether simulating "host" by patching `mimetypes` represents a real host difference.
- Non-JSON files with embedded digests (for example `judgment-authority/model.orm.yaml`): I didn't open them.
- My inline run for v8 crashed on my own temp-dir symlink (`/var` vs `/private/var`), not on the code under review. v8 itself passes under pytest, so my extra probes cover v6 and v7 only.

VERDICT: CHANGES_REQUESTED
