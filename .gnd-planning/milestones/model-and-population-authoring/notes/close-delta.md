# Authoring close delta

Issue #332 adds per-file defaults with immutable provenance, mechanical fact readings and complete headed-clause lists. Issue #334 adds opt-in typed code generation and declared records, native component access and structural identity. Both are implemented on PR 346 for owner merge. They remain open pending merge.

Each phase ran independent review with public findings and repair dispositions. The first two phases preserve ordinary loaders and evaluator paths. The last two retain default output and tool signatures. Separate reviewed plan and phase rulings identify the accepted wire shape and verification obligations. External reporter signoff, merge, release and certification were outside the named work.

An additional historical test, test_rf2_helpers.py::test_diverged_encoder_source_unchanged, expects bab1c76fb43845f582b21ecd1e0569eab00156ecd10abe57003e217569397403 for gnd.output._canonical_payload. The observed source hash is 2a122898e7d39045982d462499adfc3b0ff6013fcf3f296299ab1c74ad02199b on the intake commit 83cd4170, the MA4 base and the implementation. This separately run native/refactoring selection passed 180 with this single pre-existing failure. No encoder or historical baseline was modified for it.
