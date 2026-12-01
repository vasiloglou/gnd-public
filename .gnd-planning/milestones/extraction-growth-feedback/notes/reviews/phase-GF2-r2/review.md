I recommend approving GF2. The F1 repair works for both sidecar versions and for `gnd fidelity`, and I found no defect.

All 27 files in the brief matched their SHA-256 values. The repository is at `c73d335c`, and the only untracked files are the two review folders.

## 1. Findings

No blocking findings.

- **F1 (style, nothing visible that wasn't already visible): an unknown key's name is shown as typed.** The error location is built from pydantic's location in `src/gnd/errors.py:27`, which `src/gnd/extract/manifest.py:382` puts into the reason. That location includes the name of a key the sidecar isn't allowed to have. So if a sidecar has the key `"Zq9 private observation"` under `feedback.unplaced[0]`, the reason, the issues and the text output all show `feedback.unplaced.0.Zq9 private observation: Extra inputs are not permitted`. This is the behaviour C1 asks for, since the key is the invalid field (the tests expect `unexpected` to appear). It also happens before redaction applies (the payload's `redaction` was `None`), and before GF2 the v1 sidecar error already printed keys and values. It only matters if an extractor writes document text as a key name. No change is needed.

## 2. What I checked and found true

**C1, field names without values.** In `manifest.py:378-385` the sidecar message is now built from `issue.path: issue.message` taken from `issues_from_validation_error`, which uses only pydantic's location and message, never the rejected input. I ran a secret string through `gnd verify` in both JSON and text output, for each of these invalid inputs:
- `note` set to an integer
- `nearest` set to a string
- `feedback` set to a string
- `unplaced` set to a dict keyed by the secret
- `span` set to a list
- `row_sha256` that isn't a hex digest
- a repeated observation `id`
- `skill` set to the secret
- `row_index` set to a string
- a v1 sidecar with `population_sha256` set to a list
- a sidecar whose top level is a list

Every case named the right field and none printed the value. The only case where the secret appeared was the key-name case in F1. The repeated-id error names its position and not the id itself.

**Fidelity consumer.** `fidelity/service.py:253` puts `str(error)` into the case reason. I tried a v2 sidecar with a bad nested `note`, a v1 sidecar with a bad `model_sha256`, and a v2 sidecar with an extra key, each in JSON and text output. Each reason names the field (for example `unexpected: Extra inputs are not permitted`) and none contains the secret.

**v1 privacy improved.** Before this change, `manifest.py` included pydantic's full error text, rejected values and all, for every sidecar. Now both `ExtractionSidecar` and `ExtractionSidecarV2` use the located form that shows no values.

**Include-backed coverage.** `test_feedback_resolves_an_included_fact_type` asserts that the root model has no `fact_types`, so every fact type the feedback references has to come from the pinned include. It then regenerates the bundle and passes with `recorded(2, 1)`. `binding_issue` reads fact IDs from `ModelIndex.for_model(model).iter_fact_types_shared()` on the loaded composed model, and code that read only the root document would find no fact types and fail this test.

**Tests.** `tests/test_extraction_feedback.py` and `tests/test_extraction_feedback_growth.py` pass: 44 passed.

**Code fitted to its examples.** The repair adds no regular expression, string split or special case. The `"; ".join` only puts together structured issue records and doesn't parse anything. The `Digest` (`^[0-9a-f]{64}$`) and `Text` (`\S`) patterns in `feedback.py` each describe a whole flat token, and the bad-digest input was rejected with a located message. The version check uses `type(version) is int`, so `True` is refused, which the existing tests cover.

## 3. What I could not check

- I didn't run the full default suite, only the two GF2 test files and my own probes, which I wrote as temporary tests in `/private/tmp` and deleted afterwards.
- Errors from `DocumentManifest` (the document manifest, not the sidecar) still include pydantic's full text in the fidelity reason. That was already the case before this change and GF2's privacy claim doesn't cover it, so I'm only noting it.
- I didn't read `phase-GF2-r2/review.md` or `FINDINGS.md`, to keep this review independent.

VERDICT: APPROVE
