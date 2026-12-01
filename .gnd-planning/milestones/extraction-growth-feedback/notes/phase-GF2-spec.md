# GF2 · Extraction feedback for the next growth round (#403)

**Owner-decided (2026-12-01).** Draft of December 1, 2026. Base commit `3bbdf651`. The [approved plan](extraction-growth-feedback-plan.md) assigns GF2 to owner priority 2. This draft has received no independent review.

## Obligations

| Source | Approval criterion | Gate |
|---|---|---|
| #403 and plan §4 GF2 | Capture unplaced claims and individual stretched rows during extraction, while preserving the source population. | T1–T3 |
| Plan §§0, 4, 6 | Validate spans, row identity, old sidecars and all existing digest bindings. Well-formed annotations preserve the checker outcome. | T1–T4 |
| Plan §§3–5, 9 | Give the next grower two independently usable observations and trace each to a distinct additive change. The handoff works before the GF5 routing edit. | T5–T6 |
| Plan §§3, 8–10 and GF1 close | Coordinate verifier ownership with GF4b. Retain GF1 disclosure and blind controls. Each must demonstration needs evidence at close. | T4, T7 |

## Goal and standing rules

A host that cannot place a claim can return to its passage. A host that stretched an emitted row can return to the row, see what it packed into a role, and propose a more expressive fact type. Use the model index, the bounded manifest reader, authenticated population and document bytes, and parsed JSON throughout. Aggregate counts describe what the extractor recorded. The fixture alone supplies an independent inventory against which omissions can be measured.

## Design

**Producer and wire format.** The executing gnd-extract skill writes `<population-stem>.extraction.json` beside the original population before verification, using the same raw-JSON convention and digest fields as today. Introduce sidecar v2 with a required `feedback` object. Its literal empty form is `{"unplaced":[],"stretched":[]}`. Preserve v1's closed shape and its existing reader behavior. New executions write both arrays, even when empty. A new reader accepts both versions. A v0.6.6 reader will refuse v2. The population, distinct anchor sidecar, and extraction bundle retain their current formats.

The [source document](GF2-cases/document.txt) and [worked wire example](GF2-cases/observation-example.json) contain exact offsets and hashes. The JSON example pairs the population's facts fragment with the sidecar's feedback fragment for inspection. In production they live in their respective files.

| Entry | Required fields | Optional fields |
|---|---|---|
| Unplaced claim | `id`, `span`, `note` | `nearest` as a closed object containing an existing `fact_type` ID and a nonblank `reason` |
| Stretched row | `id`, `fact_type`, `row_index`, `row_sha256`, `span`, `note` explaining the compromise | none |
| Source span | `document_sha256`, `start`, `end`, `excerpt_sha256` | none |

All new objects reject extra keys. IDs and text fields are nonblank strings; IDs are unique across both arrays, document-local and stable when another entry is withheld. Hashes are 64 lowercase hex digits. Offsets and row indices are strict nonnegative integers. A stretched entry selects one emitted row at zero-based `facts[fact_type][row_index]` in the bound population file. Permit at most one marker per selected row, even if its note explains several compromises. Multiple marked rows of one fact type count separately. Use the row's canonical JSON digest to detect selection of a different row even at a valid index. Compute it over the original parsed row using the repository's lossless JSON numeric reader and `canonical_json_bytes(row, exact_numbers=True)`, including its trailing newline. Population digest and index distinguish duplicate equal rows.

**Verification order and public outputs.** In `src/gnd/extract/manifest.py` extend the existing closed, byte-capped sidecar loader to dispatch by version. Preserve the existing v1 class/import surface and common fields read by fidelity. In `src/gnd/export/verification_service.py` keep existing manifest, safe-path, digest, model, population and header checks in their current order. After successful header checking and before checker composition, validate v2 evidence against the same authenticated buffers and resolved model. Read the raw facts array without sorting, deduplicating or coercing row values. Reuse `gnd.anchors.canonical_document_text` and `excerpt_matches`: each half-open range must select a nonempty excerpt from strict UTF-8 text normalized to NFC. The span document digest must equal the digest of the complete original document bytes. Decode once if spans exist. If the retained document exceeds the anchor cap, refuse a span-bearing sidecar explicitly. Empty or legacy feedback adds no document decoding requirement. Preserve the manifest byte cap and index lookups so that repeated entries do not require rescanning the whole document or population.

