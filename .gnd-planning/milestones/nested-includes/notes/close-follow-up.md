# Follow-up to the five valid close reviews

The three original panel subjects remain unchanged. This note records actions following the advisory report. [The approved gate](../001-plan-gate.md) governs the pinned plan. Its header describes its status before that gate. The [NI1 inventory](NI1-inventory.md) identifies 11 consumer groups and the affected version readers. The plan gate records the compatibility and unattended decisions, and the [NI2 spec](phase-NI2-spec.md) fixes the limits and the 30-second ceiling before measurement.

## Route and limit evidence

The [NI3 matrix](NI3-consumers.md) identifies the supported operations and their identity checks. The interim NI2 global refusal was lifted for supported paths in NI3. A successful PyRel export, for example, must authenticate the tree. It would be a regression to require that export to report an unsupported route. Historical and census lanes are test selections, not model entry points.

The final admission controls in `tests/test_mc1_guards.py` passed all 69 cases. These include 34 parameterized v6 cases, the matching 34 v5 cases and one packaged-fixture inventory. The table groups actual assertions by outcome. A refusal before a copy or write is called out only where the fixture checks it.

| Entry points in guard suite | Observed behavior |
|---|---|
| Codegen emit and manifest, conformance currency | Unsupported route before adding files to the model directory |
| Codegen, conformance and measure CLI | Exit 3 with unsupported route and no output directory |
| Standalone validate and migration | Unsupported route with a pointer to rooted validation |
| Batch, fidelity and document checks | Unsupported route through the existing aggregate or CLI result |
| Lean, Soufflé, application execute and proposal | Unsupported route with no output directory |
| RAI import and recovery | Unsupported route before temporary copying |
| Session case-model and bound copy, contract, replay, judgments and composition verification | Unsupported route at the entry guard. Session bound-copy creates no view. Composition verification guards before its reader. |
| Unrooted witness input, in-memory witness, mechanical judgment and application runtime side calls | Unsupported route at the guarded service boundary |
| Population compose, discovery, ILP preparation and rooted judgments | Changed vocabulary triggers hash mismatch, including the wrapped judgments binding error |
| Evolution authored parse and rooted loading | Parsing preserves the authored declaration. Rooted loading authenticates it and rejects stale pins. Unrooted loading reports unresolved. |
| PyRel rules | Renders include metadata and flattening digest in memory, without adding files to the model directory |

In `tests/test_nested_model_includes.py`, the depth and visit test exercises 8/9 and 64/65 edges. The byte-budget test exercises 10 MiB and 32 MiB and one byte beyond each, and asserts the preset wall-time ceiling on both deep shapes. The path-alias test rejects a hard link and repeated file, while accepting distinct files with identical bytes. The new fan-out test accepts eight children, counts one semantic validation for each visited import, and rejects a ninth child. The sibling test rejects a fact which borrows an object declared only by a sibling, and accepts it once the object is a descendant of the declaring layer. A process-local mutation disabling imported-layer semantic checks made the negative control fail with “DID NOT RAISE ModelValidationError”. The ordinary tree module plus the NI1 v5 exact-byte fixture passed all 25 cases.

## Author workflow and release scope

A symlinked ancestor in the absolute input model path produced exit 3 with `include:unreadable`. Using the physical model path with the same symlink in the output path produced exit 0 and the expected flattening record. This is the distinction documented by the example. The development checkout and published CLI can both identify as 0.7.1. The worked example requires this checkout, and the documented command selects it. Release numbering remains with release preparation.

PR 418 implements the nested authored-vocabulary request in issue 416. The issue stays open pending merge. The alternative flat snapshot distribution scheme, remote dependencies, diamonds and importing unattended layers remain outside this change. An unattended outer root can still import eligible reviewed layers.

## Independent review coverage

Every phase received its selected independent diff review and one confirmation. Neither instrument issued independent approval of the later corrective bytes in NI1 (tests and inventory), NI2 (source-label and collision diagnostics), NI3 (publication basename and parsing), or NI4 (input-path wording). Gemini considered the NI3 gap blocking. Under the delegated close ruling, accept local verification for these bounded final repairs. The phase ledgers preserve the exact reviewed commits and findings. No policy requires an approving final opinion for each corrective edit, and no further approval or independent opinion is implied. The final cross-milestone runs cover the integrated runtime, including the NI3 correction.

The full instrument attempted all six seats. Codex approved. Claude, Qwen and GLM requested revisions. Gemini blocked on NI3 review coverage. Kimi was missing. Qwen's response retained eight of nine declared concerns. Its ninth cited a path outside the three offered artifacts and was dropped. Fourteen of the 17 retained concerns had anchored evidence, including all of Claude's, Qwen's and GLM's. None of Gemini's three quoted observations was automatically anchored. Their substantive claims were checked against the phase records and the two symlink demonstrations. The signed-off work is the delegated milestone scope only. No merge, release or certification is authorized.
