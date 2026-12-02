# GF2 r1 review: changes requested

I found one defect: the change breaks an existing test, and the sidecar loader's error message no longer names the bad field. Everything else I tested, including claim C1, held up.

All 27 files listed in the brief match their SHA-256 values, so I reviewed the intended bytes. I made no changes to the repository. Plan mode required a plan file, so I wrote this result to `~/.claude/plans/…7636a1d3….md`, outside the repository.

## 1. Findings

**F1: the sidecar loader's error message no longer names the bad field, and an existing test now fails** (`src/gnd/extract/manifest.py:378-381`)

- **What's wrong:** for both sidecar versions, `_load` now drops the pydantic detail from the `ManifestError` text. The text is now only "`<path> is not a valid ExtractionSidecar`".
- **What someone would see:**
  - `tests/test_extract_manifest.py::test_unknown_field_is_rejected` fails. Running `uv run python scripts/test_affected.py --base bc767685` gives **1 failed, 1026 passed**. Because `test_affected.py` selects this test, T7 is not met as recorded.
  - `gnd verify` sets `extraction.reason` to "extraction sidecar is invalid: …". That reason no longer names the field. The `issues` list still does.
  - `gnd fidelity` reports a malformed case as `reason=f"handoff file invalid: {error}"` (`src/gnd/fidelity/service.py:254`) and passes along no issues. Its output now names no field at all. I confirmed this by reading the code, not by running it.
  - This goes against D1 ("Preserve v1's closed shape and its existing reader behavior"). It also contradicts the updated `extraction-contract.md` §2, which still says an unexpected key is "a rejection naming the key".
- **How to reproduce:** run `uv run pytest -q tests/test_extract_manifest.py::test_unknown_field_is_rejected`. A second route: take the fixture sidecar, set it to v1 and add `"fidelity": 1.0`, then call `read_extraction_sidecar`. Here `str(error)` ends "…is not a valid ExtractionSidecar", while `error.issues` still holds `('fidelity', 'Extra inputs are not permitted')`.
- **Likely reason and fix:** the change probably meant to avoid repeating note or excerpt text in errors, but it dropped the field names too. One fix is to build the message from the issue paths and messages, which carry no input values, so the key is still named. The other is to change the test and the contract wording, which needs the owner's consent.

## 2. What I checked and found true

- **v1/v2 compatibility:**
  - The loader picks the version only when `type(version) is int` and the value is 1 or 2. A boolean, a missing value or 3 is refused.
  - The v1 sidecar keeps `extra="forbid"`, so a v1 file that contains `feedback` is refused.
  - `ExtractionSidecarV2` is a subclass of the v1 class, so fidelity reads the shared fields unchanged.
  - The frozen v1 and v0.6.6 tests pass.
- **Order of checks and output:**
  - Feedback is checked after the existing binding and header checks and before the checker runs.
  - A failure gives exit 3, state `failed` and `extraction:feedback-invalid` with the entry path.
  - Counts are published only when the state is `ran`. The report schema's `dependentSchemas` enforces this.
  - The text line is printed once. In redacted mode nothing is printed.
- **Row and span checks:**
  - Spans are compared with the document's SHA-256, then checked through `canonical_document_text` and `excerpt_matches`. Those enforce the 10 MiB limit, strict UTF-8, NFC normalisation and `start < end`.
  - A document over the limit is refused, because the retained buffer is capped at the limit plus one byte.
  - Row digests use `input_policy.loads(parse_float=Decimal)` and `canonical_json_bytes(exact_numbers=True)` over the population in its original order.
  - The JSON and population byte caps are both 10 MiB, so the second parse cannot falsely refuse a population the loader accepted.
  - A row marked twice, keyed by `(fact_type, row_index)`, is refused, and observation IDs must be unique across both arrays.
- **Claim C1 holds:**
  - In the evidence, `trace.json`'s `proposal_file_sha256` equals the actual digest of `proposal.json`, and `sidecar_sha256` and `population_sha256` match the fixtures.
  - Each operation's `after_sha256` matches `canonical_sha256(after)`.
  - Each operation cites only its own observation's span in its `spans` and `sample_spans`, with samples Atlas/8 and Atlas/Delta/MAE/3. The `s-dataset` entry carries the row locator.
  - The four replays pass. The test that swaps the two traces fails as intended.
- **Pattern checks (the standing check), each input run:**
  - Digest pattern `^[0-9a-f]{64}$` with a 64-hex value plus a trailing `\n`: refused (correct).
  - Text pattern `\S` with a note that is only a non-breaking space: refused (correct, since it is blank).
  - `nearest: null`: refused.
  - `start: 0.0`: refused by strict mode.
  - `extraction_line` renders from the data rather than matching text.
  - I found no pattern fitted to the fixtures.
- **Tests:** the focused suites (feedback, growth, manifest, rf5) pass apart from F1's test: 329 passed, 1 failed.

## 3. What I could not check

- I did not build an include-backed model to test a stretched row on an included fact type. From reading the code, `verify` passes the flattened bundle model, so this looks consistent.
- I did not run the full default suite, only the affected selection.

VERDICT: CHANGES_REQUESTED
