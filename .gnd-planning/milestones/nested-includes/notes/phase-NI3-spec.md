# NI3 · Bind consumers to nested dependencies

Draft for the NI2 exit. This phase depends on NI2 acceptance. The plan gate, NI1 consumer inventory and NI2 corpus define its inputs.

## Public contracts

A version-6 authenticated flatten record uses format gnd-flattening/2. Keep the complete ordered id path, edge-local path, root-relative path and raw SHA-256 for every dependency. Each declaration retains its composing and authored addresses, declaring id path, owner digest and source mode. Use the authored root digest when the path is empty. Select the record version by outer model version, including a v6 root with one edge. All existing v5 records stay byte-identical. The flat model retains its declared version for re-entry.

Reader and writer share the resolved model snapshot. Build the v6 record from the verified closure. Extraction, verification, rooted witness/replay and PyRel bind that same record. Compare fresh bytes and sidecars, a stale descendant before publication, and a valid bottom-up re-pin. Historical input must include the complete closure, use only authenticated bytes and refuse missing or superfluous captures. Files may have disappeared since capture. Existing path components retain the ordinary historical safety checks.

Admit ordinary root-owned evolution edits against an inherited fact using complete before/candidate snapshots and preserve v5 snapshot compatibility. Explicitly refuse v6 re-pin proposals until the evolution locator can describe transitive historical replacements. The worked example updates authored pins directly. For consolidation, owner digests follow the declaring model at every depth. A published root preserves nested child-relative paths and its own immutable pins. Existing unsupported routes keep their guard.

## Verification

The four-layer corpus is the reference case. Assert ordered origin arrays and attachment ownership for all three layers. Change only a leaf and verify root and affected dependency hashes move while other declarations keep their coordinates. Recompute record digests independently. Test the v5 pinned pair in the NI1 suite. Exercise valid and stale consumers through the CLI and test historical replay with missing directories. Test ordinary evolution and publication for descendant ownership, and verify deterministic refusal of unsupported re-pin operations before mutation. Run the affected selector, structural guards, focused consumer tests and the whole-repository Ruff baseline comparison. One Claude Code phase diff review is selected.

## Design and evidence

Keep composition in model/_includes.py, flat encoding in model/flattening.py, evolution conversion in evolve/_includes.py and authenticated union intake in evolve/consolidation_inputs.py. Reuse bounded reading and one traversal. The metadata producer must remain total for malformed captures. Preserve current path confinement, source mode admission, byte and graph limits. Compare actual bytes for any representation dispute. The representation reference owns the user contract. Estimate 150–350 source lines and 100–250 tests lines.

The pre-implementation oracle in evidence/NI3/expected.json records the three edge digests and the attachment ownership fields. It was computed directly from the four authored files with Python's JSON and SHA-256 libraries. Missing source modes serialize as JSON null. For imported layers use the authored source mode. Each origin also records its composed address and element id. All edge paths are relative to the outer trusted directory. The declared path is relative to its declaring file.