| Input at the public verifier | Expected behavior |
|---|---|
| v1 with absent feedback | Successful extraction reports `feedback={"status":"unknown","unplaced_claims":null,"stretched_rows":null}`. |
| v2 with valid feedback | Publish `feedback={"status":"recorded","unplaced_claims":2,"stretched_rows":1}` for the example. Empty arrays yield two zeros. In JSON place it under `extraction`; in normal text print one summary. Preserve checker exit and diagnostics for identical rows. |
| Missing/unknown version, missing v2 fields, duplicate observation ID or row marker, malformed type, extra key | Exit 3 with `extraction:sidecar-invalid`. Name the offending field or entry. |
| Wrong existing model/population/projection/document binding | Retain exit 3, `extraction:binding-mismatch`, and existing precedence over semantic annotation checks. |
| Structurally valid but invalid excerpt, referenced fact, index, or row hash | Exit 3, extraction state `failed`, rule `extraction:feedback-invalid` with the entry path. Example: `feedback.stretched[0].row_sha256`. Publish counts only after all feedback validates. |
| Explicitly skipped, missing sidecar, or failed extraction | Keep the existing state and exit; omit feedback counts. Apply existing output redaction policy. Avoid echoing excerpts, notes or row values in summaries or errors. |

The extractor owns the judgment that a fit was poor. The verifier authenticates references and checks internal consistency; it cannot prove coverage of an arbitrary document. In particular, a well-formed sidecar from which an observation was removed remains valid. The frozen inventory and withholding tests serve different purposes.

## The next round, worked end to end

The base fixture declares `run_metric_value(run, metric, value)` and the player types needed by the two additions, including dataset and count. Its population has two rows. Row 0 records the ordinary MAE. Row 1 records the metric as “MAE on Delta”. The example source also mentions accelerator count and optimizer. The fixture's expected unplaced IDs are exactly `{u-compute, u-optimizer}`.

| Verified observation | Host decision and independent source trace | Contribution to the next preview |
|---|---|---|
| `u-compute`: “Atlas used 8 GPUs.” | Follow its document and excerpt hashes and offsets. The passage supports a run and an accelerator count. | ADD operation `add-run-gpu-count`, creating `run_gpu_count(run,count)` with sample Atlas / 8 and the original source span. |
| `s-dataset`: “Atlas reported MAE 3 on Delta.” | Resolve the bound population digest, `run_metric_value[1]` and row hash. Compare the packed metric to the passage, which distinguishes MAE from Delta. | ADD operation `add-run-dataset-metric-value`, creating `run_dataset_metric_value(run,dataset,metric,value)` with sample Atlas / Delta / MAE / 3 and that passage's span. Row 0 provides a negative control. |
| `u-optimizer`: “Atlas used Adam.” | Record a deferred disposition. This fixture scopes the next round to compute and measurement context. | No operation. The observation stays available for later growth. |

Use **one existing EvolutionProposal with two ADD operations and one additive preview**. The host reads the verified sidecar, document and population. For each observation it records an operation ID or a deferred disposition in the round's evidence. For each proposed operation retain sidecar SHA-256 plus observation ID, source span, proposal ID, operation ID, target fact ID and the operation's `after_sha256`. For a stretched row also retain population digest, fact type, row index and row digest. Bind the trace to the exact proposal file digest. Store this as a host-authored JSON trace beside the round evidence; the evolve schema stays compatible. Recompute these bindings for every replay. The trace is auditable by joining to the actual operation in the preview, its candidate declaration and source passage.

Use the current additive preview command with model and proposal paths, a workspace containing the original source, `--records`, `--out`, `--policy additive`, and `--sample-document` pointing at that source. Where the extraction shows an existing fact type is populated, supply its ID through `--populated`. Validate the candidate and its declaration/sample spans against the source via the unattended validation route. Preview's sample-document checks for appends do not by themselves establish the provenance of a newly added fact. Each new fact cites its own excerpt in its declaration and sample provenance. The host uses the ordinary growth reply/proposal writer. No new ingestion flag is required.

### Withholding test

Hold source, population, base model, host selection policy and ordinary rows constant. Start each replay from the same base. Remove only the named observation from a fresh sidecar, verify it and run the same host handoff again. Build the operations from the available records; deleting operations from an already built proposal would skip the consumer under test.

| Available observations | Verify counts (unplaced, stretched) | Expected ADD operation IDs |
|---|---|---|
| Both selected observations plus deferred optimizer | (2, 1) | `add-run-gpu-count`, `add-run-dataset-metric-value` |
| Withhold compute | (1, 1) | `add-run-dataset-metric-value` only |
| Withhold stretched row | (2, 0) | `add-run-gpu-count` only |
| Withhold both selected observations | (1, 0) | Empty handoff; record optimizer as deferred and skip preview. The evolution proposal schema requires at least one operation. |

