---
name: gnd-merge-sanity
description: Legacy receipt-check mode of gnd-merge. Use on explicit request or before reasoning from a published consolidation. Trace the premises back to original roots and passages. For preview, publication or recovery use gnd-merge.
---

# Check reasoning against a merged model

When invoked directly by its legacy name, tell the user once before proceeding: “Deprecated in GND 0.7.0: gnd-merge-sanity. Use gnd-merge for read-only receipt tracing for new requests.” Continue the requested operation with its existing checks. When another skill references this procedure internally, omit the notice.

The read-only receipt operation of [gnd-merge](../gnd-merge/SKILL.md) uses this tracing procedure.

Start with the proposed conclusion, the published destination, and any supplied original roots and documents. For a reasoning request, write down the premises that could change the answer. Record the source, time, population, modality, units and qualifiers the conclusion assumes. For an explicit whole-merge check, work through the mappings and rules in batches and report what remains unchecked. Publishing a merge alone does not trigger this skill.

## Follow the evidence

1. Identify the revision from `receipt.json`. Match it to the recorded publication receipt digest when available. Verify each consumed artifact against its entry in the receipt. Use structured parsers to select records locally before bringing them into context. If reusing a previous finding, match the receipt, original source and document digests, claim, scope and premises. Widening the question may require more evidence.
2. For a row, identify the exact assertion being used. If it comes from an embedded model sample or a rendering, compare it with the population row the helper returns. Follow the destination fact ID and zero-based row through `verbalization/attributions.json`. Retain every contributing source, including counterevidence. The helper below retrieves a page of witnesses. With the original model files it compares the merged role bindings to the original typed rows. Numeric roles compare by their decimal value on the wire, including equivalent integer and fractional spellings. Booleans and strings retain their own types. With the documents it verifies the byte digests and extracts the cited half-open character ranges from canonical text. Supply original roots with their pinned includes and references beside them. A seed-owned row may require the original pin.

   ```sh
   python SKILL_DIR/scripts/trace_row.py DEST FACT_ID ROW --source A.json --source B.json --document A.txt --document B.txt
   ```

   Replace `SKILL_DIR` with this skill’s installed directory and run the command with the Python interpreter that has GND installed. For a POSIX `uv tool install get-nick-done` installation, that interpreter is `"$(uv tool dir)/get-nick-done/bin/python"`. Use `--receipt-sha256 SHA` to pin a known publication. Follow `next_offset` with `--offset N` for additional witnesses. Exit 2 reports a concrete row contradiction. Exit 3 reports unavailable or inconsistent lineage. Exit 0 means the trace ran. Inspect `source_row_checked`, excerpts, approved drops and remaining witnesses before drawing a conclusion. For an indirect attribution, verify the connecting mapping, membership or lifted rule before using the row as evidence. A truncated excerpt includes the first 1,000 characters of the verified span. Retrieve the rest of the passage when the claim depends on it. Missing originals or passages leave the corresponding comparison open. Respect the project’s disclosure setting for source values and quotations.
3. For a rule, identity, type or derived conclusion, trace each premise. Read the relevant records from `constraint-origins.json`, `origin-table.json`, `mappings.json`, `identities.json` and `reviewed-proposal.json`. Resolve source-local IDs by root digest. Locate the original declaration, seed rule or attachment; compare its quantifier, role order, population and modality with the merged assertion. Compare rule verdicts in `constraints.json` and the actual `population.json` coverage. Use concrete witnesses or replayable derivations when available. For a negative or universal claim, establish that all relevant source relations and domains were covered. A schema conflict may require a legal source counterexample even when all observed rows pass.
4. Read just the passages needed to decide the disputed meaning, in context on either side of the span when necessary. For rules, use the provenance spans on the original declaration. Verify the raw document SHA-256, normalize UTF-8 text to NFC, and verify the SHA-256 of the specified excerpt before quoting. The source-specific renderings under `views/<root digest>/` help locate claims; the original model and passage provide independent evidence. Track qualifiers through the same result identity. If a source is itself a published merge, recurse on the relevant premise and stop on repeated receipt/claim pairs.

## Raise a scoped exception

Return a verdict for each necessary premise and then for the conclusion.

- **Contradicted** means two assertions about the same subject under compatible conditions cannot both hold, or a concrete source counterexample falsifies the merged claim. Raise a **merge sanity exception** with the exact claim, merged coordinate, original root and coordinate, differing values or rules, and the smallest relevant passage and locator. State whether the discrepancy lies between merge and model, model and text, or the sources themselves.
- **Unresolved** means the conclusion needs an unsupported equivalence, a missing qualifier, unreported population, unverified source or incomplete search. Name the missing evidence and withhold that dependent inference. Distinct reports of opposite winners on different benchmarks can both be true. Neither report by itself warrants an unconditional ordering.
- **Supported within scope** means the traced premises warrant this answer under the stated conditions. List the sources and limits. An approved role drop can limit an answer; a deontic warning can describe a violated obligation. Neither alone establishes a logical contradiction.

Surface the exception to the caller before using the disputed premise. Continue with independent conclusions where possible. Return findings directly; leave the model, publication and source files intact. The calling agent performs the check locally and expands it only as needed.