For each nonempty set require preview exit 0, exact operation membership and a source-valid candidate. Replay previously reviewed host decisions keyed to observations for a deterministic, credential-free test. This gate tests the documented interface and provenance, not a live model's ability to infer the same change.

## Verification ledger

- **T1 · Inventory.** Compare exact unplaced IDs and cited spans to a separately frozen expectation. Deliberately dropping either unplaced claim must fail that comparison. Verify both actual rows remain byte-identical.
- **T2 · Counts and parity.** Ordinary and stretched rows share a fact type. Marking two distinct rows counts two; marking the same row twice refuses. Compare empty/nonempty, legacy/collected, checker-clean and checker-violation cases. Changing only valid annotations preserves population bytes, checker diagnostics and exit band.
- **T3 · Binding and refusal.** Mutate model, projection, source and population independently. Also refresh the outer digest while keeping a stale row hash or excerpt. Exercise missing fact/row, wrong but in-range row, invalid nearest fact, reordered rows, multibyte decomposed Unicode, malformed UTF-8 with spans, invalid bounds, unknown keys and versions. Check diagnostic path, rule, state and exit.
- **T4 · Compatibility.** Read the frozen v1 sidecar at `tests/fixtures/roundtrip/faithful/extracted.population.extraction.json` from b3083a89. Also use the v0.6.6 extractor fixture with a matching sidecar from the original verifier helper. Record baseline exits before altering expectations. Retain blind fidelity's disclosure refusal, skipped and redacted routes, GF1's vocabulary matrix and include-backed verification. Fidelity must read common v2 fields and preserve its prior scoring semantics.
- **T5 · Round handoff.** Run the four cases above through the documented host procedure. Assert the unplaced and stretched traces independently down to their sample values, row locator where applicable, operation digests and source excerpts. Deliberately cross-wiring their traces must fail even when preview itself succeeds.
- **T6 · Documentation.** Update the executing skill and its normative `references/extraction-contract.md` with the v2 producer, integrity checks and next-round consumer. Document how a host reopens unresolved observations. Verify a reader can carry out T5 from those instructions alone. GF5 owns the later cadence paragraph.
- **T7 · Impact.** Run focused manifest/verify/fidelity, affected CLI payload and redaction tests, additive preview, GF1 and the two new fixture suites, plus `uv run python scripts/test_affected.py`. Update the component index and any exact successor pins for the changed public behavior. Preserve historical evidence. Record exact checks, fixture hashes and exits; a skipped must demonstration blocks closure.

## Implementation homes and scope

Reuse `extract.manifest` for closed version dispatch, `export.verification` for authenticated inputs, `gnd.anchors` for excerpt checks, and `gnd.payloads` / `gnd.output` for summaries. Component-index searches used “extraction sidecar” and “sample document”. Proposed private binder: `bind_extraction_feedback(sidecar, *, model, population_bytes, document_bytes)`, returning a validated summary or located issues. Keep typed feedback validation with extraction code. Preserve the public `read_extraction_sidecar(path)` entry point. Anticipated size is 120–220 runtime lines plus 180–350 test and fixture lines, subject to measurement. GF4b owns model-path equivalence. GF3's consolidation ranking, GF5's cadence edit, automatic growth/apply and release are outside GF2.

## Decisions for approval

| ID | Proposed ruling |
|---|---|
| D1 | Write closed v2 with both arrays required. Continue reading v1 as collection status unknown. |
| D2 | Bind each marked row by fact ID, zero-based index and canonical row digest within its population. Bind observations to the original document with NFC code-point spans and excerpt digests. |
| D3 | Use one additive preview, one operation per selected observation, and a digest-bound round trace. Permit a recorded deferral and an empty handoff. |
| D4 | Use this spec, the worked wire example and the independently enumerated fixture outcomes above as the approval instrument. Freeze executable positive and negative fixtures before implementing the reader and verifier. |

Approval is pending for D1–D4 and T1–T7. The proposed wire format, results and public diagnostics are design targets.

## Owner gate

The owner explicitly approved D1–D4 and T1–T7 in the draft at SHA-256 1df1265973863a3cb989cdfd293c6c25cc7cc496ae31269ce0c9011973f5712d (bc767685), authorized fixture freeze before implementation, verification, and independent review, and separately authorized the GF2 Opus review through the configured Anthropic account.
